from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Payment(Base, PKMixin, TimestampMixin):
    __tablename__ = "payments"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    fund_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id", ondelete="RESTRICT"), nullable=False)
    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))
    bill_id: Mapped[Optional[int]] = mapped_column(ForeignKey("purchase_bills.id", ondelete="SET NULL"))

    payment_type: Mapped[str] = mapped_column(String(40), nullable=False)  # supplier_payment | customer_refund | salary | other
    payment_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    to_name: Mapped[str] = mapped_column(String(200), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    mode: Mapped[Optional[str]] = mapped_column(String(30))
    reference_no: Mapped[Optional[str]] = mapped_column(String(80))
    remarks: Mapped[Optional[str]] = mapped_column(String(250))
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_draft: Mapped[bool] = mapped_column(Boolean, default=False)