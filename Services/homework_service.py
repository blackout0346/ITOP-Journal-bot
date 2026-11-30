from typing import Any

from top_academy_api.models.homework import (
    HomeworkCounters,
    HomeworkEvaluationResponse,
    HomeworkItem,
    HomeworkList,
    HomeworkUploadResponse,
)

from .session_service import SessionService


class HomeworkService:
    """Сервис домашних заданий (client.homework)."""

    def __init__(self, sessions: SessionService) -> None:
        self._sessions = sessions

    async def get_counters(self, user_id: int) -> HomeworkCounters:
        client = self._sessions.get_client(user_id)
        return await client.homework.get_counters()

    async def get_group_history(self, user_id: int, group_id: int | None = None) -> list:
        client = self._sessions.get_client(user_id)
        return await client.homework.get_group_history(group_id=group_id)

    async def get_evaluation_tags(self, user_id: int) -> list:
        client = self._sessions.get_client(user_id)
        return await client.homework.get_evaluation_tags()

    async def get_info(self, user_id: int, homework_id: int) -> HomeworkItem:
        client = self._sessions.get_client(user_id)
        return await client.homework.get_info(homework_id)

    async def has_material(self, user_id: int, homework_id: int) -> bool:
        client = self._sessions.get_client(user_id)
        return await client.homework.has_material(homework_id)

    async def delete_homework(self, user_id: int, homework_id: int) -> Any:
        client = self._sessions.get_client(user_id)
        return await client.homework.delete_homework(homework_id)

    async def list_homeworks(
        self,
        user_id: int,
        page_start: int = 1,
        status: int = 0,
        type_: int = 0,
        group_id: int | None = None,
    ) -> HomeworkList:
        client = self._sessions.get_client(user_id)
        if group_id is None:
            user_info = await client.user.get_info()
            group_id = user_info.current_group_id
            if not group_id and user_info.groups:
                group_id = user_info.groups[0].id
        return await client.homework.list_homeworks(
            page_start=page_start,
            status=status,
            type_=type_,
            group_id=group_id,
        )

    async def create_homework(
        self,
        user_id: int,
        homework_id: int,
        file_path: str | None = None,
        answer_text: str | None = None,
        spent_hours: str = "00",
        spent_minutes: str = "00",
    ) -> HomeworkUploadResponse:
        client = self._sessions.get_client(user_id)
        return await client.homework.create_homework(
            id_=homework_id,
            file_path=file_path,
            answer_text=answer_text,
            spent_hours=spent_hours,
            spent_minutes=spent_minutes,
        )

    async def rate_homework(
        self,
        user_id: int,
        id_dom_zad: int,
        mark: int,
        comment: str = "",
        tags: list[str] | None = None,
    ) -> HomeworkEvaluationResponse:
        client = self._sessions.get_client(user_id)
        return await client.homework.rate_homework(
            id_dom_zad=id_dom_zad,
            mark=mark,
            comment=comment,
            tags=tags,
        )
