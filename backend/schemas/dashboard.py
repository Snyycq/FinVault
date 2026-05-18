from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from backend.schemas.wealth import WealthTrendPoint, AssetCategorySummary
from backend.schemas.income import IncomeCategorySummary
from backend.schemas.expense import ExpenseCategorySummary


class SummaryCards(BaseModel):
    total_wealth: float
    monthly_income: float
    monthly_necessary_expense: float
    monthly_wants_expense: float
    monthly_expense: float
    savings_rate: float


class DashboardResponse(BaseModel):
    summary: SummaryCards
    asset_composition: List[AssetCategorySummary]
    wealth_trend: List[WealthTrendPoint]
    income_composition: List[IncomeCategorySummary]
    expense_composition: List[ExpenseCategorySummary]
    last_update_time: Optional[datetime] = None
