import asyncio
import logging

from top_academy_api.exceptions import TopAcademyAuthError, TopAcademyError

from Services.profile_service import ProfileService
from Services.schedule_monitor_service import ScheduleMonitorService
from Services.session_service import SessionService

from .helpers import esc

logger = logging.getLogger(__name__)


async def _run_baseline_check(monitor: ScheduleMonitorService, user_id: int) -> None:
    try:
        await monitor.check_user_changes(user_id)
    except Exception as exc:
        logger.warning(
            "Не удалось выполнить первичную проверку расписания после входа для пользователя %s: %s",
            user_id,
            exc,
        )


class AuthController:
    def __init__(
        self,
        sessions: SessionService,
        profiles: ProfileService,
        monitor: ScheduleMonitorService | None = None,
    ) -> None:
        self._sessions = sessions
        self._profiles = profiles
        self._monitor = monitor

    async def login(
        self,
        user_id: int,
        username: str,
        password: str,
        chat_id: int | None = None,
    ) -> tuple[bool, str]:
        if not username or not password:
            return False, "⚠️ Логин и пароль не могут быть пустыми. Попробуйте /login"

        try:
            await self._sessions.login(user_id, username, password)
            info = await self._profiles.get_user_info(user_id)
        except TopAcademyAuthError:
            return False, "❌ Неверный логин или пароль. Попробуйте снова: /login"
        except TopAcademyError as exc:
            return False, f"⚠️ Ошибка подключения к Журналу: <code>{esc(exc)}</code>"

        notify_note = ""
        if self._monitor is not None and chat_id is not None:
            await self._monitor.enable_async(user_id, chat_id)
            asyncio.create_task(_run_baseline_check(self._monitor, user_id))
            notify_note = "\n🔔 Уведомления об изменении расписания включены (/notify)."

        return True, (
            "✅ <b>Вход выполнен!</b>\n\n"
            f"👤 <b>Студент:</b> {esc(info.full_name)}\n"
            f"🎓 <b>Группа:</b> {esc(info.group_name)}"
            f"{notify_note}\n\n"
            "Выберите нужный раздел в меню ниже 👇"
        )

    async def logout(self, user_id: int) -> str:
        if not self._sessions.is_authorized(user_id):
            return "ℹ️ Вы не авторизованы."
        if self._monitor is not None:
            await self._monitor.clear_user_async(user_id)
        await self._sessions.logout(user_id)
        return "👋 Вы вышли из аккаунта.\nЧтобы войти снова, используйте /login."

    def is_authorized(self, user_id: int) -> bool:
        return self._sessions.is_authorized(user_id)
