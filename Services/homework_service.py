from top_academy_api.models.homework import HomeworkCounters, HomeworkList

from .session_service import SessionService


class HomeworkService:
    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_counters(self, user_id: int) -> HomeworkCounters:
        client = self._sessions.get_client(user_id)
        return await client.homework.get_counters()

    async def list_homeworks(
        self,
        user_id: int,
        status: int = 0,
        group_id: int | None = None,
    ) -> HomeworkList:
        client = self._sessions.get_client(user_id)
        if group_id is None:
            user_info = await client.user.get_info()
            group_id = user_info.current_group_id
            if not group_id and user_info.groups:
                group_id = user_info.groups[0].id
        return await client.homework.list_homeworks(status=status, group_id=group_id)
