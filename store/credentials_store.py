import base64
import hashlib
import logging

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from model import DecryptedCredentials, UserCredentials

from .database import PostgresDatabase

logger = logging.getLogger(__name__)


def build_fernet(secret_key: str) -> Fernet | None:
    """Создаёт экземпляр Fernet из готового ключа или произвольной секретной фразы."""
    cleaned = secret_key.strip()
    if not cleaned:
        return None
    try:
        return Fernet(cleaned.encode("ascii"))
    except (ValueError, UnicodeEncodeError):
        digest = hashlib.sha256(cleaned.encode("utf-8")).digest()
        derived_key = base64.urlsafe_b64encode(digest)
        return Fernet(derived_key)


class CredentialsStore:
    """Хранилище зашифрованных учётных данных пользователей в PostgreSQL."""

    def __init__(self, db: PostgresDatabase, secret_key: str) -> None:
        self._db = db
        self._fernet = build_fernet(secret_key)
        if db.enabled and self._fernet is None:
            logger.warning(
                "CREDENTIALS_SECRET_KEY не задан — сохранение логина и пароля в PostgreSQL отключено."
            )

    @property
    def enabled(self) -> bool:
        return self._db.available and self._fernet is not None

    def _encrypt(self, value: str) -> str:
        assert self._fernet is not None
        return self._fernet.encrypt(value.encode("utf-8")).decode("ascii")

    def _decrypt(self, token: str) -> str:
        assert self._fernet is not None
        return self._fernet.decrypt(token.encode("ascii")).decode("utf-8")

    async def save_credentials(self, user_id: int, username: str, password: str) -> bool:
        """Сохраняет или обновляет зашифрованные логин и пароль пользователя."""
        if not self.enabled:
            return False

        username_enc = self._encrypt(username)
        password_enc = self._encrypt(password)

        try:
            async with self._db.session() as session:
                if self._db.dialect_name == "postgresql":
                    stmt = pg_insert(UserCredentials).values(
                        user_id=user_id,
                        username_encrypted=username_enc,
                        password_encrypted=password_enc,
                    )
                    stmt = stmt.on_conflict_do_update(
                        index_elements=[UserCredentials.user_id],
                        set_={
                            "username_encrypted": stmt.excluded.username_encrypted,
                            "password_encrypted": stmt.excluded.password_encrypted,
                            "updated_at": func.now(),
                        },
                    )
                    await session.execute(stmt)
                else:
                    existing = await session.get(UserCredentials, user_id)
                    if existing is None:
                        session.add(
                            UserCredentials(
                                user_id=user_id,
                                username_encrypted=username_enc,
                                password_encrypted=password_enc,
                            )
                        )
                    else:
                        existing.username_encrypted = username_enc
                        existing.password_encrypted = password_enc
            return True
        except Exception as exc:
            logger.warning("Не удалось сохранить учётные данные пользователя %s: %s", user_id, exc)
            return False

    async def get_credentials(self, user_id: int) -> DecryptedCredentials | None:
        """Возвращает расшифрованные учётные данные пользователя или None."""
        if not self.enabled:
            return None

        try:
            async with self._db.session() as session:
                row = await session.get(UserCredentials, user_id)
                if row is None:
                    return None
                username = self._decrypt(row.username_encrypted)
                password = self._decrypt(row.password_encrypted)
                return DecryptedCredentials(
                    user_id=row.user_id,
                    username=username,
                    password=password,
                    updated_at=row.updated_at,
                )
        except InvalidToken:
            logger.warning(
                "Не удалось расшифровать учётные данные пользователя %s (проверьте CREDENTIALS_SECRET_KEY).",
                user_id,
            )
            return None
        except Exception as exc:
            logger.warning("Ошибка чтения учётных данных пользователя %s: %s", user_id, exc)
            return None

    async def delete_credentials(self, user_id: int) -> bool:
        """Удаляет учётные данные пользователя из PostgreSQL."""
        if not self.enabled:
            return False

        try:
            async with self._db.session() as session:
                result = await session.execute(
                    delete(UserCredentials).where(UserCredentials.user_id == user_id)
                )
                return (result.rowcount or 0) > 0
        except Exception as exc:
            logger.warning("Ошибка удаления учётных данных пользователя %s: %s", user_id, exc)
            return False

    async def list_user_ids(self) -> list[int]:
        """Возвращает список user_id всех сохранённых пользователей."""
        if not self.enabled:
            return []

        try:
            async with self._db.session() as session:
                result = await session.execute(
                    select(UserCredentials.user_id).order_by(UserCredentials.user_id)
                )
                return [int(uid) for uid in result.scalars().all()]
        except Exception as exc:
            logger.warning("Ошибка получения списка пользователей из PostgreSQL: %s", exc)
            return []
