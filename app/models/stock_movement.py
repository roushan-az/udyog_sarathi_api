from decimal import Decimal
from typing import Optional

from sqlalchemy import String, ForeignKey, Numeric, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class StockMovement(Base, PKMixin, TimestampMixin):
    __tablename__ = "stock_movements"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), index=True)

    movement_type: Mapped[str] = mapped_column(String(20), nullable=False)
    # positive qty = stock added (purchase, sales return, transfer in, opening)
    # negative qty = stock removed (sale, purchase return, transfer out)
    qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    balance_after: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    ref_type: Mapped[Optional[str]] = mapped_column(String(30))  # sales_bill | purchase_bill | ...
    ref_id: Mapped[Optional[int]] = mapped_column(Integer)
    note: Mapped[Optional[str]] = mapped_column(String(255))
