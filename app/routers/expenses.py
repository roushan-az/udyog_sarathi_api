from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.fund_account import FundAccount
from app.models.expense import Expense
from app.schemas.expense import ExpenseCreate, ExpenseOut

router = APIRouter(prefix="/expenses", tags=["Expenses (SCR-008)"])


@router.get("", response_model=list[ExpenseOut])
def list_expenses(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(
        select(Expense).where(Expense.company_id == company.id).order_by(Expense.expense_date.desc())
    ).scalars().all()


@router.post("", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    acct = db.execute(
        select(FundAccount).where(FundAccount.id == payload.fund_account_id, FundAccount.company_id == company.id)
    ).scalar_one_or_none()
    if not acct:
        raise HTTPException(404, "चुना गया Cash/Bank खाता नहीं मिला।")

    if not payload.is_draft:
        if acct.current_balance < payload.amount:
            raise HTTPException(400, f"खाते में पर्याप्त शेष नहीं है (उपलब्ध: ₹ {acct.current_balance})।")
        acct.current_balance -= payload.amount

    exp = Expense(company_id=company.id, **payload.model_dump())
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return exp