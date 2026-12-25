from datetime import date
from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, Field


class ReceiptCreate(BaseModel):
    receipt_type: Literal["customer_receipt", "other_income", "loan_received", "owner_fund"]
    receipt_date: date
    from_name: str = Field(..., min_length=1, max_length=200)
    party_id: Optional[int] = None
    fund_account_id: int
    amount: Decimal = Field(..., gt=0)
    mode: Optional[str] = "Cash"
    remarks: Optional[str] = None
    note: Optional[str] = None
    attachment_url: Optional[str] = None
    is_draft: bool = False


class ReceiptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    receipt_type: str
    receipt_date: date
    from_name: str
    fund_account_id: int
    amount: Decimal
    mode: Optional[str] = None
    is_draft: bool