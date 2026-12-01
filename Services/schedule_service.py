from datetime import date, datetime
from typing import Any

from top_academy_api.models.schedule import ScheduleDay, ScheduleMonth
from top_academy_api.utils import normalize_date

from .cache_service import RedisCacheService
from .session_service import SessionService


class ScheduleService:
    """Сервис расписания (client.schedule)."""

    def __init__(
        self,
        sessions: SessionService,
        cache: RedisCacheService | None = None,
    ) -> None:
        self._sessions = sessions
        self._cache = cache

    @staticmethod
    def _date_key(value: str | datetime | date) -> str:
        try:
            return normalize_date(value)
        except Exception:
            return str(value)

    async def get_day(
        self,
        user_id: int,
        target_date: str | datetime | date,
        *,
        use_cache: bool = True,
    ) -> ScheduleDay:
        async def _load() -> ScheduleDay:
            client = self._sessions.get_client(user_id)
            return await client.schedule.get_schedule_day(target_date)

        if self._cache is None:
            return await _load()

        key = self._cache.build_key("schedule", user_id, "day", self._date_key(target_date))
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_schedule,
            model_cls=ScheduleDay,
            use_cache=use_cache,
        )

    async def refresh_day(
        self,
        user_id: int,
        target_date: str | datetime | date,
    ) -> ScheduleDay:
        """Загружает расписание на день напрямую из API и обновляет кэш."""
        return await self.get_day(user_id, target_date, use_cache=False)

    async def get_month(
        self,
        user_id: int,
        target_date: str | datetime | date,
        *,
        use_cache: bool = True,
    ) -> ScheduleMonth:
        async def _load() -> ScheduleMonth:
            client = self._sessions.get_client(user_id)
            return await client.schedule.get_schedule_month(target_date)

        if self._cache is None:
            return await _load()

        month_key = self._date_key(target_date)[:7]
        key = self._cache.build_key("schedule", user_id, "month", month_key)
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_schedule,
            model_cls=ScheduleMonth,
            use_cache=use_cache,
        )

    async def get_by_date_range(
        self,
        user_id: int,
        date_start: str | datetime | date,
        date_end: str | datetime | date,
        extra_params: dict[str, Any] | None = None,
        *,
        use_cache: bool = True,
    ) -> Any:
        async def _load() -> Any:
            client = self._sessions.get_client(user_id)
            return await client.schedule.get_by_date_range(
                date_start,
                date_end,
                extra_params=extra_params,
            )

        if self._cache is None:
            return await _load()

        extra_hash = self._cache.hash_params(extra_params)
        key = self._cache.build_key(
            "schedule",
            user_id,
            "range",
            self._date_key(date_start),
            self._date_key(date_end),
            extra_hash or None,
        )
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_schedule,
            use_cache=use_cache,
        )

    async def get_month_events(
        self,
        user_id: int,
        target_date: str | datetime | date,
        *,
        use_cache: bool = True,
    ) -> Any:
        async def _load() -> Any:
            client = self._sessions.get_client(user_id)
            return await client.schedule.get_month_events(target_date)

        if self._cache is None:
            return await _load()

        month_key = self._date_key(target_date)[:7]
        key = self._cache.build_key("schedule", user_id, "events", month_key)
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_schedule,
            use_cache=use_cache,
        )
