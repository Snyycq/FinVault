from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from backend.database import get_db
from backend.auth import get_current_user
from backend.models.user import User
from backend.schemas.wealth import WealthSnapshotCreate, WealthSnapshotUpdate, WealthSnapshotResponse
from backend.services import wealth_service

router = APIRouter()


@router.get("/", response_model=List[WealthSnapshotResponse])
async def list_snapshots(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await wealth_service.get_all_snapshots(db, current_user.id)


@router.get("/{snapshot_id}", response_model=WealthSnapshotResponse)
async def get_snapshot(snapshot_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    snapshot = await wealth_service.get_snapshot_by_id(db, snapshot_id, current_user.id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return snapshot


@router.post("/", response_model=WealthSnapshotResponse, status_code=201)
async def create_snapshot(data: WealthSnapshotCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await wealth_service.create_snapshot(db, data, current_user.id)


@router.put("/{snapshot_id}", response_model=WealthSnapshotResponse)
async def update_snapshot(snapshot_id: int, data: WealthSnapshotUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    snapshot = await wealth_service.update_snapshot(db, snapshot_id, data, current_user.id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return snapshot


@router.delete("/{snapshot_id}")
async def delete_snapshot(snapshot_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    success = await wealth_service.delete_snapshot(db, snapshot_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return {"success": True}
