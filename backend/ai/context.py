from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date, timedelta
from backend.models.wealth import WealthSnapshot, AssetItem
from backend.models.income import MonthlyIncome
from backend.models.expense import MonthlyExpense
from backend.utils import ASSET_CATEGORIES, INCOME_CATEGORIES, EXPENSE_CATEGORIES


async def build_financial_context(db: AsyncSession, user_id: int) -> str:
    lines = ["=== 用户财务数据 ===\n"]

    # 1. Latest wealth snapshot
    snapshot_result = await db.execute(
        select(WealthSnapshot)
        .where(WealthSnapshot.user_id == user_id)
        .order_by(WealthSnapshot.snapshot_date.desc())
        .limit(1)
    )
    snapshot = snapshot_result.scalar_one_or_none()

    if snapshot:
        lines.append(f"## 最新财富快照 ({snapshot.snapshot_date})")
        lines.append(f"总资产: ¥{snapshot.total_wealth:,.2f}")

        assets_result = await db.execute(
            select(AssetItem).where(AssetItem.snapshot_id == snapshot.id)
        )
        assets = list(assets_result.scalars().all())

        if assets:
            lines.append("资产明细:")
            for asset in assets:
                label = ASSET_CATEGORIES.get(asset.category, asset.category)
                lines.append(f"  - {label} ({asset.name}): ¥{asset.amount:,.2f}")
    else:
        lines.append("暂无财富快照数据")

    # 2. Current month income & expense
    current_month = date.today().strftime("%Y-%m")
    lines.append(f"\n## 当月数据 ({current_month})")

    income_result = await db.execute(
        select(MonthlyIncome)
        .where(MonthlyIncome.year_month == current_month, MonthlyIncome.user_id == user_id)
    )
    income_items = list(income_result.scalars().all())
    total_income = sum(item.amount for item in income_items)

    if income_items:
        lines.append(f"总收入: ¥{total_income:,.2f}")
        for item in income_items:
            label = INCOME_CATEGORIES.get(item.category, item.category)
            lines.append(f"  - {label} ({item.name}): ¥{item.amount:,.2f}")
    else:
        lines.append("当月暂无收入数据")

    expense_result = await db.execute(
        select(MonthlyExpense)
        .where(MonthlyExpense.year_month == current_month, MonthlyExpense.user_id == user_id)
    )
    expense_items = list(expense_result.scalars().all())
    total_expense = sum(item.amount for item in expense_items)

    if expense_items:
        lines.append(f"总支出: ¥{total_expense:,.2f}")
        for item in expense_items:
            label = EXPENSE_CATEGORIES.get(item.category, item.category)
            lines.append(f"  - {label} ({item.name}): ¥{item.amount:,.2f}")
    else:
        lines.append("当月暂无支出数据")

    # 3. Key metrics
    lines.append("\n## 关键指标")
    if total_income > 0:
        savings_rate = (total_income - total_expense) / total_income * 100
        lines.append(f"储蓄率: {savings_rate:.1f}%")
        lines.append(f"月结余: ¥{total_income - total_expense:,.2f}")

    # 4. Historical trend (last 6 snapshots)
    trend_result = await db.execute(
        select(WealthSnapshot)
        .where(WealthSnapshot.user_id == user_id)
        .order_by(WealthSnapshot.snapshot_date.desc())
        .limit(6)
    )
    snapshots = list(trend_result.scalars().all())

    if len(snapshots) >= 2:
        lines.append("\n## 财富趋势")
        for s in reversed(snapshots):
            lines.append(f"  {s.snapshot_date}: ¥{s.total_wealth:,.2f}")

        first = snapshots[-1].total_wealth
        last = snapshots[0].total_wealth
        if first > 0:
            growth = (last - first) / first * 100
            lines.append(f"近期增长: {growth:+.1f}%")

    return "\n".join(lines)
