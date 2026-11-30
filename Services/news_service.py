from typing import Any

from .session_service import SessionService


class NewsService:
    """Сервис новостей и историй (client.news, client.story)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    # --- client.news ---

    async def get_latest(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.news.get_latest()

    async def count_unread(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.news.count_unread()

    async def detail(self, user_id: int, news_id: int | str, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.news.detail(news_id, **params)

    async def set_view(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.news.set_view(payload)

    # --- client.story ---

    async def get_stories(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.story.get_stories()

    async def get_login_page_stories(self, user_id: int) -> Any:
        return await self._sessions.run_with_client(
            user_id, lambda c: c.story.get_login_page_stories()
        )

    async def send_lead(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.story.send_lead(payload)
