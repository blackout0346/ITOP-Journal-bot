from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    WebAppInfo,
)

BTN_MINI_APP = "📱 Открыть Mini App"
BTN_LOGIN = "🔑 Войти"
BTN_TODAY = "📅 Сегодня"
BTN_TOMORROW = "📆 Завтра"
BTN_HOMEWORK = "📚 Домашние задания"
BTN_PROFILE = "👤 Профиль и рейтинг"
BTN_NOTIFICATIONS = "🔔 Уведомления"
BTN_SECTIONS = "🗂 Все разделы"
BTN_LOGOUT = "🚪 Выйти"
BTN_CHANNEL = "👨‍💻 Канал IT-Разработчик"


def is_https_url(url: str) -> bool:
    return url.startswith("https://")


def login_keyboard(webapp_url: str = "") -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    if is_https_url(webapp_url):
        # Reply-кнопка с web_app в Telegram не передаёт initData, поэтому открываем Mini App через /app (inline-кнопка)
        kb.row(KeyboardButton(BTN_MINI_APP))
    kb.row(KeyboardButton(BTN_LOGIN))
    kb.row(KeyboardButton(BTN_CHANNEL))
    return kb


def main_menu_keyboard(webapp_url: str = "") -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    if is_https_url(webapp_url):
        kb.row(KeyboardButton(BTN_MINI_APP))
    kb.row(KeyboardButton(BTN_TODAY), KeyboardButton(BTN_TOMORROW))
    kb.row(KeyboardButton(BTN_HOMEWORK), KeyboardButton(BTN_PROFILE))
    kb.row(KeyboardButton(BTN_NOTIFICATIONS), KeyboardButton(BTN_LOGOUT))
    kb.row(KeyboardButton(BTN_CHANNEL))
    return kb


def webapp_inline_keyboard(webapp_url: str) -> InlineKeyboardMarkup | None:
    if not is_https_url(webapp_url):
        return None
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton(BTN_MINI_APP, web_app=WebAppInfo(webapp_url)))
    return kb


def channel_inline_keyboard(channel_url: str) -> InlineKeyboardMarkup | None:
    if not channel_url:
        return None
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton(BTN_CHANNEL, url=channel_url))
    return kb


def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()
