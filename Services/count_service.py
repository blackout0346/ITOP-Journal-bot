from typing import Any

from top_academy_api.models.homework import HomeworkCounters

from .session_service import SessionService


class CountService:
    """Сервис счётчиков (client.count)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_page_counters(self, user_id: int, filter_type: int = 0) -> list[Any]:
        client = self._sessions.get_client(user_id)
        return await client.count.get_page_counters(filter_type=filter_type)

    async def get_library_count(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.count.get_library_count()

    async def get_homework_count(self, user_id: int) -> HomeworkCounters:
        client = self._sessions.get_client(user_id)
        return await client.count.get_homework_count()

    async def set_view_materials(self, user_id: int, payload: dict[str, Any] | None = None) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.count.set_view_materials(payload)
