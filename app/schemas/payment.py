from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PaymentCreate(BaseModel):
    payment_type: str  # supplier_payment | customer_refund | salary_payment | other_payment
    payment_date: date
    amount: Decimal
    party_id: Optional[int] = None
    paid_to: Optional[str] = None
    source_account_id: int
    mode_of_payment: Optional[str] = None
    linked_bill_id: Optional[int] = None
    reference_no: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    status: str = "saved"


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    payment_type: str
    payment_date: date
    amount: Decimal
    party_id: Optional[int] = None
    paid_to: Optional[str] = None
    source_account_id: int
    mode_of_payment: Optional[str] = None
    status: str
