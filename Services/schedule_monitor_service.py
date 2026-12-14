import asyncio
import logging
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from typing import Any

from .cache_service import RedisCacheService
from .schedule_service import ScheduleService
from .session_service import SessionService

logger = logging.getLogger(__name__)

_SNAPSHOT_TTL_SECONDS = 5 * 24 * 3600


@dataclass(frozen=True)
class LessonSnapshot:
    lesson: int
    started_at: str
    finished_at: str
    subject_name: str
    room_name: str
    teacher_name: str


@dataclass(frozen=True)
class ScheduleChange:
    target_date: date
    added: list[LessonSnapshot]
    removed: list[LessonSnapshot]
    modified: list[tuple[LessonSnapshot, LessonSnapshot]]


class ScheduleMonitorService:
    def __init__(
        self,
        sessions: SessionService,
        schedule: ScheduleService,
        cache: RedisCacheService | None = None,
    ) -> None:
        self._sessions = sessions
        self._schedule = schedule
        self._cache = cache
        self._subscriptions: dict[int, int] = {}
        self._snapshots: dict[tuple[int, date], list[LessonSnapshot]] = {}

    def _sub_key(self, user_id: int) -> str:
        assert self._cache is not None
        return self._cache.build_key("notify_sub", user_id)

    def _snap_key(self, user_id: int, target_date: date) -> str:
        assert self._cache is not None
        return self._cache.build_key("notify_snap", user_id, target_date.isoformat())

    def is_authorized(self, user_id: int) -> bool:
        return self._sessions.is_authorized(user_id)

    def enable(self, user_id: int, chat_id: int) -> None:
        self._subscriptions[user_id] = chat_id

    def disable(self, user_id: int) -> None:
        self._subscriptions.pop(user_id, None)
        self._drop_user_snapshots(user_id)

    async def _save_sub_to_cache(self, user_id: int, chat_id: int) -> None:
        if self._cache is not None and self._cache.enabled and self._cache.ttl_session > 0:
            await self._cache.set_json(
                self._sub_key(user_id),
                {"chat_id": chat_id},
                ttl=self._cache.ttl_session,
            )

    async def enable_async(self, user_id: int, chat_id: int) -> None:
        self.enable(user_id, chat_id)
        await self._save_sub_to_cache(user_id, chat_id)

    async def disable_async(self, user_id: int) -> None:
        self.disable(user_id)
        if self._cache is not None and self._cache.enabled:
            await self._cache.delete(self._sub_key(user_id))
            await self._cache.invalidate_namespace(user_id, "notify_snap")

    async def clear_user_async(self, user_id: int) -> None:
        await self.disable_async(user_id)

    async def handle_auth_error(self, user_id: int) -> None:
        await self.disable_async(user_id)
        drop_session = getattr(self._sessions, "drop_session", None)
        if callable(drop_session):
            await drop_session(user_id)

    async def restore_subscriptions(self) -> int:
        if self._cache is None or not self._cache.enabled:
            return 0

        restored = 0
        keys = await self._cache.scan_keys(self._cache.build_key("notify_sub", "*"))
        for key in keys:
            raw_uid = key.rsplit(":", 1)[-1]
            if not raw_uid.lstrip("-").isdigit():
                continue
            user_id = int(raw_uid)
            if not self._sessions.is_authorized(user_id):
                await self._cache.delete(key)
                continue
            data = await self._cache.get_json(key)
            if not isinstance(data, dict) or data.get("chat_id") is None:
                await self._cache.delete(key)
                continue
            chat_id = int(data["chat_id"])
            if user_id not in self._subscriptions:
                self._subscriptions[user_id] = chat_id
                restored += 1

        return restored

    def is_enabled(self, user_id: int) -> bool:
        return user_id in self._subscriptions

    def get_chat_id(self, user_id: int) -> int | None:
        return self._subscriptions.get(user_id)

    def subscribed_user_ids(self) -> list[int]:
        return [
            uid for uid in list(self._subscriptions.keys())
            if self._sessions.is_authorized(uid)
        ]

    def clear_user(self, user_id: int) -> None:
        self._subscriptions.pop(user_id, None)
        self._drop_user_snapshots(user_id)

    def _drop_user_snapshots(self, user_id: int) -> None:
        stale_keys = [key for key in self._snapshots if key[0] == user_id]
        for key in stale_keys:
            self._snapshots.pop(key, None)

    def _cleanup_old_dates(self, today: date) -> None:
        stale_keys = [key for key in self._snapshots if key[1] < today]
        for key in stale_keys:
            self._snapshots.pop(key, None)

    async def _load_cached_snapshot(self, user_id: int, target_date: date) -> list[LessonSnapshot] | None:
        if self._cache is None or not self._cache.enabled:
            return None
        key = self._snap_key(user_id, target_date)
        raw = await self._cache.get_json(key)
        if raw is self._cache.CACHE_MISS or not isinstance(raw, list):
            return None
        try:
            return [LessonSnapshot(**item) for item in raw]
        except Exception as exc:
            logger.warning("Corrupted cached schedule snapshot for user %s (%s): %s", user_id, target_date, exc)
            await self._cache.delete(key)
            return None

    async def _save_cached_snapshot(
        self,
        user_id: int,
        target_date: date,
        snapshot: list[LessonSnapshot],
    ) -> None:
        if self._cache is None or not self._cache.enabled:
            return
        await self._cache.set_json(
            self._snap_key(user_id, target_date),
            [asdict(item) for item in snapshot],
            ttl=_SNAPSHOT_TTL_SECONDS,
        )

    async def check_user_changes(self, user_id: int) -> list[ScheduleChange]:
        today = date.today()
        self._cleanup_old_dates(today)

        dates = [today + timedelta(days=offset) for offset in range(4)]
        refresh_day = getattr(self._schedule, "refresh_day", None)

        async def _fetch(target_date: date) -> Any:
            if callable(refresh_day):
                return await refresh_day(user_id, target_date)
            return await self._schedule.get_day(user_id, target_date)

        days_items = await asyncio.gather(*(_fetch(d) for d in dates))

        changes: list[ScheduleChange] = []
        for target_date, items in zip(dates, days_items):
            new_snap = sorted(
                (
                    LessonSnapshot(
                        lesson=item.lesson,
                        started_at=item.started_at,
                        finished_at=item.finished_at,
                        subject_name=item.subject_name,
                        room_name=item.room_name,
                        teacher_name=item.teacher_name,
                    )
                    for item in items
                ),
                key=lambda x: (x.lesson, x.started_at, x.subject_name),
            )

            key = (user_id, target_date)
            old_snap = self._snapshots.get(key)
            if old_snap is None:
                old_snap = await self._load_cached_snapshot(user_id, target_date)
            self._snapshots[key] = new_snap
            await self._save_cached_snapshot(user_id, target_date, new_snap)

            if old_snap is None or old_snap == new_snap:
                continue

            change = _diff_snapshots(target_date, old_snap, new_snap)
            if change.added or change.removed or change.modified:
                changes.append(change)

        return changes


