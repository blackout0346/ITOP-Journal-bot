from Services.count_service import CountService
from Services.metrics_service import MetricsService
from Services.rating_service import RatingService

from .helpers import esc, format_data_response, run_api_action


class AcademicController:
    """Контроллер метрик, успеваемости, рейтинга и счётчиков."""

    def __init__(
        self,
        metrics: MetricsService,
        rating: RatingService,
        counts: CountService,
    ) -> None:
        self._metrics = metrics
        self._rating = rating
        self._counts = counts

    # --- Рейтинг ---

    async def get_group_leaders_text(self, user_id: int) -> str:
        def _format(entries) -> str:
            if len(entries) == 0:
                return "🏆 <b>Лидеры группы</b>\n\nСписок пуст."
            lines = ["🏆 <b>Топ лидеров группы</b>\n━━━━━━━━━━━━━━━━━━"]
            for entry in entries[:15]:
                name = esc(entry.full_name or "Студент")
                amount = entry.amount if entry.amount is not None else 0
                lines.append(f"<b>#{entry.position}</b> · {name} — <code>{amount}</code>")
            return "\n".join(lines)

        return await run_api_action(lambda: self._rating.get_group_leaders(user_id), _format)

    async def get_stream_leaders_text(self, user_id: int) -> str:
        def _format(entries) -> str:
            if len(entries) == 0:
                return "🏆 <b>Лидеры потока</b>\n\nСписок пуст."
            lines = ["🏆 <b>Топ лидеров потока</b>\n━━━━━━━━━━━━━━━━━━"]
            for entry in entries[:15]:
                name = esc(entry.full_name or "Студент")
                amount = entry.amount if entry.amount is not None else 0
                lines.append(f"<b>#{entry.position}</b> · {name} — <code>{amount}</code>")
            return "\n".join(lines)

        return await run_api_action(lambda: self._rating.get_leader_stream(user_id), _format)

    # --- Метрики и прогресс ---

    async def get_future_exams_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_future_exams(user_id),
            lambda data: format_data_response("Предстоящие экзамены", data),
        )

    async def get_activity_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_activity(user_id),
            lambda data: format_data_response("Активность студента", data),
        )

    async def get_progress_chart_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_progress_chart(user_id),
            lambda data: format_data_response("График прогресса", data),
        )

    async def get_attendance_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_attendance(user_id),
            lambda data: format_data_response("Посещаемость (график)", data),
        )

    async def get_average_grade_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_average_grade(user_id),
            lambda data: format_data_response("Средний балл (график)", data),
        )

    async def get_academic_performance_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_academic_performance(user_id),
            lambda data: format_data_response("Академическая успеваемость", data),
        )

    async def get_attendance_statistic_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_attendance_statistic(user_id),
            lambda data: format_data_response("Статистика посещаемости", data),
        )

    async def get_student_visits_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_student_visits(user_id),
            lambda data: format_data_response("Посещения и оценки", data),
        )

    async def get_student_exams_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_student_exams(user_id),
            lambda data: format_data_response("Экзамены студента", data),
        )

    async def get_plan_url_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_plan_url(user_id),
            lambda data: format_data_response("Учебный план (ссылка)", data),
        )

    async def get_quarterly_grades_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._metrics.get_school_quarterly_grades(user_id),
            lambda data: format_data_response("Четвертные оценки", data),
        )

    # --- Счётчики ---

    async def get_page_counters_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._counts.get_page_counters(user_id),
            lambda data: format_data_response("Счётчики страниц", data),
        )

    async def get_library_count_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._counts.get_library_count(user_id),
            lambda data: format_data_response("Счётчик библиотеки", data),
        )

    async def get_homework_count_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._counts.get_homework_count(user_id),
            lambda data: format_data_response("Счётчик ДЗ", data),
        )
