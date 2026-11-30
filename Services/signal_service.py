from typing import Any

from .session_service import SessionService


class SignalService:
    """Сервис обращений и сигналов (client.signal)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def list_(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.list_()

    async def count_unread(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.count_unread()

    async def create(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.create(payload)

    async def update(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.update(payload)

    async def delete(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.delete(payload)

    async def approve(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.approve(payload)

    async def set_to_work(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.set_to_work(payload)

    async def set_view(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.set_view(payload)

    async def get_reference_data(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.get_reference_data(**params)

    async def get_reference_status(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.get_reference_status(**params)

    async def problems_list(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.problems_list(**params)

    async def signals_comments(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.signal.signals_comments(**params)
