from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.expense import Expense
from app.models.fund_account import FundAccount
from app.schemas.expense import ExpenseCreate, ExpenseOut
from app.services.ledger import apply_fund_account_delta

router = APIRouter(prefix="/expenses", tags=["Expenses"])

VALID_TYPES = {"operational", "capital", "personal"}


@router.get("", response_model=List[ExpenseOut])
def list_expenses(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    expense_type: Optional[str] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = db.query(Expense).filter(Expense.company_id == company.id, Expense.status != "draft")
    if date_from:
        query = query.filter(Expense.expense_date >= date_from)
    if date_to:
        query = query.filter(Expense.expense_date <= date_to)
    if expense_type:
        query = query.filter(Expense.expense_type == expense_type)
    return query.order_by(Expense.expense_date.desc(), Expense.id.desc()).all()


@router.post("", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    if payload.expense_type not in VALID_TYPES:
        raise HTTPException(status_code=400, detail="अमान्य खर्च प्रकार।")

    account = (
        db.query(FundAccount)
        .filter(FundAccount.id == payload.source_account_id, FundAccount.company_id == company.id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="भुगतान का माध्यम (खाता) नहीं मिला।")

    expense = Expense(company_id=company.id, **payload.model_dump())
    db.add(expense)

    # Effects per SCR-008 rules panel:
    #  - Operational -> P&L expense (tracked via query at report time)
    #  - Capital -> goes to Assets (tracked via expense_type at report time)
    #  - Personal -> Withdrawal ledger (never touches P&L or Assets)
    # In every case, money physically leaves the chosen Cash/Bank account now.
    if payload.status == "saved":
        apply_fund_account_delta(db, account, -payload.amount, allow_negative=False)

    db.commit()
    db.refresh(expense)
    return expense
