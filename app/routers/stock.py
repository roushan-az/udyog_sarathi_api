from datetime import date
from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.product import Product
from app.models.stock_movement import StockMovement

router = APIRouter(prefix="/stock", tags=["Stock Summary (SCR-012)"])


@router.get("/summary")
def get_stock_summary(
    from_date: Optional[date] = Query(default=None),
    to_date: Optional[date] = Query(default=None),
    category: Optional[str] = None,
    q: Optional[str] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    today = date.today()
    start = from_date or today.replace(day=1)
    end = to_date or today

    products = db.execute(select(Product).where(Product.company_id == company.id)).scalars().all()
    movements = db.execute(
        select(StockMovement).where(StockMovement.company_id == company.id)
    ).scalars().all()

    mov_by_prod: dict[int, list[StockMovement]] = {}
    for m in movements:
        mov_by_prod.setdefault(m.product_id, []).append(m)

    rows = []
    today_sale_qty = Decimal("0.00")
    cat_values: dict[str, Decimal] = {}

    for p in products:
        p_movs = mov_by_prod.get(p.id, [])
        opening = sum((m.quantity for m in p_movs if m.movement_date < start), Decimal("0.00"))
        purchase = sum((m.quantity for m in p_movs if start <= m.movement_date <= end and m.movement_type == "purchase"), Decimal("0.00"))
        sale = sum((abs(m.quantity) for m in p_movs if start <= m.movement_date <= end and m.movement_type == "sale"), Decimal("0.00"))
        returns = sum((abs(m.quantity) for m in p_movs if start <= m.movement_date <= end and m.movement_type in ("purchase_return", "sales_return")), Decimal("0.00"))
        today_sale_qty += sum((abs(m.quantity) for m in p_movs if m.movement_date == today and m.movement_type == "sale"), Decimal("0.00"))

        avail = p.stock
        val = p.stock_value
        cat_values[p.category] = cat_values.get(p.category, Decimal("0.00")) + val

        if avail <= 0:
            st = "आउट ऑफ स्टॉक"
        elif avail <= p.low_stock_threshold:
            st = "लो स्टॉक"
        else:
            st = "उपलब्ध"

        if category and category != "सभी" and p.category != category:
            continue
        if q and q.lower() not in p.name.lower() and q.lower() not in (p.hsn or "").lower():
            continue

        rows.append({
            "id": p.id, "code": p.hsn or f"P-{p.id:03d}", "name": p.name, "category": p.category,
            "opening": opening, "purchase": purchase, "sale": sale, "returns": returns,
            "transfer": Decimal("0.00"), "available": avail, "value": val, "status": st,
        })

    return {
        "quick_stats": {
            "total_products": len(products),
            "total_available": sum((p.stock for p in products), Decimal("0.00")),
            "total_value": sum((p.stock_value for p in products), Decimal("0.00")),
            "low_stock": sum(1 for p in products if 0 < p.stock <= p.low_stock_threshold),
            "out_of_stock": sum(1 for p in products if p.stock <= 0),
            "today_sale_qty": today_sale_qty,
        },
        "category_value": [{"name": k, "value": v} for k, v in cat_values.items()],
        "items": rows,
    }