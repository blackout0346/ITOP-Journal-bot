import logging

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from model import NotificationSubscription

from .database import PostgresDatabase

logger = logging.getLogger(__name__)


class SubscriptionStore:
    """Хранилище подписок на уведомления о расписании в PostgreSQL."""

    def __init__(self, db: PostgresDatabase) -> None:
        self._db = db

    @property
    def enabled(self) -> bool:
        return self._db.available

    async def save_subscription(self, user_id: int, chat_id: int) -> bool:
        """Сохраняет или обновляет подписку пользователя на уведомления."""
        if not self.enabled:
            return False

        try:
            async with self._db.session() as session:
                if self._db.dialect_name == "postgresql":
                    stmt = pg_insert(NotificationSubscription).values(
                        user_id=user_id,
                        chat_id=chat_id,
                    )
                    stmt = stmt.on_conflict_do_update(
                        index_elements=[NotificationSubscription.user_id],
                        set_={
                            "chat_id": stmt.excluded.chat_id,
                            "updated_at": func.now(),
                        },
                    )
                    await session.execute(stmt)
                else:
                    existing = await session.get(NotificationSubscription, user_id)
                    if existing is None:
                        session.add(
                            NotificationSubscription(
                                user_id=user_id,
                                chat_id=chat_id,
                            )
                        )
                    else:
                        existing.chat_id = chat_id
            return True
        except Exception as exc:
            logger.warning("Не удалось сохранить подписку пользователя %s: %s", user_id, exc)
            return False

    async def delete_subscription(self, user_id: int) -> bool:
        """Удаляет подписку пользователя на уведомления из PostgreSQL."""
        if not self.enabled:
            return False

        try:
            async with self._db.session() as session:
                result = await session.execute(
                    delete(NotificationSubscription).where(
                        NotificationSubscription.user_id == user_id
                    )
                )
                return (result.rowcount or 0) > 0
        except Exception as exc:
            logger.warning("Ошибка удаления подписки пользователя %s: %s", user_id, exc)
            return False

    async def list_subscriptions(self) -> dict[int, int]:
        """Возвращает отображение {user_id: chat_id} всех активных подписок."""
        if not self.enabled:
            return {}

        try:
            async with self._db.session() as session:
                result = await session.execute(
                    select(
                        NotificationSubscription.user_id,
                        NotificationSubscription.chat_id,
                    ).order_by(NotificationSubscription.user_id)
                )
                return {int(uid): int(cid) for uid, cid in result.all()}
        except Exception as exc:
            logger.warning("Ошибка получения списка подписок из PostgreSQL: %s", exc)
            return {}
