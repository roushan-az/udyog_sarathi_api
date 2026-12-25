from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Product(Base, PKMixin, TimestampMixin):
    __tablename__ = "products"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    hsn: Mapped[Optional[str]] = mapped_column(String(20), index=True)
    category: Mapped[str] = mapped_column(String(100), default="General", nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS", nullable=False)
    sale_rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    purchase_rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("18.00"), nullable=False)
    stock: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    low_stock_threshold: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("10.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="सक्रिय", nullable=False)  # सक्रिय | कम स्टॉक | निष्क्रिय

    @property
    def stock_value(self) -> Decimal:
        return (self.stock or Decimal("0")) * (self.purchase_rate or Decimal("0"))