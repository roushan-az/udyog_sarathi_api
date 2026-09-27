from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Receipt(Base, PKMixin, TimestampMixin):
    __tablename__ = "receipts"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    receipt_type: Mapped[str] = mapped_column(String(30), nullable=False)
    # customer_receipt | other_income | loan_received | owner_fund_addition

    receipt_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))
    received_from: Mapped[Optional[str]] = mapped_column(String(255))

    destination_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id"), nullable=False)
    mode_of_receipt: Mapped[Optional[str]] = mapped_column(String(20))  # NEFT | RTGS | UPI | Cheque | Cash

    linked_bill_id: Mapped[Optional[int]] = mapped_column(ForeignKey("sales_bills.id", ondelete="SET NULL"))
    remarks: Mapped[Optional[str]] = mapped_column(Text)
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    note: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10), default="saved")
