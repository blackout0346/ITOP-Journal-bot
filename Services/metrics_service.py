from typing import Any

from top_academy_api.models.metrics import AttendanceMetrics, AverageGradesMetrics

from .session_service import SessionService


class MetricsService:
    """Сервис метрик и успеваемости (client.metrics, client.progress)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    # --- client.metrics ---

    async def get_future_exams(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.metrics.get_future_exams()

    async def get_activity(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.metrics.get_activity()

    async def get_progress_chart(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.metrics.get_progress_chart()

    async def get_attendance(self, user_id: int) -> AttendanceMetrics:
        client = self._sessions.get_client(user_id)
        return await client.metrics.get_attendance()

    async def get_average_grade(self, user_id: int) -> AverageGradesMetrics:
        client = self._sessions.get_client(user_id)
        return await client.metrics.get_average_grade()

    async def get_academic_performance(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.metrics.get_academic_performance()

    async def get_attendance_statistic(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.metrics.get_attendance_statistic()

    # --- client.progress ---

    async def get_student_visits(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.progress.get_student_visits()

    async def get_student_exams(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.progress.get_student_exams()

    async def get_plan_url(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.progress.get_plan_url(**params)

    async def get_school_quarterly_grades(self, user_id: int, **params: Any) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.progress.get_school_quarterly_grades(**params)

    async def upload_student_exams_file(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.progress.upload_student_exams_file(payload)
