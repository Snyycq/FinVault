from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from backend.database import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)
    ai_provider = Column(String(20), default="deepseek")
    ai_api_key = Column(Text, nullable=True)
    ai_model = Column(String(100), default="deepseek-chat")
    ai_base_url = Column(String(200), nullable=True)
    currency = Column(String(10), default="CNY")
    theme = Column(String(10), default="light")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
