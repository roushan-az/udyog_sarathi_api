from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.fund_account import FundAccount

router = APIRouter(prefix="/accounts", tags=["Fund Accounts (SCR-014)"])


class AccountCreate(BaseModel):
    name: str
    account_type: str = "bank"  # cash | bank
    account_number: Optional[str] = None
    ifsc: Optional[str] = None
    opening_balance: Decimal = Decimal("0.00")


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    account_type: str
    account_number: Optional[str] = None
    ifsc: Optional[str] = None
    current_balance: Decimal


@router.get("", response_model=list[AccountOut])
def list_accounts(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(select(FundAccount).where(FundAccount.company_id == company.id)).scalars().all()


@router.post("", response_model=AccountOut, status_code=201)
def create_account(payload: AccountCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    acct = FundAccount(
        company_id=company.id,
        **payload.model_dump(),
        current_balance=payload.opening_balance,
    )
    db.add(acct)
    db.commit()
    db.refresh(acct)
    return acct