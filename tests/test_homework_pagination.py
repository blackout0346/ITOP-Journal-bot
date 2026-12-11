import unittest
from types import SimpleNamespace

from Services.homework_service import HomeworkService


def _hw_payload(hw_id: int) -> dict:
    return {
        "id": hw_id,
        "id_spec": 1,
        "id_teach": 2,
        "id_group": 10,
        "fio_teach": "Преподаватель П.П.",
        "theme": f"Тема #{hw_id}",
        "completion_time": "2026-12-01",
        "creation_time": "2026-11-20",
        "overdue_time": "2026-12-01",
        "filename": None,
        "file_path": None,
        "comment": None,
        "name_spec": "Python",
        "status": 0,
        "common_status": 0,
        "homework_stud": None,
        "homework_comment": None,
        "cover_image": None,
    }


class _FakeUserEndpoints:
    async def get_info(self):
        return SimpleNamespace(current_group_id=10, groups=[])


class _FakeClient:
    def __init__(self, pages: dict[int, list[dict]]) -> None:
        self.homework_page_size = 10
        self.homework_max_pages = 10
        self.user = _FakeUserEndpoints()
        self.pages = pages
        self.requested_pages: list[int] = []

    async def _request(self, method: str, endpoint: str, *, params=None, **_kwargs):
        page = params["page"]
        self.requested_pages.append(page)
        return self.pages.get(page, [])


class _FakeSessionService:
    def __init__(self, client: _FakeClient) -> None:
        self._client = client

    def get_client(self, _user_id: int) -> _FakeClient:
        return self._client


class HomeworkPaginationTests(unittest.IsolatedAsyncioTestCase):
    async def test_loads_all_pages_beyond_client_limits_and_small_page_size(self) -> None:
        # 12 страниц по 6 ДЗ (< homework_page_size=10 и > homework_max_pages=10)
        pages = {
            page: [_hw_payload((page - 1) * 6 + offset + 1) for offset in range(6)]
            for page in range(1, 13)
        }
        client = _FakeClient(pages)
        service = HomeworkService(_FakeSessionService(client))  # type: ignore[arg-type]

        result = await service.list_homeworks(user_id=1, status=0)

        self.assertEqual(len(result), 72)
        self.assertEqual([item.id for item in result], list(range(1, 73)))
        self.assertEqual(client.requested_pages, list(range(1, 14)))

    async def test_stops_when_api_repeats_same_page(self) -> None:
        repeated = [_hw_payload(1), _hw_payload(2)]
        pages = {1: repeated, 2: repeated, 3: repeated}
        client = _FakeClient(pages)
        service = HomeworkService(_FakeSessionService(client))  # type: ignore[arg-type]

        result = await service.list_homeworks(user_id=1, status=0)

        self.assertEqual([item.id for item in result], [1, 2])
        self.assertEqual(client.requested_pages, [1, 2])

    async def test_list_homeworks_page_returns_single_page_and_has_next(self) -> None:
        pages = {
            1: [_hw_payload(1), _hw_payload(2)],
            2: [_hw_payload(3), _hw_payload(4)],
            3: [],
        }
        client = _FakeClient(pages)
        service = HomeworkService(_FakeSessionService(client))  # type: ignore[arg-type]

        page1, has_next1 = await service.list_homeworks_page(user_id=1, page=1, status=1)
        self.assertEqual([item.id for item in page1], [1, 2])
        self.assertTrue(has_next1)

        page2, has_next2 = await service.list_homeworks_page(user_id=1, page=2, status=1)
        self.assertEqual([item.id for item in page2], [3, 4])
        self.assertFalse(has_next2)

    async def test_list_homeworks_page_detects_repeated_next_page(self) -> None:
        repeated = [_hw_payload(10), _hw_payload(11)]
        pages = {1: repeated, 2: repeated}
        client = _FakeClient(pages)
        service = HomeworkService(_FakeSessionService(client))  # type: ignore[arg-type]

        page1, has_next = await service.list_homeworks_page(user_id=1, page=1, status=1)
        self.assertEqual([item.id for item in page1], [10, 11])
        self.assertFalse(has_next)


if __name__ == "__main__":
    unittest.main()
