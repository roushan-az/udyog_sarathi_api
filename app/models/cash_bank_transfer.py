from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class CashBankTransfer(Base, PKMixin, TimestampMixin):
    __tablename__ = "cash_bank_transfers"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    transfer_date: Mapped[date] = mapped_column(Date, nullable=False)
    from_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id"), nullable=False)
    to_account_id: Mapped[int] = mapped_column(ForeignKey("fund_accounts.id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    transfer_type: Mapped[str] = mapped_column(String(30), nullable=False)
    # cash_deposit | cash_withdrawal | bank_transfer | cheque_deposit | cheque_withdrawal

    reference_no: Mapped[Optional[str]] = mapped_column(String(60))
    remarks: Mapped[Optional[str]] = mapped_column(Text)
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
