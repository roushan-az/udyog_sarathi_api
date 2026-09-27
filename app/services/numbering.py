from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.sales_bill import SalesBill
from app.models.purchase_bill import PurchaseBill


def next_sales_bill_no(db: Session, company_id: int, prefix: str = "INV-") -> str:
    count = db.query(func.count(SalesBill.id)).filter(SalesBill.company_id == company_id).scalar() or 0
    return f"{prefix}{1000 + count + 1}"


def next_purchase_bill_no(db: Session, company_id: int, prefix: str = "PB-") -> str:
    count = db.query(func.count(PurchaseBill.id)).filter(PurchaseBill.company_id == company_id).scalar() or 0
    year = date.today().year
    return f"{prefix}{year}-{str(count + 1).zfill(4)}"
