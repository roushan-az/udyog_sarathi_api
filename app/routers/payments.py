from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.fund_account import FundAccount
from app.models.party import Party
from app.models.purchase_bill import PurchaseBill
from app.models.payment import Payment
from app.schemas.payment import PaymentCreate, PaymentOut

router = APIRouter(prefix="/payments", tags=["Payments (SCR-010)"])


@router.get("", response_model=list[PaymentOut])
def list_payments(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(
        select(Payment).where(Payment.company_id == company.id).order_by(Payment.payment_date.desc())
    ).scalars().all()


@router.post("", response_model=PaymentOut, status_code=201)
def create_payment(payload: PaymentCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    acct = db.execute(
        select(FundAccount).where(FundAccount.id == payload.fund_account_id, FundAccount.company_id == company.id)
    ).scalar_one_or_none()
    if not acct:
        raise HTTPException(404, "चुना गया Cash/Bank खाता नहीं मिला।")

    if not payload.is_draft:
        if acct.current_balance < payload.amount:
            raise HTTPException(400, f"खाते में पर्याप्त शेष नहीं है (उपलब्ध: ₹ {acct.current_balance})।")
        acct.current_balance -= payload.amount

        if payload.payment_type in ("supplier_payment", "customer_refund") and payload.party_id:
            party = db.get(Party, payload.party_id)
            if party and party.company_id == company.id:
                party.balance = max(Decimal("0.00"), party.balance - payload.amount)

        if payload.bill_id:
            bill = db.get(PurchaseBill, payload.bill_id)
            if bill and bill.company_id == company.id:
                bill.due_amount = max(Decimal("0.00"), bill.due_amount - payload.amount)

    pay = Payment(company_id=company.id, **payload.model_dump())
    db.add(pay)
    db.commit()
    db.refresh(pay)
    return pay