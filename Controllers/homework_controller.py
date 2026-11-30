from Services.homework_service import HomeworkService

from .helpers import esc, format_data_response, run_api_action

_MAX_MESSAGE_LEN = 3900


def _short_text(text: str | None, max_len: int = 120) -> str:
    clean = " ".join((text or "").split())
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rstrip() + "…"


class HomeworkController:
    def __init__(self, homeworks: HomeworkService) -> None:
        self._homeworks = homeworks

    async def get_homework_summary(self, user_id: int, limit: int = 10) -> str:
        def _format(hw_list) -> str:
            if len(hw_list) == 0:
                return "📚 <b>Домашние задания</b>\n\n🎉 Активных домашних заданий нет!"

            lines = [
                f"📚 <b>Домашние задания</b> (показано {min(len(hw_list), limit)} из {len(hw_list)})\n"
                "━━━━━━━━━━━━━━━━━━"
            ]

            shown = 0
            for idx, hw in enumerate(hw_list[:limit], start=1):
                entry_parts = [
                    f"\n<b>{idx}. {esc(hw.name_spec)}</b> (ID: <code>{hw.id}</code>)",
                    f"📝 {esc(hw.theme)}",
                    f"⏰ Сдать до: <code>{esc(hw.completion_time)}</code>",
                    f"👨‍🏫 {esc(hw.fio_teach)}",
                ]
                if hw.comment:
                    entry_parts.append(f"💬 <i>{esc(_short_text(hw.comment))}</i>")
                if hw.homework_stud and hw.homework_stud.mark is not None:
                    entry_parts.append(f"⭐ Оценка: <b>{hw.homework_stud.mark}</b>")

                block = "\n".join(entry_parts)
                candidate = "\n".join(lines + [block])
                if len(candidate) > _MAX_MESSAGE_LEN:
                    break

                lines.append(block)
                shown += 1

            remaining = len(hw_list) - shown
            if remaining > 0:
                lines.append(f"\n<i>… и ещё {remaining} заданий.</i>")

            return "\n".join(lines)

        return await run_api_action(
            lambda: self._homeworks.list_homeworks(user_id, status=0),
            _format,
        )

    async def get_counters_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._homeworks.get_counters(user_id),
            lambda data: format_data_response("Счётчики домашних заданий", data),
        )

    async def get_group_history_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._homeworks.get_group_history(user_id),
            lambda data: format_data_response("История групп ДЗ", data),
        )

    async def get_evaluation_tags_text(self, user_id: int) -> str:
        return await run_api_action(
            lambda: self._homeworks.get_evaluation_tags(user_id),
            lambda data: format_data_response("Теги оценки ДЗ", data),
        )

    async def get_homework_info_text(self, user_id: int, homework_id: int) -> str:
        def _format(hw) -> str:
            lines = [
                f"📝 <b>Домашнее задание #{hw.id}</b>",
                "━━━━━━━━━━━━━━━━━━",
                f"📘 <b>Предмет:</b> {esc(hw.name_spec)}",
                f"📌 <b>Тема:</b> {esc(hw.theme)}",
                f"👨‍🏫 <b>Преподаватель:</b> {esc(hw.fio_teach)}",
                f"⏰ <b>Сдать до:</b> <code>{esc(hw.completion_time)}</code>",
            ]
            if hw.comment:
                lines.append(f"💬 <b>Комментарий:</b> {esc(_short_text(hw.comment, 300))}")
            if hw.file_path:
                lines.append(f"📎 <b>Файл задания:</b> {esc(hw.file_path)}")
            if hw.homework_stud:
                if hw.homework_stud.mark is not None:
                    lines.append(f"⭐ <b>Оценка:</b> {hw.homework_stud.mark}")
                if hw.homework_stud.stud_answer:
                    lines.append(f"✍️ <b>Ваш ответ:</b> {esc(_short_text(hw.homework_stud.stud_answer, 200))}")
            return "\n".join(lines)

        return await run_api_action(
            lambda: self._homeworks.get_info(user_id, homework_id),
            _format,
        )

    async def has_material_text(self, user_id: int, homework_id: int) -> str:
        return await run_api_action(
            lambda: self._homeworks.has_material(user_id, homework_id),
            lambda exists: (
                f"📎 Материалы для ДЗ <code>#{homework_id}</code>: "
                f"<b>{'есть' if exists else 'отсутствуют'}</b>"
            ),
        )

    async def submit_homework_text(
        self,
        user_id: int,
        homework_id: int,
        answer_text: str,
    ) -> str:
        return await run_api_action(
            lambda: self._homeworks.create_homework(
                user_id,
                homework_id=homework_id,
                answer_text=answer_text,
            ),
            lambda resp: (
                f"✅ ДЗ <code>#{homework_id}</code> отправлено!\n"
                f"ID ответа: <code>{resp.id}</code> | Дата: <code>{esc(resp.creation_time)}</code>"
            ),
        )

    async def rate_homework_text(
        self,
        user_id: int,
        id_dom_zad: int,
        mark: int,
        comment: str = "",
    ) -> str:
        return await run_api_action(
            lambda: self._homeworks.rate_homework(
                user_id,
                id_dom_zad=id_dom_zad,
                mark=mark,
                comment=comment,
            ),
            lambda resp: (
                f"⭐ Оценка ДЗ <code>#{id_dom_zad}</code> сохранена: "
                f"<b>{resp.mark}</b>"
            ),
        )

    async def delete_homework_text(self, user_id: int, homework_id: int) -> str:
        return await run_api_action(
            lambda: self._homeworks.delete_homework(user_id, homework_id),
            lambda data: format_data_response(f"Удаление ответа ДЗ #{homework_id}", data),
        )
