from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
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
from app.schemas.reports import ReportsResponse, ReportsSummary, ReportsQuickView

router = APIRouter(prefix="/reports", tags=["Reports"])


def _sum(db: Session, model, date_field, amount_field, cid, start, end, extra_filter=None):
    q = db.query(func.coalesce(func.sum(amount_field), 0)).filter(
        model.company_id == cid, date_field >= start, date_field <= end, model.status != "draft"
    )
    if extra_filter is not None:
        q = q.filter(extra_filter)
    return Decimal(q.scalar() or 0)


@router.get("", response_model=ReportsResponse)
def get_reports(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    today = date.today()
    date_from = date_from or today.replace(day=1)
    date_to = date_to or today
    cid = company.id

    total_sales = _sum(db, SalesBill, SalesBill.bill_date, SalesBill.grand_total, cid, date_from, date_to)
    total_purchase = _sum(db, PurchaseBill, PurchaseBill.bill_date, PurchaseBill.grand_total, cid, date_from, date_to)
    total_expense = _sum(db, Expense, Expense.expense_date, Expense.amount, cid, date_from, date_to)
    total_payment = _sum(db, Payment, Payment.payment_date, Payment.amount, cid, date_from, date_to)
    total_profit = total_sales - total_purchase
    net_profit = total_sales - total_purchase - total_expense

    # weekly buckets between date_from..date_to for the sales-vs-purchase line
    svp = []
    span_days = max((date_to - date_from).days, 1)
    step = max(span_days // 5, 1)
    cursor = date_from
    while cursor <= date_to:
        bucket_end = min(cursor + timedelta(days=step - 1), date_to)
        s = _sum(db, SalesBill, SalesBill.bill_date, SalesBill.grand_total, cid, cursor, bucket_end)
        p = _sum(db, PurchaseBill, PurchaseBill.bill_date, PurchaseBill.grand_total, cid, cursor, bucket_end)
        svp.append({"date": bucket_end.strftime("%d/%m"), "sales": float(s), "purchase": float(p)})
        cursor = bucket_end + timedelta(days=1)

    # expense breakup by type (operational / capital / personal)
    expense_rows = (
        db.query(Expense.expense_type, func.coalesce(func.sum(Expense.amount), 0))
        .filter(Expense.company_id == cid, Expense.expense_date >= date_from, Expense.expense_date <= date_to, Expense.status != "draft")
        .group_by(Expense.expense_type)
        .all()
    )
    type_labels = {"operational": "ऑपरेशनल खर्च", "capital": "पूंजीगत खर्च", "personal": "व्यक्तिगत निकासी"}
    expense_total = sum(float(v) for _, v in expense_rows) or 1
    expense_breakup = [
        {"name": type_labels.get(t, t), "value": round(float(v) / expense_total * 100, 1)} for t, v in expense_rows
    ]

    net_profit_trend = [
        {"label": "कुल बिक्री", "value": float(total_sales)},
        {"label": "कुल खर्च", "value": float(total_expense)},
        {"label": "शुद्ध लाभ", "value": float(net_profit)},
    ]

    quick_view = ReportsQuickView(
        sales_bills=db.query(func.count(SalesBill.id)).filter(SalesBill.company_id == cid, SalesBill.status != "draft").scalar() or 0,
        purchase_bills=db.query(func.count(PurchaseBill.id)).filter(PurchaseBill.company_id == cid, PurchaseBill.status != "draft").scalar() or 0,
        customers=db.query(func.count(Party.id)).filter(Party.company_id == cid, Party.party_type == "customer").scalar() or 0,
        suppliers=db.query(func.count(Party.id)).filter(Party.company_id == cid, Party.party_type == "supplier").scalar() or 0,
        products=db.query(func.count(Product.id)).filter(Product.company_id == cid).scalar() or 0,
    )

    return ReportsResponse(
        summary=ReportsSummary(
            total_sales=total_sales, total_purchase=total_purchase, total_profit=total_profit,
            total_payment=total_payment, total_expense=total_expense, net_profit=net_profit,
        ),
        sales_vs_purchase=svp,
        expense_breakup=expense_breakup,
        net_profit_trend=net_profit_trend,
        quick_view=quick_view,
    )
