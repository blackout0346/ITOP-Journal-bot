import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from model import Base

logger = logging.getLogger(__name__)


def normalize_postgres_dsn(dsn: str) -> str:
    """Приводит PostgreSQL DSN к формату драйвера asyncpg."""
    cleaned = dsn.strip()
    if cleaned.startswith("postgres://"):
        return "postgresql+asyncpg://" + cleaned[len("postgres://") :]
    if cleaned.startswith("postgresql://"):
        return "postgresql+asyncpg://" + cleaned[len("postgresql://") :]
    return cleaned


class PostgresDatabase:
    """Управление пулом подключений и схемой PostgreSQL."""

    def __init__(
        self,
        dsn: str = "",
        *,
        enabled: bool = True,
        echo: bool = False,
        pool_size: int = 5,
        max_overflow: int = 10,
        engine: AsyncEngine | None = None,
    ) -> None:
        self.dsn = normalize_postgres_dsn(dsn) if dsn else ""
        self.enabled = bool(enabled and (self.dsn or engine is not None))
        self._engine: AsyncEngine | None = engine
        self._session_factory: async_sessionmaker[AsyncSession] | None = None
        self._available = engine is not None and self.enabled

        if self.enabled and self._engine is None:
            self._engine = create_async_engine(
                self.dsn,
                echo=echo,
                pool_size=pool_size,
                max_overflow=max_overflow,
                pool_pre_ping=False,
                pool_recycle=1800,
            )

        if self._engine is not None:
            self._session_factory = async_sessionmaker(
                self._engine,
                expire_on_commit=False,
            )

    @property
    def available(self) -> bool:
        return self.enabled and self._available and self._session_factory is not None

    @property
    def dialect_name(self) -> str:
        if self._engine is None:
            return ""
        return self._engine.dialect.name

    async def connect(self) -> bool:
        """Проверяет подключение к PostgreSQL и создаёт недостающие таблицы."""
        if not self.enabled or self._engine is None:
            self._available = False
            return False

        try:
            async with self._engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
                await conn.run_sync(Base.metadata.create_all)
        except Exception as exc:
            self._available = False
            logger.warning("PostgreSQL недоступен: %s", exc)
            return False

        self._available = True
        return True

    async def ping(self) -> bool:
        """Проверяет доступность PostgreSQL."""
        if not self.enabled or self._engine is None:
            return False
        try:
            async with self._engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        """Предоставляет асинхронную сессию БД с автоматическим commit/rollback."""
        if not self.available or self._session_factory is None:
            raise RuntimeError("PostgreSQL database is not available")

        async with self._session_factory() as db_session:
            try:
                yield db_session
                await db_session.commit()
            except Exception:
                await db_session.rollback()
                raise

    async def close(self) -> None:
        """Закрывает пул подключений PostgreSQL."""
        self._available = False
        if self._engine is not None:
            await self._engine.dispose()
