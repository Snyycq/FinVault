from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from backend.database import get_db
from backend.schemas.wealth import WealthSnapshotCreate, WealthSnapshotUpdate, WealthSnapshotResponse
from backend.services import wealth_service

router = APIRouter()


@router.get("/", response_model=List[WealthSnapshotResponse])
async def list_snapshots(db: AsyncSession = Depends(get_db)):
    return await wealth_service.get_all_snapshots(db)


@router.get("/{snapshot_id}", response_model=WealthSnapshotResponse)
async def get_snapshot(snapshot_id: int, db: AsyncSession = Depends(get_db)):
    snapshot = await wealth_service.get_snapshot_by_id(db, snapshot_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return snapshot


@router.post("/", response_model=WealthSnapshotResponse, status_code=201)
async def create_snapshot(data: WealthSnapshotCreate, db: AsyncSession = Depends(get_db)):
    return await wealth_service.create_snapshot(db, data)


@router.put("/{snapshot_id}", response_model=WealthSnapshotResponse)
async def update_snapshot(snapshot_id: int, data: WealthSnapshotUpdate, db: AsyncSession = Depends(get_db)):
    snapshot = await wealth_service.update_snapshot(db, snapshot_id, data)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return snapshot


@router.delete("/{snapshot_id}")
async def delete_snapshot(snapshot_id: int, db: AsyncSession = Depends(get_db)):
    success = await wealth_service.delete_snapshot(db, snapshot_id)
    if not success:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return {"success": True}
