import fnmatch
import os
import time
import unittest
from datetime import date
from types import SimpleNamespace
from unittest.mock import patch

from redis.exceptions import ConnectionError as RedisConnectionError
from top_academy_api.models.auth import AuthLogin
from top_academy_api.models.dashboard import LeaderPointsResponse
from top_academy_api.models.rating import GroupRating, StreamRating
from top_academy_api.models.schedule import ScheduleDay, ScheduleMonth
from top_academy_api.models.user import UserInfo

from config import load_config
from Services.cache_service import RedisCacheService
from Services.homework_service import HomeworkService
from Services.metrics_service import MetricsService
from Services.profile_service import ProfileService
from Services.public_files_service import PublicFilesService
from Services.rating_service import RatingService
from Services.schedule_monitor_service import ScheduleMonitorService
from Services.schedule_service import ScheduleService
from Services.session_service import SessionService


class FakeRedisClient:
    """Минимальный in-memory аналог redis.asyncio.Redis для тестов."""

    def __init__(self, *, fail: bool = False) -> None:
        self.store: dict[str, tuple[str, int | None]] = {}
        self.fail = fail
        self.get_calls = 0
        self.set_calls = 0

    def _check(self) -> None:
        if self.fail:
            raise RedisConnectionError("Redis unavailable")

    async def ping(self) -> bool:
        self._check()
        return True

    async def get(self, key: str) -> str | None:
        self._check()
        self.get_calls += 1
        entry = self.store.get(key)
        return entry[0] if entry is not None else None

    async def set(self, key: str, value: str, ex: int | None = None) -> bool:
        self._check()
        self.set_calls += 1
        self.store[key] = (value, ex)
        return True

    async def delete(self, *keys: str) -> int:
        self._check()
        removed = 0
        for key in keys:
            if key in self.store:
                del self.store[key]
                removed += 1
        return removed

    async def scan_iter(self, match: str = "*", count: int = 100):
        self._check()
        for key in list(self.store.keys()):
            if fnmatch.fnmatch(key, match):
                yield key


