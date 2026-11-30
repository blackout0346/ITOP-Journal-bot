from Services.homework_service import HomeworkService

from .helpers import run_api_action


class HomeworkController:
    def __init__(self, homeworks: HomeworkService) -> None:
        self._homeworks = homeworks

    async def get_homework_summary(self, user_id: int, limit: int = 10) -> str:
        def _format(hw_list) -> str:
            if len(hw_list) == 0:
                return "Домашних заданий не найдено."

            lines = ["Текущие домашние задания:"]
            for idx, hw in enumerate(hw_list[:limit], start=1):
                lines.append(
                    f"{idx}. {hw.name_spec}: {hw.theme}\n"
                    f"   Сдать до: {hw.completion_time} | Преп.: {hw.fio_teach}"
                )
            if len(hw_list) > limit:
                lines.append(f"... и ещё {len(hw_list) - limit}")
            return "\n".join(lines)

        return await run_api_action(
            lambda: self._homeworks.list_homeworks(user_id, status=0),
            _format,
        )
