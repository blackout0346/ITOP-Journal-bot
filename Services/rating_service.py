from top_academy_api.models.dashboard import LeaderPointsResponse
from top_academy_api.models.rating import GroupRating, StreamRating

from .cache_service import RedisCacheService
from .session_service import SessionService


class RatingService:
    """Сервис рейтинга (client.rating)."""

    def __init__(
        self,
        sessions: SessionService,
        cache: RedisCacheService | None = None,
    ) -> None:
        self._sessions = sessions
        self._cache = cache

    async def get_group_points(
        self,
        user_id: int,
        *,
        use_cache: bool = True,
    ) -> LeaderPointsResponse:
        async def _load() -> LeaderPointsResponse:
            client = self._sessions.get_client(user_id)
            return await client.rating.get_leader_group_points()

        if self._cache is None:
            return await _load()

        key = self._cache.build_key("rating", user_id, "group_points")
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_rating,
            model_cls=LeaderPointsResponse,
            use_cache=use_cache,
        )

    async def get_stream_points(
        self,
        user_id: int,
        *,
        use_cache: bool = True,
    ) -> LeaderPointsResponse:
        async def _load() -> LeaderPointsResponse:
            client = self._sessions.get_client(user_id)
            return await client.rating.get_leader_stream_points()

        if self._cache is None:
            return await _load()

        key = self._cache.build_key("rating", user_id, "stream_points")
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_rating,
            model_cls=LeaderPointsResponse,
            use_cache=use_cache,
        )

    async def get_group_leaders(
        self,
        user_id: int,
        *,
        use_cache: bool = True,
    ) -> GroupRating:
        async def _load() -> GroupRating:
            client = self._sessions.get_client(user_id)
            return await client.rating.get_group_leaders()

        if self._cache is None:
            return await _load()

        key = self._cache.build_key("rating", user_id, "group_leaders")
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_rating,
            model_cls=GroupRating,
            use_cache=use_cache,
        )

    async def get_leader_stream(
        self,
        user_id: int,
        *,
        use_cache: bool = True,
    ) -> StreamRating:
        async def _load() -> StreamRating:
            client = self._sessions.get_client(user_id)
            return await client.rating.get_leader_stream()

        if self._cache is None:
            return await _load()

        key = self._cache.build_key("rating", user_id, "stream_leaders")
        return await self._cache.get_or_set(
            key,
            _load,
            ttl=self._cache.ttl_rating,
            model_cls=StreamRating,
            use_cache=use_cache,
        )
