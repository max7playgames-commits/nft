from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import ActivityLog, DailyClaim, Item, User, UserItem
from app.schemas import DailyRewardOut, InventoryItemOut

router = APIRouter(prefix="/api/rewards", tags=["rewards"])


@router.post("/daily", response_model=DailyRewardOut)
def claim_daily_reward(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    claim_date = now.date().isoformat()
    item = db.query(Item).filter(
        Item.id == settings.daily_reward_item_id,
        Item.is_active.is_(True),
    ).first()

    if item is None:
        raise HTTPException(status_code=503, detail="Daily reward item is not configured")

    existing = db.query(DailyClaim).filter(
        DailyClaim.user_id == current_user.id,
        DailyClaim.claim_date == claim_date,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Daily reward already claimed today")

    try:
        claim = DailyClaim(user_id=current_user.id, item_id=item.id, claim_date=claim_date)
        inventory_item = UserItem(user_id=current_user.id, item_id=item.id, source="daily_reward")
        log = ActivityLog(
            user_id=current_user.id,
            action="daily_reward",
            description=f"Получен ежедневный предмет: {item.name}",
        )
        db.add_all([claim, inventory_item, log])
        db.commit()
        db.refresh(inventory_item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Daily reward already claimed today")

    inventory_item = (
        db.query(UserItem)
        .options(joinedload(UserItem.item))
        .filter(UserItem.id == inventory_item.id)
        .first()
    )
    return DailyRewardOut(
        message="Ежедневный подарок добавлен в инвентарь",
        claim_date=claim_date,
        inventory_item=InventoryItemOut.model_validate(inventory_item),
    )
