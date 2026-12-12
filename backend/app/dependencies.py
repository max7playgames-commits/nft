from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.security import validate_telegram_init_data


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("tma "):
        raise HTTPException(status_code=401, detail="Missing Telegram authorization")

    init_data = authorization[4:].strip()
    if not init_data:
        raise HTTPException(status_code=401, detail="Missing Telegram initData")

    telegram_user = validate_telegram_init_data(init_data)
    user = db.query(User).filter(User.telegram_id == int(telegram_user["id"])).first()

    if user is None:
        user = User(
            telegram_id=int(telegram_user["id"]),
            username=telegram_user.get("username"),
            first_name=telegram_user.get("first_name", "Telegram user"),
            last_name=telegram_user.get("last_name"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        user.username = telegram_user.get("username")
        user.first_name = telegram_user.get("first_name", "Telegram user")
        user.last_name = telegram_user.get("last_name")
        db.commit()
        db.refresh(user)

    return user
