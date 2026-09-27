from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.receipt import Receipt
from app.models.fund_account import FundAccount
from app.models.party import Party
from app.schemas.receipt import ReceiptCreate, ReceiptOut
from app.services.ledger import apply_fund_account_delta, apply_party_balance_delta

router = APIRouter(prefix="/receipts", tags=["Receipts"])

VALID_TYPES = {"customer_receipt", "other_income", "loan_received", "owner_fund_addition"}


@router.get("", response_model=List[ReceiptOut])
def list_receipts(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    receipt_type: Optional[str] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = db.query(Receipt).filter(Receipt.company_id == company.id, Receipt.status != "draft")
    if date_from:
        query = query.filter(Receipt.receipt_date >= date_from)
    if date_to:
        query = query.filter(Receipt.receipt_date <= date_to)
    if receipt_type:
        query = query.filter(Receipt.receipt_type == receipt_type)
    return query.order_by(Receipt.receipt_date.desc(), Receipt.id.desc()).all()


@router.post("", response_model=ReceiptOut, status_code=201)
def create_receipt(payload: ReceiptCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    if payload.receipt_type not in VALID_TYPES:
        raise HTTPException(status_code=400, detail="अमान्य प्राप्ति प्रकार।")

    account = (
        db.query(FundAccount)
        .filter(FundAccount.id == payload.destination_account_id, FundAccount.company_id == company.id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="भुगतान का माध्यम (खाता) नहीं मिला।")

    party = None
    if payload.party_id:
        party = db.query(Party).filter(Party.id == payload.party_id, Party.company_id == company.id).first()

    receipt = Receipt(company_id=company.id, **payload.model_dump())
    db.add(receipt)

    if payload.status == "saved":
        # Money always comes IN to the chosen account.
        apply_fund_account_delta(db, account, payload.amount)

        # Effects per SCR-009 rules panel:
        #  - customer_receipt -> reduces the customer's outstanding (वकाया)
        #  - other_income -> P&L Other Income (tracked via receipt_type at report time)
        #  - loan_received -> Liability, not P&L (tracked via receipt_type at report time)
        #  - owner_fund_addition -> Capital Account, not P&L (tracked via receipt_type at report time)
        if payload.receipt_type == "customer_receipt" and party:
            apply_party_balance_delta(db, party, -Decimal(payload.amount))

    db.commit()
    db.refresh(receipt)
    return receipt
