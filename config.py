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


@dataclass(frozen=True)
class Config:
    bot_token: str
    schedule_check_interval: int = 300
    webapp_host: str = "0.0.0.0"
    webapp_port: int = 8080
    webapp_url: str = ""
    webapp_dev_user_id: int | None = None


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

    return Config(
        bot_token=token,
        schedule_check_interval=interval,
        webapp_host=webapp_host,
        webapp_port=webapp_port,
        webapp_url=webapp_url,
        webapp_dev_user_id=dev_user_id,
    )
