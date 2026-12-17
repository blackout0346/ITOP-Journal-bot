import asyncio
import logging

from telebot.async_telebot import AsyncTeleBot
from telebot.asyncio_handler_backends import BaseMiddleware
from telebot.types import CallbackQuery, Message

logger = logging.getLogger(__name__)


def format_error_message(exception: BaseException) -> str:
    """Формирует понятное пользователю сообщение о сбое."""
    if isinstance(exception, (TimeoutError, asyncio.TimeoutError)):
        return "⏳ Превышено время ожидания ответа от сервера. Попробуйте позже."
    if isinstance(exception, ConnectionError):
        return "🌐 Ошибка соединения с сервером. Попробуйте позже."
    return "⚠️ Произошёл сбой при обработке запроса. Попробуйте повторить позже или нажмите /start."


class ErrorHandlingMiddleware(BaseMiddleware):
    """Глобальный перехват необработанных исключений в обработчиках бота."""

    def __init__(self, bot: AsyncTeleBot) -> None:
        super().__init__()
        self._bot = bot
        self.update_types = ["message", "callback_query"]
        self.update_sensitive = False

    async def pre_process(self, message: Message | CallbackQuery, data: dict) -> None:
        return None

    async def post_process(
        self,
        message: Message | CallbackQuery,
        data: dict,
        exception: BaseException | None,
    ) -> None:
        if exception is None:
            return

        logger.exception(
            "Необработанная ошибка при обработке обновления %s",
            type(message).__name__,
            exc_info=exception,
        )

        text = format_error_message(exception)
        chat_id: int | None = None

        if isinstance(message, CallbackQuery):
            try:
                await self._bot.answer_callback_query(
                    message.id,
                    text="Произошла техническая ошибка на стороне сервера. Пожалуйста, повторите попытку через несколько минут.",
                    show_alert=False,
                )
            except Exception:
                logger.debug("Не удалось ответить на callback_query %s", message.id, exc_info=True)

            if message.message is not None:
                chat_id = message.message.chat.id
            elif message.from_user is not None:
                chat_id = message.from_user.id
        elif isinstance(message, Message):
            chat_id = message.chat.id

        if chat_id is None:
            return

        try:
            await self._bot.send_message(chat_id, text)
        except Exception:
            logger.exception("Не удалось отправить сообщение об ошибке в чат %s", chat_id)
