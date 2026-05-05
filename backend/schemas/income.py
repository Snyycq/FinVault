from pydantic import BaseModel
from typing import List, Optional


class IncomeItemBase(BaseModel):
    category: str
    name: str
    amount: float


class IncomeItemCreate(IncomeItemBase):
    pass


class IncomeItemResponse(IncomeItemBase):
    id: int
    year_month: str

    model_config = {"from_attributes": True}


class MonthlyIncomeCreate(BaseModel):
    year_month: str  # YYYY-MM
    items: List[IncomeItemCreate]


class MonthlyIncomeResponse(BaseModel):
    year_month: str
    total: float
    items: List[IncomeItemResponse]


class IncomeCategorySummary(BaseModel):
    category: str
    label: str
    total: float
    percentage: float
