from typing import Any

from .session_service import SessionService


class PortfolioService:
    """Сервис портфолио (client.portfolio)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def list_(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.portfolio.list_()

    async def get_design_teachers(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.portfolio.get_design_teachers()

    async def get_design_specs(self, user_id: int, id_spec: int | None = None) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.portfolio.get_design_specs(id_spec=id_spec)

    async def get_history(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.portfolio.get_history(**params)

    async def create(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.portfolio.create(payload)

    async def delete(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.portfolio.delete(payload)
