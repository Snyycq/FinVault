from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base


class WealthSnapshot(Base):
    __tablename__ = "wealth_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    snapshot_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    total_wealth = Column(Float, nullable=False, default=0)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    asset_items = relationship("AssetItem", back_populates="snapshot", cascade="all, delete-orphan")


class AssetItem(Base):
    __tablename__ = "asset_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    snapshot_id = Column(Integer, ForeignKey("wealth_snapshots.id", ondelete="CASCADE"), nullable=False)
    category = Column(String(20), nullable=False)  # deposit, stock, fund, bond, real_estate, insurance, crypto, other
    name = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    snapshot = relationship("WealthSnapshot", back_populates="asset_items")
