from typing import Any, Awaitable, Callable, TypeVar

from top_academy_api import TopAcademyClient
from top_academy_api.models.auth import AuthLogin

from .cache_service import RedisCacheService

T = TypeVar("T")


class NotAuthorizedError(Exception):
    """Выбрасывается, когда студент ещё не выполнил вход в боте."""


class SessionService:
    """Управляет индивидуальными сессиями TopAcademyClient и методами авторизации."""

    def __init__(self, cache: RedisCacheService | None = None) -> None:
        self._clients: dict[int, TopAcademyClient] = {}
        self._cache = cache

    async def _invalidate_on_mutation(self, user_id: int, endpoint: str) -> None:
        if self._cache is None:
            return
        path = endpoint.split("?", 1)[0].strip()
        if path == "/settings/change-current-group":
            await self._cache.invalidate_user(user_id)
            return
        if path.startswith("/profile/") or path.startswith("/settings/"):
            await self._cache.invalidate_namespace(user_id, "profile")
        await self._cache.invalidate_namespace(user_id, "get")

    def _wrap_client(
        self,
        client: TopAcademyClient,
        *,
        user_scope: int | str,
        invalidate_user_id: int | None,
    ) -> TopAcademyClient:
        if self._cache is None or getattr(client, "_ittop_cache_wrapped", False):
            return client

        cache = self._cache
        original_request = client._request

        async def _cached_request(
            method: str,
            endpoint: str,
            *,
            params: Any = None,
            json_: Any = None,
            data: Any = None,
            files: Any = None,
            headers: Any = None,
            raise_for_status: bool = True,
            skip_auth_refresh: bool = False,
        ) -> Any:
            method_upper = method.upper()
            cacheable_get = (
                method_upper == "GET"
                and cache.enabled
                and not cache.is_get_bypassed()
                and raise_for_status
                and not headers
                and not skip_auth_refresh
            )
            ttl = cache.ttl_for_endpoint(endpoint) if cacheable_get else 0
            cache_key = (
                cache.build_get_key(user_scope, endpoint, params)
                if cacheable_get and ttl > 0
                else ""
            )

            if cache_key:
                cached = await cache.get_json(cache_key)
                if cached is not cache.CACHE_MISS:
                    return cached

            result = await original_request(
                method,
                endpoint,
                params=params,
                json_=json_,
                data=data,
                files=files,
                headers=headers,
                raise_for_status=raise_for_status,
                skip_auth_refresh=skip_auth_refresh,
            )

            if cache_key:
                await cache.set_json(cache_key, result, ttl=ttl)
            elif (
                method_upper not in ("GET", "HEAD", "OPTIONS")
                and invalidate_user_id is not None
                and not endpoint.split("?", 1)[0].rstrip("/").endswith("/auth/refresh")
            ):
                await self._invalidate_on_mutation(invalidate_user_id, endpoint)

            return result

        client._request = _cached_request  # type: ignore[method-assign]
        setattr(client, "_ittop_cache_wrapped", True)
        return client

    async def invalidate_user_cache(self, user_id: int) -> None:
        if self._cache is not None:
            await self._cache.invalidate_user(user_id)

    async def login(self, user_id: int, username: str, password: str) -> TopAcademyClient:
        await self.logout(user_id)

        client = TopAcademyClient()
        await client.start()
        try:
            await client.auth.login(username, password)
        except Exception:
            await client.close()
            raise

        self._wrap_client(client, user_scope=user_id, invalidate_user_id=user_id)
        self._clients[user_id] = client
        await self.invalidate_user_cache(user_id)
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
            self._wrap_client(anon_client, user_scope="anon", invalidate_user_id=None)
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
        await self.invalidate_user_cache(user_id)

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
        self._wrap_client(client, user_scope=user_id, invalidate_user_id=user_id)
        self._clients[user_id] = client
        await self.invalidate_user_cache(user_id)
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
        res = await client.authmanager.login_as_child(payload)
        await self.invalidate_user_cache(user_id)
        return res

    async def login_as_student(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self.get_client(user_id)
        res = await client.authmanager.login_as_student(payload)
        await self.invalidate_user_cache(user_id)
        return res

    async def login_market_admin(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self.get_client(user_id)
        return await client.authmanager.login_market_admin(payload)

    async def logout_as_student(self, user_id: int, payload: dict[str, Any] | None = None) -> Any:
        client = self.get_client(user_id)
        res = await client.authmanager.logout_as_student(payload)
        await self.invalidate_user_cache(user_id)
        return res
