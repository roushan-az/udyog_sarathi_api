from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.product import Product
from app.models.party import Party
from app.models.purchase_bill import PurchaseBill, PurchaseBillItem, PurchaseReturn, PurchaseReturnItem
from app.schemas.purchase_bill import (
    PurchaseBillCreate, PurchaseBillOut, PurchaseReturnCreate, PurchaseReturnOut,
)
from app.services.gst import compute_line_item, sum_bill_totals
from app.services.numbering import next_purchase_bill_no
from app.services.stock import apply_stock_movement
from app.services.ledger import apply_party_balance_delta

router = APIRouter(prefix="/purchase-bills", tags=["Purchase Bills"])


@router.get("", response_model=List[PurchaseBillOut])
def list_purchase_bills(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    party_id: Optional[int] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = (
        db.query(PurchaseBill)
        .options(joinedload(PurchaseBill.items))
        .filter(PurchaseBill.company_id == company.id, PurchaseBill.status != "cancelled")
    )
    if date_from:
        query = query.filter(PurchaseBill.bill_date >= date_from)
    if date_to:
        query = query.filter(PurchaseBill.bill_date <= date_to)
    if party_id:
        query = query.filter(PurchaseBill.party_id == party_id)
    return query.order_by(PurchaseBill.bill_date.desc(), PurchaseBill.id.desc()).all()


@router.get("/{bill_id}", response_model=PurchaseBillOut)
def get_purchase_bill(bill_id: int, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    bill = (
        db.query(PurchaseBill)
        .options(joinedload(PurchaseBill.items))
        .filter(PurchaseBill.id == bill_id, PurchaseBill.company_id == company.id)
        .first()
    )
    if not bill:
        raise HTTPException(status_code=404, detail="बिल नहीं मिला।")
    return bill


@router.post("", response_model=PurchaseBillOut, status_code=201)
def create_purchase_bill(
    payload: PurchaseBillCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    if not payload.items:
        raise HTTPException(status_code=400, detail="कृपया कम से कम एक आइटम जोड़ें।")

    party = None
    if payload.party_id:
        party = db.query(Party).filter(Party.id == payload.party_id, Party.company_id == company.id).first()
        if not party:
            raise HTTPException(status_code=404, detail="सप्लायर नहीं मिला।")

    interstate = bool(payload.state and company.state and payload.state != company.state)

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
    bill_no = payload.bill_no or next_purchase_bill_no(db, company.id, company.purchase_bill_prefix)

    bill = PurchaseBill(
        company_id=company.id,
        bill_no=bill_no,
        bill_date=payload.bill_date,
        bill_type=payload.bill_type,
        is_retail_b2c=payload.is_retail_b2c,
        party_id=payload.party_id,
        supplier_name=payload.supplier_name,
        supplier_mobile=payload.supplier_mobile,
        supplier_gstin=payload.supplier_gstin,
        state=payload.state,
        transport_name=payload.transport_name,
        eway_bill_no=payload.eway_bill_no,
        vehicle_no=payload.vehicle_no,
        payment_mode=payload.payment_mode,
        payment_terms=payload.payment_terms,
        remarks=payload.remarks,
        attachment_url=payload.attachment_url,
        status=payload.status,
        **bill_totals,
    )
    db.add(bill)
    db.flush()

    for item, calc in computed_items:
        db.add(PurchaseBillItem(bill_id=bill.id, **item.model_dump(), **calc))

        # Stock comes IN on a finalized purchase bill; also refreshes purchase_rate for the product.
        if payload.status == "saved" and item.product_id:
            product = db.query(Product).filter(Product.id == item.product_id, Product.company_id == company.id).first()
            if product:
                apply_stock_movement(
                    db, company_id=company.id, product=product, movement_type="purchase",
                    qty_delta=item.qty, ref_type="purchase_bill", ref_id=bill.id,
                    note=f"खरीद बिल {bill_no}",
                )
                product.purchase_rate = item.rate

    # Supplier's outstanding (देय) increases by the bill amount
    if payload.status == "saved" and party:
        apply_party_balance_delta(db, party, totals["amount"])

    db.commit()
    db.refresh(bill)
    return get_purchase_bill(bill.id, db, company)


@router.post("/returns", response_model=PurchaseReturnOut, status_code=201)
def create_purchase_return(
    payload: PurchaseReturnCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    """Purchase Return / Debit Note: removes stock again and reduces supplier outstanding."""
    if not payload.items:
        raise HTTPException(status_code=400, detail="कृपया कम से कम एक उत्पाद जोड़ें।")

    original_bill = None
    if payload.original_bill_id:
        original_bill = (
            db.query(PurchaseBill)
            .filter(PurchaseBill.id == payload.original_bill_id, PurchaseBill.company_id == company.id)
            .first()
        )
        if not original_bill:
            raise HTTPException(status_code=404, detail="मूल बिल नहीं मिला।")

    total_qty = sum(i.qty for i in payload.items)
    total_amount = sum(i.qty * i.rate for i in payload.items)

    pr = PurchaseReturn(
        company_id=company.id,
        original_bill_id=payload.original_bill_id,
        original_bill_no=payload.original_bill_no or (original_bill.bill_no if original_bill else None),
        debit_note_no=payload.debit_note_no,
        return_date=payload.return_date,
        reason=payload.reason,
        remarks=payload.remarks,
        attachment_url=payload.attachment_url,
        total_qty=total_qty,
        total_amount=total_amount,
    )
    db.add(pr)
    db.flush()

    for item in payload.items:
        amount = item.qty * item.rate
        db.add(PurchaseReturnItem(purchase_return_id=pr.id, **item.model_dump(), amount=amount))
        if item.product_id:
            product = db.query(Product).filter(Product.id == item.product_id, Product.company_id == company.id).first()
            if product:
                apply_stock_movement(
                    db, company_id=company.id, product=product, movement_type="purchase_return",
                    qty_delta=-item.qty, ref_type="purchase_return", ref_id=pr.id, note="खरीद वापसी",
                )

    if original_bill and original_bill.party_id:
        party = db.get(Party, original_bill.party_id)
        if party:
            apply_party_balance_delta(db, party, -Decimal(total_amount))

    db.commit()
    db.refresh(pr)
    return pr
