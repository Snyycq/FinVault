from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from backend.database import get_db
from backend.auth import get_current_user
from backend.models.user import User
from backend.schemas.expense import ExpenseItemCreate, ExpenseItemResponse
from backend.services import expense_service

router = APIRouter()


@router.get("/{year_month}", response_model=List[ExpenseItemResponse])
async def get_expense(year_month: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    items = await expense_service.get_expense_by_month(db, year_month, current_user.id)
    return items


@router.put("/{year_month}", response_model=List[ExpenseItemResponse])
async def upsert_expense(year_month: str, items: List[ExpenseItemCreate], db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await expense_service.upsert_monthly_expense(db, year_month, items, current_user.id)


@router.get("/", response_model=List[str])
async def list_months(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await expense_service.get_expense_months(db, current_user.id)
