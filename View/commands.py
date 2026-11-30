import asyncio
import logging

from telebot.async_telebot import AsyncTeleBot
from telebot.types import BotCommand, Message

from .ui_helper import ScreenManager

logger = logging.getLogger(__name__)

BOT_COMMANDS: list[BotCommand] = [
    BotCommand("start", "Запустить бота и открыть меню"),
    BotCommand("login", "Войти в аккаунт Журнала"),
    BotCommand("today", "Расписание на сегодня"),
    BotCommand("tomorrow", "Расписание на завтра"),
    BotCommand("homework", "Домашние задания"),
    BotCommand("profile", "Профиль и рейтинг"),
    BotCommand("sections", "Все разделы и методы API"),
    BotCommand("notify", "Уведомления об изменении расписания"),
    BotCommand("test_notify", "Тест уведомления о расписании"),
    BotCommand("cancel", "Отменить текущее действие"),
    BotCommand("logout", "Выйти из аккаунта"),
    BotCommand("help", "Список всех команд"),
]


async def setup_bot_commands(bot: AsyncTeleBot) -> None:
    """Устанавливает меню команд бота в Telegram (не блокирует запуск при ошибке)."""
    try:
        await asyncio.wait_for(bot.set_my_commands(BOT_COMMANDS), timeout=10)
        logger.info("Меню команд бота обновлено.")
    except Exception as exc:
        logger.warning("Не удалось обновить меню команд: %s: %s", type(exc).__name__, exc)


def register_help_view(bot: AsyncTeleBot, ui: ScreenManager) -> None:
    @bot.message_handler(commands=["help"])
    async def cmd_help(message: Message) -> None:
        lines = ["📋 <b>Доступные команды:</b>\n"]
        for cmd in BOT_COMMANDS:
            lines.append(f"/{cmd.command} — {cmd.description}")
        await ui.show_screen(
            bot,
            message.chat.id,
            "\n".join(lines),
            user_message_id=message.message_id,
        )
