from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.auth import get_current_user
from backend.models.user import User
from backend.schemas.dashboard import DashboardResponse
from backend.services import dashboard_service

router = APIRouter()


@router.get("/", response_model=DashboardResponse)
async def get_dashboard(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await dashboard_service.get_dashboard_data(db, current_user.id)
