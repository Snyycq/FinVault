from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from typing import List, Optional
from backend.models.wealth import WealthSnapshot, AssetItem
from backend.schemas.wealth import WealthSnapshotCreate, WealthSnapshotUpdate


async def get_all_snapshots(db: AsyncSession, user_id: int) -> List[WealthSnapshot]:
    result = await db.execute(
        select(WealthSnapshot)
        .options(selectinload(WealthSnapshot.asset_items))
        .where(WealthSnapshot.user_id == user_id)
        .order_by(WealthSnapshot.snapshot_date.desc())
    )
    return list(result.scalars().all())


async def get_snapshot_by_id(db: AsyncSession, snapshot_id: int, user_id: int) -> Optional[WealthSnapshot]:
    result = await db.execute(
        select(WealthSnapshot)
        .options(selectinload(WealthSnapshot.asset_items))
        .where(WealthSnapshot.id == snapshot_id, WealthSnapshot.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def create_snapshot(db: AsyncSession, data: WealthSnapshotCreate, user_id: int) -> WealthSnapshot:
    total_wealth = sum(item.amount for item in data.asset_items)

    snapshot = WealthSnapshot(
        user_id=user_id,
        snapshot_date=data.snapshot_date.isoformat(),
        total_wealth=total_wealth,
        notes=data.notes,
    )
    db.add(snapshot)
    await db.flush()

    for item in data.asset_items:
        asset = AssetItem(
            snapshot_id=snapshot.id,
            category=item.category,
            name=item.name,
            amount=item.amount,
        )
        db.add(asset)

    await db.flush()

    result = await db.execute(
        select(WealthSnapshot).options(selectinload(WealthSnapshot.asset_items)).where(WealthSnapshot.id == snapshot.id)
    )
    return result.scalar_one()


async def update_snapshot(db: AsyncSession, snapshot_id: int, data: WealthSnapshotUpdate, user_id: int) -> Optional[WealthSnapshot]:
    snapshot = await get_snapshot_by_id(db, snapshot_id, user_id)
    if not snapshot:
        return None

    if data.snapshot_date is not None:
        snapshot.snapshot_date = data.snapshot_date.isoformat()
    if data.notes is not None:
        snapshot.notes = data.notes

    if data.asset_items is not None:
        await db.execute(delete(AssetItem).where(AssetItem.snapshot_id == snapshot_id))

        total_wealth = sum(item.amount for item in data.asset_items)
        snapshot.total_wealth = total_wealth

        for item in data.asset_items:
            asset = AssetItem(
                snapshot_id=snapshot_id,
                category=item.category,
                name=item.name,
                amount=item.amount,
            )
            db.add(asset)

    await db.flush()

    result = await db.execute(
        select(WealthSnapshot).options(selectinload(WealthSnapshot.asset_items)).where(WealthSnapshot.id == snapshot_id)
    )
    return result.scalar_one()


async def delete_snapshot(db: AsyncSession, snapshot_id: int, user_id: int) -> bool:
    snapshot = await get_snapshot_by_id(db, snapshot_id, user_id)
    if not snapshot:
        return False

    await db.delete(snapshot)
    await db.flush()
    return True
