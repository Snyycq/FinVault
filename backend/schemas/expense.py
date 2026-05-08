from pydantic import BaseModel
from typing import List, Optional


class ExpenseItemBase(BaseModel):
    category: str
    expense_type: str = "necessary"  # necessary or wants
    name: str
    amount: float


class ExpenseItemCreate(ExpenseItemBase):
    pass


class ExpenseItemResponse(ExpenseItemBase):
    id: int
    year_month: str

    model_config = {"from_attributes": True}


class MonthlyExpenseCreate(BaseModel):
    year_month: str  # YYYY-MM
    items: List[ExpenseItemCreate]


class MonthlyExpenseResponse(BaseModel):
    year_month: str
    total: float
    items: List[ExpenseItemResponse]


class ExpenseCategorySummary(BaseModel):
    category: str
    label: str
    total: float
    percentage: float
