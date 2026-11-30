from top_academy_api.models.user import UserInfo

from .session_service import SessionService


class ProfileService:
    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_user_info(self, user_id: int) -> UserInfo:
        client = self._sessions.get_client(user_id)
        return await client.user.get_info()
