from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    hsn: Optional[str] = None
    category: str = "General"
    unit: str = "PCS"
    sale_rate: Decimal = Decimal("0.00")
    purchase_rate: Decimal = Decimal("0.00")
    gst_rate: Decimal = Decimal("18.00")
    stock: Decimal = Decimal("0.00")
    low_stock_threshold: Decimal = Decimal("10.00")
    status: str = "सक्रिय"


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    hsn: Optional[str] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    sale_rate: Optional[Decimal] = None
    purchase_rate: Optional[Decimal] = None
    gst_rate: Optional[Decimal] = None
    low_stock_threshold: Optional[Decimal] = None
    status: Optional[str] = None


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    hsn: Optional[str] = None
    category: str
    unit: str
    sale_rate: Decimal
    purchase_rate: Decimal
    gst_rate: Decimal
    stock: Decimal
    stock_value: Decimal
    low_stock_threshold: Decimal
    status: str


class ProductListResponse(BaseModel):
    summary: dict
    items: list[ProductOut]
    total: int