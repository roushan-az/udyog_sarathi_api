from datetime import date
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class PurchaseBillItemIn(BaseModel):
    product_id: Optional[int] = None
    product_name: str
    hsn_code: Optional[str] = None
    qty: Decimal
    unit: str = "PCS"
    rate: Decimal
    discount_pct: Decimal = Decimal(0)
    gst_pct: Decimal = Decimal(0)


class PurchaseBillItemOut(PurchaseBillItemIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    taxable_value: Decimal
    cgst: Decimal
    sgst: Decimal
    igst: Decimal
    cess: Decimal
    amount: Decimal


class PurchaseBillCreate(BaseModel):
    bill_no: Optional[str] = None
    bill_date: date
    bill_type: str = "tax_invoice"
    is_retail_b2c: bool = False

    party_id: Optional[int] = None
    supplier_name: str
    supplier_mobile: Optional[str] = None
    supplier_gstin: Optional[str] = None
    state: Optional[str] = None

    transport_name: Optional[str] = None
    eway_bill_no: Optional[str] = None
    vehicle_no: Optional[str] = None
    payment_mode: Optional[str] = None
    payment_terms: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    status: str = "saved"

    items: List[PurchaseBillItemIn]


class PurchaseBillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bill_no: str
    bill_date: date
    bill_type: str
    party_id: Optional[int] = None
    supplier_name: str
    supplier_mobile: Optional[str] = None
    supplier_gstin: Optional[str] = None
    taxable_value: Decimal
    total_cgst: Decimal
    total_sgst: Decimal
    total_igst: Decimal
    total_cess: Decimal
    grand_total: Decimal
    status: str
    items: List[PurchaseBillItemOut] = []


class PurchaseReturnItemIn(BaseModel):
    product_id: Optional[int] = None
    product_name: str
    qty: Decimal
    rate: Decimal = Decimal(0)


class PurchaseReturnCreate(BaseModel):
    original_bill_id: Optional[int] = None
    original_bill_no: Optional[str] = None
    debit_note_no: Optional[str] = None
    return_date: date
    reason: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    items: List[PurchaseReturnItemIn]


class PurchaseReturnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    original_bill_no: Optional[str] = None
    debit_note_no: Optional[str] = None
    return_date: date
    reason: Optional[str] = None
    total_qty: Decimal
    total_amount: Decimal
