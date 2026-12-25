from datetime import date, timedelta
from decimal import Decimal
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.purchase_bill import PurchaseBill
from app.models.expense import Expense
from app.models.receipt import Receipt
from app.models.payment import Payment
from app.models.sales_bill import SalesBill

router = APIRouter(prefix="/dashboard", tags=["Dashboard (SCR-003)"])


@router.get("")
def get_dashboard(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    today = date.today()
    month_start = today.replace(day=1)

    # Today's Purchase & Expense (SalesBill aggregation plugs in identically once added)
    today_purchase_amt, today_purchase_cnt = db.execute(
        select(func.coalesce(func.sum(PurchaseBill.total_amount), 0), func.count(PurchaseBill.id))
        .where(PurchaseBill.company_id == company.id, PurchaseBill.bill_date == today, PurchaseBill.is_draft.is_(False))
    ).one()

    today_expense_amt, today_expense_cnt = db.execute(
        select(func.coalesce(func.sum(Expense.amount), 0), func.count(Expense.id))
        .where(Expense.company_id == company.id, Expense.expense_date == today, Expense.is_draft.is_(False))
    ).one()

    # Month Summary
    month_purchase = db.execute(
        select(func.coalesce(func.sum(PurchaseBill.total_amount), 0))
        .where(PurchaseBill.company_id == company.id, PurchaseBill.bill_date >= month_start, PurchaseBill.is_draft.is_(False))
    ).scalar_one()

    month_expense = db.execute(
        select(func.coalesce(func.sum(Expense.amount), 0))
        .where(
            Expense.company_id == company.id,
            Expense.expense_date >= month_start,
            Expense.expense_type == "operational",
            Expense.is_draft.is_(False),
        )
    ).scalar_one()

    # Pending purchase bills reminder
    pending_pb_cnt, pending_pb_amt = db.execute(
        select(func.count(PurchaseBill.id), func.coalesce(func.sum(PurchaseBill.due_amount), 0))
        .where(PurchaseBill.company_id == company.id, PurchaseBill.due_amount > 0, PurchaseBill.is_draft.is_(False))
    ).one()

    # Sales Bill
    today_sales_amt, today_sales_cnt = db.execute(
        select(func.coalesce(func.sum(SalesBill.total_amount), 0), func.count(SalesBill.id))
        .where(SalesBill.company_id == company.id, SalesBill.bill_date == today, SalesBill.is_draft.is_(False))
    ).one()

    month_sales = db.execute(
        select(func.coalesce(func.sum(SalesBill.total_amount), 0))
        .where(SalesBill.company_id == company.id, SalesBill.bill_date >= month_start, SalesBill.is_draft.is_(False))
    ).scalar_one()

    pending_sb_cnt, pending_sb_amt = db.execute(
        select(func.count(SalesBill.id), func.coalesce(func.sum(SalesBill.due_amount), 0))
        .where(SalesBill.company_id == company.id, SalesBill.due_amount > 0, SalesBill.is_draft.is_(False))
    ).one()

    # Recent activity feed (latest 5 across purchase, expense, receipt, payment)
    recent_purchases = db.execute(
        select(PurchaseBill).where(PurchaseBill.company_id == company.id, PurchaseBill.bill_date == today).limit(5)
    ).scalars().all()
    recent_expenses = db.execute(
        select(Expense).where(Expense.company_id == company.id, Expense.expense_date == today).limit(5)
    ).scalars().all()
    recent_receipts = db.execute(
        select(Receipt).where(Receipt.company_id == company.id, Receipt.receipt_date == today).limit(5)
    ).scalars().all()
    recent_payments = db.execute(
        select(Payment).where(Payment.company_id == company.id, Payment.payment_date == today).limit(5)
    ).scalars().all()

    activity = (
        [{"type": "खरीद", "desc": b.supplier_name, "ref": b.bill_no, "amount": b.total_amount, "color": "green"} for b in recent_purchases]
        + [{"type": "खर्च", "desc": e.category, "ref": f"EXP-{e.id}", "amount": e.amount, "color": "orange"} for e in recent_expenses]
        + [{"type": "प्राप्ति", "desc": r.from_name, "ref": f"REC-{r.id}", "amount": r.amount, "color": "purple"} for r in recent_receipts]
        + [{"type": "भुगतान", "desc": p.to_name, "ref": f"PAY-{p.id}", "amount": p.amount, "color": "sky"} for p in recent_payments]
    )

    return {
        "today_stats": {
            "today_sales": {"amount": Decimal("0.00"), "count": 0},
            "today_purchase": {"amount": today_purchase_amt, "count": today_purchase_cnt},
            "today_expense": {"amount": today_expense_amt, "count": today_expense_cnt},
            "today_profit": {"amount": Decimal("0.00") - today_expense_amt, "label": "आज"},
        },
        "month_summary": {
            "total_sales": Decimal("0.00"),
            "total_purchase": month_purchase,
            "total_expense": month_expense,
            "total_profit": Decimal("0.00") - month_purchase - month_expense,
        },
        "today_activity": activity[:10],
        "reminders": {
            "pending_purchase_bills": {"count": pending_pb_cnt, "amount": pending_pb_amt},
            "license_valid_until": company.license_valid_until,
        },
    }