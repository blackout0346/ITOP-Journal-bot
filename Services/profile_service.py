from typing import Any

from top_academy_api.models.user import UserInfo

from .session_service import SessionService


class ProfileService:
    """Сервис пользователя, профиля и дополнительных настроек (user, profile, settings_extra)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    # --- client.user ---

    async def get_user_info(self, user_id: int) -> UserInfo:
        client = self._sessions.get_client(user_id)
        return await client.user.get_info()

    # --- client.profile ---

    async def get_student_achievements(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.profile.get_student_achievements()

    async def get_settings(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.profile.get_settings()

    async def update_settings(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.profile.update_settings(payload)

    async def change_password(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.profile.change_password(payload)

    async def change_personal_data(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.profile.change_personal_data(payload)

    # --- client.settings_extra ---

    async def get_history_specs(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.settings_extra.get_history_specs()

    async def get_group_specs(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.settings_extra.get_group_specs()

    async def get_public_forms(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.settings_extra.get_public_forms()

    async def get_public_specs(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.settings_extra.get_public_specs()

    async def change_current_group(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.settings_extra.change_current_group(payload)

    async def get_admin_groups(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.settings_extra.get_admin_groups(**params)

    async def get_admin_group_students(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.settings_extra.get_admin_group_students(**params)
