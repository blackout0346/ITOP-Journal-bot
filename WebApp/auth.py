import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


def verify_telegram_init_data(
    init_data: str,
    bot_token: str,
    *,
    max_age_seconds: int = 86400,
) -> int | None:
    """
    Проверяет подпись Telegram WebApp initData (HMAC-SHA256) и возвращает user_id.
    Возвращает None, если подпись невалидна или данные устарели.
    """
    if not init_data or not bot_token:
        return None

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        return None

    if max_age_seconds > 0 and "auth_date" in pairs:
        try:
            auth_date = int(pairs["auth_date"])
        except ValueError:
            return None
        if int(time.time()) - auth_date > max_age_seconds:
            return None

    data_check_string = "\n".join(
        f"{k}={v}" for k, v in sorted(pairs.items(), key=lambda item: item[0])
    )
    secret_key = hmac.new(
        b"WebAppData",
        bot_token.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    computed_hash = hmac.new(
        secret_key,
        data_check_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(computed_hash, received_hash):
        return None

    raw_user = pairs.get("user")
    if not raw_user:
        return None

    try:
        user_obj = json.loads(raw_user)
        user_id = int(user_obj["id"])
    except (ValueError, TypeError, KeyError):
        return None

    return user_id
