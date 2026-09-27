from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.payment import Payment
from app.models.fund_account import FundAccount
from app.models.party import Party
from app.schemas.payment import PaymentCreate, PaymentOut
from app.services.ledger import apply_fund_account_delta, apply_party_balance_delta

router = APIRouter(prefix="/payments", tags=["Payments"])

VALID_TYPES = {"supplier_payment", "customer_refund", "salary_payment", "other_payment"}


@router.get("", response_model=List[PaymentOut])
def list_payments(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    payment_type: Optional[str] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = db.query(Payment).filter(Payment.company_id == company.id, Payment.status != "draft")
    if date_from:
        query = query.filter(Payment.payment_date >= date_from)
    if date_to:
        query = query.filter(Payment.payment_date <= date_to)
    if payment_type:
        query = query.filter(Payment.payment_type == payment_type)
    return query.order_by(Payment.payment_date.desc(), Payment.id.desc()).all()


@router.post("", response_model=PaymentOut, status_code=201)
def create_payment(payload: PaymentCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    if payload.payment_type not in VALID_TYPES:
        raise HTTPException(status_code=400, detail="अमान्य भुगतान प्रकार।")

    account = (
        db.query(FundAccount)
        .filter(FundAccount.id == payload.source_account_id, FundAccount.company_id == company.id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="भुगतान का माध्यम (खाता) नहीं मिला।")

    party = None
    if payload.party_id:
        party = db.query(Party).filter(Party.id == payload.party_id, Party.company_id == company.id).first()

    payment = Payment(company_id=company.id, **payload.model_dump())
    db.add(payment)

    if payload.status == "saved":
        # Money always goes OUT of the chosen account (SCR-010 note: "यह स्क्रीन पैसा बाहर जाने के लिए है").
        apply_fund_account_delta(db, account, -payload.amount, allow_negative=False)

        # Effects per SCR-010 rules panel:
        #  - supplier_payment -> reduces supplier's outstanding (देय)
        #  - customer_refund -> reduces customer's outstanding (वकाया)
        #  - salary_payment -> P&L Salary Expense (tracked via payment_type at report time)
        #  - other_payment -> related Expense account (tracked via payment_type at report time)
        if payload.payment_type in ("supplier_payment", "customer_refund") and party:
            apply_party_balance_delta(db, party, -Decimal(payload.amount))

    db.commit()
    db.refresh(payment)
    return payment
