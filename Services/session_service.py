from top_academy_api import TopAcademyClient


class NotAuthorizedError(Exception):
    """Выбрасывается, когда студент ещё не выполнил вход в боте."""


class SessionService:
    """Управляет индивидуальными сессиями TopAcademyClient для каждого Telegram-пользователя."""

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

    def is_authorized(self, user_id: int) -> bool:
        return user_id in self._clients

    def get_client(self, user_id: int) -> TopAcademyClient:
        client = self._clients.get(user_id)
        if client is None:
            raise NotAuthorizedError("Сначала войдите в аккаунт командой /login")
        return client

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
