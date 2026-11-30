from typing import Any

from .session_service import SessionService


class FeedbackService:
    """Сервис отзывов и оценки занятий (client.reviews, client.feedback)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    # --- client.reviews ---

    async def list_reviews(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.reviews.list_()

    async def get_reviews_instruction(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.reviews.get_instruction()

    # --- client.feedback ---

    async def get_evaluate_lesson_list(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.feedback.get_evaluate_lesson_list()

    async def get_social_reviews(self, user_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.feedback.get_social_reviews()

    async def screen_review(
        self,
        user_id: int,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.feedback.screen_review(payload)

    async def evaluate_lesson(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.feedback.evaluate_lesson(payload)

    async def evaluate_academy_day(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.feedback.evaluate_academy_day(payload)

    async def comment_academy_day(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.feedback.comment_academy_day(payload)
