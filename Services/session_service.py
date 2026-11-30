from typing import Any, Awaitable, Callable, TypeVar

from top_academy_api import TopAcademyClient
from top_academy_api.models.auth import AuthLogin

T = TypeVar("T")


class NotAuthorizedError(Exception):
    """Выбрасывается, когда студент ещё не выполнил вход в боте."""


class SessionService:
    """Управляет индивидуальными сессиями TopAcademyClient и методами авторизации."""

    def __init__(self) -> None:
        self._clients: dict[int, TopAcademyClient] = {}

    async def login(self, user_id: int, username: str, password: str) -> TopAcademyClient:
        await self.logout(user_id)

        client = TopAcademyClient()
        await client.start()
        try:
            await client.auth.login(username, password)
        except Exception:
            await client.close()
            raise

        self._clients[user_id] = client
        return client

    async def refresh(self, user_id: int, refresh_token: str) -> AuthLogin:
        client = self.get_client(user_id)
        return await client.auth.refresh(refresh_token)

    def is_authorized(self, user_id: int) -> bool:
        return user_id in self._clients

    def list_user_ids(self) -> list[int]:
        return list(self._clients.keys())

    def get_client(self, user_id: int) -> TopAcademyClient:
        client = self._clients.get(user_id)
        if client is None:
            raise NotAuthorizedError("Сначала войдите в аккаунт командой /login")
        return client

    async def run_with_client(
        self,
        user_id: int,
        action: Callable[[TopAcademyClient], Awaitable[T]],
    ) -> T:
        """Выполняет запрос от имени авторизованного пользователя или временного анонимного клиента."""
        client = self._clients.get(user_id)
        if client is not None:
            return await action(client)
        async with TopAcademyClient() as anon_client:
            return await action(anon_client)

    async def logout(self, user_id: int) -> None:
        client = self._clients.pop(user_id, None)
        if client is not None:
            try:
                await client.auth.logout()
            except Exception:
                pass
            finally:
                await client.close()

    async def close_all(self) -> None:
        for client in list(self._clients.values()):
            await client.close()
        self._clients.clear()

    # --- Низкоуровневые методы AuthEndpoints (client.authmanager) ---

    async def authmanager_login(
        self,
        user_id: int,
        app_key: str,
        username: str,
        password: str,
    ) -> AuthLogin:
        await self.logout(user_id)
        client = TopAcademyClient()
        await client.start()
        try:
            model = await client.authmanager.login(app_key, username, password)
        except Exception:
            await client.close()
            raise
        self._clients[user_id] = client
        return model

    async def authmanager_refresh(self, user_id: int, refresh_token: str) -> AuthLogin:
        client = self.get_client(user_id)
        return await client.authmanager.refresh(refresh_token)

    async def authmanager_logout(self, user_id: int) -> None:
        await self.logout(user_id)

    async def get_file_token(self, user_id: int, payload: dict[str, Any] | None = None) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.file_token(payload)

    async def handoff(self, user_id: int, payload: dict[str, Any] | None = None) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.handoff(payload)

    async def reset_password(self, user_id: int, payload: dict[str, Any]) -> Any:
        return await self.run_with_client(
            user_id, lambda c: c.authmanager.reset_password(payload)
        )

    async def login_admin(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.login_admin(payload)

    async def login_as_child(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.login_as_child(payload)

    async def login_as_student(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.login_as_student(payload)

    async def login_market_admin(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.login_market_admin(payload)

    async def logout_as_student(self, user_id: int, payload: dict[str, Any] | None = None) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.logout_as_student(payload)
