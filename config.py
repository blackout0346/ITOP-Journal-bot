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
    webapp_dev_user_id: int | None = None
    redis_url: str = "redis://localhost:6379/0"
    redis_enabled: bool = True
    cache_ttl_schedule: int = 300
    cache_ttl_rating: int = 300
    cache_ttl_profile: int = 600
    cache_ttl_get: int = 180
    cache_ttl_session: int = 2592000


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

    raw_dev_id = os.getenv("WEBAPP_DEV_USER_ID", "").strip()
    dev_user_id: int | None = None
    if raw_dev_id.isdigit():
        dev_user_id = int(raw_dev_id)

    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0").strip()
    redis_enabled = _parse_bool(os.getenv("REDIS_ENABLED", ""), True) and bool(redis_url)

    return Config(
        bot_token=token,
        schedule_check_interval=interval,
        webapp_host=webapp_host,
        webapp_port=webapp_port,
        webapp_url=webapp_url,
        webapp_dev_user_id=dev_user_id,
        redis_url=redis_url,
        redis_enabled=redis_enabled,
        cache_ttl_schedule=_parse_non_negative_int(os.getenv("CACHE_TTL_SCHEDULE", "300"), 300),
        cache_ttl_rating=_parse_non_negative_int(os.getenv("CACHE_TTL_RATING", "300"), 300),
        cache_ttl_profile=_parse_non_negative_int(os.getenv("CACHE_TTL_PROFILE", "600"), 600),
        cache_ttl_get=_parse_non_negative_int(os.getenv("CACHE_TTL_GET", "180"), 180),
        cache_ttl_session=_parse_non_negative_int(os.getenv("CACHE_TTL_SESSION", "2592000"), 2592000),
    )
