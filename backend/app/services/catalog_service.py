from sqlalchemy.orm import Session
from app.models import Item

DEFAULT_ITEMS = [
    {"name": "Blue Star", "description": "Синий коллекционный предмет.", "emoji": "💠", "rarity": "rare", "display_order": 1},
    {"name": "Cyber Bear", "description": "Коллекционный медвежонок.", "emoji": "🧸", "rarity": "common", "display_order": 2},
    {"name": "Neon Rose", "description": "Неоновая роза.", "emoji": "🌹", "rarity": "common", "display_order": 3},
    {"name": "Magic Potion", "description": "Фиолетовое зелье.", "emoji": "🧪", "rarity": "epic", "display_order": 4},
    {"name": "Astral Crown", "description": "Корона из коллекции.", "emoji": "👑", "rarity": "legendary", "display_order": 5},
]


def seed_catalog(db: Session) -> None:
    if db.query(Item).count() > 0:
        return
    db.add_all([Item(**item) for item in DEFAULT_ITEMS])
    db.commit()
