from decimal import Decimal
from typing import List

from pydantic import BaseModel


class ReportsSummary(BaseModel):
    total_sales: Decimal
    total_purchase: Decimal
    total_profit: Decimal
    total_payment: Decimal
    total_expense: Decimal
    net_profit: Decimal


class ReportsQuickView(BaseModel):
    sales_bills: int
    purchase_bills: int
    customers: int
    suppliers: int
    products: int


class ReportsResponse(BaseModel):
    summary: ReportsSummary
    sales_vs_purchase: List[dict]
    expense_breakup: List[dict]
    net_profit_trend: List[dict]
    quick_view: ReportsQuickView
