from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Expense(Base, PKMixin, TimestampMixin):
    __tablename__ = "expenses"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    expense_type: Mapped[str] = mapped_column(String(20), nullable=False)  # operational | capital | personal
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    expense_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    paid_to: Mapped[Optional[str]] = mapped_column(String(255))

    source_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    note: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10), default="saved")  # draft | saved
