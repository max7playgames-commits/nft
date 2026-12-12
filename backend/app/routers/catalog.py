from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Item
from app.schemas import ItemOut

router = APIRouter(prefix="/api/catalog", tags=["catalog"])


@router.get("", response_model=list[ItemOut])
def get_catalog(db: Session = Depends(get_db)):
    return (
        db.query(Item)
        .filter(Item.is_active.is_(True))
        .order_by(Item.display_order.asc(), Item.id.asc())
        .all()
    )