class FakeTopAcademyClient:
    """Имитация TopAcademyClient с эндпоинтами и подсчётом HTTP-вызовов."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict | None]] = []
        self.homework_page_size = 20
        self.homework_max_pages = 5
        self.day_version = 1
        self.group_points_version = 1
        self.user_full_name = "Иванов Иван"

        self.schedule = _FakeScheduleEndpoints(self)
        self.rating = _FakeRatingEndpoints(self)
        self.user = _FakeUserEndpoints(self)
        self.profile = _FakeProfileEndpoints(self)
        self.settings_extra = _FakeSettingsExtraEndpoints(self)
        self.metrics = _FakeMetricsEndpoints(self)
        self.public = _FakePublicEndpoints(self)

    async def _request(
        self,
        method: str,
        endpoint: str,
        *,
        params=None,
        json_=None,
        data=None,
        files=None,
        headers=None,
        raise_for_status: bool = True,
        skip_auth_refresh: bool = False,
    ):
        self.calls.append((method, endpoint, params))
        if endpoint == "/schedule/operations/get-by-date":
            return [
                {
                    "date": params["date_filter"],
                    "lesson": 1,
                    "started_at": "09:00",
                    "finished_at": "10:30",
                    "teacher_name": "Петров П.П.",
                    "subject_name": f"Python v{self.day_version}",
                    "room_name": "101",
                }
            ]
        if endpoint == "/schedule/operations/get-month":
            return [
                {
                    "date": params["date_filter"],
                    "lesson": 1,
                    "started_at": "09:00",
                    "finished_at": "10:30",
                    "teacher_name": "Петров П.П.",
                    "subject_name": "Алгоритмы",
                    "room_name": "202",
                }
            ]
        if endpoint == "/schedule/operations/get-by-date-range":
            return [{"date": params["date_start"], "subject_name": "Сети"}]
        if endpoint == "/schedule/operations/month-events":
            return [{"event": "Хакатон", "date": params["date_filter"]}]
        if endpoint == "/dashboard/progress/leader-group-points":
            return {
                "totalCount": 25,
                "studentPosition": self.group_points_version,
                "weekDiff": 2,
                "monthDiff": 4,
            }
        if endpoint == "/dashboard/progress/leader-stream-points":
            return {"totalCount": 120, "studentPosition": 10, "weekDiff": 1, "monthDiff": 3}
        if endpoint == "/dashboard/progress/leader-group":
            return [
                {"id": 1, "full_name": "Лидер Группы", "photo_path": None, "position": 1, "amount": 500}
            ]
        if endpoint == "/dashboard/progress/leader-stream":
            return [
                {"id": 2, "full_name": "Лидер Потока", "photo_path": None, "position": 1, "amount": 900}
            ]
        if endpoint == "/settings/user-info":
            return {
                "groups": [{"id": 10, "name": "П-11", "group_status": 1, "is_primary": True}],
                "current_group_id": 10,
                "photo": "https://example.com/photo.jpg",
                "full_name": self.user_full_name,
                "age": 18,
                "group_name": "П-11",
                "stream_name": "Python",
                "birthday": "2008-01-01",
                "gaming_points": [{"new_gaming_point_types__id": 1, "points": 250}],
            }
        if endpoint == "/profile/statistic/student-achievements":
            return [{"id": 1, "achievements_name": "Отличник"}]
        if endpoint == "/profile/operations/settings":
            return {"theme": "dark"}
        if endpoint == "/profile/operations/settings" and method == "POST":
            return {"ok": True}
        if endpoint == "/settings/change-current-group":
            return {"ok": True}
        if endpoint == "/homework/operations/list":
            if params.get("page", 1) > 1:
                return []
            return []
        if endpoint == "/homework/evaluation/operations/get":
            return {
                "id": params["id"],
                "id_spec": 5,
                "id_teach": 12,
                "id_group": 10,
                "fio_teach": "Петров П.П.",
                "name_spec": "Python",
                "theme": "Redis",
                "completion_time": "2026-12-10",
                "creation_time": "2026-12-01",
                "overdue_time": None,
                "filename": None,
                "file_path": None,
                "comment": None,
                "status": 3,
                "common_status": 3,
                "homework_stud": None,
                "homework_comment": None,
                "cover_image": None,
            }
        if endpoint == "/dashboard/info/future-exams":
            return [{"name_spec": "Базы данных", "date": "2026-12-20"}]
        if endpoint == "/public/translations":
            return {"hello": "Привет"}
        if endpoint == "/auth/refresh":
            return {
                "access_token": "new-access-token",
                "refresh_token": "new-refresh-token",
                "expires_in_access": int(time.time()) + 21600,
                "expires_in_refresh": int(time.time()) + 2592000,
            }
        return {"ok": True}


class _FakeScheduleEndpoints:
    def __init__(self, client: FakeTopAcademyClient) -> None:
        self._client = client

    async def get_schedule_day(self, target_date) -> ScheduleDay:
        d = target_date.isoformat() if isinstance(target_date, date) else str(target_date)
        data = await self._client._request("GET", "/schedule/operations/get-by-date", params={"date_filter": d})
        return ScheduleDay.model_validate(data)

    async def get_schedule_month(self, target_date) -> ScheduleMonth:
        d = target_date.isoformat() if isinstance(target_date, date) else str(target_date)
        data = await self._client._request("GET", "/schedule/operations/get-month", params={"date_filter": d})
        return ScheduleMonth.model_validate(data)

    async def get_by_date_range(self, date_start, date_end, *, extra_params=None):
        s = date_start.isoformat() if isinstance(date_start, date) else str(date_start)
        e = date_end.isoformat() if isinstance(date_end, date) else str(date_end)
        params = {"date_start": s, "date_end": e, **(extra_params or {})}
        return await self._client._request("GET", "/schedule/operations/get-by-date-range", params=params)

    async def get_month_events(self, target_date):
        d = target_date.isoformat() if isinstance(target_date, date) else str(target_date)
        return await self._client._request("GET", "/schedule/operations/month-events", params={"date_filter": d})


class _FakeRatingEndpoints:
    def __init__(self, client: FakeTopAcademyClient) -> None:
        self._client = client

    async def get_leader_group_points(self) -> LeaderPointsResponse:
        return LeaderPointsResponse.model_validate(
            await self._client._request("GET", "/dashboard/progress/leader-group-points")
        )

    async def get_leader_stream_points(self) -> LeaderPointsResponse:
        return LeaderPointsResponse.model_validate(
            await self._client._request("GET", "/dashboard/progress/leader-stream-points")
        )

    async def get_group_leaders(self) -> GroupRating:
        return GroupRating.model_validate(
            await self._client._request("GET", "/dashboard/progress/leader-group")
        )

    async def get_leader_stream(self) -> StreamRating:
        return StreamRating.model_validate(
            await self._client._request("GET", "/dashboard/progress/leader-stream")
        )


class _FakeUserEndpoints:
    def __init__(self, client: FakeTopAcademyClient) -> None:
        self._client = client

    async def get_info(self) -> UserInfo:
        return UserInfo.model_validate(await self._client._request("GET", "/settings/user-info"))


class _FakeProfileEndpoints:
    def __init__(self, client: FakeTopAcademyClient) -> None:
        self._client = client

    async def get_student_achievements(self):
        return await self._client._request("GET", "/profile/statistic/student-achievements")

    async def get_settings(self):
        return await self._client._request("GET", "/profile/operations/settings")

    async def update_settings(self, payload):
        return await self._client._request("POST", "/profile/operations/settings", json_=payload)


class _FakeSettingsExtraEndpoints:
    def __init__(self, client: FakeTopAcademyClient) -> None:
        self._client = client

    async def change_current_group(self, payload):
        return await self._client._request("POST", "/settings/change-current-group", json_=payload)


class _FakeMetricsEndpoints:
    def __init__(self, client: FakeTopAcademyClient) -> None:
        self._client = client

    async def get_future_exams(self):
        return await self._client._request("GET", "/dashboard/info/future-exams")


class _FakePublicEndpoints:
    def __init__(self, client: FakeTopAcademyClient) -> None:
        self._client = client

    async def get_translations(self, **params):
        return await self._client._request("GET", "/public/translations", params=params or None)


class RedisCacheTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.user_id = 42
        self.fake_redis = FakeRedisClient()
        self.cache = RedisCacheService(
            ttl_schedule=300,
            ttl_rating=300,
            ttl_profile=600,
            ttl_get=180,
            client=self.fake_redis,
        )
        self.sessions = SessionService(cache=self.cache)
        self.raw_client = FakeTopAcademyClient()
        self.sessions._wrap_client(
            self.raw_client,  # type: ignore[arg-type]
            user_scope=self.user_id,
            invalidate_user_id=self.user_id,
        )
        self.sessions._clients[self.user_id] = self.raw_client  # type: ignore[assignment]

        self.schedule = ScheduleService(self.sessions, cache=self.cache)
        self.rating = RatingService(self.sessions, cache=self.cache)
        self.profile = ProfileService(self.sessions, cache=self.cache)
        self.metrics = MetricsService(self.sessions)
        self.homeworks = HomeworkService(self.sessions)
        self.public_files = PublicFilesService(self.sessions)

    async def test_schedule_cached_and_refresh_updates_cache(self) -> None:
        target = date(2026, 12, 1)
        day1 = await self.schedule.get_day(self.user_id, target)
        self.assertEqual(day1[0].subject_name, "Python v1")
        self.assertEqual(len(self.raw_client.calls), 1)
        # No duplicate ittop:get:* key created by inner _request
        self.assertIn("ittop:schedule:42:day:2026-12-01", self.fake_redis.store)
        self.assertFalse(any(k.startswith("ittop:get:") for k in self.fake_redis.store))

        # Изменяем ответ API, но get_day должен вернуть кэш без HTTP-запроса
        self.raw_client.day_version = 2
        day2 = await self.schedule.get_day(self.user_id, "2026-12-01")
        self.assertEqual(day2[0].subject_name, "Python v1")
        self.assertEqual(len(self.raw_client.calls), 1)

        # refresh_day идёт в API и перезаписывает кэш
        day3 = await self.schedule.refresh_day(self.user_id, target)
        self.assertEqual(day3[0].subject_name, "Python v2")
        self.assertEqual(len(self.raw_client.calls), 2)

        # После refresh_day обычный get_day уже берёт новое значение из Redis
        day4 = await self.schedule.get_day(self.user_id, target)
        self.assertEqual(day4[0].subject_name, "Python v2")
        self.assertEqual(len(self.raw_client.calls), 2)

        # Месяц, диапазон и события месяца тоже кэшируются
        month = await self.schedule.get_month(self.user_id, target)
        self.assertIsInstance(month, ScheduleMonth)
        await self.schedule.get_month(self.user_id, date(2026, 12, 20))
        await self.schedule.get_by_date_range(self.user_id, "2026-12-01", "2026-12-07")
        await self.schedule.get_by_date_range(self.user_id, "2026-12-01", "2026-12-07")
        await self.schedule.get_month_events(self.user_id, target)
        await self.schedule.get_month_events(self.user_id, date(2026, 12, 15))
        # +3 вызова (month, range, events — по одному на каждый)
        self.assertEqual(len(self.raw_client.calls), 5)

    async def test_rating_cached_with_models(self) -> None:
        gp1 = await self.rating.get_group_points(self.user_id)
        self.assertEqual(gp1.studentPosition, 1)
        self.raw_client.group_points_version = 9
        gp2 = await self.rating.get_group_points(self.user_id)
        self.assertEqual(gp2.studentPosition, 1)

        sp = await self.rating.get_stream_points(self.user_id)
        gl = await self.rating.get_group_leaders(self.user_id)
        sl = await self.rating.get_leader_stream(self.user_id)
        self.assertEqual(sp.studentPosition, 10)
        self.assertEqual(gl[0].full_name, "Лидер Группы")
        self.assertEqual(sl[0].full_name, "Лидер Потока")

        # Повторные вызовы идут из Redis
        await self.rating.get_stream_points(self.user_id)
        await self.rating.get_group_leaders(self.user_id)
        await self.rating.get_leader_stream(self.user_id)
        self.assertEqual(len(self.raw_client.calls), 4)

    async def test_profile_cached_with_aliases_and_invalidation(self) -> None:
        info1 = await self.profile.get_user_info(self.user_id)
        self.assertIsInstance(info1, UserInfo)
        self.assertEqual(info1.gaming_points[0].type_id, 1)
        self.assertEqual(info1.groups[0].status, 1)

        self.raw_client.user_full_name = "Петров Пётр"
        info2 = await self.profile.get_user_info(self.user_id)
        self.assertEqual(info2.full_name, "Иванов Иван")
        self.assertEqual(info2.gaming_points[0].type_id, 1)
        self.assertEqual(len(self.raw_client.calls), 1)

        # Кэшируем расписание и профиль, затем меняем группу -> сбрасывается весь кэш пользователя
        await self.schedule.get_day(self.user_id, date(2026, 12, 1))
        await self.profile.get_student_achievements(self.user_id)
        await self.profile.change_current_group(self.user_id, {"id_tgroups": 99})

        self.assertEqual(
            [k for k in self.fake_redis.store if f":{self.user_id}:" in k],
            [],
        )
        info3 = await self.profile.get_user_info(self.user_id)
        self.assertEqual(info3.full_name, "Петров Пётр")

    async def test_generic_get_requests_cached_and_invalidated_on_post(self) -> None:
        exams1 = await self.metrics.get_future_exams(self.user_id)
        exams2 = await self.metrics.get_future_exams(self.user_id)
        self.assertEqual(exams1, exams2)
        self.assertEqual(len(self.raw_client.calls), 1)
        self.assertTrue(any(k.startswith("ittop:get:42:dashboard/info/future-exams") for k in self.fake_redis.store))

        hw1 = await self.homeworks.get_info(self.user_id, 777)
        hw2 = await self.homeworks.get_info(self.user_id, 777)
        self.assertEqual(hw1.id, 777)
        self.assertEqual(hw2.id, 777)
        self.assertEqual(len(self.raw_client.calls), 2)

        tr1 = await self.public_files.get_translations(self.user_id, lang="ru")
        tr2 = await self.public_files.get_translations(self.user_id, lang="ru")
        self.assertEqual(tr1, tr2)
        self.assertEqual(len(self.raw_client.calls), 3)

        # POST /auth/refresh не должен сбрасывать кэш
        await self.raw_client._request("POST", "/auth/refresh", json_={"refresh_token": "r"})
        self.assertTrue(any(k.startswith("ittop:get:42:") for k in self.fake_redis.store))

        # POST-запрос (не /auth/refresh) очищает get-кэш пользователя
        await self.raw_client._request("POST", "/homework/operations/delete", json_={"id": 777})
        self.assertFalse(any(k.startswith("ittop:get:42:") for k in self.fake_redis.store))

        await self.metrics.get_future_exams(self.user_id)
        self.assertEqual(len(self.raw_client.calls), 6)

    async def test_redis_failure_falls_back_gracefully(self) -> None:
        self.fake_redis.fail = True
        day = await self.schedule.get_day(self.user_id, date(2026, 12, 1))
        points = await self.rating.get_group_points(self.user_id)
        info = await self.profile.get_user_info(self.user_id)
        exams = await self.metrics.get_future_exams(self.user_id)

        self.assertEqual(day[0].subject_name, "Python v1")
        self.assertEqual(points.studentPosition, 1)
        self.assertEqual(info.full_name, "Иванов Иван")
        self.assertEqual(exams[0]["name_spec"], "Базы данных")
        self.assertEqual(len(self.raw_client.calls), 4)

    def test_config_loads_redis_settings(self) -> None:
        env_patch = {
            "BOT_TOKEN": "123:ABC",
            "REDIS_URL": "redis://127.0.0.1:6380/2",
            "REDIS_ENABLED": "true",
            "CACHE_TTL_SCHEDULE": "120",
            "CACHE_TTL_RATING": "240",
            "CACHE_TTL_PROFILE": "900",
            "CACHE_TTL_GET": "60",
            "CACHE_TTL_SESSION": "86400",
        }
        with patch.dict(os.environ, env_patch, clear=False):
            cfg = load_config()
        self.assertEqual(cfg.redis_url, "redis://127.0.0.1:6380/2")
        self.assertTrue(cfg.redis_enabled)
        self.assertEqual(cfg.cache_ttl_schedule, 120)
        self.assertEqual(cfg.cache_ttl_rating, 240)
        self.assertEqual(cfg.cache_ttl_profile, 900)
        self.assertEqual(cfg.cache_ttl_get, 60)
        self.assertEqual(cfg.cache_ttl_session, 86400)

    async def test_session_tokens_and_subscriptions_persist_and_restore(self) -> None:
        now = int(time.time())
        auth_model = AuthLogin(
            access_token="initial-access",
            refresh_token="initial-refresh",
            expires_in_access=now + 3600,
            expires_in_refresh=now + 86400,
        )
        await self.sessions._save_session_tokens(self.user_id, auth_model)

        monitor1 = ScheduleMonitorService(self.sessions, self.schedule, cache=self.cache)
        await monitor1.enable_async(self.user_id, 9001)

        # Смена группы очищает кэш данных, но НЕ удаляет токен сессии и подписку
        await self.profile.change_current_group(self.user_id, {"id_tgroups": 77})
        self.assertIn(f"ittop:session:{self.user_id}", self.fake_redis.store)
        self.assertIn(f"ittop:notify_sub:{self.user_id}", self.fake_redis.store)

        # Обновление токена через /auth/refresh обновляет токен в Redis
        await self.raw_client._request("POST", "/auth/refresh", json_={"refresh_token": "initial-refresh"})
        saved_raw = self.fake_redis.store[f"ittop:session:{self.user_id}"][0]
        saved_model = AuthLogin.model_validate_json(saved_raw)
        self.assertEqual(saved_model.access_token, "new-access-token")
        self.assertEqual(saved_model.refresh_token, "new-refresh-token")

        # Имитируем перезапуск бота: новые SessionService и ScheduleMonitorService с тем же Redis
        class RestoredFakeClient(FakeTopAcademyClient):
            def __init__(self) -> None:
                super().__init__()
                self.auth = SimpleNamespace(model=None, token=None)
                self.auth_header: str | None = None
                self.started = False
                self.closed = False

            async def start(self) -> None:
                self.started = True

            async def close(self) -> None:
                self.closed = True

            def set_authorization(self, token: str | None) -> None:
                self.auth_header = token

        sessions2 = SessionService(cache=self.cache)
        restored_sessions = await sessions2.restore_sessions(client_factory=RestoredFakeClient)  # type: ignore[arg-type]
        self.assertEqual(restored_sessions, 1)
        self.assertTrue(sessions2.is_authorized(self.user_id))
        restored_client = sessions2.get_client(self.user_id)
        self.assertEqual(restored_client.auth_header, "new-access-token")
        self.assertEqual(restored_client.auth.model.refresh_token, "new-refresh-token")

        schedule2 = ScheduleService(sessions2, cache=self.cache)
        monitor2 = ScheduleMonitorService(sessions2, schedule2, cache=self.cache)
        restored_subs = await monitor2.restore_subscriptions()
        self.assertEqual(restored_subs, 1)
        self.assertTrue(monitor2.is_enabled(self.user_id))
        self.assertEqual(monitor2.get_chat_id(self.user_id), 9001)

        # Истечение авторизации очищает и подписку, и токен сессии в Redis
        await monitor2.handle_auth_error(self.user_id)
        self.assertFalse(monitor2.is_enabled(self.user_id))
        self.assertFalse(sessions2.is_authorized(self.user_id))
        self.assertNotIn(f"ittop:session:{self.user_id}", self.fake_redis.store)
        self.assertNotIn(f"ittop:notify_sub:{self.user_id}", self.fake_redis.store)


if __name__ == "__main__":
    unittest.main()
