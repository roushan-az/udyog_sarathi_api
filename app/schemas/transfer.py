from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator


class TransferCreate(BaseModel):
    transfer_date: date
    from_account_id: int
    to_account_id: int
    transfer_type: str
    amount: Decimal = Field(..., gt=0)
    reference_no: Optional[str] = None
    remarks: Optional[str] = Field(default=None, max_length=150)
    attachment_url: Optional[str] = None
    is_draft: bool = False

    @model_validator(mode="after")
    def check_distinct_accounts(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("From और To एक जैसा नहीं हो सकता।")
        return self


class TransferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    transfer_date: date
    from_account_id: int
    to_account_id: int
    transfer_type: str
    amount: Decimal
    reference_no: Optional[str] = None
    is_draft: bool