from typing import Optional
from decimal import Decimal

from sqlalchemy import String, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Party(Base, PKMixin, TimestampMixin):
    __tablename__ = "parties"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    party_type: Mapped[str] = mapped_column(String(10), nullable=False)  # customer | supplier
    mobile: Mapped[Optional[str]] = mapped_column(String(15), index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255))
    gstin: Mapped[Optional[str]] = mapped_column(String(20))

    address: Mapped[Optional[str]] = mapped_column(String(500))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    district: Mapped[Optional[str]] = mapped_column(String(100))
    city: Mapped[Optional[str]] = mapped_column(String(100))

    credit_period_days: Mapped[Optional[int]] = mapped_column(default=0)

    opening_balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    # Running balance: for customers, positive = वकाया (receivable, they owe us).
    # For suppliers, positive = देय (payable, we owe them).
    balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    status: Mapped[str] = mapped_column(String(10), default="active")  # active | inactive
