from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class PurchaseBill(Base, PKMixin, TimestampMixin):
    __tablename__ = "purchase_bills"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))

    bill_no: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    bill_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    bill_type: Mapped[str] = mapped_column(String(40), default="Tax Invoice")
    purchase_type: Mapped[str] = mapped_column(String(40), default="Taxable Purchase")
    is_retail: Mapped[bool] = mapped_column(Boolean, default=False)

    supplier_name: Mapped[str] = mapped_column(String(255), nullable=False)
    supplier_mobile: Mapped[Optional[str]] = mapped_column(String(15))
    supplier_gstin: Mapped[Optional[str]] = mapped_column(String(15))
    supplier_state: Mapped[str] = mapped_column(String(80), nullable=False)

    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("18.00"))
    taxable_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_tax: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    due_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))

    transport_name: Mapped[Optional[str]] = mapped_column(String(150))
    eway_bill_no: Mapped[Optional[str]] = mapped_column(String(50))
    vehicle_no: Mapped[Optional[str]] = mapped_column(String(30))
    payment_method: Mapped[str] = mapped_column(String(40), default="Bank Transfer")
    payment_term: Mapped[Optional[str]] = mapped_column(String(80))
    remarks: Mapped[Optional[str]] = mapped_column(String(250))
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_draft: Mapped[bool] = mapped_column(Boolean, default=False)

    items = relationship("PurchaseBillItem", back_populates="bill", cascade="all, delete-orphan")


class PurchaseBillItem(Base, PKMixin):
    __tablename__ = "purchase_bill_items"

    bill_id: Mapped[int] = mapped_column(ForeignKey("purchase_bills.id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    hsn: Mapped[Optional[str]] = mapped_column(String(20))
    qty: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS")
    rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    taxable_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    bill = relationship("PurchaseBill", back_populates="items")


class PurchaseReturn(Base, PKMixin, TimestampMixin):
    __tablename__ = "purchase_returns"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    original_bill_id: Mapped[Optional[int]] = mapped_column(ForeignKey("purchase_bills.id", ondelete="SET NULL"))
    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))

    original_bill_no: Mapped[str] = mapped_column(String(50), nullable=False)
    original_bill_date: Mapped[Optional[date]] = mapped_column(Date)
    supplier_name: Mapped[str] = mapped_column(String(255), nullable=False)
    debit_note_no: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    return_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(String(250))

    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("18.00"))
    taxable_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_tax: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))

    remarks: Mapped[Optional[str]] = mapped_column(String(250))
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_draft: Mapped[bool] = mapped_column(Boolean, default=False)

    items = relationship("PurchaseReturnItem", back_populates="purchase_return", cascade="all, delete-orphan")


class PurchaseReturnItem(Base, PKMixin):
    __tablename__ = "purchase_return_items"

    return_id: Mapped[int] = mapped_column(ForeignKey("purchase_returns.id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    hsn: Mapped[Optional[str]] = mapped_column(String(20))
    qty: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS")
    rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    discount_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    taxable_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    purchase_return = relationship("PurchaseReturn", back_populates="items")