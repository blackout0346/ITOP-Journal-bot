from telebot.async_telebot import AsyncTeleBot
from telebot.asyncio_handler_backends import State, StatesGroup
from telebot.types import Message

from Controllers.auth_controller import AuthController

from .keyboards import (
    BTN_LOGIN,
    BTN_LOGOUT,
    is_https_url,
    login_keyboard,
    main_menu_keyboard,
)
from .ui_helper import ScreenManager


class AuthStates(StatesGroup):
    waiting_credentials = State()
    waiting_password = State()


def parse_credentials(raw_text: str) -> tuple[str, str] | None:
    """Извлекает (логин, пароль) из одного сообщения (через перенос строки или пробел)."""
    text = (raw_text or "").strip()
    if not text:
        return None

    if "\n" in text:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if len(lines) >= 2:
            return lines[0], lines[1]
        text = lines[0] if lines else ""

    parts = text.split(maxsplit=1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return None


async def _finish_login(
    bot: AsyncTeleBot,
    auth: AuthController,
    ui: ScreenManager,
    message: Message,
    username: str,
    password: str,
    webapp_url: str,
) -> None:
    ok, text = await auth.login(
        message.from_user.id,
        username,
        password,
        chat_id=message.chat.id,
    )
    markup = main_menu_keyboard(webapp_url) if ok else login_keyboard(webapp_url)
    await ui.show_screen(bot, message.chat.id, text, reply_markup=markup)


def register_auth_view(
    bot: AsyncTeleBot,
    auth: AuthController,
    ui: ScreenManager,
    webapp_url: str = "",
) -> None:
    @bot.message_handler(commands=["start"])
    async def cmd_start(message: Message) -> None:
        await bot.delete_state(message.from_user.id, message.chat.id)
        user_id = message.from_user.id
        app_hint = (
            "\n\n📱 Откройте <b>Mini App</b> кнопкой ниже — там доступны все разделы, расписание, ДЗ и статистика."
            if is_https_url(webapp_url)
            else ""
        )

        if auth.is_authorized(user_id):
            await ui.show_screen(
                bot,
                message.chat.id,
                "👋 <b>Привет! Я бот Журнала IT TOP Academy.</b>\n\n"
                "Вы уже вошли в Журнал. Выберите нужный раздел на клавиатуре ниже:"
                + app_hint,
                reply_markup=main_menu_keyboard(webapp_url),
                user_message_id=message.message_id,
            )
            return

        await ui.show_screen(
            bot,
            message.chat.id,
            "👋 <b>Привет! Я бот Журнала IT TOP Academy.</b>\n\n"
            "Войдите через <b>🔑 Войти</b> (или <code>/login логин пароль</code>)"
            + app_hint,
            reply_markup=login_keyboard(webapp_url),
            user_message_id=message.message_id,
        )

    @bot.message_handler(commands=["cancel"])
    async def cmd_cancel(message: Message) -> None:
        await bot.delete_state(message.from_user.id, message.chat.id)
        markup = (
            main_menu_keyboard(webapp_url)
            if auth.is_authorized(message.from_user.id)
            else login_keyboard(webapp_url)
        )
        await ui.show_screen(
            bot,
            message.chat.id,
            "↩️ Действие отменено.",
            reply_markup=markup,
            user_message_id=message.message_id,
        )

    @bot.message_handler(commands=["login"])
    @bot.message_handler(func=lambda m: m.text == BTN_LOGIN)
    async def cmd_login(message: Message) -> None:
        raw = (message.text or "").strip()
        if raw.startswith("/login"):
            arg_text = raw.split(maxsplit=1)[1] if len(raw.split(maxsplit=1)) > 1 else ""
            creds = parse_credentials(arg_text)
            if creds is not None:
                await ui.safe_delete(bot, message.chat.id, message.message_id)
                await bot.delete_state(message.from_user.id, message.chat.id)
                await _finish_login(bot, auth, ui, message, creds[0], creds[1], webapp_url)
                return

        await bot.set_state(
            message.from_user.id,
            AuthStates.waiting_credentials,
            message.chat.id,
        )
        await ui.show_screen(
            bot,
            message.chat.id,
            "🔑 <b>Форма входа в Журнал</b>\n\n"
            "Отправьте <b>логин и пароль одним сообщением</b> "
            "(через пробел или с новой строки):\n"
            "<code>логин пароль</code>\n\n"
            "<i>Сообщение с паролем будет автоматически удалено.</i>\n"
            "Для отмены: /cancel",
            user_message_id=message.message_id,
        )

    @bot.message_handler(state=AuthStates.waiting_credentials)
    async def process_credentials(message: Message) -> None:
        raw = (message.text or "").strip()
        creds = parse_credentials(raw)
        if creds is not None:
            await ui.safe_delete(bot, message.chat.id, message.message_id)
            await bot.delete_state(message.from_user.id, message.chat.id)
            await _finish_login(bot, auth, ui, message, creds[0], creds[1], webapp_url)
            return

        if not raw:
            await ui.show_screen(
                bot,
                message.chat.id,
                "⚠️ Пустое сообщение. Введите <code>логин пароль</code> или /cancel.",
                user_message_id=message.message_id,
            )
            return

        async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["username"] = raw
        await bot.set_state(message.from_user.id, AuthStates.waiting_password, message.chat.id)
        await ui.show_screen(
            bot,
            message.chat.id,
            "🔐 Теперь введите <b>пароль</b> (сообщение будет автоматически удалено):",
            user_message_id=message.message_id,
        )

    @bot.message_handler(state=AuthStates.waiting_password)
    async def process_password(message: Message) -> None:
        password = (message.text or "").strip()
        await ui.safe_delete(bot, message.chat.id, message.message_id)

        async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            username = data.get("username", "")

        await bot.delete_state(message.from_user.id, message.chat.id)
        await _finish_login(bot, auth, ui, message, username, password, webapp_url)

    @bot.message_handler(commands=["logout"])
    @bot.message_handler(func=lambda m: m.text == BTN_LOGOUT)
    async def cmd_logout(message: Message) -> None:
        text = await auth.logout(message.from_user.id)
        await ui.show_screen(
            bot,
            message.chat.id,
            text,
            reply_markup=login_keyboard(webapp_url),
            user_message_id=message.message_id,
        )
