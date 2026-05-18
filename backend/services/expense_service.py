from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List, Optional
from backend.models.expense import MonthlyExpense
from backend.schemas.expense import ExpenseItemCreate


async def get_expense_by_month(db: AsyncSession, year_month: str, user_id: int) -> List[MonthlyExpense]:
    result = await db.execute(
        select(MonthlyExpense)
        .where(MonthlyExpense.year_month == year_month, MonthlyExpense.user_id == user_id)
        .order_by(MonthlyExpense.category)
    )
    return list(result.scalars().all())


async def upsert_monthly_expense(db: AsyncSession, year_month: str, items: List[ExpenseItemCreate], user_id: int) -> List[MonthlyExpense]:
    await db.execute(delete(MonthlyExpense).where(MonthlyExpense.year_month == year_month, MonthlyExpense.user_id == user_id))

    for item in items:
        expense = MonthlyExpense(
            user_id=user_id,
            year_month=year_month,
            category=item.category,
            expense_type=item.expense_type,
            name=item.name,
            amount=item.amount,
        )
        db.add(expense)

    await db.flush()
    return await get_expense_by_month(db, year_month, user_id)


async def get_expense_months(db: AsyncSession, user_id: int) -> List[str]:
    result = await db.execute(
        select(MonthlyExpense.year_month)
        .where(MonthlyExpense.user_id == user_id)
        .distinct()
        .order_by(MonthlyExpense.year_month.desc())
    )
    return [row[0] for row in result.all()]
