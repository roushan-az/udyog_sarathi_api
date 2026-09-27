from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ReceiptCreate(BaseModel):
    receipt_type: str  # customer_receipt | other_income | loan_received | owner_fund_addition
    receipt_date: date
    amount: Decimal
    party_id: Optional[int] = None
    received_from: Optional[str] = None
    destination_account_id: int
    mode_of_receipt: Optional[str] = None
    linked_bill_id: Optional[int] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None
    note: Optional[str] = None
    status: str = "saved"


class ReceiptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    receipt_type: str
    receipt_date: date
    amount: Decimal
    party_id: Optional[int] = None
    received_from: Optional[str] = None
    destination_account_id: int
    mode_of_receipt: Optional[str] = None
    status: str
