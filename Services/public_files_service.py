from typing import Any

from .session_service import SessionService


class PublicFilesService:
    """Сервис публичных справочников и файлов (client.public, client.files)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    # --- client.public ---

    async def get_languages(self, user_id: int) -> Any:
        return await self._sessions.run_with_client(
            user_id, lambda c: c.public.get_languages()
        )

    async def get_cities(self, user_id: int, **params: Any) -> Any:
        return await self._sessions.run_with_client(
            user_id, lambda c: c.public.get_cities(**params)
        )

    async def get_tags(self, user_id: int, **params: Any) -> Any:
        return await self._sessions.run_with_client(
            user_id, lambda c: c.public.get_tags(**params)
        )

    async def get_translations(self, user_id: int, **params: Any) -> Any:
        return await self._sessions.run_with_client(
            user_id, lambda c: c.public.get_translations(**params)
        )

    # --- client.files ---

    async def get_file_url(self, user_id: int, file_id: str) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.files.get_file_url(file_id)
