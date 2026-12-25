from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Date, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class SalesBill(Base, PKMixin, TimestampMixin):
    __tablename__ = "sales_bills"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))

    bill_no: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    bill_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    bill_type: Mapped[str] = mapped_column(String(40), default="Tax Invoice (GST)")

    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    customer_mobile: Mapped[Optional[str]] = mapped_column(String(15))
    customer_gstin: Mapped[Optional[str]] = mapped_column(String(15))
    place_of_supply: Mapped[str] = mapped_column(String(80), nullable=False)

    taxable_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_tax: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    due_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))

    transport_details: Mapped[Optional[str]] = mapped_column(String(300))
    eway_bill_no: Mapped[Optional[str]] = mapped_column(String(50))
    remarks: Mapped[Optional[str]] = mapped_column(String(250))
    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_draft: Mapped[bool] = mapped_column(Boolean, default=False)

    items = relationship("SalesBillItem", back_populates="bill", cascade="all, delete-orphan")


class SalesBillItem(Base, PKMixin):
    __tablename__ = "sales_bill_items"

    bill_id: Mapped[int] = mapped_column(ForeignKey("sales_bills.id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    hsn: Mapped[Optional[str]] = mapped_column(String(20))
    qty: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS")
    rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("18.00"))
    taxable_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))

    bill = relationship("SalesBill", back_populates="items")


class SalesReturn(Base, PKMixin, TimestampMixin):
    __tablename__ = "sales_returns"

    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False)
    original_bill_id: Mapped[Optional[int]] = mapped_column(ForeignKey("sales_bills.id", ondelete="SET NULL"))
    party_id: Mapped[Optional[int]] = mapped_column(ForeignKey("parties.id", ondelete="SET NULL"))

    return_mode: Mapped[str] = mapped_column(String(30), default="Credit Note")  # Credit Note | Sales Return
    original_invoice_no: Mapped[str] = mapped_column(String(50), nullable=False)
    original_invoice_date: Mapped[Optional[date]] = mapped_column(Date)
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    return_no: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    return_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    reason: Mapped[str] = mapped_column(String(150), nullable=False)
    other_reason: Mapped[Optional[str]] = mapped_column(String(250))

    taxable_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_tax: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))

    attachment_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_draft: Mapped[bool] = mapped_column(Boolean, default=False)

    items = relationship("SalesReturnItem", back_populates="sales_return", cascade="all, delete-orphan")


class SalesReturnItem(Base, PKMixin):
    __tablename__ = "sales_return_items"

    return_id: Mapped[int] = mapped_column(ForeignKey("sales_returns.id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[Optional[int]] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    hsn: Mapped[Optional[str]] = mapped_column(String(20))
    qty: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS")
    rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"))
    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("18.00"))
    taxable_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    net_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    sales_return = relationship("SalesReturn", back_populates="items")