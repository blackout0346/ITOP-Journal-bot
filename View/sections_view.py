from typing import Awaitable, Callable

from telebot.async_telebot import AsyncTeleBot
from telebot.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from Controllers import (
    AcademicController,
    HomeworkController,
    ProfileController,
    ScheduleController,
    SectionsController,
)
from Controllers.helpers import esc

from .keyboards import BTN_SECTIONS
from .ui_helper import ScreenManager

_CATEGORIES: list[tuple[str, str]] = [
    ("academic", "📊 Метрики и успеваемость"),
    ("rating", "🏆 Рейтинг и счётчики"),
    ("schedule", "📅 Расписание (расшир.)"),
    ("homework", "📚 ДЗ (расшир.)"),
    ("library", "📖 Библиотека и квизы"),
    ("payment", "💳 Оплата"),
    ("portfolio", "💼 Портфолио"),
    ("news", "📰 Новости и истории"),
    ("feedback", "⭐ Отзывы"),
    ("signal", "🚨 Сигналы"),
    ("contacts", "📞 Контакты"),
    ("profile_extra", "⚙️ Настройки и публичные"),
]

_CATEGORY_ACTIONS: dict[str, list[tuple[str, str]]] = {
    "academic": [
        ("future_exams", "Предстоящие экзамены"),
        ("student_exams", "Экзамены студента"),
        ("academic_perf", "Успеваемость"),
        ("attendance_stat", "Статистика посещаемости"),
        ("student_visits", "Посещения и оценки"),
        ("activity", "Активность"),
        ("progress_chart", "График прогресса"),
        ("attendance_chart", "График посещаемости"),
        ("avg_grade", "График среднего балла"),
        ("plan_url", "Учебный план"),
        ("quarterly_grades", "Четвертные оценки"),
    ],
    "rating": [
        ("group_leaders", "Лидеры группы"),
        ("stream_leaders", "Лидеры потока"),
        ("page_counters", "Счётчики страниц"),
        ("lib_count", "Счётчик библиотеки"),
        ("hw_count", "Счётчик ДЗ"),
    ],
    "schedule": [
        ("sch_month", "Расписание на месяц"),
        ("sch_events", "События месяца"),
    ],
    "homework": [
        ("hw_counters", "Счётчики ДЗ"),
        ("hw_group_history", "История групп ДЗ"),
        ("hw_tags", "Теги оценки ДЗ"),
    ],
    "library": [
        ("lib_list", "Материалы библиотеки"),
        ("lib_all", "Все материалы"),
        ("lib_interview", "Открытое интервью"),
        ("lib_debt", "Квизы (академ. долги)"),
        ("lib_retries", "Время между попытками"),
    ],
    "payment": [
        ("pay_schedule", "График платежей"),
        ("pay_index", "Сводка платежей"),
        ("pay_history", "История платежей"),
        ("pay_epay", "Проверка ePay"),
        ("pay_cancel", "Проверка отмены"),
        ("pay_reqs", "Реквизиты"),
    ],
    "portfolio": [
        ("port_list", "Моё портфолио"),
        ("port_teachers", "Преподаватели (дизайн)"),
        ("port_specs", "Спец. (дизайн)"),
        ("port_history", "История портфолио"),
    ],
    "news": [
        ("news_latest", "Последние новости"),
        ("news_unread", "Непрочитанные новости"),
        ("stories", "Истории"),
        ("login_stories", "Истории входа"),
    ],
    "feedback": [
        ("rev_list", "Список отзывов"),
        ("rev_instr", "Инструкция по отзывам"),
        ("fb_lessons", "Уроки для оценки"),
        ("fb_social", "Отзывы в соцсетях"),
    ],
    "signal": [
        ("sig_list", "Список сигналов"),
        ("sig_unread", "Непрочитанные сигналы"),
        ("sig_ref", "Справочник сигналов"),
        ("sig_status", "Статусы сигналов"),
        ("sig_problems", "Список проблем"),
        ("sig_comments", "Комментарии сигналов"),
    ],
    "contacts": [
        ("cnt_info", "Контакты"),
        ("cnt_mailing", "Статус рассылки"),
        ("cnt_unsub", "Ключ отписки"),
        ("cnt_emails", "Список email"),
    ],
    "profile_extra": [
        ("prof_ach", "Достижения"),
        ("prof_set", "Настройки профиля"),
        ("spec_hist", "История специальностей"),
        ("spec_group", "Специальности группы"),
        ("pub_forms", "Публичные формы"),
        ("pub_specs", "Публичные спец."),
        ("pub_langs", "Языки"),
        ("pub_cities", "Города"),
        ("pub_tags", "Теги"),
        ("pub_trans", "Переводы"),
    ],
}

