from datetime import date
from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.sales_bill import SalesBill
from app.models.purchase_bill import PurchaseBill
from app.models.expense import Expense
from app.models.payment import Payment
from app.models.party import Party
from app.models.product import Product

router = APIRouter(prefix="/reports", tags=["Reports (SCR-013)"])


@router.get("/overview")
def get_reports_overview(
    from_date: Optional[date] = Query(default=None),
    to_date: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    today = date.today()
    start = from_date or today.replace(day=1)
    end = to_date or today

    total_sales, sales_bills_cnt = db.execute(
        select(func.coalesce(func.sum(SalesBill.total_amount), 0), func.count(SalesBill.id))
        .where(SalesBill.company_id == company.id, SalesBill.bill_date.between(start, end), SalesBill.is_draft.is_(False))
    ).one()

    total_purchase, purchase_bills_cnt = db.execute(
        select(func.coalesce(func.sum(PurchaseBill.total_amount), 0), func.count(PurchaseBill.id))
        .where(PurchaseBill.company_id == company.id, PurchaseBill.bill_date.between(start, end), PurchaseBill.is_draft.is_(False))
    ).one()

    total_payment = db.execute(
        select(func.coalesce(func.sum(Payment.amount), 0))
        .where(Payment.company_id == company.id, Payment.payment_date.between(start, end), Payment.is_draft.is_(False))
    ).scalar_one()

    total_expense = db.execute(
        select(func.coalesce(func.sum(Expense.amount), 0))
        .where(
            Expense.company_id == company.id,
            Expense.expense_date.between(start, end),
            Expense.expense_type == "operational",
            Expense.is_draft.is_(False),
        )
    ).scalar_one()

    # Expense category breakup for PieChart
    exp_rows = db.execute(
        select(Expense.category, func.sum(Expense.amount))
        .where(Expense.company_id == company.id, Expense.expense_date.between(start, end), Expense.is_draft.is_(False))
        .group_by(Expense.category)
    ).all()

    gross_profit = total_sales - total_purchase
    net_profit = gross_profit - total_expense

    customers_cnt = db.execute(
        select(func.count(Party.id)).where(Party.company_id == company.id, Party.party_type == "ग्राहक")
    ).scalar_one()
    suppliers_cnt = db.execute(
        select(func.count(Party.id)).where(Party.company_id == company.id, Party.party_type == "सप्लायर")
    ).scalar_one()
    products_cnt = db.execute(
        select(func.count(Product.id)).where(Product.company_id == company.id)
    ).scalar_one()

    return {
        "summary": {
            "total_sales": total_sales,
            "total_purchase": total_purchase,
            "total_profit": gross_profit,
            "total_payment": total_payment,
            "total_expense": total_expense,
            "net_profit": net_profit,
        },
        "expense_breakup": [{"name": cat, "amount": amt} for cat, amt in exp_rows],
        "quick_view_summary": {
            "sales_bills": sales_bills_cnt,
            "purchase_bills": purchase_bills_cnt,
            "customers": customers_cnt,
            "suppliers": suppliers_cnt,
            "products": products_cnt,
        },
    }