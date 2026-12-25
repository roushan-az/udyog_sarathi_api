from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Party(Base, PKMixin, TimestampMixin):
    __tablename__ = "parties"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    party_type: Mapped[str] = mapped_column(String(20), nullable=False)  # ग्राहक | सप्लायर
    mobile: Mapped[Optional[str]] = mapped_column(String(15), index=True)
    place: Mapped[Optional[str]] = mapped_column(String(150))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    gstin: Mapped[Optional[str]] = mapped_column(String(15))
    ledger_type: Mapped[str] = mapped_column(String(20), default="वकाया", nullable=False)  # वकाया | देय
    balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="सक्रिय", nullable=False)  # सक्रिय | निष्क्रिय