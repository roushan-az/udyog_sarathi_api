from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut, ProductListResponse

router = APIRouter(prefix="/products", tags=["Products (SCR-006)"])


@router.get("", response_model=ProductListResponse)
def list_products(
    q: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    all_rows = db.execute(select(Product).where(Product.company_id == company.id)).scalars().all()
    summary = {
        "total": len(all_rows),
        "active": sum(1 for p in all_rows if p.status == "सक्रिय"),
        "inactive": sum(1 for p in all_rows if p.status == "निष्क्रिय"),
        "low_stock": sum(1 for p in all_rows if p.status == "कम स्टॉक" or (p.status == "सक्रिय" and p.stock <= p.low_stock_threshold)),
        "total_stock_value": sum((p.stock_value for p in all_rows), 0),
    }

    stmt = select(Product).where(Product.company_id == company.id)
    if q:
        stmt = stmt.where(or_(Product.name.ilike(f"%{q}%"), Product.hsn.ilike(f"%{q}%")))
    if category and category != "सभी श्रेणी":
        stmt = stmt.where(Product.category == category)
    if status and status != "सभी स्थिति":
        stmt = stmt.where(Product.status == status)

    filtered = db.execute(stmt.order_by(Product.id.desc())).scalars().all()
    start = (page - 1) * limit
    return ProductListResponse(summary=summary, items=filtered[start:start + limit], total=len(filtered))


@router.post("", response_model=ProductOut, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    prod = Product(company_id=company.id, **payload.model_dump())
    if prod.status != "निष्क्रिय" and prod.stock <= prod.low_stock_threshold:
        prod.status = "कम स्टॉक"
    db.add(prod)
    db.commit()
    db.refresh(prod)
    return prod


@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    prod = db.execute(select(Product).where(Product.id == product_id, Product.company_id == company.id)).scalar_one_or_none()
    if not prod:
        raise HTTPException(404, "प्रोडक्ट नहीं मिला।")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(prod, k, v)
    db.commit()
    db.refresh(prod)
    return prod


@router.delete("/{product_id}")
def deactivate_product(product_id: int, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    """Soft-deactivates product so historical bill data stays intact."""
    prod = db.execute(select(Product).where(Product.id == product_id, Product.company_id == company.id)).scalar_one_or_none()
    if not prod:
        raise HTTPException(404, "प्रोडक्ट नहीं मिला।")
    prod.status = "निष्क्रिय"
    db.commit()
    return {"detail": "प्रोडक्ट निष्क्रिय कर दिया गया।"}