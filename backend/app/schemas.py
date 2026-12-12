from datetime import datetime
from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    id: int
    telegram_id: int
    username: str | None
    first_name: str
    last_name: str | None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ItemOut(BaseModel):
    id: int
    name: str
    description: str
    emoji: str
    rarity: str
    model_config = ConfigDict(from_attributes=True)


class InventoryItemOut(BaseModel):
    id: int
    source: str
    obtained_at: datetime
    item: ItemOut
    model_config = ConfigDict(from_attributes=True)


class DailyRewardOut(BaseModel):
    message: str
    claim_date: str
    inventory_item: InventoryItemOut


class ActivityOut(BaseModel):
    id: int
    action: str
    description: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class AuthOut(BaseModel):
    access_token: str
    token_type: str = "tma"
    user: UserOut
