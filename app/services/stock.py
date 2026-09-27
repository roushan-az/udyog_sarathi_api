from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.stock_movement import StockMovement


def apply_stock_movement(
    db: Session,
    *,
    company_id: int,
    product: Product,
    movement_type: str,
    qty_delta: Decimal,
    ref_type: Optional[str] = None,
    ref_id: Optional[int] = None,
    note: Optional[str] = None,
) -> StockMovement:
    """
    Adjusts `product.current_stock` by `qty_delta` (positive = stock added,
    negative = stock removed) and writes an audit row to `stock_movements`.
    Caller is responsible for the surrounding transaction / commit.
    """
    product.current_stock = (product.current_stock or Decimal(0)) + qty_delta

    movement = StockMovement(
        company_id=company_id,
        product_id=product.id,
        movement_type=movement_type,
        qty=qty_delta,
        balance_after=product.current_stock,
        ref_type=ref_type,
        ref_id=ref_id,
        note=note,
    )
    db.add(movement)
    db.add(product)
    return movement
