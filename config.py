import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv(dotenv_path: Path) -> None:
    if not dotenv_path.is_file():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


def _parse_bool(value: str, default: bool) -> bool:
    cleaned = value.strip().lower()
    if not cleaned:
        return default
    if cleaned in {"1", "true", "yes", "on"}:
        return True
    if cleaned in {"0", "false", "no", "off"}:
        return False
    return default


def _parse_non_negative_int(value: str, default: int) -> int:
    try:
        return max(0, int(value.strip()))
    except ValueError:
        return default


@dataclass(frozen=True)
class Config:
    bot_token: str
    schedule_check_interval: int = 300
    webapp_host: str = "0.0.0.0"
    webapp_port: int = 8080
    webapp_url: str = ""
    channel_url: str = ""
    webapp_dev_user_id: int | None = None
    redis_url: str = "redis://localhost:6379/0"
    redis_enabled: bool = True
    cache_ttl_schedule: int = 300
    cache_ttl_rating: int = 300
    cache_ttl_profile: int = 600
    cache_ttl_get: int = 180
    cache_ttl_session: int = 2592000
    postgres_dsn: str = "postgresql+asyncpg://tgbot:tgbot_password@localhost:5432/tgbot_ittop"
    postgres_enabled: bool = True
    credentials_secret_key: str = ""


def _build_postgres_dsn() -> str:
    explicit = os.getenv("DATABASE_URL", "").strip() or os.getenv("POSTGRES_DSN", "").strip()
    if explicit:
        if explicit.startswith("postgres://"):
            return "postgresql+asyncpg://" + explicit[len("postgres://") :]
        if explicit.startswith("postgresql://"):
            return "postgresql+asyncpg://" + explicit[len("postgresql://") :]
        return explicit

    user = os.getenv("POSTGRES_USER", "tgbot").strip() or "tgbot"
    password = os.getenv("POSTGRES_PASSWORD", "tgbot_password").strip() or "tgbot_password"
    host = os.getenv("POSTGRES_HOST", "localhost").strip() or "localhost"
    port = os.getenv("POSTGRES_PORT", "5432").strip() or "5432"
    db_name = os.getenv("POSTGRES_DB", "tgbot_ittop").strip() or "tgbot_ittop"
    return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}"


def load_config() -> Config:
    _load_dotenv(Path(__file__).resolve().parent / ".env")
    token = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")

    raw_interval = os.getenv("SCHEDULE_CHECK_INTERVAL", "300").strip()
    try:
        interval = max(30, int(raw_interval))
    except ValueError:
        interval = 300

    webapp_host = os.getenv("WEBAPP_HOST", "0.0.0.0").strip() or "0.0.0.0"
    raw_port = os.getenv("WEBAPP_PORT", "8080").strip()
    try:
        webapp_port = int(raw_port)
    except ValueError:
        webapp_port = 8080

    webapp_url = os.getenv("WEBAPP_URL", "").strip().rstrip("/")
    channel_url = os.getenv("CHANNEL_URL", "").strip().strip('"').strip("'")

    raw_dev_id = os.getenv("WEBAPP_DEV_USER_ID", "").strip()
    dev_user_id: int | None = None
    if raw_dev_id.isdigit():
        dev_user_id = int(raw_dev_id)

    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0").strip()
    redis_enabled = _parse_bool(os.getenv("REDIS_ENABLED", ""), True) and bool(redis_url)

    postgres_dsn = _build_postgres_dsn()
    postgres_enabled = _parse_bool(os.getenv("POSTGRES_ENABLED", ""), True) and bool(postgres_dsn)
    credentials_secret_key = (
        os.getenv("CREDENTIALS_SECRET_KEY", "").strip().strip('"').strip("'")
    )

    return Config(
        bot_token=token,
        schedule_check_interval=interval,
        webapp_host=webapp_host,
        webapp_port=webapp_port,
        webapp_url=webapp_url,
        channel_url=channel_url,
        webapp_dev_user_id=dev_user_id,
        redis_url=redis_url,
        redis_enabled=redis_enabled,
        cache_ttl_schedule=_parse_non_negative_int(os.getenv("CACHE_TTL_SCHEDULE", "300"), 300),
        cache_ttl_rating=_parse_non_negative_int(os.getenv("CACHE_TTL_RATING", "300"), 300),
        cache_ttl_profile=_parse_non_negative_int(os.getenv("CACHE_TTL_PROFILE", "600"), 600),
        cache_ttl_get=_parse_non_negative_int(os.getenv("CACHE_TTL_GET", "180"), 180),
        cache_ttl_session=_parse_non_negative_int(os.getenv("CACHE_TTL_SESSION", "2592000"), 2592000),
        postgres_dsn=postgres_dsn,
        postgres_enabled=postgres_enabled,
        credentials_secret_key=credentials_secret_key,
    )
