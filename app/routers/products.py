from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut, ProductSummary

router = APIRouter(prefix="/products", tags=["Products"])


def _to_out(p: Product) -> ProductOut:
    out = ProductOut.model_validate(p)
    out.stock_value = (p.current_stock or Decimal(0)) * (p.purchase_rate or Decimal(0))
    out.stock_status = p.stock_status
    return out


@router.get("", response_model=List[ProductOut])
def list_products(
    q: Optional[str] = Query(None, description="प्रोडक्ट नाम / HSN कोड से खोजें"),
    category: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = db.query(Product).filter(Product.company_id == company.id)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Product.name.ilike(like), Product.hsn_code.ilike(like)))
    if category and category != "सभी श्रेणी":
        query = query.filter(Product.category == category)
    if status and status != "सभी स्थिति":
        query = query.filter(Product.status == status)
    products = query.order_by(Product.name).all()
    return [_to_out(p) for p in products]


@router.get("/summary", response_model=ProductSummary)
def product_summary(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    products = db.query(Product).filter(Product.company_id == company.id).all()
    total = len(products)
    active = sum(1 for p in products if p.status == "active")
    low_stock = sum(1 for p in products if 0 < p.current_stock <= p.low_stock_threshold)
    total_value = sum((p.current_stock or Decimal(0)) * (p.purchase_rate or Decimal(0)) for p in products)
    return ProductSummary(total=total, active=active, inactive=total - active, low_stock=low_stock, total_stock_value=total_value)


@router.post("", response_model=ProductOut, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    product = Product(company_id=company.id, current_stock=payload.opening_stock, **payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return _to_out(product)


@router.put("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int, payload: ProductUpdate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    product = db.query(Product).filter(Product.id == product_id, Product.company_id == company.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="प्रोडक्ट नहीं मिला।")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.add(product)
    db.commit()
    db.refresh(product)
    return _to_out(product)


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    """Soft-delete: marks inactive so historical bills/stock data stays intact (per SCR-006 note)."""
    product = db.query(Product).filter(Product.id == product_id, Product.company_id == company.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="प्रोडक्ट नहीं मिला।")
    product.status = "inactive"
    db.add(product)
    db.commit()
    return None
