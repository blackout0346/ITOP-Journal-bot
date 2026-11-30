from telebot.async_telebot import AsyncTeleBot
from telebot.asyncio_handler_backends import State, StatesGroup
from telebot.types import Message

from Controllers.auth_controller import AuthController

from .keyboards import BTN_LOGOUT, main_menu_keyboard, remove_keyboard


class AuthStates(StatesGroup):
    waiting_login = State()
    waiting_password = State()


def register_auth_view(bot: AsyncTeleBot, auth: AuthController) -> None:
    @bot.message_handler(commands=["start"])
    async def cmd_start(message: Message) -> None:
        user_id = message.from_user.id
        if auth.is_authorized(user_id):
            await bot.send_message(
                message.chat.id,
                "Вы уже вошли в Журнал. Выберите раздел на клавиатуре:",
                reply_markup=main_menu_keyboard(),
            )
            return

        await bot.send_message(
            message.chat.id,
            "Привет! Я бот Журнала ITTOP Academy.\n"
            "Для начала работы войдите в свой аккаунт: /login",
            reply_markup=remove_keyboard(),
        )

    @bot.message_handler(commands=["cancel"], state="*")
    async def cmd_cancel(message: Message) -> None:
        await bot.delete_state(message.from_user.id, message.chat.id)
        await bot.send_message(message.chat.id, "Действие отменено.")

    @bot.message_handler(commands=["login"])
    async def cmd_login(message: Message) -> None:
        await bot.set_state(message.from_user.id, AuthStates.waiting_login, message.chat.id)
        await bot.send_message(
            message.chat.id,
            "Введите ваш логин от Журнала (или /cancel для отмены):",
        )

    @bot.message_handler(state=AuthStates.waiting_login)
    async def process_login(message: Message) -> None:
        username = (message.text or "").strip()
        async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["username"] = username
        await bot.set_state(message.from_user.id, AuthStates.waiting_password, message.chat.id)
        await bot.send_message(
            message.chat.id,
            "Введите пароль (сообщение с паролем будет удалено):",
        )

    @bot.message_handler(state=AuthStates.waiting_password)
    async def process_password(message: Message) -> None:
        password = (message.text or "").strip()
        try:
            await bot.delete_message(message.chat.id, message.message_id)
        except Exception:
            pass

        async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            username = data.get("username", "")

        await bot.delete_state(message.from_user.id, message.chat.id)
        ok, text = await auth.login(message.from_user.id, username, password)
        markup = main_menu_keyboard() if ok else remove_keyboard()
        await bot.send_message(message.chat.id, text, reply_markup=markup)

    @bot.message_handler(commands=["logout"])
    @bot.message_handler(func=lambda m: m.text == BTN_LOGOUT)
    async def cmd_logout(message: Message) -> None:
        text = await auth.logout(message.from_user.id)
        await bot.send_message(message.chat.id, text, reply_markup=remove_keyboard())
