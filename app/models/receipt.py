from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Receipt(Base, PKMixin, TimestampMixin):
    __tablename__ = "receipts"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    fund_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id", ondelete="RESTRICT"), nullable=False)
    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))

    receipt_type: Mapped[str] = mapped_column(String(40), nullable=False)  # customer_receipt | other_income | loan_received | owner_fund
    receipt_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    from_name: Mapped[str] = mapped_column(String(200), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    mode: Mapped[Optional[str]] = mapped_column(String(30))  # NEFT | RTGS | UPI | चेक | Cash
    remarks: Mapped[Optional[str]] = mapped_column(String(250))
    note: Mapped[Optional[str]] = mapped_column(String(250))
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_draft: Mapped[bool] = mapped_column(Boolean, default=False)