from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class FundAccountCreate(BaseModel):
    account_type: str  # cash | bank
    name: str
    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    ifsc: Optional[str] = None
    upi_qr_url: Optional[str] = None
    is_default: bool = False
    opening_balance: Decimal = Decimal(0)


class FundAccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_type: str
    name: str
    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    ifsc: Optional[str] = None
    is_default: bool
    balance: Decimal
