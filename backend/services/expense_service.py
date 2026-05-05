from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List, Optional
from backend.models.expense import MonthlyExpense
from backend.schemas.expense import ExpenseItemCreate


async def get_expense_by_month(db: AsyncSession, year_month: str) -> List[MonthlyExpense]:
    result = await db.execute(
        select(MonthlyExpense).where(MonthlyExpense.year_month == year_month).order_by(MonthlyExpense.category)
    )
    return list(result.scalars().all())


async def upsert_monthly_expense(db: AsyncSession, year_month: str, items: List[ExpenseItemCreate]) -> List[MonthlyExpense]:
    await db.execute(delete(MonthlyExpense).where(MonthlyExpense.year_month == year_month))

    for item in items:
        expense = MonthlyExpense(
            year_month=year_month,
            category=item.category,
            name=item.name,
            amount=item.amount,
        )
        db.add(expense)

    await db.flush()
    return await get_expense_by_month(db, year_month)


async def get_expense_months(db: AsyncSession) -> List[str]:
    result = await db.execute(
        select(MonthlyExpense.year_month).distinct().order_by(MonthlyExpense.year_month.desc())
    )
    return [row[0] for row in result.all()]
