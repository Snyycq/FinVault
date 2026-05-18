from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from backend.database import get_db
from backend.auth import get_current_user
from backend.models.user import User
from backend.schemas.income import IncomeItemCreate, IncomeItemResponse
from backend.services import income_service

router = APIRouter()


@router.get("/{year_month}", response_model=List[IncomeItemResponse])
async def get_income(year_month: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    items = await income_service.get_income_by_month(db, year_month, current_user.id)
    return items


@router.put("/{year_month}", response_model=List[IncomeItemResponse])
async def upsert_income(year_month: str, items: List[IncomeItemCreate], db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await income_service.upsert_monthly_income(db, year_month, items, current_user.id)


@router.get("/", response_model=List[str])
async def list_months(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await income_service.get_income_months(db, current_user.id)