def _diff_snapshots(
    target_date: date,
    old_snap: list[LessonSnapshot],
    new_snap: list[LessonSnapshot],
) -> ScheduleChange:
    old_by_lesson: dict[int, list[LessonSnapshot]] = {}
    new_by_lesson: dict[int, list[LessonSnapshot]] = {}

    for item in old_snap:
        old_by_lesson.setdefault(item.lesson, []).append(item)
    for item in new_snap:
        new_by_lesson.setdefault(item.lesson, []).append(item)

    added: list[LessonSnapshot] = []
    removed: list[LessonSnapshot] = []
    modified: list[tuple[LessonSnapshot, LessonSnapshot]] = []

    all_lessons = sorted(set(old_by_lesson) | set(new_by_lesson))
    for lesson_num in all_lessons:
        old_list = old_by_lesson.get(lesson_num, [])
        new_list = new_by_lesson.get(lesson_num, [])

        if len(old_list) == 1 and len(new_list) == 1:
            if old_list[0] != new_list[0]:
                modified.append((old_list[0], new_list[0]))
            continue

        old_set = set(old_list)
        new_set = set(new_list)
        removed.extend(item for item in old_list if item not in new_set)
        added.extend(item for item in new_list if item not in old_set)

    return ScheduleChange(
        target_date=target_date,
        added=added,
        removed=removed,
        modified=modified,
    )
