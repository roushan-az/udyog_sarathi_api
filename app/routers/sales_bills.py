from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.product import Product
from app.models.party import Party
from app.models.fund_account import FundAccount
from app.models.sales_bill import SalesBill, SalesBillItem, SalesReturn, SalesReturnItem
from app.schemas.sales_bill import (
    SalesBillCreate, SalesBillOut, SalesReturnCreate, SalesReturnOut,
)
from app.services.gst import compute_line_item, sum_bill_totals
from app.services.numbering import next_sales_bill_no
from app.services.stock import apply_stock_movement
from app.services.ledger import apply_party_balance_delta

router = APIRouter(prefix="/sales-bills", tags=["Sales Bills"])


@router.get("", response_model=List[SalesBillOut])
def list_sales_bills(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    party_id: Optional[int] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = (
        db.query(SalesBill)
        .options(joinedload(SalesBill.items))
        .filter(SalesBill.company_id == company.id, SalesBill.status != "cancelled")
    )
    if date_from:
        query = query.filter(SalesBill.bill_date >= date_from)
    if date_to:
        query = query.filter(SalesBill.bill_date <= date_to)
    if party_id:
        query = query.filter(SalesBill.party_id == party_id)
    return query.order_by(SalesBill.bill_date.desc(), SalesBill.id.desc()).all()


@router.get("/{bill_id}", response_model=SalesBillOut)
def get_sales_bill(bill_id: int, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    bill = (
        db.query(SalesBill)
        .options(joinedload(SalesBill.items))
        .filter(SalesBill.id == bill_id, SalesBill.company_id == company.id)
        .first()
    )
    if not bill:
        raise HTTPException(status_code=404, detail="बिल नहीं मिला।")
    return bill


@router.post("", response_model=SalesBillOut, status_code=201)
def create_sales_bill(
    payload: SalesBillCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    if not payload.items:
        raise HTTPException(status_code=400, detail="कृपया कम से कम एक उत्पाद जोड़ें।")

    party = None
    if payload.party_id:
        party = db.query(Party).filter(Party.id == payload.party_id, Party.company_id == company.id).first()
        if not party:
            raise HTTPException(status_code=404, detail="ग्राहक नहीं मिला।")

    interstate = bool(payload.place_of_supply and company.state and payload.place_of_supply != company.state)

    computed_items = []
    for item in payload.items:
        calc = compute_line_item(item.qty, item.rate, item.discount_pct, item.gst_pct, interstate=interstate)
        computed_items.append((item, calc))

    totals = sum_bill_totals([c for _, c in computed_items])
    bill_totals = {
        "taxable_value": totals["taxable_value"],
        "total_cgst": totals["cgst"],
        "total_sgst": totals["sgst"],
        "total_igst": totals["igst"],
        "total_cess": totals["cess"],
        "grand_total": totals["amount"],
    }

    bill_no = payload.bill_no or next_sales_bill_no(db, company.id, company.bill_prefix)

    bill = SalesBill(
        company_id=company.id,
        bill_no=bill_no,
        bill_date=payload.bill_date,
        bill_type=payload.bill_type,
        party_id=payload.party_id,
        party_name=payload.party_name,
        party_mobile=payload.party_mobile,
        party_gstin=payload.party_gstin,
        place_of_supply=payload.place_of_supply,
        transport_name=payload.transport_name,
        vehicle_no=payload.vehicle_no,
        eway_bill_no=payload.eway_bill_no,
        remarks=payload.remarks,
        attachment_url=payload.attachment_url,
        status=payload.status,
        **bill_totals,
    )
    db.add(bill)
    db.flush()

    for item, calc in computed_items:
        db.add(SalesBillItem(bill_id=bill.id, **item.model_dump(), **calc))

        # Stock only moves out for a bill that's actually finalized (not a draft)
        if payload.status == "saved" and item.product_id:
            product = db.query(Product).filter(Product.id == item.product_id, Product.company_id == company.id).first()
            if product:
                apply_stock_movement(
                    db, company_id=company.id, product=product, movement_type="sale",
                    qty_delta=-item.qty, ref_type="sales_bill", ref_id=bill.id,
                    note=f"बिक्री बिल {bill_no}",
                )

    # Customer's outstanding (वकाया) increases by the bill amount
    if payload.status == "saved" and party:
        apply_party_balance_delta(db, party, totals["amount"])

    db.commit()
    db.refresh(bill)
    return get_sales_bill(bill.id, db, company)


@router.post("/returns", response_model=SalesReturnOut, status_code=201)
def create_sales_return(
    payload: SalesReturnCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    """SCR-004 section 7: Credit Note / Sales Return. Adds stock back and reduces customer outstanding."""
    if not payload.items:
        raise HTTPException(status_code=400, detail="कृपया कम से कम एक उत्पाद जोड़ें।")

    original_bill = None
    if payload.original_bill_id:
        original_bill = (
            db.query(SalesBill)
            .filter(SalesBill.id == payload.original_bill_id, SalesBill.company_id == company.id)
            .first()
        )
        if not original_bill:
            raise HTTPException(status_code=404, detail="मूल बिल नहीं मिला।")

    total_qty = sum(i.qty for i in payload.items)
    total_amount = sum(i.qty * i.rate for i in payload.items)

    sr = SalesReturn(
        company_id=company.id,
        original_bill_id=payload.original_bill_id,
        original_bill_no=payload.original_bill_no or (original_bill.bill_no if original_bill else None),
        return_mode=payload.return_mode,
        credit_note_no=payload.credit_note_no,
        return_date=payload.return_date,
        reason=payload.reason,
        remarks=payload.remarks,
        attachment_url=payload.attachment_url,
        total_qty=total_qty,
        total_amount=total_amount,
    )
    db.add(sr)
    db.flush()

    for item in payload.items:
        amount = item.qty * item.rate
        db.add(SalesReturnItem(sales_return_id=sr.id, **item.model_dump(), amount=amount))
        if item.product_id:
            product = db.query(Product).filter(Product.id == item.product_id, Product.company_id == company.id).first()
            if product:
                apply_stock_movement(
                    db, company_id=company.id, product=product, movement_type="sale_return",
                    qty_delta=item.qty, ref_type="sales_return", ref_id=sr.id, note="बिक्री वापसी",
                )

    if original_bill and original_bill.party_id:
        party = db.get(Party, original_bill.party_id)
        if party:
            apply_party_balance_delta(db, party, -Decimal(total_amount))

    db.commit()
    db.refresh(sr)
    return sr
