from typing import Optional
from decimal import Decimal

from sqlalchemy import String, Boolean, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class FundAccount(Base, PKMixin, TimestampMixin):
    """
    A ledger account money can move in/out of: either the single 'Cash in hand'
    account, or one of possibly many bank accounts. Used as the source/destination
    for Expense, Receipt, Payment and Cash & Bank Transfer entries.
    """

    __tablename__ = "fund_accounts"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    account_type: Mapped[str] = mapped_column(String(10), nullable=False)  # cash | bank
    name: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g. "नकद (Cash)" or "SBI Current A/c - ..."
    bank_name: Mapped[Optional[str]] = mapped_column(String(100))
    account_number: Mapped[Optional[str]] = mapped_column(String(40))
    ifsc: Mapped[Optional[str]] = mapped_column(String(20))
    upi_qr_url: Mapped[Optional[str]] = mapped_column(String(500))

    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    opening_balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    # Denormalized running balance, kept in sync transactionally by services/ledger.py
    balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    company = relationship("Company", back_populates="accounts")
