import unittest
from datetime import date, timedelta
from types import SimpleNamespace

from top_academy_api.exceptions import TopAcademyAuthError

from Controllers.notification_controller import NotificationController
from Services.cache_service import RedisCacheService
from Services.schedule_monitor_service import ScheduleMonitorService
from tests.test_redis_cache import FakeRedisClient


class FakeSubscriptionStore:
    def __init__(self, *, enabled: bool = True) -> None:
        self._enabled = enabled
        self.records: dict[int, int] = {}

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def save_subscription(self, user_id: int, chat_id: int) -> bool:
        if not self._enabled:
            return False
        self.records[user_id] = chat_id
        return True

    async def delete_subscription(self, user_id: int) -> bool:
        if not self._enabled:
            return False
        return self.records.pop(user_id, None) is not None

    async def list_subscriptions(self) -> dict[int, int]:
        if not self._enabled:
            return {}
        return dict(self.records)


def _make_item(
    target_date: date,
    lesson: int,
    started_at: str,
    finished_at: str,
    subject_name: str,
    room_name: str,
    teacher_name: str,
) -> SimpleNamespace:
    return SimpleNamespace(
        date=target_date.isoformat(),
        lesson=lesson,
        started_at=started_at,
        finished_at=finished_at,
        subject_name=subject_name,
        room_name=room_name,
        teacher_name=teacher_name,
    )


class FakeSessionService:
    def __init__(self, authorized_users: set[int] | None = None) -> None:
        self.authorized_users = authorized_users or set()

    def is_authorized(self, user_id: int) -> bool:
        return user_id in self.authorized_users


class FakeScheduleService:
    def __init__(self) -> None:
        self.schedules: dict[tuple[int, date], list[SimpleNamespace]] = {}
        self.raise_auth_error_for: set[int] = set()

    async def get_day(self, user_id: int, target_date: date) -> list[SimpleNamespace]:
        if user_id in self.raise_auth_error_for:
            raise TopAcademyAuthError("Token expired", status_code=401)
        return list(self.schedules.get((user_id, target_date), []))


class FakeBot:
    def __init__(self) -> None:
        self.sent_messages: list[tuple[int, str]] = []

    async def send_message(self, chat_id: int, text: str) -> None:
        self.sent_messages.append((chat_id, text))


class ScheduleNotificationsTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.user_id = 1001
        self.chat_id = 5001
        self.today = date.today()
        self.tomorrow = self.today + timedelta(days=1)

        self.sessions = FakeSessionService({self.user_id})
        self.schedule = FakeScheduleService()
        self.monitor = ScheduleMonitorService(self.sessions, self.schedule)
        self.controller = NotificationController(self.monitor, interval_seconds=300)
        self.bot = FakeBot()

        self.schedule.schedules[(self.user_id, self.today)] = [
            _make_item(self.today, 1, "09:00", "10:30", "Python", "101", "Иванов И.И."),
            _make_item(self.today, 2, "10:45", "12:15", "Базы данных", "102", "Петров П.П."),
        ]
        self.schedule.schedules[(self.user_id, self.tomorrow)] = [
            _make_item(self.tomorrow, 1, "09:00", "10:30", "Алгоритмы", "301", "Сидоров С.С."),
        ]

    async def test_first_check_sets_baseline_without_notification(self) -> None:
        self.monitor.enable(self.user_id, self.chat_id)

        await self.controller.check_now(self.bot)
        self.assertEqual(self.bot.sent_messages, [])

        # Повторная проверка без изменений тоже не отправляет уведомление
        await self.controller.check_now(self.bot)
        self.assertEqual(self.bot.sent_messages, [])

    async def test_detects_modified_added_and_removed_lessons(self) -> None:
        self.monitor.enable(self.user_id, self.chat_id)
        await self.controller.check_now(self.bot)
        self.assertEqual(self.bot.sent_messages, [])

        # Меняем 1-ю пару (кабинет и время), отменяем 2-ю пару и добавляем 3-ю пару
        self.schedule.schedules[(self.user_id, self.today)] = [
            _make_item(self.today, 1, "09:15", "10:45", "Python", "205", "Иванов И.И."),
            _make_item(self.today, 3, "12:30", "14:00", "Git <Основы>", "205", "Кузнецов А.А."),
        ]
        # На завтра меняем предмет 1-й пары
        self.schedule.schedules[(self.user_id, self.tomorrow)] = [
            _make_item(self.tomorrow, 1, "09:00", "10:30", "Сети", "301", "Сидоров С.С."),
        ]

        await self.controller.check_now(self.bot)

        self.assertEqual(len(self.bot.sent_messages), 2)

        chat_today, msg_today = self.bot.sent_messages[0]
        self.assertEqual(chat_today, self.chat_id)
        self.assertIn("Изменена 1 пара", msg_today)
        self.assertIn("<s>101</s> → <b>205</b>", msg_today)
        self.assertIn("<s>09:00–10:30</s> → <code>09:15–10:45</code>", msg_today)
        self.assertIn("Отменена пара", msg_today)
        self.assertIn("Базы данных", msg_today)
        self.assertIn("Добавлена пара", msg_today)
        self.assertIn("Git &lt;Основы&gt;", msg_today)

        chat_tomorrow, msg_tomorrow = self.bot.sent_messages[1]
        self.assertEqual(chat_tomorrow, self.chat_id)
        self.assertIn("<s>Алгоритмы</s> → <b>Сети</b>", msg_tomorrow)

        # Третья проверка без новых изменений снова молчит
        self.bot.sent_messages.clear()
        await self.controller.check_now(self.bot)
        self.assertEqual(self.bot.sent_messages, [])

    async def test_toggle_notifications_and_unauthorized_guard(self) -> None:
        unauth_reply = await self.controller.toggle(9999, 9999)
        self.assertIn("/login", unauth_reply)

        on_reply = await self.controller.toggle(self.user_id, self.chat_id)
        self.assertIn("включены", on_reply)
        self.assertTrue(self.monitor.is_enabled(self.user_id))

        off_reply = await self.controller.toggle(self.user_id, self.chat_id)
        self.assertIn("выключены", off_reply)
        self.assertFalse(self.monitor.is_enabled(self.user_id))

        # После выключения изменения не приходят
        self.schedule.schedules[(self.user_id, self.today)].append(
            _make_item(self.today, 4, "14:15", "15:45", "Docker", "404", "Орлов О.О.")
        )
        await self.controller.check_now(self.bot)
        self.assertEqual(self.bot.sent_messages, [])

    async def test_auth_error_disables_notifications_and_notifies_once(self) -> None:
        self.monitor.enable(self.user_id, self.chat_id)
        await self.controller.check_now(self.bot)

        self.schedule.raise_auth_error_for.add(self.user_id)
        await self.controller.check_now(self.bot)

        self.assertEqual(len(self.bot.sent_messages), 1)
        self.assertEqual(self.bot.sent_messages[0][0], self.chat_id)
        self.assertIn("Сессия Журнала истекла", self.bot.sent_messages[0][1])
        self.assertFalse(self.monitor.is_enabled(self.user_id))

        # Повторный тик не спамит сообщением об истекшей сессии
        self.bot.sent_messages.clear()
        await self.controller.check_now(self.bot)
        self.assertEqual(self.bot.sent_messages, [])

    async def test_snapshots_persist_in_redis_across_restarts(self) -> None:
        fake_redis = FakeRedisClient()
        cache = RedisCacheService(client=fake_redis)
        sub_store = FakeSubscriptionStore()

        monitor1 = ScheduleMonitorService(
            self.sessions,
            self.schedule,
            cache=cache,
            subscription_store=sub_store,
        )
        await monitor1.enable_async(self.user_id, self.chat_id)
        changes1 = await monitor1.check_user_changes(self.user_id)
        self.assertEqual(changes1, [])
        self.assertIn(f"ittop:notify_snap:{self.user_id}:{self.today.isoformat()}", fake_redis.store)

        # Меняем расписание пока бот «перезапускается»
        self.schedule.schedules[(self.user_id, self.today)] = [
            _make_item(self.today, 1, "09:00", "10:30", "Python", "999", "Иванов И.И."),
            _make_item(self.today, 2, "10:45", "12:15", "Базы данных", "102", "Петров П.П."),
        ]

        monitor2 = ScheduleMonitorService(
            self.sessions,
            self.schedule,
            cache=cache,
            subscription_store=sub_store,
        )
        restored = await monitor2.restore_subscriptions()
        self.assertEqual(restored, 1)

        controller2 = NotificationController(monitor2, interval_seconds=300)
        await controller2.check_now(self.bot)
        self.assertEqual(len(self.bot.sent_messages), 1)
        self.assertIn("<s>101</s> → <b>999</b>", self.bot.sent_messages[0][1])

        # Отключение очищает подписку и снапшоты из Redis и БД
        await monitor2.disable_async(self.user_id)
        self.assertNotIn(self.user_id, sub_store.records)
        self.assertNotIn(f"ittop:notify_snap:{self.user_id}:{self.today.isoformat()}", fake_redis.store)

    async def test_subscription_restores_from_store_when_redis_empty(self) -> None:
        fake_redis = FakeRedisClient()
        cache = RedisCacheService(client=fake_redis)
        sub_store = FakeSubscriptionStore()

        monitor1 = ScheduleMonitorService(
            self.sessions,
            self.schedule,
            cache=cache,
            subscription_store=sub_store,
        )
        await monitor1.enable_async(self.user_id, self.chat_id)

        # Очищаем Redis (имитация рестарта Redis без AOF или отключённого Redis)
        fake_redis.store.clear()

        monitor2 = ScheduleMonitorService(
            self.sessions,
            self.schedule,
            cache=cache,
            subscription_store=sub_store,
        )
        restored = await monitor2.restore_subscriptions()
        self.assertEqual(restored, 1)
        self.assertTrue(monitor2.is_enabled(self.user_id))
        self.assertEqual(monitor2.get_chat_id(self.user_id), self.chat_id)
        self.assertIn(f"ittop:notify_sub:{self.user_id}", fake_redis.store)


if __name__ == "__main__":
    unittest.main()
