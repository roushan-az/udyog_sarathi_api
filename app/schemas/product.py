from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str
    hsn_code: Optional[str] = None
    category: Optional[str] = None
    unit: str = "PCS"
    sale_rate: Decimal = Decimal(0)
    purchase_rate: Decimal = Decimal(0)
    default_gst_pct: Decimal = Decimal(0)
    opening_stock: Decimal = Decimal(0)
    low_stock_threshold: Decimal = Decimal(10)
    status: str = "active"


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    hsn_code: Optional[str] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    sale_rate: Optional[Decimal] = None
    purchase_rate: Optional[Decimal] = None
    default_gst_pct: Optional[Decimal] = None
    low_stock_threshold: Optional[Decimal] = None
    status: Optional[str] = None


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    hsn_code: Optional[str] = None
    category: Optional[str] = None
    unit: str
    sale_rate: Decimal
    purchase_rate: Decimal
    default_gst_pct: Decimal
    current_stock: Decimal
    low_stock_threshold: Decimal
    status: str
    stock_value: Decimal = Decimal(0)
    stock_status: str = ""


class ProductSummary(BaseModel):
    total: int
    active: int
    inactive: int
    low_stock: int
    total_stock_value: Decimal
