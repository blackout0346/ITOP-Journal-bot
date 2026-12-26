from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message

from .keyboards import BTN_CHANNEL, channel_inline_keyboard
from .ui_helper import ScreenManager


def channel_view(
    bot: AsyncTeleBot,
    ui: ScreenManager,
    channel_url: str = "",
) -> None:
    last_channel_msgs: dict[int, int] = {}

    @bot.message_handler(commands=["channel"])
    @bot.message_handler(func=lambda m: m.text == BTN_CHANNEL)
    async def cmd_channel(message: Message) -> None:
        chat_id = message.chat.id
        await ui.safe_delete(bot, chat_id, message.message_id)

        prev_channel_id = last_channel_msgs.pop(chat_id, None)
        text = (
            "<b>👨‍💻 Канал IT-Разработчик</b>\n\n"
            "Здесь вы можете следить за процессом разработки "
            "Telegram-бота, предлагать улучшения и оставлять жалобы:"
        )
        sent = await bot.send_message(
            chat_id,
            text,
            reply_markup=channel_inline_keyboard(channel_url),
        )
        last_channel_msgs[chat_id] = sent.message_id
        ui.track_message(chat_id, sent.message_id)

        if prev_channel_id is not None:
            await ui.safe_delete(bot, chat_id, prev_channel_id)
