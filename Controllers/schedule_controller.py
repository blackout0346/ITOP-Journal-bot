from datetime import date, timedelta

from Services.schedule_service import ScheduleService

from .helpers import esc, format_data_response, format_date_ru, run_api_action


class ScheduleController:
    def __init__(self, schedule: ScheduleService) -> None:
        self._schedule = schedule

    async def get_schedule_text(self, user_id: int, offset_days: int = 0) -> str:
        target_date = date.today() + timedelta(days=offset_days)
        date_title = format_date_ru(target_date)

        def _format(items) -> str:
            header = f"📅 <b>Расписание на {date_title}</b>\n━━━━━━━━━━━━━━━━━━"
            if len(items) == 0:
                return f"{header}\n\n🎉 Занятий нет — можно отдохнуть!"

            ordered = sorted(items, key=lambda x: (x.lesson, x.started_at))
            blocks = [header]
            for item in ordered:
                blocks.append(
                    f"\n<b>{item.lesson} пара</b> · <code>{esc(item.started_at)}–{esc(item.finished_at)}</code>\n"
                    f"📘 <b>{esc(item.subject_name)}</b>\n"
                    f"🏫 Каб. <b>{esc(item.room_name)}</b> · 👨‍🏫 {esc(item.teacher_name)}"
                )
            return "\n".join(blocks)

        return await run_api_action(
            lambda: self._schedule.get_day(user_id, target_date),
            _format,
        )

    async def get_month_schedule_text(self, user_id: int, target_date: date | None = None) -> str:
        ref_date = target_date or date.today()

        def _format(items) -> str:
            header = f"🗓 <b>Расписание на месяц ({ref_date.strftime('%m.%Y')})</b>\n━━━━━━━━━━━━━━━━━━"
            if len(items) == 0:
                return f"{header}\n\nЗанятий не найдено."

            lines = [header]
            for item in items[:25]:
                lines.append(
                    f"• <code>{esc(item.date)}</code> | {item.lesson} пара "
                    f"(<code>{esc(item.started_at)}</code>) — <b>{esc(item.subject_name)}</b>"
                )
            if len(items) > 25:
                lines.append(f"\n<i>… показаны первые 25 из {len(items)} занятий.</i>")
            return "\n".join(lines)

        return await run_api_action(
            lambda: self._schedule.get_month(user_id, ref_date),
            _format,
        )

    async def get_date_range_text(self, user_id: int, date_start: str, date_end: str) -> str:
        return await run_api_action(
            lambda: self._schedule.get_by_date_range(user_id, date_start, date_end),
            lambda data: format_data_response(f"Расписание {date_start} — {date_end}", data),
        )

    async def get_month_events_text(self, user_id: int, target_date: date | None = None) -> str:
        ref_date = target_date or date.today()
        return await run_api_action(
            lambda: self._schedule.get_month_events(user_id, ref_date),
            lambda data: format_data_response(f"События месяца ({ref_date.strftime('%m.%Y')})", data),
        )
