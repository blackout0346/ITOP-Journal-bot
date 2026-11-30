from Services.profile_service import ProfileService
from Services.rating_service import RatingService

from .helpers import run_api_action


class ProfileController:
    def __init__(self, profiles: ProfileService, ratings: RatingService) -> None:
        self._profiles = profiles
        self._ratings = ratings

    async def get_profile_summary(self, user_id: int) -> str:
        async def _load():
            info = await self._profiles.get_user_info(user_id)
            group_pos = await self._ratings.get_group_points(user_id)
            stream_pos = await self._ratings.get_stream_points(user_id)
            return info, group_pos, stream_pos

        def _format(data) -> str:
            info, group_pos, stream_pos = data
            return (
                f"Профиль: {info.full_name}\n"
                f"Группа: {info.group_name}\n"
                f"Поток: {info.stream_name}\n"
                f"Место в группе: {group_pos.studentPosition}\n"
                f"Место в потоке: {stream_pos.studentPosition}"
            )

        return await run_api_action(_load, _format)
