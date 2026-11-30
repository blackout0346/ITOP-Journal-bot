from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message

from Controllers.homework_controller import HomeworkController

from .keyboards import BTN_HOMEWORK


def register_homework_view(bot: AsyncTeleBot, homework: HomeworkController) -> None:
    @bot.message_handler(commands=["homework"])
    @bot.message_handler(func=lambda m: m.text == BTN_HOMEWORK)
    async def cmd_homework(message: Message) -> None:
        text = await homework.get_homework_summary(message.from_user.id)
        await bot.send_message(message.chat.id, text)
