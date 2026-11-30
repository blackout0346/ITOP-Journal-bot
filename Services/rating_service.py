from top_academy_api.models.dashboard import LeaderPointsResponse
from top_academy_api.models.rating import GroupRating, StreamRating

from .session_service import SessionService


class RatingService:
    """Сервис рейтинга (client.rating)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_group_points(self, user_id: int) -> LeaderPointsResponse:
        client = self._sessions.get_client(user_id)
        return await client.rating.get_leader_group_points()

    async def get_stream_points(self, user_id: int) -> LeaderPointsResponse:
        client = self._sessions.get_client(user_id)
        return await client.rating.get_leader_stream_points()

    async def get_group_leaders(self, user_id: int) -> GroupRating:
        client = self._sessions.get_client(user_id)
        return await client.rating.get_group_leaders()

    async def get_leader_stream(self, user_id: int) -> StreamRating:
        client = self._sessions.get_client(user_id)
        return await client.rating.get_leader_stream()
