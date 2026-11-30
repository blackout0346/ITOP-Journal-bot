from datetime import date, datetime
from typing import Any

from top_academy_api.models.schedule import ScheduleDay, ScheduleMonth

from .session_service import SessionService


class ScheduleService:
    """Сервис расписания (client.schedule)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_day(self, user_id: int, target_date: str | datetime | date) -> ScheduleDay:
        client = self._sessions.get_client(user_id)
        return await client.schedule.get_schedule_day(target_date)

    async def get_month(self, user_id: int, target_date: str | datetime | date) -> ScheduleMonth:
        client = self._sessions.get_client(user_id)
        return await client.schedule.get_schedule_month(target_date)

    async def get_by_date_range(
        self,
        user_id: int,
        date_start: str | datetime | date,
        date_end: str | datetime | date,
        extra_params: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.schedule.get_by_date_range(
            date_start,
            date_end,
            extra_params=extra_params,
        )

    async def get_month_events(self, user_id: int, target_date: str | datetime | date) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.schedule.get_month_events(target_date)
