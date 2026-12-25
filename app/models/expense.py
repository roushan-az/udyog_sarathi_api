from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Expense(Base, PKMixin, TimestampMixin):
    __tablename__ = "expenses"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    fund_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id", ondelete="RESTRICT"), nullable=False)

    expense_type: Mapped[str] = mapped_column(String(30), nullable=False)  # operational | capital | personal
    expense_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    details: Mapped[str] = mapped_column(String(250), nullable=False)
    payee: Mapped[str] = mapped_column(String(150), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    note: Mapped[Optional[str]] = mapped_column(String(250))
    is_draft: Mapped[bool] = mapped_column(Boolean, default=False)