_ACTION_TO_CATEGORY: dict[str, str] = {
    act_id: cat_id
    for cat_id, actions in _CATEGORY_ACTIONS.items()
    for act_id, _ in actions
}


def _root_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton(label, callback_data=f"sec_cat:{cat_id}")
        for cat_id, label in _CATEGORIES
    ]
    kb.add(*buttons)
    return kb


def _category_keyboard(cat_id: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=2)
    actions = _CATEGORY_ACTIONS.get(cat_id, [])
    buttons = [
        InlineKeyboardButton(label, callback_data=f"sec_act:{act_id}")
        for act_id, label in actions
    ]
    kb.add(*buttons)
    kb.row(InlineKeyboardButton("⬅️ Все разделы", callback_data="sec_cat:root"))
    return kb


def _result_back_keyboard(cat_id: str | None) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=2)
    buttons: list[InlineKeyboardButton] = []
    if cat_id:
        buttons.append(InlineKeyboardButton("⬅️ Назад", callback_data=f"sec_cat:{cat_id}"))
    buttons.append(InlineKeyboardButton("🗂 Все разделы", callback_data="sec_cat:root"))
    kb.row(*buttons)
    return kb


def register_sections_view(
    bot: AsyncTeleBot,
    profile: ProfileController,
    schedule: ScheduleController,
    homework: HomeworkController,
    academic: AcademicController,
    sections: SectionsController,
    ui: ScreenManager,
) -> None:
    action_handlers: dict[str, Callable[[int], Awaitable[str]]] = {
        # academic
        "future_exams": academic.get_future_exams_text,
        "student_exams": academic.get_student_exams_text,
        "academic_perf": academic.get_academic_performance_text,
        "attendance_stat": academic.get_attendance_statistic_text,
        "student_visits": academic.get_student_visits_text,
        "activity": academic.get_activity_text,
        "progress_chart": academic.get_progress_chart_text,
        "attendance_chart": academic.get_attendance_text,
        "avg_grade": academic.get_average_grade_text,
        "plan_url": academic.get_plan_url_text,
        "quarterly_grades": academic.get_quarterly_grades_text,
        # rating & count
        "group_leaders": academic.get_group_leaders_text,
        "stream_leaders": academic.get_stream_leaders_text,
        "page_counters": academic.get_page_counters_text,
        "lib_count": academic.get_library_count_text,
        "hw_count": academic.get_homework_count_text,
        # schedule
        "sch_month": schedule.get_month_schedule_text,
        "sch_events": schedule.get_month_events_text,
        # homework
        "hw_counters": homework.get_counters_text,
        "hw_group_history": homework.get_group_history_text,
        "hw_tags": homework.get_evaluation_tags_text,
        # library
        "lib_list": sections.library_list,
        "lib_all": sections.library_list_all,
        "lib_interview": sections.library_opened_interview,
        "lib_debt": sections.library_academic_debt,
        "lib_retries": sections.library_quiz_retries,
        # payment
        "pay_schedule": sections.payment_schedule,
        "pay_index": sections.payment_index,
        "pay_history": sections.payment_history,
        "pay_epay": sections.payment_epay_check,
        "pay_cancel": sections.payment_cancellation,
        "pay_reqs": sections.payment_requisites,
        # portfolio
        "port_list": sections.portfolio_list,
        "port_teachers": sections.portfolio_teachers,
        "port_specs": sections.portfolio_specs,
        "port_history": sections.portfolio_history,
        # news
        "news_latest": sections.news_latest,
        "news_unread": sections.news_unread,
        "stories": sections.stories_list,
        "login_stories": sections.stories_login,
        # feedback
        "rev_list": sections.reviews_list,
        "rev_instr": sections.reviews_instruction,
        "fb_lessons": sections.feedback_lessons,
        "fb_social": sections.feedback_social,
        # signal
        "sig_list": sections.signals_list,
        "sig_unread": sections.signals_unread,
        "sig_ref": sections.signals_ref_data,
        "sig_status": sections.signals_ref_status,
        "sig_problems": sections.signals_problems,
        "sig_comments": sections.signals_comments,
        # contacts
        "cnt_info": sections.contacts_info,
        "cnt_mailing": sections.contacts_mailing_check,
        "cnt_unsub": sections.contacts_unsub_check,
        "cnt_emails": sections.contacts_emails,
        # profile & public
        "prof_ach": profile.get_achievements_text,
        "prof_set": profile.get_settings_text,
        "spec_hist": profile.get_history_specs_text,
        "spec_group": profile.get_group_specs_text,
        "pub_forms": profile.get_public_forms_text,
        "pub_specs": profile.get_public_specs_text,
        "pub_langs": sections.public_languages,
        "pub_cities": sections.public_cities,
        "pub_tags": sections.public_tags,
        "pub_trans": sections.public_translations,
    }

    @bot.message_handler(commands=["sections", "menu"])
    @bot.message_handler(func=lambda m: m.text == BTN_SECTIONS)
    async def cmd_sections(message: Message) -> None:
        await ui.show_screen(
            bot,
            message.chat.id,
            "🗂 <b>Все разделы Журнала</b>\n\n"
            "Выберите категорию ниже или используйте команды с параметрами:\n"
            "• <code>/schedule_range YYYY-MM-DD YYYY-MM-DD</code>\n"
            "• <code>/hw_info &lt;id&gt;</code>, <code>/hw_material &lt;id&gt;</code>\n"
            "• <code>/hw_submit &lt;id&gt; &lt;ответ&gt;</code>, <code>/hw_rate &lt;id&gt; &lt;оценка&gt; [комментарий]</code>\n"
            "• <code>/hw_delete &lt;id&gt;</code>, <code>/news_detail &lt;id&gt;</code>\n"
            "• <code>/file_url &lt;file_id&gt;</code>, <code>/set_group &lt;group_id&gt;</code>\n"
            "• <code>/api list</code> — все методы с параметрами",
            reply_markup=_root_keyboard(),
            user_message_id=message.message_id,
        )

    @bot.callback_query_handler(func=lambda c: (c.data or "").startswith("sec_cat:"))
    async def cb_category(call: CallbackQuery) -> None:
        cat_id = (call.data or "").split(":", 1)[1]
        await bot.answer_callback_query(call.id)
        if cat_id == "root":
            await ui.edit_or_show(
                bot,
                call,
                "🗂 <b>Все разделы Журнала</b>\nВыберите категорию:",
                reply_markup=_root_keyboard(),
            )
            return

        label = dict(_CATEGORIES).get(cat_id, "Раздел")
        await ui.edit_or_show(
            bot,
            call,
            f"<b>{esc(label)}</b>\nВыберите запрос:",
            reply_markup=_category_keyboard(cat_id),
        )

    @bot.callback_query_handler(func=lambda c: (c.data or "").startswith("sec_act:"))
    async def cb_action(call: CallbackQuery) -> None:
        act_id = (call.data or "").split(":", 1)[1]
        await bot.answer_callback_query(call.id)
        handler = action_handlers.get(act_id)
        if handler is None:
            await ui.edit_or_show(
                bot,
                call,
                "⚠️ Неизвестное действие.",
                reply_markup=_result_back_keyboard(None),
            )
            return
        text = await handler(call.from_user.id)
        cat_id = _ACTION_TO_CATEGORY.get(act_id)
        await ui.edit_or_show(
            bot,
            call,
            text,
            reply_markup=_result_back_keyboard(cat_id),
        )

    # --- Команды для параметризованных методов ---

    @bot.message_handler(commands=["schedule_month"])
    async def cmd_schedule_month(message: Message) -> None:
        text = await schedule.get_month_schedule_text(message.from_user.id)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["month_events"])
    async def cmd_month_events(message: Message) -> None:
        text = await schedule.get_month_events_text(message.from_user.id)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["schedule_range"])
    async def cmd_schedule_range(message: Message) -> None:
        parts = (message.text or "").split()
        if len(parts) < 3:
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/schedule_range 2026-11-01 2026-11-30</code>",
                user_message_id=message.message_id,
            )
            return
        text = await schedule.get_date_range_text(message.from_user.id, parts[1], parts[2])
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["hw_info"])
    async def cmd_hw_info(message: Message) -> None:
        parts = (message.text or "").split()
        if len(parts) < 2 or not parts[1].isdigit():
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/hw_info 12345</code>",
                user_message_id=message.message_id,
            )
            return
        text = await homework.get_homework_info_text(message.from_user.id, int(parts[1]))
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["hw_material"])
    async def cmd_hw_material(message: Message) -> None:
        parts = (message.text or "").split()
        if len(parts) < 2 or not parts[1].isdigit():
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/hw_material 12345</code>",
                user_message_id=message.message_id,
            )
            return
        text = await homework.has_material_text(message.from_user.id, int(parts[1]))
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["hw_submit"])
    async def cmd_hw_submit(message: Message) -> None:
        parts = (message.text or "").split(maxsplit=2)
        if len(parts) < 3 or not parts[1].isdigit():
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/hw_submit 12345 Текст ответа</code>",
                user_message_id=message.message_id,
            )
            return
        text = await homework.submit_homework_text(message.from_user.id, int(parts[1]), parts[2])
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["hw_rate"])
    async def cmd_hw_rate(message: Message) -> None:
        parts = (message.text or "").split(maxsplit=3)
        if len(parts) < 3 or not parts[1].isdigit() or not parts[2].isdigit():
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/hw_rate 12345 5 Комментарий</code>",
                user_message_id=message.message_id,
            )
            return
        comment = parts[3] if len(parts) > 3 else ""
        text = await homework.rate_homework_text(
            message.from_user.id,
            int(parts[1]),
            int(parts[2]),
            comment,
        )
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["hw_delete"])
    async def cmd_hw_delete(message: Message) -> None:
        parts = (message.text or "").split()
        if len(parts) < 2 or not parts[1].isdigit():
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/hw_delete 12345</code>",
                user_message_id=message.message_id,
            )
            return
        text = await homework.delete_homework_text(message.from_user.id, int(parts[1]))
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["news_detail"])
    async def cmd_news_detail(message: Message) -> None:
        parts = (message.text or "").split()
        if len(parts) < 2:
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/news_detail 123</code>",
                user_message_id=message.message_id,
            )
            return
        text = await sections.news_detail(message.from_user.id, parts[1])
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["file_url"])
    async def cmd_file_url(message: Message) -> None:
        parts = (message.text or "").split(maxsplit=1)
        if len(parts) < 2:
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/file_url FILE_ID</code>",
                user_message_id=message.message_id,
            )
            return
        text = await sections.file_url(message.from_user.id, parts[1].strip())
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["set_group"])
    async def cmd_set_group(message: Message) -> None:
        parts = (message.text or "").split()
        if len(parts) < 2 or not parts[1].isdigit():
            await ui.show_screen(
                bot,
                message.chat.id,
                "Использование: <code>/set_group 2</code>",
                user_message_id=message.message_id,
            )
            return
        text = await profile.change_current_group_text(message.from_user.id, int(parts[1]))
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)

    @bot.message_handler(commands=["api"])
    async def cmd_api(message: Message) -> None:
        parts = (message.text or "").split(maxsplit=2)
        if len(parts) < 2 or parts[1] == "list":
            methods = sections.available_raw_methods()
            chunks: list[str] = []
            current = ["🛠 <b>Методы /api &lt;метод&gt; [json]:</b>\n"]
            for m in methods:
                line = f"• <code>{esc(m)}</code>"
                if sum(len(x) + 1 for x in current) + len(line) > 3600:
                    chunks.append("\n".join(current))
                    current = []
                current.append(line)
            if current:
                chunks.append("\n".join(current))

            await ui.safe_delete(bot, message.chat.id, message.message_id)
            if chunks:
                await ui.show_screen(bot, message.chat.id, chunks[0])
                for chunk in chunks[1:]:
                    await bot.send_message(message.chat.id, chunk)
            return

        method_key = parts[1].strip()
        raw_json = parts[2] if len(parts) > 2 else ""
        text = await sections.execute_raw_api(message.from_user.id, method_key, raw_json)
        await ui.show_screen(bot, message.chat.id, text, user_message_id=message.message_id)
