from datetime import date, timedelta

from Services.schedule_service import ScheduleService

from .helpers import run_api_action


class ScheduleController:
    def __init__(self, schedule: ScheduleService) -> None:
        self._schedule = schedule

    async def get_schedule_text(self, user_id: int, offset_days: int = 0) -> str:
        target_date = date.today() + timedelta(days=offset_days)

        def _format(items) -> str:
            header = f"Расписание на {target_date.strftime('%d.%m.%Y')}:"
            if len(items) == 0:
                return f"{header}\nЗанятий нет."

            lines = [header]
            for item in items:
                lines.append(
                    f"{item.lesson}. {item.started_at}–{item.finished_at} | "
                    f"{item.subject_name}\n"
                    f"   Каб.: {item.room_name} | Преп.: {item.teacher_name}"
                )
            return "\n".join(lines)

        return await run_api_action(
            lambda: self._schedule.get_day(user_id, target_date),
            _format,
        )
