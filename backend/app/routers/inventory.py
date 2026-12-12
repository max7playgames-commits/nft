from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User, UserItem
from app.schemas import InventoryItemOut

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


@router.get("", response_model=list[InventoryItemOut])
def get_inventory(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(UserItem)
        .options(joinedload(UserItem.item))
        .filter(UserItem.user_id == current_user.id)
        .order_by(UserItem.obtained_at.desc())
        .all()
    )
