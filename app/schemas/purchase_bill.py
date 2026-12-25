from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class PurchaseItemIn(BaseModel):
    product_id: Optional[int] = None
    name: str
    hsn: Optional[str] = None
    qty: Decimal = Field(..., gt=0)
    unit: str = "PCS"
    rate: Decimal = Field(..., ge=0)
    discount_pct: Decimal = Decimal("0.00")


class PurchaseBillCreate(BaseModel):
    party_id: Optional[int] = None
    bill_no: str
    bill_date: date
    bill_type: str = "Tax Invoice"
    purchase_type: str = "Taxable Purchase"
    is_retail: bool = False
    supplier_name: str
    supplier_mobile: Optional[str] = None
    supplier_gstin: Optional[str] = None
    supplier_state: str
    gst_rate: Decimal = Decimal("18.00")
    transport_name: Optional[str] = None
    eway_bill_no: Optional[str] = None
    vehicle_no: Optional[str] = None
    payment_method: str = "Bank Transfer"
    payment_term: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    is_draft: bool = False
    items: list[PurchaseItemIn] = Field(..., min_length=1)


class PurchaseBillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bill_no: str
    bill_date: date
    supplier_name: str
    taxable_amount: Decimal
    cgst: Decimal
    sgst: Decimal
    igst: Decimal
    total_tax: Decimal
    total_amount: Decimal
    due_amount: Decimal
    is_draft: bool


class PurchaseReturnCreate(BaseModel):
    original_bill_no: str
    original_bill_date: Optional[date] = None
    supplier_name: str
    debit_note_no: str
    return_date: date
    reason: Optional[str] = None
    gst_rate: Decimal = Decimal("18.00")
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    is_draft: bool = False
    items: list[PurchaseItemIn] = Field(..., min_length=1)


class PurchaseReturnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    debit_note_no: str
    original_bill_no: str
    return_date: date
    supplier_name: str
    taxable_amount: Decimal
    total_tax: Decimal
    total_amount: Decimal
    is_draft: bool