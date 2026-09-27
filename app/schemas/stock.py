from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel


class StockRow(BaseModel):
    product_id: int
    name: str
    code: str
    category: Optional[str] = None
    opening: Decimal
    purchase: Decimal
    sale: Decimal
    returns: Decimal
    transfer: Decimal
    available: Decimal
    value: Decimal
    status: str


class StockQuickStats(BaseModel):
    total_products: int
    total_available: Decimal
    total_value: Decimal
    low_stock: int
    out_of_stock: int
    today_sale_qty: Decimal


class StockCategoryValue(BaseModel):
    name: str
    value: Decimal


class StockSummaryResponse(BaseModel):
    quick_stats: StockQuickStats
    rows: List[StockRow]
    category_value: List[StockCategoryValue]
    top_products: List[StockRow]
