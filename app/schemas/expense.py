from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ExpenseCreate(BaseModel):
    expense_type: str  # operational | capital | personal
    category: str
    expense_date: date
    description: str
    paid_to: Optional[str] = None
    source_account_id: int
    amount: Decimal
    attachment_url: Optional[str] = None
    note: Optional[str] = None
    status: str = "saved"  # draft | saved


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    expense_type: str
    category: str
    expense_date: date
    description: str
    paid_to: Optional[str] = None
    source_account_id: int
    amount: Decimal
    status: str
