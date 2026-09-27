from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel


class StatBlock(BaseModel):
    amount: Decimal
    count: int = 0
    label: Optional[str] = None


class ActivityItem(BaseModel):
    type: str
    desc: str
    ref: str
    amount: Decimal
    time: str
    color: str


class ReminderItem(BaseModel):
    text: str
    sub: str
    tone: str  # info | warn


class DashboardResponse(BaseModel):
    today_sales: StatBlock
    today_purchase: StatBlock
    today_expense: StatBlock
    today_profit: StatBlock
    today_activity: List[ActivityItem]
    month_total_sales: Decimal
    month_total_purchase: Decimal
    month_total_expense: Decimal
    month_total_profit: Decimal
    sales_vs_purchase: List[dict]
    reminders: List[ReminderItem]
    last_updated: datetime
