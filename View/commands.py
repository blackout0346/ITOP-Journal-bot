import asyncio
import logging

from telebot.async_telebot import AsyncTeleBot
from telebot.types import BotCommand, MenuButtonWebApp, Message, WebAppInfo

from .keyboards import BTN_MINI_APP, is_https_url, webapp_inline_keyboard
from .ui_helper import ScreenManager

logger = logging.getLogger(__name__)

BOT_COMMANDS: list[BotCommand] = [
    BotCommand("start", "Запустить бота и открыть меню"),
    BotCommand("app", "Открыть Mini App"),
    BotCommand("login", "Войти в аккаунт Журнала"),
    BotCommand("today", "Расписание на сегодня"),
    BotCommand("tomorrow", "Расписание на завтра"),
    BotCommand("homework", "Домашние задания"),
    BotCommand("profile", "Профиль и рейтинг"),
    BotCommand("notify", "Уведомления об изменении расписания"),
    BotCommand("cancel", "Отменить текущее действие"),
    BotCommand("logout", "Выйти из аккаунта"),
    BotCommand("help", "Список всех команд"),
    BotCommand("channel", "Канал IT-Разработчик"),
]


async def setup_bot_commands(bot: AsyncTeleBot, webapp_url: str = "") -> None:
    """Устанавливает меню команд и кнопку Mini App в Telegram (не блокирует запуск при ошибке)."""
    try:
        await asyncio.wait_for(bot.set_my_commands(BOT_COMMANDS), timeout=10)
        logger.info("Меню команд бота обновлено.")
    except Exception as exc:
        logger.warning("Не удалось обновить меню команд: %s: %s", type(exc).__name__, exc)

    if is_https_url(webapp_url):
        try:
            await asyncio.wait_for(
                bot.set_chat_menu_button(
                    menu_button=MenuButtonWebApp(
                        text="📱 Журнал",
                        web_app=WebAppInfo(webapp_url),
                    )
                ),
                timeout=10,
            )
            logger.info("Кнопка меню Mini App установлена: %s", webapp_url)
        except Exception as exc:
            logger.warning("Не удалось установить кнопку Mini App: %s: %s", type(exc).__name__, exc)


def register_help_view(
    bot: AsyncTeleBot,
    ui: ScreenManager,
    webapp_url: str = "",
    webapp_port: int = 8080,
) -> None:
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

    @bot.message_handler(commands=["app"])
    @bot.message_handler(func=lambda m: m.text == BTN_MINI_APP)
    async def cmd_app(message: Message) -> None:
        kb = webapp_inline_keyboard(webapp_url)
        if kb is not None:
            await ui.show_screen(
                bot,
                message.chat.id,
                "📱 <b>IT TOP Журнал Mini App</b>\n\n"
                "Нажмите кнопку ниже, чтобы открыть приложение со всеми разделами:",
                reply_markup=kb,
                user_message_id=message.message_id,
            )
            return

        await ui.show_screen(
            bot,
            message.chat.id,
            "⚙️ <b>Mini App работает локально</b> на порту "
            f"<code>{webapp_port}</code>.\n\n"
            "Telegram открывает Mini App только по <b>HTTPS</b>.\n"
            "Пробросьте порт (например, <code>cloudflared tunnel --url http://127.0.0.1:"
            f"{webapp_port}</code> или <code>ngrok http {webapp_port}</code>) "
            "и добавьте полученный адрес в <code>.env</code>:\n"
            "<code>WEBAPP_URL=https://ваш-адрес</code>",
            user_message_id=message.message_id,
        )
