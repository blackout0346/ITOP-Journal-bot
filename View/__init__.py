from telebot.async_telebot import AsyncTeleBot

from Controllers import (
    AuthController,
    HomeworkController,
    ProfileController,
    ScheduleController,
)

from .auth_view import register_auth_view
from .homework_view import register_homework_view
from .profile_view import register_profile_view
from .schedule_view import register_schedule_view


def register_views(
    bot: AsyncTeleBot,
    auth_controller: AuthController,
    profile_controller: ProfileController,
    schedule_controller: ScheduleController,
    homework_controller: HomeworkController,
) -> None:
    """Регистрирует все View-обработчики в боте."""
    register_auth_view(bot, auth_controller)
    register_schedule_view(bot, schedule_controller)
    register_homework_view(bot, homework_controller)
    register_profile_view(bot, profile_controller)
