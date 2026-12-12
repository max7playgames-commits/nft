import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl
from fastapi import HTTPException, status
from app.config import settings


def validate_telegram_init_data(init_data: str) -> dict:
    """Validate Telegram Mini App initData using the bot token.

    Returns the decoded Telegram user object. Never trust initDataUnsafe from the client.
    """
    if not settings.bot_token:
        raise HTTPException(status_code=503, detail="Telegram authentication is not configured")

    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True, strict_parsing=True))
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid Telegram initData")

    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise HTTPException(status_code=401, detail="Missing Telegram signature")

    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", settings.bot_token.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(status_code=401, detail="Telegram signature check failed")

    try:
        auth_date = int(pairs.get("auth_date", "0"))
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid auth_date")

    now = int(time.time())
    max_age = settings.telegram_initdata_max_age_seconds
    if auth_date > now + 60 or now - auth_date > max_age:
        raise HTTPException(status_code=401, detail="Telegram initData has expired")

    try:
        user = json.loads(pairs["user"])
        telegram_id = int(user["id"])
        first_name = str(user["first_name"])
    except (KeyError, ValueError, TypeError, json.JSONDecodeError):
        raise HTTPException(status_code=401, detail="Telegram user data is invalid")

    if telegram_id <= 0 or not first_name:
        raise HTTPException(status_code=401, detail="Telegram user data is invalid")

    return user
