import asyncio
import importlib.util
import os
import time
import unittest
from dataclasses import dataclass
from types import SimpleNamespace
from unittest.mock import patch

from top_academy_api.exceptions import TopAcademyAuthError, TopAcademyError
from top_academy_api.models.auth import AuthLogin

from config import load_config
from Services.cache_service import RedisCacheService
from Services.session_service import SessionService
from tests.test_redis_cache import FakeRedisClient


@dataclass(frozen=True)
class _FakeStoredCreds:
    user_id: int
    username: str
    password: str


class FakeCredentialsStore:
    """In-memory имитация CredentialsStore для unit-тестов SessionService."""

    def __init__(self, *, enabled: bool = True) -> None:
        self._enabled = enabled
        self.records: dict[int, _FakeStoredCreds] = {}

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def save_credentials(self, user_id: int, username: str, password: str) -> bool:
        if not self._enabled:
            return False
        self.records[user_id] = _FakeStoredCreds(user_id=user_id, username=username, password=password)
        return True

    async def get_credentials(self, user_id: int) -> _FakeStoredCreds | None:
        if not self._enabled:
            return None
        return self.records.get(user_id)

    async def delete_credentials(self, user_id: int) -> bool:
        return self.records.pop(user_id, None) is not None

    async def list_user_ids(self) -> list[int]:
        return sorted(self.records.keys())


class FakeAuthEndpoints:
    def __init__(self, client: "FakeAutoReloginClient") -> None:
        self._client = client
        self.model: AuthLogin | None = None
        self.token: str | None = None

    async def login(self, username: str, password: str) -> AuthLogin:
        self._client.login_calls.append((username, password))
        if self._client.raise_network_on_login:
            raise TopAcademyError("Temporary network error")
        if (username, password) != (self._client.valid_username, self._client.valid_password):
            raise TopAcademyAuthError("Invalid credentials", status_code=401)
        now = int(time.time())
        model = AuthLogin(
            access_token=f"access-{len(self._client.login_calls)}",
            refresh_token=f"refresh-{len(self._client.login_calls)}",
            expires_in_access=now + 3600,
            expires_in_refresh=now + 86400,
        )
        self.model = model
        self.token = model.access_token
        self._client.set_authorization(model.access_token)
        self._client.expired = False
        return model

    async def logout(self) -> None:
        self._client.logged_out = True


class FakeAutoReloginClient:
    """Имитация TopAcademyClient с истечением токена и авто-перелогином."""

    def __init__(
        self,
        *,
        valid_username: str = "student",
        valid_password: str = "secret123",
    ) -> None:
        self.valid_username = valid_username
        self.valid_password = valid_password
        self.auth = FakeAuthEndpoints(self)
        self.auth_header: str | None = None
        self.started = False
        self.closed = False
        self.logged_out = False
        self.expired = False
        self.raise_network_on_login = False
        self.login_calls: list[tuple[str, str]] = []
        self.request_calls: list[tuple[str, str, bool]] = []

    async def start(self) -> "FakeAutoReloginClient":
        self.started = True
        return self

    async def close(self) -> None:
        self.closed = True

    def set_authorization(self, token: str | None) -> None:
        self.auth_header = token

    async def _request(
        self,
        method: str,
        endpoint: str,
        *,
        params=None,
        json_=None,
        data=None,
        files=None,
        headers=None,
        raise_for_status: bool = True,
        skip_auth_refresh: bool = False,
    ):
        self.request_calls.append((method, endpoint, skip_auth_refresh))
        if self.expired:
            raise TopAcademyAuthError("You Unauthorized!", status_code=401)
        return {"ok": True, "token": self.auth.token}


class PostgresCredentialsSessionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.user_id = 777
        self.fake_redis = FakeRedisClient()
        self.cache = RedisCacheService(client=self.fake_redis)
        self.store = FakeCredentialsStore(enabled=True)
        self.sessions = SessionService(cache=self.cache, credentials_store=self.store)

    async def test_auto_relogin_on_auth_error_and_retry(self) -> None:
        await self.store.save_credentials(self.user_id, "student", "secret123")
        client = FakeAutoReloginClient()
        await client.start()
        client.auth.token = "stale-token"
        client.expired = True

        self.sessions._wrap_client(
            client,  # type: ignore[arg-type]
            user_scope=self.user_id,
            invalidate_user_id=self.user_id,
        )
        self.sessions._clients[self.user_id] = client  # type: ignore[assignment]

        result = await client._request("GET", "/schedule/operations/get-by-date")
        self.assertEqual(result, {"ok": True, "token": "access-1"})
        self.assertEqual(client.login_calls, [("student", "secret123")])
        self.assertEqual(client.auth_header, "access-1")
        self.assertIn(f"ittop:session:{self.user_id}", self.fake_redis.store)

    async def test_invalid_stored_credentials_are_deleted_on_relogin_failure(self) -> None:
        await self.store.save_credentials(self.user_id, "student", "old-wrong-pass")
        client = FakeAutoReloginClient(valid_username="student", valid_password="new-password")
        await client.start()
        client.auth.token = "stale-token"
        client.expired = True

        self.sessions._wrap_client(
            client,  # type: ignore[arg-type]
            user_scope=self.user_id,
            invalidate_user_id=self.user_id,
        )
        self.sessions._clients[self.user_id] = client  # type: ignore[assignment]

        with self.assertRaises(TopAcademyAuthError):
            await client._request("GET", "/settings/user-info")

        self.assertNotIn(self.user_id, self.store.records)
        self.assertNotIn(f"ittop:session:{self.user_id}", self.fake_redis.store)

    async def test_temporary_network_error_preserves_stored_credentials(self) -> None:
        await self.store.save_credentials(self.user_id, "student", "secret123")
        client = FakeAutoReloginClient()
        await client.start()
        client.auth.token = "stale-token"
        client.expired = True
        client.raise_network_on_login = True

        self.sessions._wrap_client(
            client,  # type: ignore[arg-type]
            user_scope=self.user_id,
            invalidate_user_id=self.user_id,
        )
        self.sessions._clients[self.user_id] = client  # type: ignore[assignment]

        with self.assertRaises(TopAcademyError):
            await client._request("GET", "/settings/user-info")

        self.assertIn(self.user_id, self.store.records)

    async def test_restore_sessions_falls_back_to_postgres_when_redis_empty(self) -> None:
        await self.store.save_credentials(self.user_id, "student", "secret123")

        restored = await self.sessions.restore_sessions(
            client_factory=FakeAutoReloginClient,  # type: ignore[arg-type]
        )
        self.assertEqual(restored, 1)
        self.assertTrue(self.sessions.is_authorized(self.user_id))
        restored_client = self.sessions.get_client(self.user_id)
        self.assertEqual(restored_client.auth.token, "access-1")  # type: ignore[union-attr]
        self.assertIn(f"ittop:session:{self.user_id}", self.fake_redis.store)

    async def test_logout_removes_stored_credentials_but_drop_session_keeps_them(self) -> None:
        await self.store.save_credentials(self.user_id, "student", "secret123")
        client = FakeAutoReloginClient()
        await client.start()
        self.sessions._clients[self.user_id] = client  # type: ignore[assignment]

        await self.sessions.drop_session(self.user_id)
        self.assertIn(self.user_id, self.store.records)
        self.assertFalse(self.sessions.is_authorized(self.user_id))

        client2 = FakeAutoReloginClient()
        await client2.start()
        self.sessions._clients[self.user_id] = client2  # type: ignore[assignment]
        await self.sessions.logout(self.user_id)
        self.assertNotIn(self.user_id, self.store.records)
        self.assertTrue(client2.logged_out)

    def test_config_loads_postgres_settings(self) -> None:
        env_patch = {
            "BOT_TOKEN": "123:ABC",
            "DATABASE_URL": "postgresql://u:p@db-host:5433/journal",
            "POSTGRES_ENABLED": "true",
            "CREDENTIALS_SECRET_KEY": "my-super-secret",
        }
        with patch.dict(os.environ, env_patch, clear=False):
            cfg = load_config()
        self.assertEqual(cfg.postgres_dsn, "postgresql+asyncpg://u:p@db-host:5433/journal")
        self.assertTrue(cfg.postgres_enabled)
        self.assertEqual(cfg.credentials_secret_key, "my-super-secret")

    @unittest.skipUnless(
        importlib.util.find_spec("sqlalchemy") is not None
        and importlib.util.find_spec("greenlet") is not None
        and importlib.util.find_spec("cryptography") is not None,
        "sqlalchemy[asyncio]/greenlet/cryptography not installed in current venv",
    )
    def test_store_crypto_and_dsn_helpers(self) -> None:
        from store import build_fernet, normalize_postgres_dsn

        self.assertEqual(
            normalize_postgres_dsn("postgres://user:pass@pg:5432/db"),
            "postgresql+asyncpg://user:pass@pg:5432/db",
        )
        self.assertIsNone(build_fernet(""))
        fernet = build_fernet("arbitrary-passphrase")
        self.assertIsNotNone(fernet)
        assert fernet is not None
        token = fernet.encrypt(b"hello")
        self.assertEqual(fernet.decrypt(token), b"hello")

    async def test_redis_circuit_breaker_avoids_repeated_timeouts(self) -> None:
        failing_redis = FakeRedisClient(fail=True)
        cache = RedisCacheService(client=failing_redis)
        # First call hits Redis, fails, and trips 30s cooldown
        self.assertIsNone(await cache.get_raw("k1"))
        calls_after_first = failing_redis.get_calls
        # Subsequent calls within cooldown skip Redis immediately without hitting client
        self.assertIsNone(await cache.get_raw("k2"))
        self.assertIsNone(await cache.get_raw("k3"))
        self.assertEqual(failing_redis.get_calls, calls_after_first)

    async def test_singleflight_deduplicates_concurrent_get_requests(self) -> None:
        call_count = 0

        class SlowClient(FakeAutoReloginClient):
            async def _request(self, method: str, endpoint: str, **kwargs):
                nonlocal call_count
                call_count += 1
                await asyncio.sleep(0.05)
                return {"ok": True, "calls": call_count}

        client = SlowClient()
        await client.start()
        self.sessions._wrap_client(
            client,  # type: ignore[arg-type]
            user_scope=self.user_id,
            invalidate_user_id=self.user_id,
        )

        res1, res2 = await asyncio.gather(
            client._request("GET", "/dashboard/progress/activity"),
            client._request("GET", "/dashboard/progress/activity"),
        )
        self.assertEqual(call_count, 1)
        self.assertEqual(res1, res2)


if __name__ == "__main__":
    unittest.main()
