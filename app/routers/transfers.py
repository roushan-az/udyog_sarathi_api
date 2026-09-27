from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.cash_bank_transfer import CashBankTransfer
from app.models.fund_account import FundAccount
from app.schemas.cash_bank_transfer import CashBankTransferCreate, CashBankTransferOut
from app.services.ledger import apply_fund_account_delta

router = APIRouter(prefix="/cash-bank-transfers", tags=["Cash & Bank Transfers"])

VALID_TYPES = {"cash_deposit", "cash_withdrawal", "bank_transfer", "cheque_deposit", "cheque_withdrawal"}


@router.get("", response_model=List[CashBankTransferOut])
def list_transfers(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = db.query(CashBankTransfer).filter(CashBankTransfer.company_id == company.id)
    if date_from:
        query = query.filter(CashBankTransfer.transfer_date >= date_from)
    if date_to:
        query = query.filter(CashBankTransfer.transfer_date <= date_to)
    return query.order_by(CashBankTransfer.transfer_date.desc(), CashBankTransfer.id.desc()).all()


@router.post("", response_model=CashBankTransferOut, status_code=201)
def create_transfer(
    payload: CashBankTransferCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    if payload.transfer_type not in VALID_TYPES:
        raise HTTPException(status_code=400, detail="अमान्य स्थानांतरण प्रकार।")
    if payload.from_account_id == payload.to_account_id:
        raise HTTPException(status_code=400, detail="From और To एक जैसा नहीं हो सकता।")

    from_account = (
        db.query(FundAccount)
        .filter(FundAccount.id == payload.from_account_id, FundAccount.company_id == company.id)
        .first()
    )
    to_account = (
        db.query(FundAccount)
        .filter(FundAccount.id == payload.to_account_id, FundAccount.company_id == company.id)
        .first()
    )
    if not from_account or not to_account:
        raise HTTPException(status_code=404, detail="खाता नहीं मिला।")

    transfer = CashBankTransfer(company_id=company.id, **payload.model_dump())
    db.add(transfer)

    # Pure transfer: no income, no expense, no P&L impact — only balances move.
    apply_fund_account_delta(db, from_account, -payload.amount, allow_negative=False)
    apply_fund_account_delta(db, to_account, payload.amount)

    db.commit()
    db.refresh(transfer)
    return transfer
