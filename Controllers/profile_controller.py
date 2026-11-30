from Services.profile_service import ProfileService
from Services.rating_service import RatingService

from .helpers import esc, format_data_response, format_diff, run_api_action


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
            total_coins = sum(gp.points for gp in info.gaming_points)
            group_diff = format_diff(group_pos.weekDiff)
            stream_diff = format_diff(stream_pos.weekDiff)

            return (
                "👤 <b>Профиль студента</b>\n"
                "━━━━━━━━━━━━━━━━━━\n"
                f"<b>ФИО:</b> {esc(info.full_name)}\n"
                f"<b>Группа:</b> {esc(info.group_name)} (ID: <code>{info.current_group_id}</code>)\n"
                f"<b>Поток:</b> {esc(info.stream_name)}\n"
                f"<b>Возраст:</b> {info.age} ({esc(info.birthday)})\n"
                f"🪙 <b>Топкоины / баллы:</b> <code>{total_coins}</code>\n\n"
                "🏆 <b>Рейтинг</b>\n"
                f"• В группе: <b>#{group_pos.studentPosition}</b>{esc(group_diff)}\n"
                f"• В потоке: <b>#{stream_pos.studentPosition}</b>{esc(stream_diff)}"
            )

        return await run_api_action(_load, _format)

    async def get_achievements_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._profiles.get_student_achievements(user_id),
            lambda data: format_data_response("Достижения студента", data),
        )

    async def get_settings_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._profiles.get_settings(user_id),
            lambda data: format_data_response("Настройки профиля", data),
        )

    async def get_history_specs_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._profiles.get_history_specs(user_id),
            lambda data: format_data_response("История специальностей", data),
        )

    async def get_group_specs_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._profiles.get_group_specs(user_id),
            lambda data: format_data_response("Специальности группы", data),
        )

    async def get_public_forms_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._profiles.get_public_forms(user_id),
            lambda data: format_data_response("Публичные формы", data),
        )

    async def get_public_specs_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._profiles.get_public_specs(user_id),
            lambda data: format_data_response("Публичные специальности", data),
        )

    async def change_current_group_text(self, user_id: int, group_id: int) -> str:
        return await run_api_action(
            lambda: self._profiles.change_current_group(user_id, {"id_tgroups": group_id}),
            lambda data: format_data_response(f"Смена текущей группы на #{group_id}", data),
        )
