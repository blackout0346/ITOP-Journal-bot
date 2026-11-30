from top_academy_api.models.dashboard import LeaderPointsResponse

from .session_service import SessionService


class RatingService:
    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_group_points(self, user_id: int) -> LeaderPointsResponse:
        client = self._sessions.get_client(user_id)
        return await client.rating.get_leader_group_points()

    async def get_stream_points(self, user_id: int) -> LeaderPointsResponse:
        client = self._sessions.get_client(user_id)
        return await client.rating.get_leader_stream_points()
