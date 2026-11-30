from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message

from Controllers.homework_controller import HomeworkController

from .keyboards import BTN_HOMEWORK
from .ui_helper import ScreenManager


def register_homework_view(
    bot: AsyncTeleBot,
    homework: HomeworkController,
    ui: ScreenManager,
) -> None:
    @bot.message_handler(commands=["homework"])
    @bot.message_handler(func=lambda m: m.text == BTN_HOMEWORK)
    async def cmd_homework(message: Message) -> None:
        text = await homework.get_homework_summary(message.from_user.id)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)
