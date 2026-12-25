from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.fund_account import FundAccount
from app.models.party import Party
from app.models.receipt import Receipt
from app.schemas.receipt import ReceiptCreate, ReceiptOut

router = APIRouter(prefix="/receipts", tags=["Receipts (SCR-009)"])


@router.get("", response_model=list[ReceiptOut])
def list_receipts(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(
        select(Receipt).where(Receipt.company_id == company.id).order_by(Receipt.receipt_date.desc())
    ).scalars().all()


@router.post("", response_model=ReceiptOut, status_code=201)
def create_receipt(payload: ReceiptCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    acct = db.execute(
        select(FundAccount).where(FundAccount.id == payload.fund_account_id, FundAccount.company_id == company.id)
    ).scalar_one_or_none()
    if not acct:
        raise HTTPException(404, "चुना गया Cash/Bank खाता नहीं मिला।")

    if not payload.is_draft:
        acct.current_balance += payload.amount
        if payload.receipt_type == "customer_receipt" and payload.party_id:
            party = db.get(Party, payload.party_id)
            if party and party.company_id == company.id:
                party.balance = max(Decimal("0.00"), party.balance - payload.amount)

    rec = Receipt(company_id=company.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec