from datetime import date
from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, Field


class PaymentCreate(BaseModel):
    payment_type: Literal["supplier_payment", "customer_refund", "salary", "other"]
    payment_date: date
    to_name: str = Field(..., min_length=1, max_length=200)
    party_id: Optional[int] = None
    bill_id: Optional[int] = None
    fund_account_id: int
    amount: Decimal = Field(..., gt=0)
    mode: Optional[str] = "Cash"
    reference_no: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    is_draft: bool = False


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    payment_type: str
    payment_date: date
    to_name: str
    fund_account_id: int
    amount: Decimal
    mode: Optional[str] = None
    reference_no: Optional[str] = None
    is_draft: bool