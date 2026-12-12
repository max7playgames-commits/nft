from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import AuthOut, UserOut
from app.security import validate_telegram_init_data

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/telegram", response_model=AuthOut)
def telegram_auth(payload: dict, db: Session = Depends(get_db)):
    init_data = payload.get("initData")
    if not isinstance(init_data, str) or not init_data:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="initData is required")

    tg_user = validate_telegram_init_data(init_data)
    user = db.query(User).filter(User.telegram_id == int(tg_user["id"])).first()

    if user is None:
        user = User(
            telegram_id=int(tg_user["id"]),
            username=tg_user.get("username"),
            first_name=tg_user.get("first_name", "Telegram user"),
            last_name=tg_user.get("last_name"),
        )
        db.add(user)
    else:
        user.username = tg_user.get("username")
        user.first_name = tg_user.get("first_name", "Telegram user")
        user.last_name = tg_user.get("last_name")

    db.commit()
    db.refresh(user)

    # initData is used as the short-lived bearer credential in v1.
    # It is verified again on each protected request; no custom session token is minted.
    return AuthOut(access_token=init_data, user=UserOut.model_validate(user))
