from datetime import date

from top_academy_api.models.schedule import ScheduleDay

from .session_service import SessionService


class ScheduleService:
    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_day(self, user_id: int, target_date: date) -> ScheduleDay:
        client = self._sessions.get_client(user_id)
        return await client.schedule.get_schedule_day(target_date)
