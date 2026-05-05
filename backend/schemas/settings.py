from pydantic import BaseModel
from typing import Optional


class SettingsUpdate(BaseModel):
    ai_provider: Optional[str] = None
    ai_api_key: Optional[str] = None
    ai_model: Optional[str] = None
    ai_base_url: Optional[str] = None
    currency: Optional[str] = None
    theme: Optional[str] = None


class SettingsResponse(BaseModel):
    ai_provider: str
    ai_model: str
    ai_base_url: Optional[str]
    currency: str
    theme: str
    has_api_key: bool

    model_config = {"from_attributes": True}
