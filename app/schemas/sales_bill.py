from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class SalesItemIn(BaseModel):
    product_id: Optional[int] = None
    name: str
    hsn: Optional[str] = None
    qty: Decimal = Field(..., gt=0)
    unit: str = "PCS"
    rate: Decimal = Field(..., ge=0)
    gst_rate: Decimal = Decimal("18.00")
    discount: Decimal = Decimal("0.00")


class SalesBillCreate(BaseModel):
    party_id: Optional[int] = None
    bill_no: str
    bill_date: date
    bill_type: str = "Tax Invoice (GST)"
    customer_name: str
    customer_mobile: Optional[str] = None
    customer_gstin: Optional[str] = None
    place_of_supply: str
    transport_details: Optional[str] = None
    eway_bill_no: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    is_draft: bool = False
    items: list[SalesItemIn] = Field(..., min_length=1)


class SalesBillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bill_no: str
    bill_date: date
    bill_type: str
    customer_name: str
    place_of_supply: str
    taxable_amount: Decimal
    cgst: Decimal
    sgst: Decimal
    igst: Decimal
    total_tax: Decimal
    total_amount: Decimal
    due_amount: Decimal
    is_draft: bool


class SalesReturnCreate(BaseModel):
    return_mode: str = "Credit Note"
    original_invoice_no: str
    original_invoice_date: Optional[date] = None
    customer_name: str
    return_no: str
    return_date: date
    reason: str
    other_reason: Optional[str] = None
    attachment_url: Optional[str] = None
    is_draft: bool = False
    items: list[SalesItemIn] = Field(..., min_length=1)


class SalesReturnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    return_no: str
    original_invoice_no: str
    return_date: date
    customer_name: str
    taxable_amount: Decimal
    total_tax: Decimal
    total_amount: Decimal
    is_draft: bool