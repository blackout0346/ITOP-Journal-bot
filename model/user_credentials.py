from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class UserCredentials(Base):
    """Зашифрованные учётные данные пользователя Top Academy в PostgreSQL."""

    __tablename__ = "user_credentials"

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    username_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    password_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


@dataclass(frozen=True)
class DecryptedCredentials:
    """Расшифрованные учётные данные пользователя для авто-перелогина."""

    user_id: int
    username: str
    password: str
    updated_at: datetime | None = None
