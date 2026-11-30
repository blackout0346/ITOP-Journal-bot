from top_academy_api.exceptions import TopAcademyAuthError, TopAcademyError

from Services.profile_service import ProfileService
from Services.session_service import SessionService


class AuthController:
    def __init__(self, sessions: SessionService, profiles: ProfileService) -> None:
        self._sessions = sessions
        self._profiles = profiles

    async def login(self, user_id: int, username: str, password: str) -> tuple[bool, str]:
        if not username or not password:
            return False, "Логин и пароль не могут быть пустыми. Попробуйте /login"

        try:
            await self._sessions.login(user_id, username, password)
            info = await self._profiles.get_user_info(user_id)
        except TopAcademyAuthError:
            return False, "Неверный логин или пароль. Попробуйте снова: /login"
        except TopAcademyError as exc:
            return False, f"Ошибка подключения к Журналу: {exc}"

        return True, (
            f"Вход выполнен!\n"
            f"Студент: {info.full_name}\n"
            f"Группа: {info.group_name}"
        )

    async def logout(self, user_id: int) -> str:
        if not self._sessions.is_authorized(user_id):
            return "Вы не авторизованы."
        await self._sessions.logout(user_id)
        return "Вы вышли из аккаунта. Чтобы войти снова, используйте /login."

    def is_authorized(self, user_id: int) -> bool:
        return self._sessions.is_authorized(user_id)
