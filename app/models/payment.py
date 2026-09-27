from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Payment(Base, PKMixin, TimestampMixin):
    __tablename__ = "payments"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    payment_type: Mapped[str] = mapped_column(String(30), nullable=False)
    # supplier_payment | customer_refund | salary_payment | other_payment

    payment_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))
    paid_to: Mapped[Optional[str]] = mapped_column(String(255))

    source_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id"), nullable=False)
    mode_of_payment: Mapped[Optional[str]] = mapped_column(String(20))  # NEFT | RTGS | UPI | Cheque | Cash

    linked_bill_id: Mapped[Optional[int]] = mapped_column(ForeignKey("purchase_bills.id", ondelete="SET NULL"))
    reference_no: Mapped[Optional[str]] = mapped_column(String(60))
    remarks: Mapped[Optional[str]] = mapped_column(Text)
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(10), default="saved")
