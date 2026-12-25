from datetime import date
from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    expense_type: Literal["operational", "capital", "personal"]
    expense_date: date
    category: str = Field(..., min_length=1, max_length=100)
    details: str = Field(..., min_length=1, max_length=250)
    payee: str = Field(..., min_length=1, max_length=150)
    fund_account_id: int
    amount: Decimal = Field(..., gt=0)
    attachment_url: Optional[str] = None
    note: Optional[str] = None
    is_draft: bool = False


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    expense_type: str
    expense_date: date
    category: str
    details: str
    payee: str
    fund_account_id: int
    amount: Decimal
    is_draft: bool