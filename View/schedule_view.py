from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message

from Controllers.schedule_controller import ScheduleController

from .keyboards import BTN_TODAY, BTN_TOMORROW
from .ui_helper import ScreenManager


def register_schedule_view(
    bot: AsyncTeleBot,
    schedule: ScheduleController,
    ui: ScreenManager,
) -> None:
    @bot.message_handler(commands=["schedule", "today"])
    @bot.message_handler(func=lambda m: m.text == BTN_TODAY)
    async def cmd_today(message: Message) -> None:
        text = await schedule.get_schedule_text(message.from_user.id, offset_days=0)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["tomorrow"])
    @bot.message_handler(func=lambda m: m.text == BTN_TOMORROW)
    async def cmd_tomorrow(message: Message) -> None:
        text = await schedule.get_schedule_text(message.from_user.id, offset_days=1)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)
