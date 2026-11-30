from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message

from Controllers.profile_controller import ProfileController

from .keyboards import BTN_PROFILE
from .ui_helper import ScreenManager


def register_profile_view(
    bot: AsyncTeleBot,
    profile: ProfileController,
    ui: ScreenManager,
) -> None:
    @bot.message_handler(commands=["profile"])
    @bot.message_handler(func=lambda m: m.text == BTN_PROFILE)
    async def cmd_profile(message: Message) -> None:
        text = await profile.get_profile_summary(message.from_user.id)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)
