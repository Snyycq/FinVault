from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date
from typing import List
from backend.models.wealth import WealthSnapshot, AssetItem
from backend.models.income import MonthlyIncome
from backend.models.expense import MonthlyExpense
from backend.models.category import Category
from backend.schemas.dashboard import DashboardResponse, SummaryCards
from backend.schemas.wealth import WealthTrendPoint, AssetCategorySummary
from backend.schemas.income import IncomeCategorySummary
from backend.schemas.expense import ExpenseCategorySummary
from backend.utils import ASSET_CATEGORIES


async def get_category_label(db: AsyncSession, code: str, category_type: str, user_id: int) -> str:
    result = await db.execute(
        select(Category.name).where(Category.code == code, Category.type == category_type, Category.user_id == user_id)
    )
    return result.scalar_one_or_none() or ASSET_CATEGORIES.get(code, code)


async def get_dashboard_data(db: AsyncSession, user_id: int) -> DashboardResponse:
    # Latest wealth snapshot
    latest_snapshot_result = await db.execute(
        select(WealthSnapshot)
        .where(WealthSnapshot.user_id == user_id)
        .order_by(WealthSnapshot.snapshot_date.desc())
        .limit(1)
    )
    latest_snapshot = latest_snapshot_result.scalar_one_or_none()

    total_wealth = latest_snapshot.total_wealth if latest_snapshot else 0

    # Current month income
    current_month = date.today().strftime("%Y-%m")
    income_result = await db.execute(
        select(func.coalesce(func.sum(MonthlyIncome.amount), 0))
        .where(MonthlyIncome.year_month == current_month, MonthlyIncome.user_id == user_id)
    )
    monthly_income = income_result.scalar() or 0

    # Current month necessary expense
    necessary_expense_result = await db.execute(
        select(func.coalesce(func.sum(MonthlyExpense.amount), 0))
        .where(MonthlyExpense.year_month == current_month, MonthlyExpense.user_id == user_id)
        .where(MonthlyExpense.expense_type == "necessary")
    )
    monthly_necessary_expense = necessary_expense_result.scalar() or 0

    # Current month wants expense
    wants_expense_result = await db.execute(
        select(func.coalesce(func.sum(MonthlyExpense.amount), 0))
        .where(MonthlyExpense.year_month == current_month, MonthlyExpense.user_id == user_id)
        .where(MonthlyExpense.expense_type == "wants")
    )
    monthly_wants_expense = wants_expense_result.scalar() or 0

    monthly_expense = monthly_necessary_expense + monthly_wants_expense

    # Savings rate
    savings_rate = ((monthly_income - monthly_expense) / monthly_income * 100) if monthly_income > 0 else 0

    # Asset composition
    asset_composition = []
    if latest_snapshot:
        assets_result = await db.execute(
            select(AssetItem).where(AssetItem.snapshot_id == latest_snapshot.id)
        )
        assets = list(assets_result.scalars().all())

        category_totals = {}
        for asset in assets:
            cat = asset.category
            category_totals[cat] = category_totals.get(cat, 0) + asset.amount

        positive_total = sum(v for v in category_totals.values() if v > 0)
        for cat, total in category_totals.items():
            if total > 0:
                asset_composition.append(AssetCategorySummary(
                    category=cat,
                    label=ASSET_CATEGORIES.get(cat, cat),
                    total=total,
                    percentage=round(total / positive_total * 100, 1) if positive_total > 0 else 0,
                ))

    # Wealth trend
    trend_result = await db.execute(
        select(WealthSnapshot)
        .where(WealthSnapshot.user_id == user_id)
        .order_by(WealthSnapshot.snapshot_date.asc())
    )
    snapshots = list(trend_result.scalars().all())
    wealth_trend = [
        WealthTrendPoint(date=s.snapshot_date, total_wealth=s.total_wealth)
        for s in snapshots
    ]

    # Income composition
    income_items_result = await db.execute(
        select(MonthlyIncome)
        .where(MonthlyIncome.year_month == current_month, MonthlyIncome.user_id == user_id)
    )
    income_items = list(income_items_result.scalars().all())

    income_category_totals = {}
    for item in income_items:
        cat = item.category
        income_category_totals[cat] = income_category_totals.get(cat, 0) + item.amount

    income_composition = []
    for cat, total in income_category_totals.items():
        label = await get_category_label(db, cat, "income", user_id)
        income_composition.append(IncomeCategorySummary(
            category=cat,
            label=label,
            total=total,
            percentage=round(total / monthly_income * 100, 1) if monthly_income > 0 else 0,
        ))

    # Expense composition
    expense_items_result = await db.execute(
        select(MonthlyExpense)
        .where(MonthlyExpense.year_month == current_month, MonthlyExpense.user_id == user_id)
    )
    expense_items = list(expense_items_result.scalars().all())

    expense_category_totals = {}
    for item in expense_items:
        cat = item.category
        expense_category_totals[cat] = expense_category_totals.get(cat, 0) + item.amount

    expense_composition = []
    for cat, total in expense_category_totals.items():
        label = await get_category_label(db, cat, "expense", user_id)
        expense_composition.append(ExpenseCategorySummary(
            category=cat,
            label=label,
            total=total,
            percentage=round(total / monthly_expense * 100, 1) if monthly_expense > 0 else 0,
        ))

    return DashboardResponse(
        summary=SummaryCards(
            total_wealth=total_wealth,
            monthly_income=monthly_income,
            monthly_necessary_expense=monthly_necessary_expense,
            monthly_wants_expense=monthly_wants_expense,
            monthly_expense=monthly_expense,
            savings_rate=round(savings_rate, 1),
        ),
        asset_composition=asset_composition,
        wealth_trend=wealth_trend,
        income_composition=income_composition,
        expense_composition=expense_composition,
        last_update_time=latest_snapshot.updated_at if latest_snapshot else None,
    )
