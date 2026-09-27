from datetime import date
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import String, Date, ForeignKey, Numeric, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class SalesBill(Base, PKMixin, TimestampMixin):
    __tablename__ = "sales_bills"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    bill_no: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    bill_date: Mapped[date] = mapped_column(Date, nullable=False)
    bill_type: Mapped[str] = mapped_column(String(20), default="tax_invoice")

    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))
    party_name: Mapped[str] = mapped_column(String(255), nullable=False)
    party_mobile: Mapped[Optional[str]] = mapped_column(String(15))
    party_gstin: Mapped[Optional[str]] = mapped_column(String(20))
    place_of_supply: Mapped[Optional[str]] = mapped_column(String(100))

    transport_name: Mapped[Optional[str]] = mapped_column(String(255))
    vehicle_no: Mapped[Optional[str]] = mapped_column(String(30))
    eway_bill_no: Mapped[Optional[str]] = mapped_column(String(40))
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    taxable_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(10), default="saved")  # draft | saved | cancelled

    items: Mapped[List["SalesBillItem"]] = relationship(back_populates="bill", cascade="all, delete-orphan")


class SalesBillItem(Base, PKMixin):
    __tablename__ = "sales_bill_items"

    bill_id: Mapped[int] = mapped_column(ForeignKey("sales_bills.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))

    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hsn_code: Mapped[Optional[str]] = mapped_column(String(20))
    qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS")
    rate: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)
    gst_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)

    taxable_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    bill: Mapped["SalesBill"] = relationship(back_populates="items")


class SalesReturn(Base, PKMixin, TimestampMixin):
    """Covers both 'Credit Note' and 'Sales Return' modes from SCR-004 section 7."""

    __tablename__ = "sales_returns"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    original_bill_id: Mapped[Optional[int]] = mapped_column(ForeignKey("sales_bills.id", ondelete="SET NULL"))
    original_bill_no: Mapped[Optional[str]] = mapped_column(String(40))

    return_mode: Mapped[str] = mapped_column(String(20), default="credit_note")  # credit_note | sales_return
    credit_note_no: Mapped[Optional[str]] = mapped_column(String(40))
    return_date: Mapped[date] = mapped_column(Date)
    reason: Mapped[Optional[str]] = mapped_column(String(255))
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    total_qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))

    items: Mapped[List["SalesReturnItem"]] = relationship(back_populates="sales_return", cascade="all, delete-orphan")


class SalesReturnItem(Base, PKMixin):
    __tablename__ = "sales_return_items"

    sales_return_id: Mapped[int] = mapped_column(ForeignKey("sales_returns.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    rate: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    sales_return: Mapped["SalesReturn"] = relationship(back_populates="items")
