from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List, Optional
from backend.models.income import MonthlyIncome
from backend.schemas.income import IncomeItemCreate


async def get_income_by_month(db: AsyncSession, year_month: str, user_id: int) -> List[MonthlyIncome]:
    result = await db.execute(
        select(MonthlyIncome)
        .where(MonthlyIncome.year_month == year_month, MonthlyIncome.user_id == user_id)
        .order_by(MonthlyIncome.category)
    )
    return list(result.scalars().all())


async def upsert_monthly_income(db: AsyncSession, year_month: str, items: List[IncomeItemCreate], user_id: int) -> List[MonthlyIncome]:
    await db.execute(delete(MonthlyIncome).where(MonthlyIncome.year_month == year_month, MonthlyIncome.user_id == user_id))

    for item in items:
        income = MonthlyIncome(
            user_id=user_id,
            year_month=year_month,
            category=item.category,
            name=item.name,
            amount=item.amount,
        )
        db.add(income)

    await db.flush()
    return await get_income_by_month(db, year_month, user_id)


async def get_income_months(db: AsyncSession, user_id: int) -> List[str]:
    result = await db.execute(
        select(MonthlyIncome.year_month)
        .where(MonthlyIncome.user_id == user_id)
        .distinct()
        .order_by(MonthlyIncome.year_month.desc())
    )
    return [row[0] for row in result.all()]
