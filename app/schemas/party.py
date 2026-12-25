from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class PartyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    party_type: str  # ग्राहक | सप्लायर
    mobile: Optional[str] = None
    place: Optional[str] = None
    state: Optional[str] = None
    gstin: Optional[str] = None
    balance: Decimal = Decimal("0.00")
    status: str = "सक्रिय"


class PartyUpdate(BaseModel):
    name: Optional[str] = None
    party_type: Optional[str] = None
    mobile: Optional[str] = None
    place: Optional[str] = None
    state: Optional[str] = None
    gstin: Optional[str] = None
    status: Optional[str] = None


class PartyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    party_type: str
    mobile: Optional[str] = None
    place: Optional[str] = None
    state: Optional[str] = None
    gstin: Optional[str] = None
    ledger_type: str
    balance: Decimal
    status: str


class PartyListResponse(BaseModel):
    summary: dict
    items: list[PartyOut]
    total: int