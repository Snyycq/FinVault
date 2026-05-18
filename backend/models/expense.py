from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from backend.database import Base


class MonthlyExpense(Base):
    __tablename__ = "monthly_expense"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    year_month = Column(String(7), nullable=False)  # YYYY-MM
    category = Column(String(20), nullable=False)  # food, transport, housing, entertainment, shopping, medical, education, insurance, other
    expense_type = Column(String(20), nullable=False, default="necessary")  # necessary or wants
    name = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "year_month", "category", "name", name="uq_expense_user_month_category_name"),
    )
