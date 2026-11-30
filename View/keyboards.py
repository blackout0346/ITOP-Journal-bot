from telebot.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove

BTN_TODAY = "Расписание сегодня"
BTN_TOMORROW = "Расписание завтра"
BTN_HOMEWORK = "Домашние задания"
BTN_PROFILE = "Профиль и рейтинг"
BTN_LOGOUT = "Выйти"


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(KeyboardButton(BTN_TODAY), KeyboardButton(BTN_TOMORROW))
    kb.row(KeyboardButton(BTN_HOMEWORK), KeyboardButton(BTN_PROFILE))
    kb.row(KeyboardButton(BTN_LOGOUT))
    return kb


def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()
