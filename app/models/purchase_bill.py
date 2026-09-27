from datetime import date
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import String, Date, ForeignKey, Numeric, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class PurchaseBill(Base, PKMixin, TimestampMixin):
    __tablename__ = "purchase_bills"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)

    bill_no: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    bill_date: Mapped[date] = mapped_column(Date, nullable=False)
    bill_type: Mapped[str] = mapped_column(String(20), default="tax_invoice")
    is_retail_b2c: Mapped[bool] = mapped_column(Boolean, default=False)

    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))
    supplier_name: Mapped[str] = mapped_column(String(255), nullable=False)
    supplier_mobile: Mapped[Optional[str]] = mapped_column(String(15))
    supplier_gstin: Mapped[Optional[str]] = mapped_column(String(20))
    state: Mapped[Optional[str]] = mapped_column(String(100))

    transport_name: Mapped[Optional[str]] = mapped_column(String(255))
    eway_bill_no: Mapped[Optional[str]] = mapped_column(String(40))
    vehicle_no: Mapped[Optional[str]] = mapped_column(String(30))
    payment_mode: Mapped[Optional[str]] = mapped_column(String(30))
    payment_terms: Mapped[Optional[str]] = mapped_column(String(60))
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    taxable_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(10), default="saved")

    items: Mapped[List["PurchaseBillItem"]] = relationship(back_populates="bill", cascade="all, delete-orphan")


class PurchaseBillItem(Base, PKMixin):
    __tablename__ = "purchase_bill_items"

    bill_id: Mapped[int] = mapped_column(ForeignKey("purchase_bills.id", ondelete="CASCADE"), index=True)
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

    bill: Mapped["PurchaseBill"] = relationship(back_populates="items")


class PurchaseReturn(Base, PKMixin, TimestampMixin):
    """Purchase Return / Debit Note."""

    __tablename__ = "purchase_returns"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    original_bill_id: Mapped[Optional[int]] = mapped_column(ForeignKey("purchase_bills.id", ondelete="SET NULL"))
    original_bill_no: Mapped[Optional[str]] = mapped_column(String(40))

    debit_note_no: Mapped[Optional[str]] = mapped_column(String(40))
    return_date: Mapped[date] = mapped_column(Date)
    reason: Mapped[Optional[str]] = mapped_column(String(255))
    remarks: Mapped[Optional[str]] = mapped_column(Text)

    total_qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))

    items: Mapped[List["PurchaseReturnItem"]] = relationship(back_populates="purchase_return", cascade="all, delete-orphan")


class PurchaseReturnItem(Base, PKMixin):
    __tablename__ = "purchase_return_items"

    purchase_return_id: Mapped[int] = mapped_column(ForeignKey("purchase_returns.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    rate: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    purchase_return: Mapped["PurchaseReturn"] = relationship(back_populates="items")
