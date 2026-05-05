from pydantic import BaseModel
from typing import List, Optional
from datetime import date


class AssetItemBase(BaseModel):
    category: str
    name: str
    amount: float


class AssetItemCreate(AssetItemBase):
    pass


class AssetItemResponse(AssetItemBase):
    id: int
    snapshot_id: int

    model_config = {"from_attributes": True}


class WealthSnapshotBase(BaseModel):
    snapshot_date: date
    notes: Optional[str] = None


class WealthSnapshotCreate(WealthSnapshotBase):
    asset_items: List[AssetItemCreate]


class WealthSnapshotUpdate(BaseModel):
    snapshot_date: Optional[date] = None
    notes: Optional[str] = None
    asset_items: Optional[List[AssetItemCreate]] = None


class WealthSnapshotResponse(WealthSnapshotBase):
    id: int
    total_wealth: float
    asset_items: List[AssetItemResponse]

    model_config = {"from_attributes": True}


class WealthTrendPoint(BaseModel):
    date: str
    total_wealth: float


class AssetCategorySummary(BaseModel):
    category: str
    label: str
    total: float
    percentage: float
