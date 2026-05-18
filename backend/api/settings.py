from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.auth import get_current_user
from backend.models.user import User
from backend.models.settings import UserSettings
from backend.schemas.settings import SettingsUpdate, SettingsResponse

router = APIRouter()


async def get_or_create_settings(db: AsyncSession, user_id: int) -> UserSettings:
    result = await db.execute(select(UserSettings).where(UserSettings.user_id == user_id))
    settings = result.scalar_one_or_none()
    if not settings:
        settings = UserSettings(user_id=user_id)
        db.add(settings)
        await db.flush()
    return settings


@router.get("/", response_model=SettingsResponse)
async def get_settings(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    settings = await get_or_create_settings(db, current_user.id)
    return SettingsResponse(
        ai_provider=settings.ai_provider,
        ai_model=settings.ai_model,
        ai_base_url=settings.ai_base_url,
        currency=settings.currency,
        theme=settings.theme,
        has_api_key=bool(settings.ai_api_key),
    )


@router.put("/", response_model=SettingsResponse)
async def update_settings(data: SettingsUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    settings = await get_or_create_settings(db, current_user.id)

    if data.ai_provider is not None:
        settings.ai_provider = data.ai_provider
    if data.ai_api_key is not None:
        settings.ai_api_key = data.ai_api_key
    if data.ai_model is not None:
        settings.ai_model = data.ai_model
    if data.ai_base_url is not None:
        settings.ai_base_url = data.ai_base_url
    if data.currency is not None:
        settings.currency = data.currency
    if data.theme is not None:
        settings.theme = data.theme

    await db.flush()

    return SettingsResponse(
        ai_provider=settings.ai_provider,
        ai_model=settings.ai_model,
        ai_base_url=settings.ai_base_url,
        currency=settings.currency,
        theme=settings.theme,
        has_api_key=bool(settings.ai_api_key),
    )
