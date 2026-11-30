from typing import Any

from .session_service import SessionService


class PaymentService:
    """Сервис оплат и договоров (client.payment)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def check_epay_link(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.check_epay_link()

    async def create_epay_link(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.create_epay_link(payload)

    async def get_schedule(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.get_schedule()

    async def get_index(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.get_index()

    async def get_history(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.get_history()

    async def check_cancellation(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.check_cancellation()

    async def get_contract(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.get_contract(payload)

    async def create_link(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.create_link(payload)

    async def download_requisites(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.payment.download_requisites(**params)
