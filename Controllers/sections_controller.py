import json
from typing import Any, Awaitable, Callable

from Services import (
    ContactsService,
    CountService,
    FeedbackService,
    HomeworkService,
    LibraryService,
    MetricsService,
    NewsService,
    PaymentService,
    PortfolioService,
    ProfileService,
    PublicFilesService,
    RatingService,
    ScheduleService,
    SessionService,
    SignalService,
)

from .helpers import esc, format_data_response, run_api_action


class SectionsController:
    """Контроллер дополнительных разделов API и универсального вызова методов."""

    def __init__(
        self,
        sessions: SessionService,
        profiles: ProfileService,
        schedule: ScheduleService,
        homeworks: HomeworkService,
        metrics: MetricsService,
        rating: RatingService,
        counts: CountService,
        library: LibraryService,
        payment: PaymentService,
        portfolio: PortfolioService,
        contacts: ContactsService,
        feedback: FeedbackService,
        news: NewsService,
        signal: SignalService,
        public_files: PublicFilesService,
    ) -> None:
        self._sessions = sessions
        self._profiles = profiles
        self._schedule = schedule
        self._homeworks = homeworks
        self._metrics = metrics
        self._rating = rating
        self._counts = counts
        self._library = library
        self._payment = payment
        self._portfolio = portfolio
        self._contacts = contacts
        self._feedback = feedback
        self._news = news
        self._signal = signal
        self._public_files = public_files

    async def _call(self, title: str, coro_factory: Callable[[], Awaitable[Any]]) -> str:
        return await run_api_action(
            coro_factory,
            lambda data: format_data_response(title, data),
        )

    # --- Библиотека ---
    async def library_opened_interview(self, user_id: int) -> str:
        return await self._call("Открытое интервью", lambda: self._library.get_opened_interview(user_id))

    async def library_list(self, user_id: int) -> str:
        return await self._call("Библиотека (материалы)", lambda: self._library.list_(user_id))

    async def library_list_all(self, user_id: int) -> str:
        return await self._call("Библиотека (все материалы)", lambda: self._library.list_all(user_id))

    async def library_academic_debt(self, user_id: int) -> str:
        return await self._call("Квизы (академ. долги)", lambda: self._library.quizzes_academic_debt(user_id))

    async def library_quiz_retries(self, user_id: int) -> str:
        return await self._call("Время между попытками", lambda: self._library.quiz_get_time_between_retries(user_id))

    # --- Оплата ---
    async def payment_epay_check(self, user_id: int) -> str:
        return await self._call("Проверка ePay ссылки", lambda: self._payment.check_epay_link(user_id))

    async def payment_schedule(self, user_id: int) -> str:
        return await self._call("График платежей", lambda: self._payment.get_schedule(user_id))

    async def payment_index(self, user_id: int) -> str:
        return await self._call("Платежи (сводка)", lambda: self._payment.get_index(user_id))

    async def payment_history(self, user_id: int) -> str:
        return await self._call("История платежей", lambda: self._payment.get_history(user_id))

    async def payment_cancellation(self, user_id: int) -> str:
        return await self._call("Проверка отмены оплаты", lambda: self._payment.check_cancellation(user_id))

    async def payment_requisites(self, user_id: int) -> str:
        return await self._call("Реквизиты для оплаты", lambda: self._payment.download_requisites(user_id))

    # --- Портфолио ---
    async def portfolio_list(self, user_id: int) -> str:
        return await self._call("Портфолио", lambda: self._portfolio.list_(user_id))

    async def portfolio_teachers(self, user_id: int) -> str:
        return await self._call("Преподаватели (дизайн)", lambda: self._portfolio.get_design_teachers(user_id))

    async def portfolio_specs(self, user_id: int) -> str:
        return await self._call("Специальности (дизайн)", lambda: self._portfolio.get_design_specs(user_id))

    async def portfolio_history(self, user_id: int) -> str:
        return await self._call("История портфолио", lambda: self._portfolio.get_history(user_id))

    # --- Контакты ---
    async def contacts_info(self, user_id: int) -> str:
        return await self._call("Контакты", lambda: self._contacts.get_contacts(user_id))

    async def contacts_mailing_check(self, user_id: int) -> str:
        return await self._call("Статус подтверждения рассылки", lambda: self._contacts.check_mailing_confirmation(user_id))

    async def contacts_unsub_check(self, user_id: int) -> str:
        return await self._call("Ключ отписки", lambda: self._contacts.check_unsubscription_key(user_id))

    async def contacts_emails(self, user_id: int) -> str:
        return await self._call("Список email", lambda: self._contacts.emails_list(user_id))

    # --- Отзывы и обратная связь ---
    async def reviews_list(self, user_id: int) -> str:
        return await self._call("Отзывы", lambda: self._feedback.list_reviews(user_id))

    async def reviews_instruction(self, user_id: int) -> str:
        return await self._call("Инструкция по отзывам", lambda: self._feedback.get_reviews_instruction(user_id))

    async def feedback_lessons(self, user_id: int) -> str:
        return await self._call("Уроки для оценки", lambda: self._feedback.get_evaluate_lesson_list(user_id))

    async def feedback_social(self, user_id: int) -> str:
        return await self._call("Отзывы в соцсетях", lambda: self._feedback.get_social_reviews(user_id))

    # --- Новости и истории ---
    async def news_latest(self, user_id: int) -> str:
        return await self._call("Последние новости", lambda: self._news.get_latest(user_id))

    async def news_unread(self, user_id: int) -> str:
        return await self._call("Непрочитанные новости", lambda: self._news.count_unread(user_id))

    async def news_detail(self, user_id: int, news_id: int | str) -> str:
        return await self._call(f"Новость #{news_id}", lambda: self._news.detail(user_id, news_id))

    async def stories_list(self, user_id: int) -> str:
        return await self._call("Истории", lambda: self._news.get_stories(user_id))

    async def stories_login(self, user_id: int) -> str:
        return await self._call("Истории страницы входа", lambda: self._news.get_login_page_stories(user_id))

    # --- Сигналы ---
    async def signals_list(self, user_id: int) -> str:
        return await self._call("Сигналы / обращения", lambda: self._signal.list_(user_id))

    async def signals_unread(self, user_id: int) -> str:
        return await self._call("Непрочитанные сигналы", lambda: self._signal.count_unread(user_id))

    async def signals_ref_data(self, user_id: int) -> str:
        return await self._call("Справочник сигналов", lambda: self._signal.get_reference_data(user_id))

    async def signals_ref_status(self, user_id: int) -> str:
        return await self._call("Статусы сигналов", lambda: self._signal.get_reference_status(user_id))

    async def signals_problems(self, user_id: int) -> str:
        return await self._call("Список проблем", lambda: self._signal.problems_list(user_id))

    async def signals_comments(self, user_id: int) -> str:
        return await self._call("Комментарии к сигналам", lambda: self._signal.signals_comments(user_id))

    # --- Публичные данные и файлы ---
    async def public_languages(self, user_id: int) -> str:
        return await self._call("Языки", lambda: self._public_files.get_languages(user_id))

    async def public_cities(self, user_id: int) -> str:
        return await self._call("Города", lambda: self._public_files.get_cities(user_id))

    async def public_tags(self, user_id: int) -> str:
        return await self._call("Теги", lambda: self._public_files.get_tags(user_id))

    async def public_translations(self, user_id: int) -> str:
        return await self._call("Переводы", lambda: self._public_files.get_translations(user_id))

    async def file_url(self, user_id: int, file_id: str) -> str:
        return await self._call(f"Файл {file_id}", lambda: self._public_files.get_file_url(user_id, file_id))

    # --- Универсальный вызов любого метода библиотеки через /api <endpoint.method> [json] ---

    def _raw_registry(self, user_id: int, payload: dict[str, Any]) -> dict[str, Callable[[], Awaitable[Any]]]:
        return {
            # schedule
            "schedule.get_schedule_month": lambda: self._schedule.get_month(
                user_id, payload.get("date", payload.get("target_date"))
            ),
            "schedule.get_schedule_day": lambda: self._schedule.get_day(
                user_id, payload.get("date", payload.get("target_date"))
            ),
            "schedule.get_by_date_range": lambda: self._schedule.get_by_date_range(
                user_id,
                payload["date_start"],
                payload["date_end"],
                extra_params=payload.get("extra_params"),
            ),
            "schedule.get_month_events": lambda: self._schedule.get_month_events(
                user_id, payload.get("date", payload.get("target_date"))
            ),
            # homework
            "homework.get_counters": lambda: self._homeworks.get_counters(user_id),
            "homework.get_group_history": lambda: self._homeworks.get_group_history(user_id, **payload),
            "homework.get_evaluation_tags": lambda: self._homeworks.get_evaluation_tags(user_id),
            "homework.get_info": lambda: self._homeworks.get_info(
                user_id, payload.get("id_", payload.get("homework_id", payload.get("id")))
            ),
            "homework.has_material": lambda: self._homeworks.has_material(
                user_id, payload.get("id_", payload.get("homework_id", payload.get("id")))
            ),
            "homework.delete_homework": lambda: self._homeworks.delete_homework(
                user_id, payload.get("id_", payload.get("homework_id", payload.get("id")))
            ),
            "homework.list_homeworks": lambda: self._homeworks.list_homeworks(user_id, **payload),
            "homework.create_homework": lambda: self._homeworks.create_homework(
                user_id,
                homework_id=payload.get("id_", payload.get("homework_id", payload.get("id"))),
                file_path=payload.get("file_path"),
                answer_text=payload.get("answer_text"),
                spent_hours=payload.get("spent_hours", "00"),
                spent_minutes=payload.get("spent_minutes", "00"),
            ),
            "homework.rate_homework": lambda: self._homeworks.rate_homework(user_id, **payload),
            # metrics
            "metrics.get_future_exams": lambda: self._metrics.get_future_exams(user_id),
            "metrics.get_activity": lambda: self._metrics.get_activity(user_id),
            "metrics.get_progress_chart": lambda: self._metrics.get_progress_chart(user_id),
            "metrics.get_attendance": lambda: self._metrics.get_attendance(user_id),
            "metrics.get_average_grade": lambda: self._metrics.get_average_grade(user_id),
            "metrics.get_academic_performance": lambda: self._metrics.get_academic_performance(user_id),
            "metrics.get_attendance_statistic": lambda: self._metrics.get_attendance_statistic(user_id),
            # rating
            "rating.get_leader_stream_points": lambda: self._rating.get_stream_points(user_id),
            "rating.get_leader_stream": lambda: self._rating.get_leader_stream(user_id),
            "rating.get_leader_group_points": lambda: self._rating.get_group_points(user_id),
            "rating.get_group_leaders": lambda: self._rating.get_group_leaders(user_id),
            # authmanager
            "authmanager.file_token": lambda: self._sessions.get_file_token(user_id, payload or None),
            "authmanager.handoff": lambda: self._sessions.handoff(user_id, payload or None),
            "authmanager.reset_password": lambda: self._sessions.reset_password(user_id, payload),
            "authmanager.login_admin": lambda: self._sessions.login_admin(user_id, payload),
            "authmanager.login_as_child": lambda: self._sessions.login_as_child(user_id, payload),
            "authmanager.login_as_student": lambda: self._sessions.login_as_student(user_id, payload),
            "authmanager.login_market_admin": lambda: self._sessions.login_market_admin(user_id, payload),
            "authmanager.logout_as_student": lambda: self._sessions.logout_as_student(user_id, payload or None),
            # user / profile / settings_extra
            "user.get_info": lambda: self._profiles.get_user_info(user_id),
            "profile.get_student_achievements": lambda: self._profiles.get_student_achievements(user_id),
            "profile.get_settings": lambda: self._profiles.get_settings(user_id),
            "profile.update_settings": lambda: self._profiles.update_settings(user_id, payload),
            "profile.change_password": lambda: self._profiles.change_password(user_id, payload),
            "profile.change_personal_data": lambda: self._profiles.change_personal_data(user_id, payload),
            "settings_extra.get_history_specs": lambda: self._profiles.get_history_specs(user_id),
            "settings_extra.get_group_specs": lambda: self._profiles.get_group_specs(user_id),
            "settings_extra.get_public_forms": lambda: self._profiles.get_public_forms(user_id),
            "settings_extra.get_public_specs": lambda: self._profiles.get_public_specs(user_id),
            "settings_extra.change_current_group": lambda: self._profiles.change_current_group(user_id, payload),
            "settings_extra.get_admin_groups": lambda: self._profiles.get_admin_groups(user_id, **payload),
            "settings_extra.get_admin_group_students": lambda: self._profiles.get_admin_group_students(user_id, **payload),
            # count
            "count.get_page_counters": lambda: self._counts.get_page_counters(user_id, **payload),
            "count.get_library_count": lambda: self._counts.get_library_count(user_id),
            "count.get_homework_count": lambda: self._counts.get_homework_count(user_id),
            "count.set_view_materials": lambda: self._counts.set_view_materials(user_id, payload or None),
            # library
            "library.get_opened_interview": lambda: self._library.get_opened_interview(user_id),
            "library.list_": lambda: self._library.list_(user_id, **payload),
            "library.list_all": lambda: self._library.list_all(user_id, **payload),
            "library.check_url": lambda: self._library.check_url(user_id, payload),
            "library.quizzes_academic_debt": lambda: self._library.quizzes_academic_debt(user_id, **payload),
            "library.set_use_material": lambda: self._library.set_use_material(user_id, payload),
            "library.quiz_run": lambda: self._library.quiz_run(user_id, payload),
            "library.quiz_finish": lambda: self._library.quiz_finish(user_id, payload),
            "library.quiz_delay_interview": lambda: self._library.quiz_delay_interview(user_id, payload or None),
            "library.quiz_get_time_between_retries": lambda: self._library.quiz_get_time_between_retries(user_id, **payload),
            # payment
            "payment.check_epay_link": lambda: self._payment.check_epay_link(user_id),
            "payment.create_epay_link": lambda: self._payment.create_epay_link(user_id, payload or None),
            "payment.get_schedule": lambda: self._payment.get_schedule(user_id),
            "payment.get_index": lambda: self._payment.get_index(user_id),
            "payment.get_history": lambda: self._payment.get_history(user_id),
            "payment.check_cancellation": lambda: self._payment.check_cancellation(user_id),
            "payment.get_contract": lambda: self._payment.get_contract(user_id, payload or None),
            "payment.create_link": lambda: self._payment.create_link(user_id, payload or None),
            "payment.download_requisites": lambda: self._payment.download_requisites(user_id, **payload),
            # progress
            "progress.get_student_visits": lambda: self._metrics.get_student_visits(user_id),
            "progress.get_student_exams": lambda: self._metrics.get_student_exams(user_id),
            "progress.get_plan_url": lambda: self._metrics.get_plan_url(user_id, **payload),
            "progress.get_school_quarterly_grades": lambda: self._metrics.get_school_quarterly_grades(user_id, **payload),
            "progress.upload_student_exams_file": lambda: self._metrics.upload_student_exams_file(user_id, payload or None),
            # portfolio
            "portfolio.list_": lambda: self._portfolio.list_(user_id),
            "portfolio.get_design_teachers": lambda: self._portfolio.get_design_teachers(user_id),
            "portfolio.get_design_specs": lambda: self._portfolio.get_design_specs(user_id, **payload),
            "portfolio.get_history": lambda: self._portfolio.get_history(user_id, **payload),
            "portfolio.create": lambda: self._portfolio.create(user_id, payload),
            "portfolio.delete": lambda: self._portfolio.delete(user_id, payload),
            # contacts
            "contacts.check_mailing_confirmation": lambda: self._contacts.check_mailing_confirmation(user_id),
            "contacts.get_contacts": lambda: self._contacts.get_contacts(user_id),
            "contacts.check_unsubscription_key": lambda: self._contacts.check_unsubscription_key(user_id, **payload),
            "contacts.confirm_mailing": lambda: self._contacts.confirm_mailing(user_id, payload or None),
            "contacts.delay_confirmation": lambda: self._contacts.delay_confirmation(user_id, payload or None),
            "contacts.emails_list": lambda: self._contacts.emails_list(user_id, **payload),
            "contacts.send_confirmation": lambda: self._contacts.send_confirmation(user_id, payload or None),
            "contacts.unsubscribe": lambda: self._contacts.unsubscribe(user_id, payload or None),
            "contacts.send_ceo": lambda: self._contacts.send_ceo(user_id, payload),
            "contacts.send_teach": lambda: self._contacts.send_teach(user_id, payload),
            "contacts.sms_send_code": lambda: self._contacts.sms_send_code(user_id, payload),
            "contacts.sms_verified_phone": lambda: self._contacts.sms_verified_phone(user_id, payload),
            # reviews / feedback
            "reviews.list_": lambda: self._feedback.list_reviews(user_id),
            "reviews.get_instruction": lambda: self._feedback.get_reviews_instruction(user_id),
            "feedback.get_evaluate_lesson_list": lambda: self._feedback.get_evaluate_lesson_list(user_id),
            "feedback.get_social_reviews": lambda: self._feedback.get_social_reviews(user_id),
            "feedback.screen_review": lambda: self._feedback.screen_review(user_id, payload or None),
            "feedback.evaluate_lesson": lambda: self._feedback.evaluate_lesson(user_id, payload),
            "feedback.evaluate_academy_day": lambda: self._feedback.evaluate_academy_day(user_id, payload),
            "feedback.comment_academy_day": lambda: self._feedback.comment_academy_day(user_id, payload),
            # news / story
            "news.get_latest": lambda: self._news.get_latest(user_id),
            "news.count_unread": lambda: self._news.count_unread(user_id),
            "news.detail": lambda: self._news.detail(user_id, **payload),
            "news.set_view": lambda: self._news.set_view(user_id, payload),
            "story.get_stories": lambda: self._news.get_stories(user_id),
            "story.get_login_page_stories": lambda: self._news.get_login_page_stories(user_id),
            "story.send_lead": lambda: self._news.send_lead(user_id, payload),
            # signal
            "signal.list_": lambda: self._signal.list_(user_id),
            "signal.count_unread": lambda: self._signal.count_unread(user_id),
            "signal.create": lambda: self._signal.create(user_id, payload),
            "signal.update": lambda: self._signal.update(user_id, payload),
            "signal.delete": lambda: self._signal.delete(user_id, payload),
            "signal.approve": lambda: self._signal.approve(user_id, payload),
            "signal.set_to_work": lambda: self._signal.set_to_work(user_id, payload),
            "signal.set_view": lambda: self._signal.set_view(user_id, payload),
            "signal.get_reference_data": lambda: self._signal.get_reference_data(user_id, **payload),
            "signal.get_reference_status": lambda: self._signal.get_reference_status(user_id, **payload),
            "signal.problems_list": lambda: self._signal.problems_list(user_id, **payload),
            "signal.signals_comments": lambda: self._signal.signals_comments(user_id, **payload),
            # public / files
            "public.get_languages": lambda: self._public_files.get_languages(user_id),
            "public.get_cities": lambda: self._public_files.get_cities(user_id, **payload),
            "public.get_tags": lambda: self._public_files.get_tags(user_id, **payload),
            "public.get_translations": lambda: self._public_files.get_translations(user_id, **payload),
            "files.get_file_url": lambda: self._public_files.get_file_url(user_id, **payload),
        }

    async def call_raw_data(
        self,
        user_id: int,
        method_key: str,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        """Вызывает произвольный метод API и возвращает сырые данные (без HTML)."""
        args = payload or {}
        registry = self._raw_registry(user_id, args)
        handler = registry.get(method_key)
        if handler is None:
            raise KeyError(f"Метод '{method_key}' не найден")
        return await handler()

    async def execute_raw_api(self, user_id: int, method_key: str, raw_json: str = "") -> str:
        payload: dict[str, Any] = {}
        if raw_json.strip():
            try:
                parsed = json.loads(raw_json)
            except json.JSONDecodeError as exc:
                return f"⚠️ Некорректный JSON: <code>{esc(exc)}</code>"
            if not isinstance(parsed, dict):
                return "⚠️ Аргумент должен быть JSON-объектом, например: <code>{\"id\": 1}</code>"
            payload = parsed

        registry = self._raw_registry(user_id, payload)
        handler = registry.get(method_key)
        if handler is None:
            return (
                f"⚠️ Метод <code>{esc(method_key)}</code> не найден.\n"
                "Отправьте <code>/api list</code>, чтобы увидеть список доступных методов."
            )

        try:
            return await self._call(method_key, handler)
        except (TypeError, KeyError) as exc:
            return f"⚠️ Неверные параметры для <code>{esc(method_key)}</code>: <code>{esc(exc)}</code>"

    def available_raw_methods(self) -> list[str]:
        return sorted(self._raw_registry(0, {}).keys())
