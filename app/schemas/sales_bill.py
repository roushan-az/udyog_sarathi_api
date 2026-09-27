from datetime import date
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class SalesBillItemIn(BaseModel):
    product_id: Optional[int] = None
    product_name: str
    hsn_code: Optional[str] = None
    qty: Decimal
    unit: str = "PCS"
    rate: Decimal
    discount_pct: Decimal = Decimal(0)
    gst_pct: Decimal = Decimal(0)


class SalesBillItemOut(SalesBillItemIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    taxable_value: Decimal
    cgst: Decimal
    sgst: Decimal
    igst: Decimal
    cess: Decimal
    amount: Decimal


class SalesBillCreate(BaseModel):
    bill_no: Optional[str] = None  # auto-generated if omitted
    bill_date: date
    bill_type: str = "tax_invoice"

    party_id: Optional[int] = None
    party_name: str
    party_mobile: Optional[str] = None
    party_gstin: Optional[str] = None
    place_of_supply: Optional[str] = None

    transport_name: Optional[str] = None
    vehicle_no: Optional[str] = None
    eway_bill_no: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    status: str = "saved"  # draft | saved

    items: List[SalesBillItemIn]


class SalesBillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bill_no: str
    bill_date: date
    bill_type: str
    party_id: Optional[int] = None
    party_name: str
    party_mobile: Optional[str] = None
    party_gstin: Optional[str] = None
    taxable_value: Decimal
    total_cgst: Decimal
    total_sgst: Decimal
    total_igst: Decimal
    total_cess: Decimal
    grand_total: Decimal
    status: str
    items: List[SalesBillItemOut] = []


class SalesReturnItemIn(BaseModel):
    product_id: Optional[int] = None
    product_name: str
    qty: Decimal
    rate: Decimal = Decimal(0)


class SalesReturnCreate(BaseModel):
    original_bill_id: Optional[int] = None
    original_bill_no: Optional[str] = None
    return_mode: str = "credit_note"  # credit_note | sales_return
    credit_note_no: Optional[str] = None
    return_date: date
    reason: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    items: List[SalesReturnItemIn]


class SalesReturnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    original_bill_no: Optional[str] = None
    return_mode: str
    credit_note_no: Optional[str] = None
    return_date: date
    reason: Optional[str] = None
    total_qty: Decimal
    total_amount: Decimal
