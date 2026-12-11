import asyncio
from typing import Any

from top_academy_api.models.homework import (
    HomeworkCounters,
    HomeworkEvaluationResponse,
    HomeworkItem,
    HomeworkList,
    HomeworkUploadResponse,
)

from .session_service import SessionService


def _normalize_homework_item(raw: Any) -> HomeworkItem:

    if not isinstance(raw, dict):
        return HomeworkItem.model_validate(raw)

    data = dict(raw)
    for str_field in ("fio_teach", "theme", "completion_time", "creation_time", "name_spec"):
        if data.get(str_field) is None:
            data[str_field] = ""
    hc = data.get("homework_comment")
    if isinstance(hc, dict):
        text = hc.get("text_comment") or hc.get("comment") or hc.get("text")
        data["homework_comment"] = str(text) if text is not None else None
    return HomeworkItem.model_validate(data)


class HomeworkService:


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
        data = await client._request(
            "GET",
            "/homework/evaluation/operations/get",
            params={"id": homework_id},
        )
        return _normalize_homework_item(data)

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

        items: list[HomeworkItem] = []
        seen_ids: set[int] = set()
        max_pages = max(int(getattr(client, "homework_max_pages", 10) or 10), 100)

        for page in range(page_start, page_start + max_pages):
            params = {
                "page": page,
                "status": status,
                "type": type_,
                "group_id": group_id,
            }
            data = await client._request("GET", "/homework/operations/list", params=params)
            if not isinstance(data, list) or not data:
                break

            added = 0
            for raw_item in data:
                hw = _normalize_homework_item(raw_item)
                if hw.id in seen_ids:
                    continue
                seen_ids.add(hw.id)
                items.append(hw)
                added += 1

            if added == 0:
                break

        return HomeworkList(root=items)

    async def list_homeworks_page(
        self,
        user_id: int,
        page: int = 1,
        status: int = 0,
        type_: int = 0,
        group_id: int | None = None,
    ) -> tuple[HomeworkList, bool]:
        """Возвращает одну страницу ДЗ и флаг наличия следующей страницы."""
        client = self._sessions.get_client(user_id)
        if group_id is None:
            user_info = await client.user.get_info()
            group_id = user_info.current_group_id
            if not group_id and user_info.groups:
                group_id = user_info.groups[0].id

        target_page = max(1, int(page))

        async def _fetch_page(page_num: int) -> list[HomeworkItem]:
            params = {
                "page": page_num,
                "status": status,
                "type": type_,
                "group_id": group_id,
            }
            data = await client._request("GET", "/homework/operations/list", params=params)
            if not isinstance(data, list) or not data:
                return []
            seen: set[int] = set()
            result: list[HomeworkItem] = []
            for raw_item in data:
                hw = _normalize_homework_item(raw_item)
                if hw.id not in seen:
                    seen.add(hw.id)
                    result.append(hw)
            return result

        current_items, next_items = await asyncio.gather(
            _fetch_page(target_page),
            _fetch_page(target_page + 1),
        )
        current_ids = {item.id for item in current_items}
        has_next = bool(current_items) and any(item.id not in current_ids for item in next_items)
        return HomeworkList(root=current_items), has_next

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
