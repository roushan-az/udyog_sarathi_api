from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.fund_account import FundAccount
from app.models.cash_bank_transfer import CashBankTransfer
from app.schemas.transfer import TransferCreate, TransferOut

router = APIRouter(prefix="/transfers", tags=["Cash & Bank Transfer (SCR-011)"])


@router.get("", response_model=list[TransferOut])
def list_transfers(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(
        select(CashBankTransfer).where(CashBankTransfer.company_id == company.id).order_by(CashBankTransfer.transfer_date.desc())
    ).scalars().all()


@router.post("", response_model=TransferOut, status_code=201)
def create_transfer(payload: TransferCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    src = db.execute(
        select(FundAccount).where(FundAccount.id == payload.from_account_id, FundAccount.company_id == company.id)
    ).scalar_one_or_none()
    dst = db.execute(
        select(FundAccount).where(FundAccount.id == payload.to_account_id, FundAccount.company_id == company.id)
    ).scalar_one_or_none()

    if not src or not dst:
        raise HTTPException(404, "From या To खाता नहीं मिला।")

    if not payload.is_draft:
        if src.current_balance < payload.amount:
            raise HTTPException(400, f"स्रोत खाते में पर्याप्त शेष नहीं है (उपलब्ध: ₹ {src.current_balance})।")
        src.current_balance -= payload.amount
        dst.current_balance += payload.amount

    trf = CashBankTransfer(company_id=company.id, **payload.model_dump())
    db.add(trf)
    db.commit()
    db.refresh(trf)
    return trf