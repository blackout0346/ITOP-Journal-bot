from collections.abc import Callable

from telebot.async_telebot import AsyncTeleBot
from telebot.asyncio_helper import ApiTelegramException
from telebot.types import CallbackQuery, Message


class ScreenManager:


    def __init__(self, default_markup_fn: Callable[[int], object] | None = None) -> None:
        self._last_bot_messages: dict[int, int] = {}
        self._extra_messages: dict[int, list[int]] = {}
        self._default_markup_fn = default_markup_fn

    def track_message(self, chat_id: int, message_id: int) -> None:
        self._extra_messages.setdefault(chat_id, []).append(message_id)

    async def safe_delete(self, bot: AsyncTeleBot, chat_id: int, message_id: int) -> None:
        try:
            await bot.delete_message(chat_id, message_id)
        except Exception:
            pass

    async def show_screen(
        self,
        bot: AsyncTeleBot,
        chat_id: int,
        text: str,
        *,
        reply_markup=None,
        user_message_id: int | None = None,
    ) -> Message:
        if user_message_id is not None:
            await self.safe_delete(bot, chat_id, user_message_id)

        prev_id = self._last_bot_messages.pop(chat_id, None)
        extra_ids = self._extra_messages.pop(chat_id, [])

        if reply_markup is None and self._default_markup_fn is not None:
            reply_markup = self._default_markup_fn(chat_id)

        sent = await bot.send_message(chat_id, text, reply_markup=reply_markup)
        self._last_bot_messages[chat_id] = sent.message_id

        if prev_id is not None:
            await self.safe_delete(bot, chat_id, prev_id)
        for extra_id in extra_ids:
            await self.safe_delete(bot, chat_id, extra_id)

        return sent

    async def edit_or_show(
        self,
        bot: AsyncTeleBot,
        call: CallbackQuery,
        text: str,
        *,
        reply_markup=None,
    ) -> None:
        chat_id = call.message.chat.id
        message_id = call.message.message_id
        try:
            await bot.edit_message_text(
                text,
                chat_id,
                message_id,
                reply_markup=reply_markup,
            )
            self._last_bot_messages[chat_id] = message_id
        except ApiTelegramException as exc:
            if "message is not modified" in str(exc).lower():
                return
            await self.show_screen(bot, chat_id, text, reply_markup=reply_markup)
