from dataclasses import dataclass
from datetime import date, timedelta

from .schedule_service import ScheduleService
from .session_service import SessionService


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
    """Отслеживает изменения расписания на сегодня и завтра для каждого студента."""

    def __init__(self, sessions: SessionService, schedule: ScheduleService) -> None:
        self._sessions = sessions
        self._schedule = schedule
        self._subscriptions: dict[int, int] = {}
        self._snapshots: dict[tuple[int, date], list[LessonSnapshot]] = {}

    def is_authorized(self, user_id: int) -> bool:
        return self._sessions.is_authorized(user_id)

    def enable(self, user_id: int, chat_id: int) -> None:
        self._subscriptions[user_id] = chat_id

    def disable(self, user_id: int) -> None:
        self._subscriptions.pop(user_id, None)
        self._drop_user_snapshots(user_id)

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

    def inject_test_snapshot(self, user_id: int) -> None:
        """Подменяет прошлый снимок на сегодня для проверки уведомлений."""
        today = date.today()
        key = (user_id, today)
        current = self._snapshots.get(key, [])
        if current:
            first = current[0]
            fake_first = LessonSnapshot(
                lesson=first.lesson,
                started_at=first.started_at,
                finished_at=first.finished_at,
                subject_name=first.subject_name,
                room_name=f"{first.room_name} (тест)",
                teacher_name=first.teacher_name,
            )
            self._snapshots[key] = [fake_first, *current[1:]]
        else:
            self._snapshots[key] = [
                LessonSnapshot(
                    lesson=1,
                    started_at="09:00",
                    finished_at="10:30",
                    subject_name="Тестовый предмет",
                    room_name="101",
                    teacher_name="Тестовый преподаватель",
                )
            ]

    def _drop_user_snapshots(self, user_id: int) -> None:
        stale_keys = [key for key in self._snapshots if key[0] == user_id]
        for key in stale_keys:
            self._snapshots.pop(key, None)

    def _cleanup_old_dates(self, today: date) -> None:
        stale_keys = [key for key in self._snapshots if key[1] < today]
        for key in stale_keys:
            self._snapshots.pop(key, None)

    async def check_user_changes(self, user_id: int) -> list[ScheduleChange]:
        today = date.today()
        self._cleanup_old_dates(today)

        changes: list[ScheduleChange] = []
        for offset in (0, 1):
            target_date = today + timedelta(days=offset)
            items = await self._schedule.get_day(user_id, target_date)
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
            self._snapshots[key] = new_snap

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
