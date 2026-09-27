from typing import Optional
from decimal import Decimal

from sqlalchemy import String, ForeignKey, Numeric, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Product(Base, PKMixin, TimestampMixin):
    __tablename__ = "products"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    hsn_code: Mapped[Optional[str]] = mapped_column(String(20))
    category: Mapped[Optional[str]] = mapped_column(String(100))
    unit: Mapped[str] = mapped_column(String(20), default="PCS")

    sale_rate: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    purchase_rate: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    default_gst_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)

    opening_stock: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    # Denormalized running stock quantity, kept in sync by services/stock.py
    current_stock: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    low_stock_threshold: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=10)

    status: Mapped[str] = mapped_column(String(10), default="active")  # active | inactive

    @property
    def stock_status(self) -> str:
        if self.current_stock <= 0:
            return "आउट ऑफ स्टॉक"
        if self.current_stock <= self.low_stock_threshold:
            return "कम स्टॉक"
        return "सक्रिय" if self.status == "active" else "निष्क्रिय"
