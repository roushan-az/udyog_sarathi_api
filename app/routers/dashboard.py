from datetime import date, datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.sales_bill import SalesBill
from app.models.purchase_bill import PurchaseBill
from app.models.expense import Expense
from app.models.receipt import Receipt
from app.models.payment import Payment
from app.models.party import Party
from app.schemas.dashboard import DashboardResponse, StatBlock, ActivityItem, ReminderItem

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _month_start(d: date) -> date:
    return d.replace(day=1)


@router.get("", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    today = date.today()
    month_start = _month_start(today)
    cid = company.id

    def sum_and_count(model, date_field, amount_field, day):
        q = db.query(func.coalesce(func.sum(amount_field), 0), func.count()).filter(
            model.company_id == cid, date_field == day, model.status != "draft"
        )
        total, count = q.first()
        return Decimal(total), count

    today_sales_amt, today_sales_cnt = sum_and_count(SalesBill, SalesBill.bill_date, SalesBill.grand_total, today)
    today_purchase_amt, today_purchase_cnt = sum_and_count(PurchaseBill, PurchaseBill.bill_date, PurchaseBill.grand_total, today)
    today_expense_amt, today_expense_cnt = sum_and_count(Expense, Expense.expense_date, Expense.amount, today)

    def month_sum(model, date_field, amount_field):
        return Decimal(
            db.query(func.coalesce(func.sum(amount_field), 0))
            .filter(model.company_id == cid, date_field >= month_start, date_field <= today, model.status != "draft")
            .scalar()
            or 0
        )

    month_sales = month_sum(SalesBill, SalesBill.bill_date, SalesBill.grand_total)
    month_purchase = month_sum(PurchaseBill, PurchaseBill.bill_date, PurchaseBill.grand_total)
    month_expense = month_sum(Expense, Expense.expense_date, Expense.amount)
    month_profit = month_sales - month_purchase - month_expense
    today_profit = today_sales_amt - today_purchase_amt - today_expense_amt

    # Today's activity feed: latest entries across all transaction types
    activity: list[ActivityItem] = []
    for b in db.query(SalesBill).filter(SalesBill.company_id == cid, SalesBill.bill_date == today).order_by(SalesBill.created_at.desc()).limit(5):
        activity.append(ActivityItem(type="बिक्री", desc="बिक्री बिल बनाया", ref=b.bill_no, amount=b.grand_total, time=b.created_at.strftime("%I:%M %p"), color="blue"))
    for b in db.query(PurchaseBill).filter(PurchaseBill.company_id == cid, PurchaseBill.bill_date == today).order_by(PurchaseBill.created_at.desc()).limit(5):
        activity.append(ActivityItem(type="खरीद", desc="खरीद बिल बनाया", ref=b.bill_no, amount=b.grand_total, time=b.created_at.strftime("%I:%M %p"), color="green"))
    for e in db.query(Expense).filter(Expense.company_id == cid, Expense.expense_date == today).order_by(Expense.created_at.desc()).limit(5):
        activity.append(ActivityItem(type="खर्च", desc="खर्च जोड़ा", ref=f"EXP-{e.id:05d}", amount=e.amount, time=e.created_at.strftime("%I:%M %p"), color="orange"))
    for r in db.query(Receipt).filter(Receipt.company_id == cid, Receipt.receipt_date == today).order_by(Receipt.created_at.desc()).limit(5):
        activity.append(ActivityItem(type="रसीद", desc="ग्राहक से रसीद प्राप्त", ref=f"REC-{r.id:05d}", amount=r.amount, time=r.created_at.strftime("%I:%M %p"), color="purple"))
    for p in db.query(Payment).filter(Payment.company_id == cid, Payment.payment_date == today).order_by(Payment.created_at.desc()).limit(5):
        activity.append(ActivityItem(type="भुगतान", desc="आपूर्तिकर्ता को भुगतान", ref=f"PAY-{p.id:05d}", amount=p.amount, time=p.created_at.strftime("%I:%M %p"), color="sky"))
    activity.sort(key=lambda a: a.time, reverse=True)

    # Sales vs purchase over the last 5 weeks (for the dashboard line chart)
    svp = []
    for i in range(4, -1, -1):
        week_end = today - timedelta(days=7 * i)
        week_start = week_end - timedelta(days=6)
        s = month_sum_range(db, SalesBill, SalesBill.bill_date, SalesBill.grand_total, cid, week_start, week_end)
        p = month_sum_range(db, PurchaseBill, PurchaseBill.bill_date, PurchaseBill.grand_total, cid, week_start, week_end)
        svp.append({"date": week_end.strftime("%d/%m"), "sales": float(s), "purchase": float(p)})

    # Reminders: overdue supplier payments, overdue customer collections, license expiry
    reminders: list[ReminderItem] = []
    payable_parties = db.query(Party).filter(Party.company_id == cid, Party.party_type == "supplier", Party.balance > 0).all()
    if payable_parties:
        total = sum(p.balance for p in payable_parties)
        reminders.append(ReminderItem(text=f"{len(payable_parties)} सप्लायर को भुगतान शेष है", sub=f"कुल राशि: ₹ {total:,.0f}", tone="warn"))
    receivable_parties = db.query(Party).filter(Party.company_id == cid, Party.party_type == "customer", Party.balance > 0).all()
    if receivable_parties:
        total = sum(p.balance for p in receivable_parties)
        reminders.append(ReminderItem(text=f"{len(receivable_parties)} ग्राहकों से प्राप्ति शेष है", sub=f"कुल राशि: ₹ {total:,.0f}", tone="warn"))
    if company.license_valid_until:
        reminders.append(ReminderItem(text=f"License {company.license_valid_until.strftime('%d %b %Y')} तक वैध है", sub="समय पर नवीनीकरण करें", tone="info"))

    return DashboardResponse(
        today_sales=StatBlock(amount=today_sales_amt, count=today_sales_cnt),
        today_purchase=StatBlock(amount=today_purchase_amt, count=today_purchase_cnt),
        today_expense=StatBlock(amount=today_expense_amt, count=today_expense_cnt),
        today_profit=StatBlock(amount=today_profit, label="इस माह"),
        today_activity=activity[:6],
        month_total_sales=month_sales,
        month_total_purchase=month_purchase,
        month_total_expense=month_expense,
        month_total_profit=month_profit,
        sales_vs_purchase=svp,
        reminders=reminders,
        last_updated=datetime.now(),
    )


def month_sum_range(db, model, date_field, amount_field, cid, start, end):
    return Decimal(
        db.query(func.coalesce(func.sum(amount_field), 0))
        .filter(model.company_id == cid, date_field >= start, date_field <= end, model.status != "draft")
        .scalar()
        or 0
    )
