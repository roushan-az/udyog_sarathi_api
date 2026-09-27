from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PartyCreate(BaseModel):
    name: str
    party_type: str  # customer | supplier
    mobile: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    address: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    credit_period_days: Optional[int] = 0
    opening_balance: Decimal = Decimal(0)
    status: str = "active"


class PartyUpdate(BaseModel):
    name: Optional[str] = None
    mobile: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    address: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    credit_period_days: Optional[int] = None
    status: Optional[str] = None


class PartyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    party_type: str
    mobile: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    balance: Decimal
    status: str


class PartySummary(BaseModel):
    total: int
    customers: int
    suppliers: int
    inactive: int
    total_receivable: Decimal
    total_payable: Decimal
