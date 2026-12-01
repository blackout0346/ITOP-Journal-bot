from __future__ import annotations

import contextvars
import hashlib
import json
import logging
import time
from collections.abc import Awaitable, Callable, Iterator, Mapping
from contextlib import contextmanager
from datetime import date, datetime
from typing import Any, TypeVar

from pydantic import BaseModel
from redis.asyncio import Redis
from redis.exceptions import RedisError

T = TypeVar("T")

_CACHE_MISS = object()
_BYPASS_GET_CACHE: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "ittop_bypass_get_cache",
    default=False,
)

logger = logging.getLogger(__name__)


def _to_json_compatible(value: Any) -> Any:
    """Преобразует Pydantic-модели, даты и коллекции к JSON-совместимым типам."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", by_alias=True)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(k): _to_json_compatible(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_to_json_compatible(item) for item in value]
    return value


def _serialize_value(value: Any) -> str:
    if isinstance(value, BaseModel):
        return value.model_dump_json(by_alias=True)
    return json.dumps(_to_json_compatible(value), ensure_ascii=False, default=str)


def _hash_params(params: Mapping[str, Any] | None) -> str:
    if not params:
        return ""
    cleaned = {
        str(k): _to_json_compatible(v)
        for k, v in params.items()
        if v is not None
    }
    if not cleaned:
        return ""
    canonical = json.dumps(cleaned, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


class RedisCacheService:
    """Асинхронный сервис кэширования в Redis с безопасным fallback при недоступности."""

    CACHE_MISS = _CACHE_MISS

    def __init__(
        self,
        redis_url: str = "redis://localhost:6379/0",
        *,
        enabled: bool = True,
        ttl_schedule: int = 300,
        ttl_rating: int = 300,
        ttl_profile: int = 600,
        ttl_get: int = 180,
        ttl_session: int = 2592000,
        key_prefix: str = "ittop",
        client: Any | None = None,
    ) -> None:
        self._redis_url = redis_url.strip()
        self._enabled = bool(enabled and (self._redis_url or client is not None))
        self.ttl_schedule = max(0, int(ttl_schedule))
        self.ttl_rating = max(0, int(ttl_rating))
        self.ttl_profile = max(0, int(ttl_profile))
        self.ttl_get = max(0, int(ttl_get))
        self.ttl_session = max(0, int(ttl_session))
        self._key_prefix = key_prefix.strip(":") or "ittop"
        self._client: Any | None = client
        self._owns_client = client is None
        self._last_error_log_ts = 0.0

    @property
    def enabled(self) -> bool:
        return self._enabled

    def _get_client(self) -> Any | None:
        if not self._enabled:
            return None
        if self._client is None:
            self._client = Redis.from_url(
                self._redis_url,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=2.0,
                socket_timeout=2.0,
            )
            self._owns_client = True
        return self._client

    def _log_redis_error(self, operation: str, exc: Exception) -> None:
        now = time.monotonic()
        if now - self._last_error_log_ts >= 60.0:
            self._last_error_log_ts = now
            logger.warning("Redis cache %s failed (falling back to live API): %s", operation, exc)

    async def ping(self) -> bool:
        client = self._get_client()
        if client is None:
            return False
        try:
            return bool(await client.ping())
        except (RedisError, OSError) as exc:
            self._log_redis_error("ping", exc)
            return False

    async def close(self) -> None:
        client = self._client
        self._client = None
        if client is not None and self._owns_client:
            try:
                aclose = getattr(client, "aclose", None)
                if callable(aclose):
                    await aclose()
                else:
                    await client.close()
            except Exception:
                pass

    @contextmanager
    def bypass_get_cache(self) -> Iterator[None]:
        """Временно отключает внутренний кэш HTTP GET на время доменного запроса."""
        token = _BYPASS_GET_CACHE.set(True)
        try:
            yield
        finally:
            _BYPASS_GET_CACHE.reset(token)

    def is_get_bypassed(self) -> bool:
        return _BYPASS_GET_CACHE.get()

    def build_key(self, namespace: str, user_scope: int | str, *parts: Any) -> str:
        clean_parts = [self._key_prefix, namespace, str(user_scope)]
        for part in parts:
            if part is None:
                continue
            text = str(part).strip().replace(":", "_")
            if text:
                clean_parts.append(text)
        return ":".join(clean_parts)

    def build_get_key(
        self,
        user_scope: int | str,
        endpoint: str,
        params: Mapping[str, Any] | None = None,
    ) -> str:
        clean_endpoint = endpoint.strip().lstrip("/").replace(":", "_") or "root"
        params_hash = _hash_params(params)
        if params_hash:
            return self.build_key("get", user_scope, clean_endpoint, params_hash)
        return self.build_key("get", user_scope, clean_endpoint)

    @staticmethod
    def hash_params(params: Mapping[str, Any] | None) -> str:
        return _hash_params(params)

    def ttl_for_endpoint(self, endpoint: str) -> int:
        path = endpoint.split("?", 1)[0].strip()
        if path.startswith("/schedule/"):
            return self.ttl_schedule
        if path.startswith("/dashboard/progress/leader-"):
            return self.ttl_rating
        if path == "/settings/user-info" or path.startswith("/profile/") or path.startswith("/settings/"):
            return self.ttl_profile
        return self.ttl_get

    async def get_raw(self, key: str) -> str | None:
        client = self._get_client()
        if client is None:
            return None
        try:
            value = await client.get(key)
        except (RedisError, OSError) as exc:
            self._log_redis_error(f"GET {key}", exc)
            return None
        if value is None:
            return None
        return value.decode("utf-8") if isinstance(value, bytes) else str(value)

    async def set_raw(self, key: str, value: str, *, ttl: int) -> bool:
        if ttl <= 0:
            return False
        client = self._get_client()
        if client is None:
            return False
        try:
            await client.set(key, value, ex=ttl)
            return True
        except (RedisError, OSError) as exc:
            self._log_redis_error(f"SET {key}", exc)
            return False

    async def delete(self, *keys: str) -> int:
        if not keys:
            return 0
        client = self._get_client()
        if client is None:
            return 0
        try:
            return int(await client.delete(*keys))
        except (RedisError, OSError) as exc:
            self._log_redis_error("DELETE", exc)
            return 0

    async def get_json(self, key: str) -> Any:
        raw = await self.get_raw(key)
        if raw is None:
            return _CACHE_MISS
        try:
            return json.loads(raw)
        except ValueError as exc:
            logger.warning("Corrupted JSON in Redis key %s: %s", key, exc)
            await self.delete(key)
            return _CACHE_MISS

    async def set_json(self, key: str, value: Any, *, ttl: int) -> bool:
        if ttl <= 0:
            return False
        try:
            raw = _serialize_value(value)
        except Exception as exc:
            logger.warning("Failed to serialize value for Redis key %s: %s", key, exc)
            return False
        return await self.set_raw(key, raw, ttl=ttl)

    async def get_or_set(
        self,
        key: str,
        loader: Callable[[], Awaitable[T]],
        *,
        ttl: int,
        model_cls: type[BaseModel] | None = None,
        use_cache: bool = True,
        bypass_inner_get: bool = True,
    ) -> T:
        if use_cache and self._enabled and ttl > 0:
            raw = await self.get_raw(key)
            if raw is not None:
                try:
                    if model_cls is not None:
                        return model_cls.model_validate_json(raw)  # type: ignore[return-value]
                    return json.loads(raw)
                except Exception as exc:
                    logger.warning("Invalid cached payload for key %s: %s", key, exc)
                    await self.delete(key)

        if bypass_inner_get:
            with self.bypass_get_cache():
                result = await loader()
        else:
            result = await loader()

        if self._enabled and ttl > 0:
            await self.set_json(key, result, ttl=ttl)

        return result

    async def scan_keys(self, pattern: str) -> list[str]:
        client = self._get_client()
        if client is None:
            return []
        keys: list[str] = []
        try:
            async for key in client.scan_iter(match=pattern, count=100):
                keys.append(key.decode("utf-8") if isinstance(key, bytes) else str(key))
        except (RedisError, OSError) as exc:
            self._log_redis_error(f"SCAN {pattern}", exc)
        return keys

    async def delete_by_pattern(self, pattern: str) -> int:
        client = self._get_client()
        if client is None:
            return 0
        deleted = 0
        batch: list[str] = []
        try:
            async for key in client.scan_iter(match=pattern, count=100):
                key_str = key.decode("utf-8") if isinstance(key, bytes) else str(key)
                batch.append(key_str)
                if len(batch) >= 100:
                    deleted += int(await client.delete(*batch))
                    batch.clear()
            if batch:
                deleted += int(await client.delete(*batch))
        except (RedisError, OSError) as exc:
            self._log_redis_error(f"SCAN/DEL {pattern}", exc)
        return deleted

    async def invalidate_namespace(self, user_id: int | str, namespace: str) -> int:
        return await self.delete_by_pattern(f"{self._key_prefix}:{namespace}:{user_id}:*")

    async def invalidate_user(self, user_id: int | str) -> int:
        return await self.delete_by_pattern(f"{self._key_prefix}:*:{user_id}:*")
