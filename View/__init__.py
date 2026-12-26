from telebot.async_telebot import AsyncTeleBot

from Controllers import (
    AcademicController,
    AuthController,
    HomeworkController,
    NotificationController,
    ProfileController,
    ScheduleController,
    SectionsController,
)

from .auth_view import register_auth_view
from .Channel_view import channel_view
from .commands import register_help_view, setup_bot_commands
from .homework_view import register_homework_view
from .keyboards import login_keyboard, main_menu_keyboard
from .notification_view import register_notification_view
from .profile_view import register_profile_view
from .schedule_view import register_schedule_view
from .sections_view import register_sections_view
from .ui_helper import ScreenManager

__all__ = ["register_views", "setup_bot_commands"]


def register_views(
    bot: AsyncTeleBot,
    auth_controller: AuthController,
    profile_controller: ProfileController,
    schedule_controller: ScheduleController,
    homework_controller: HomeworkController,
    notification_controller: NotificationController,
    academic_controller: AcademicController,
    sections_controller: SectionsController,
    *,
    webapp_url: str = "",
    webapp_port: int = 8080,
    channel_url: str = "",
) -> None:

    ui = ScreenManager(
        default_markup_fn=lambda chat_id: (
            main_menu_keyboard(webapp_url)
            if auth_controller.is_authorized(chat_id)
            else login_keyboard(webapp_url)
        )
    )
    register_auth_view(bot, auth_controller, ui, webapp_url=webapp_url)
    register_schedule_view(bot, schedule_controller, ui)
    register_homework_view(bot, homework_controller, ui)
    register_profile_view(bot, profile_controller, ui)
    register_notification_view(bot, notification_controller, ui)
    register_sections_view(
        bot,
        profile=profile_controller,
        schedule=schedule_controller,
        homework=homework_controller,
        academic=academic_controller,
        sections=sections_controller,
        ui=ui,
    )
    register_help_view(bot, ui, webapp_url=webapp_url, webapp_port=webapp_port)
    channel_view(bot, ui, channel_url=channel_url)
