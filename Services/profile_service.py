from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from pydantic import BaseModel
from top_academy_api.models.user import UserInfo

from .cache_service import RedisCacheService
from .session_service import SessionService

T = TypeVar("T")


class ProfileService:
    """Сервис пользователя, профиля и дополнительных настроек (user, profile, settings_extra)."""

    def __init__(
        self,
        sessions: SessionService,
        cache: RedisCacheService | None = None,
    ) -> None:
        self._sessions = sessions
        self._cache = cache

    async def _cached(
        self,
        user_id: int,
        kind: str,
        loader: Callable[[], Awaitable[T]],
        *,
        params: dict[str, Any] | None = None,
        model_cls: type[BaseModel] | None = None,
        use_cache: bool = True,
    ) -> T:
        if self._cache is None:
            return await loader()
        params_hash = self._cache.hash_params(params) if params else ""
        key = self._cache.build_key("profile", user_id, kind, params_hash or None)
        return await self._cache.get_or_set(
            key,
            loader,
            ttl=self._cache.ttl_profile,
            model_cls=model_cls,
            use_cache=use_cache,
        )

    async def _invalidate_profile(self, user_id: int, *, all_user_cache: bool = False) -> None:
        if self._cache is None:
            return
        if all_user_cache:
            await self._cache.invalidate_user(user_id)
        else:
            await self._cache.invalidate_namespace(user_id, "profile")
            await self._cache.invalidate_namespace(user_id, "get")

    # --- client.user ---

    async def get_user_info(self, user_id: int, *, use_cache: bool = True) -> UserInfo:
        return await self._cached(
            user_id,
            "user_info",
            lambda: self._sessions.get_client(user_id).user.get_info(),
            model_cls=UserInfo,
            use_cache=use_cache,
        )

    # --- client.profile ---

    async def get_student_achievements(self, user_id: int, *, use_cache: bool = True) -> Any:
        return await self._cached(
            user_id,
            "achievements",
            lambda: self._sessions.get_client(user_id).profile.get_student_achievements(),
            use_cache=use_cache,
        )

    async def get_settings(self, user_id: int, *, use_cache: bool = True) -> Any:
        return await self._cached(
            user_id,
            "settings",
            lambda: self._sessions.get_client(user_id).profile.get_settings(),
            use_cache=use_cache,
        )

    async def update_settings(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        result = await client.profile.update_settings(payload)
        await self._invalidate_profile(user_id)
        return result

    async def change_password(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        result = await client.profile.change_password(payload)
        await self._invalidate_profile(user_id)
        return result

    async def change_personal_data(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        result = await client.profile.change_personal_data(payload)
        await self._invalidate_profile(user_id)
        return result

    # --- client.settings_extra ---

    async def get_history_specs(self, user_id: int, *, use_cache: bool = True) -> Any:
        return await self._cached(
            user_id,
            "history_specs",
            lambda: self._sessions.get_client(user_id).settings_extra.get_history_specs(),
            use_cache=use_cache,
        )

    async def get_group_specs(self, user_id: int, *, use_cache: bool = True) -> Any:
        return await self._cached(
            user_id,
            "group_specs",
            lambda: self._sessions.get_client(user_id).settings_extra.get_group_specs(),
            use_cache=use_cache,
        )

    async def get_public_forms(self, user_id: int, *, use_cache: bool = True) -> Any:
        return await self._cached(
            user_id,
            "public_forms",
            lambda: self._sessions.get_client(user_id).settings_extra.get_public_forms(),
            use_cache=use_cache,
        )

    async def get_public_specs(self, user_id: int, *, use_cache: bool = True) -> Any:
        return await self._cached(
            user_id,
            "public_specs",
            lambda: self._sessions.get_client(user_id).settings_extra.get_public_specs(),
            use_cache=use_cache,
        )

    async def change_current_group(self, user_id: int, payload: dict[str, Any]) -> Any:
        client = self._sessions.get_client(user_id)
        result = await client.settings_extra.change_current_group(payload)
        await self._invalidate_profile(user_id, all_user_cache=True)
        return result

    async def get_admin_groups(self, user_id: int, *, use_cache: bool = True, **params: Any) -> Any:
        return await self._cached(
            user_id,
            "admin_groups",
            lambda: self._sessions.get_client(user_id).settings_extra.get_admin_groups(**params),
            params=params,
            use_cache=use_cache,
        )

    async def get_admin_group_students(
        self,
        user_id: int,
        *,
        use_cache: bool = True,
        **params: Any,
    ) -> Any:
        return await self._cached(
            user_id,
            "admin_group_students",
            lambda: self._sessions.get_client(user_id).settings_extra.get_admin_group_students(**params),
            params=params,
            use_cache=use_cache,
        )
