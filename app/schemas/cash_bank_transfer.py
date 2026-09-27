from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, model_validator


class CashBankTransferCreate(BaseModel):
    transfer_date: date
    from_account_id: int
    to_account_id: int
    amount: Decimal
    transfer_type: str
    reference_no: Optional[str] = None
    remarks: Optional[str] = None
    attachment_url: Optional[str] = None

    @model_validator(mode="after")
    def check_accounts_differ(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("From और To एक जैसा नहीं हो सकता।")
        return self


class CashBankTransferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    transfer_date: date
    from_account_id: int
    to_account_id: int
    amount: Decimal
    transfer_type: str
    reference_no: Optional[str] = None
