from typing import Awaitable, Callable, TypeVar

from top_academy_api.exceptions import TopAcademyAuthError, TopAcademyError

from Services.session_service import NotAuthorizedError

T = TypeVar("T")


async def run_api_action(
    action: Callable[[], Awaitable[T]],
    formatter: Callable[[T], str],
) -> str:
    """Единая обработка ошибок авторизации и API для контроллеров."""
    try:
        result = await action()
    except NotAuthorizedError as exc:
        return str(exc)
    except TopAcademyAuthError:
        return "Сессия истекла или доступ запрещён. Выполните вход заново: /login"
    except TopAcademyError as exc:
        return f"Ошибка API Журнала: {exc}"
    return formatter(result)
