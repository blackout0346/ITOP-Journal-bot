import asyncio

from telebot.async_telebot import AsyncTeleBot
from top_academy_api.exceptions import TopAcademyAuthError

from Services.schedule_monitor_service import (
    LessonSnapshot,
    ScheduleChange,
    ScheduleMonitorService,
)

from .helpers import esc, format_date_ru


def _format_lesson(item: LessonSnapshot) -> str:
    return (
        f"<b>{item.lesson} пара</b> · <code>{esc(item.started_at)}–{esc(item.finished_at)}</code>\n"
        f"📘 <b>{esc(item.subject_name)}</b> · Каб. <b>{esc(item.room_name)}</b> · {esc(item.teacher_name)}"
    )


def _format_modified(old: LessonSnapshot, new: LessonSnapshot) -> str:
    diffs: list[str] = []
    if old.subject_name != new.subject_name:
        diffs.append(f"Предмет: <s>{esc(old.subject_name)}</s> → <b>{esc(new.subject_name)}</b>")
    if old.room_name != new.room_name:
        diffs.append(f"Кабинет: <s>{esc(old.room_name)}</s> → <b>{esc(new.room_name)}</b>")
    if (old.started_at, old.finished_at) != (new.started_at, new.finished_at):
        diffs.append(
            f"Время: <s>{esc(old.started_at)}–{esc(old.finished_at)}</s> → "
            f"<code>{esc(new.started_at)}–{esc(new.finished_at)}</code>"
        )
    if old.teacher_name != new.teacher_name:
        diffs.append(f"Преподаватель: <s>{esc(old.teacher_name)}</s> → <b>{esc(new.teacher_name)}</b>")

    details = "\n   ".join(diffs)
    return (
        f"✏️ <b>Изменена {new.lesson} пара</b> ({esc(new.subject_name)}):\n"
        f"   {details}"
    )


class NotificationController:
    def __init__(self, monitor: ScheduleMonitorService, interval_seconds: int = 300) -> None:
        self._monitor = monitor
        self._interval_seconds = max(30, interval_seconds)

    async def toggle(self, user_id: int, chat_id: int) -> str:
        if not self._monitor.is_authorized(user_id):
            return "🔒 Сначала войдите в аккаунт командой /login"

        if self._monitor.is_enabled(user_id):
            self._monitor.disable(user_id)
            return "🔕 Уведомления об изменении расписания <b>выключены</b>."

        self._monitor.enable(user_id, chat_id)
        try:
            await self._monitor.check_user_changes(user_id)
        except Exception:
            pass

        minutes = max(1, self._interval_seconds // 60)
        return (
            "🔔 Уведомления об изменении расписания <b>включены</b>.\n"
            f"Проверка расписания на сегодня и завтра каждые ~{minutes} мин."
        )

    def format_change(self, change: ScheduleChange) -> str:
        lines = [
            f"🔔 <b>Изменение в расписании на {format_date_ru(change.target_date)}!</b>\n"
            "━━━━━━━━━━━━━━━━━━"
        ]
        for item in change.added:
            lines.append(f"\n➕ <b>Добавлена пара:</b>\n{_format_lesson(item)}")
        for item in change.removed:
            lines.append(f"\n➖ <b>Отменена пара:</b>\n{_format_lesson(item)}")
        for old_item, new_item in change.modified:
            lines.append(f"\n{_format_modified(old_item, new_item)}")
        return "\n".join(lines)

    async def check_now(self, bot: AsyncTeleBot) -> None:
        for user_id in self._monitor.subscribed_user_ids():
            chat_id = self._monitor.get_chat_id(user_id)
            if chat_id is None:
                continue

            try:
                changes = await self._monitor.check_user_changes(user_id)
            except TopAcademyAuthError:
                self._monitor.disable(user_id)
                try:
                    await bot.send_message(
                        chat_id,
                        "⚠️ Сессия Журнала истекла, уведомления остановлены. Войдите снова: /login",
                    )
                except Exception:
                    pass
                continue
            except Exception:
                continue

            for change in changes:
                try:
                    await bot.send_message(chat_id, self.format_change(change))
                except Exception:
                    pass

    async def send_test_notification(
        self,
        bot: AsyncTeleBot,
        user_id: int,
        chat_id: int,
    ) -> str | None:
        if not self._monitor.is_authorized(user_id):
            return "🔒 Сначала войдите в аккаунт командой /login"

        was_enabled = self._monitor.is_enabled(user_id)
        if not was_enabled:
            self._monitor.enable(user_id, chat_id)

        try:
            await self._monitor.check_user_changes(user_id)
            self._monitor.inject_test_snapshot(user_id)
            changes = await self._monitor.check_user_changes(user_id)
        except TopAcademyAuthError:
            self._monitor.disable(user_id)
            return "⚠️ Сессия истекла. Выполните вход заново: /login"
        except Exception as exc:
            return f"⚠️ Не удалось выполнить тестовую проверку: <code>{esc(exc)}</code>"
        finally:
            if not was_enabled:
                self._monitor.disable(user_id)

        if not changes:
            return "ℹ️ Изменения не обнаружены."

        for change in changes:
            await bot.send_message(chat_id, self.format_change(change))
        return None

    async def run_polling_loop(self, bot: AsyncTeleBot) -> None:
        while True:
            await asyncio.sleep(self._interval_seconds)
            await self.check_now(bot)
