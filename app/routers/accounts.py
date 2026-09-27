from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.fund_account import FundAccount
from app.schemas.fund_account import FundAccountCreate, FundAccountOut

router = APIRouter(prefix="/accounts", tags=["Fund Accounts"])


@router.get("", response_model=List[FundAccountOut])
def list_accounts(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.query(FundAccount).filter(FundAccount.company_id == company.id).order_by(FundAccount.account_type).all()


@router.post("", response_model=FundAccountOut, status_code=201)
def create_account(
    payload: FundAccountCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    if payload.account_type not in ("cash", "bank"):
        raise HTTPException(status_code=400, detail="अमान्य खाता प्रकार।")
    if payload.is_default:
        db.query(FundAccount).filter(FundAccount.company_id == company.id).update({"is_default": False})

    account = FundAccount(
        company_id=company.id,
        balance=payload.opening_balance,
        **payload.model_dump(),
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account
