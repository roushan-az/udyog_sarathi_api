from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.product import Product
from app.models.stock_movement import StockMovement
from app.schemas.stock import StockRow, StockQuickStats, StockCategoryValue, StockSummaryResponse

router = APIRouter(prefix="/stock-summary", tags=["Stock Summary"])


def _month_start(d: date) -> date:
    return d.replace(day=1)


@router.get("", response_model=StockSummaryResponse)
def stock_summary(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    today = date.today()
    date_from = date_from or _month_start(today)
    date_to = date_to or today

    products = db.query(Product).filter(Product.company_id == company.id).order_by(Product.name).all()

    rows: list[StockRow] = []
    for p in products:
        movements = (
            db.query(StockMovement)
            .filter(
                StockMovement.product_id == p.id,
                StockMovement.created_at >= datetime.combine(date_from, datetime.min.time()),
                StockMovement.created_at <= datetime.combine(date_to, datetime.max.time()),
            )
            .all()
        )
        purchase = sum(m.qty for m in movements if m.movement_type == "purchase")
        sale = sum(-m.qty for m in movements if m.movement_type == "sale")
        returns = sum(m.qty for m in movements if m.movement_type == "sale_return")
        purchase_return = sum(-m.qty for m in movements if m.movement_type == "purchase_return")
        transfer_in = sum(m.qty for m in movements if m.movement_type == "transfer_in")
        transfer_out = sum(-m.qty for m in movements if m.movement_type == "transfer_out")
        transfer = transfer_in - transfer_out

        available = p.current_stock or Decimal(0)
        # Opening = what it must have been before this period's net movement
        net_period_change = purchase - sale + returns - purchase_return + transfer
        opening = available - net_period_change

        value = available * (p.purchase_rate or Decimal(0))

        rows.append(
            StockRow(
                product_id=p.id, name=p.name, code=f"P{p.id:03d}", category=p.category,
                opening=opening, purchase=Decimal(purchase), sale=Decimal(sale),
                returns=Decimal(returns) - Decimal(purchase_return), transfer=Decimal(transfer),
                available=available, value=value, status=p.stock_status,
            )
        )

    total_value = sum(r.value for r in rows)
    low_stock = sum(1 for p in products if 0 < p.current_stock <= p.low_stock_threshold)
    out_of_stock = sum(1 for p in products if p.current_stock <= 0)

    today_sale_qty = (
        db.query(func.coalesce(func.sum(-StockMovement.qty), 0))
        .join(Product, Product.id == StockMovement.product_id)
        .filter(
            Product.company_id == company.id,
            StockMovement.movement_type == "sale",
            func.date(StockMovement.created_at) == today,
        )
        .scalar()
        or 0
    )

    category_totals: dict[str, Decimal] = {}
    for r in rows:
        key = r.category or "अन्य"
        category_totals[key] = category_totals.get(key, Decimal(0)) + r.value

    top_products = sorted(rows, key=lambda r: r.available, reverse=True)[:5]

    return StockSummaryResponse(
        quick_stats=StockQuickStats(
            total_products=len(products),
            total_available=sum((p.current_stock or Decimal(0)) for p in products),
            total_value=total_value,
            low_stock=low_stock,
            out_of_stock=out_of_stock,
            today_sale_qty=Decimal(today_sale_qty),
        ),
        rows=rows,
        category_value=[StockCategoryValue(name=k, value=v) for k, v in category_totals.items()],
        top_products=top_products,
    )
