from telebot.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove

BTN_LOGIN = "🔑 Войти"
BTN_TODAY = "📅 Сегодня"
BTN_TOMORROW = "📆 Завтра"
BTN_HOMEWORK = "📚 Домашние задания"
BTN_PROFILE = "👤 Профиль и рейтинг"
BTN_NOTIFICATIONS = "🔔 Уведомления"
BTN_SECTIONS = "🗂 Все разделы"
BTN_LOGOUT = "🚪 Выйти"


def login_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(KeyboardButton(BTN_LOGIN))
    return kb


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(KeyboardButton(BTN_TODAY), KeyboardButton(BTN_TOMORROW))
    kb.row(KeyboardButton(BTN_HOMEWORK), KeyboardButton(BTN_PROFILE))
    kb.row(KeyboardButton(BTN_SECTIONS), KeyboardButton(BTN_NOTIFICATIONS))
    kb.row(KeyboardButton(BTN_LOGOUT))
    return kb


def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()
