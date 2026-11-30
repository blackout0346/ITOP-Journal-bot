from typing import Any

from .session_service import SessionService


class ContactsService:
    """Сервис контактов, рассылок и SMS (client.contacts)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def check_mailing_confirmation(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.check_mailing_confirmation()

    async def get_contacts(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.get_contacts()

    async def check_unsubscription_key(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.check_unsubscription_key(**params)

    async def confirm_mailing(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.confirm_mailing(payload)

    async def delay_confirmation(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.delay_confirmation(payload)

    async def emails_list(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.emails_list(**params)

    async def send_confirmation(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.send_confirmation(payload)

    async def unsubscribe(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.unsubscribe(payload)

    async def send_ceo(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.send_ceo(payload)

    async def send_teach(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.send_teach(payload)

    async def sms_send_code(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.sms_send_code(payload)

    async def sms_verified_phone(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.contacts.sms_verified_phone(payload)
