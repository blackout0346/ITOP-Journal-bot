from typing import Any

from .session_service import SessionService


class LibraryService:
    """Сервис библиотеки и квизов (client.library)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_opened_interview(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.get_opened_interview()

    async def list_(
        self,
        user_id: int,
        material_type: int = 7,
        recommended_type: int = 0,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.list_(
            material_type=material_type,
            recommended_type=recommended_type,
        )

    async def list_all(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.list_all(**params)

    async def check_url(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.check_url(payload)

    async def quizzes_academic_debt(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.quizzes_academic_debt(**params)

    async def set_use_material(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.set_use_material(payload)

    async def quiz_run(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.quiz_run(payload)

    async def quiz_finish(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.quiz_finish(payload)

    async def quiz_delay_interview(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.quiz_delay_interview(payload)

    async def quiz_get_time_between_retries(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.library.quiz_get_time_between_retries(**params)
