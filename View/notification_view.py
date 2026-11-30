from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message

from Controllers.notification_controller import NotificationController

from .keyboards import BTN_NOTIFICATIONS
from .ui_helper import ScreenManager


def register_notification_view(
    bot: AsyncTeleBot,
    notifications: NotificationController,
    ui: ScreenManager,
) -> None:
    @bot.message_handler(commands=["notify"])
    @bot.message_handler(func=lambda m: m.text == BTN_NOTIFICATIONS)
    async def cmd_notify(message: Message) -> None:
        text = await notifications.toggle(message.from_user.id, message.chat.id)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)
