from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.party import Party
from app.models.product import Product
from app.models.stock_movement import StockMovement
from app.models.purchase_bill import PurchaseBill, PurchaseBillItem, PurchaseReturn, PurchaseReturnItem
from app.schemas.purchase_bill import PurchaseBillCreate, PurchaseBillOut, PurchaseReturnCreate, PurchaseReturnOut

router = APIRouter(prefix="/purchase-bills", tags=["Purchase Bills (SCR-005 & SCR-005A)"])


def _split_gst(taxable: Decimal, gst_rate: Decimal, company_state: str | None, party_state: str):
    intra = bool(company_state and company_state.lower() in party_state.lower())
    if intra:
        half = (taxable * gst_rate / Decimal("200")).quantize(Decimal("0.01"))
        return half, half, Decimal("0.00"), (half * 2)
    igst = (taxable * gst_rate / Decimal("100")).quantize(Decimal("0.01"))
    return Decimal("0.00"), Decimal("0.00"), igst, igst


@router.get("", response_model=list[PurchaseBillOut])
def list_purchase_bills(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(
        select(PurchaseBill).where(PurchaseBill.company_id == company.id).order_by(PurchaseBill.bill_date.desc())
    ).scalars().all()


@router.get("/lookup/{bill_no}", response_model=PurchaseBillOut)
def lookup_purchase_bill(bill_no: str, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    """Used by SCR-005A Purchase Return to auto-fill original bill details."""
    bill = db.execute(
        select(PurchaseBill).where(PurchaseBill.company_id == company.id, PurchaseBill.bill_no == bill_no)
    ).scalar_one_or_none()
    if not bill:
        raise HTTPException(404, "मूल बिल नहीं मिला।")
    return bill


@router.post("", response_model=PurchaseBillOut, status_code=201)
def create_purchase_bill(payload: PurchaseBillCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    taxable_total = Decimal("0.00")
    bill_items = []
    for it in payload.items:
        line_taxable = (it.qty * it.rate).quantize(Decimal("0.01"))
        taxable_total += line_taxable
        bill_items.append(PurchaseBillItem(
            product_id=it.product_id, name=it.name, hsn=it.hsn,
            qty=it.qty, unit=it.unit, rate=it.rate, taxable_value=line_taxable,
        ))

    cgst, sgst, igst, total_tax = _split_gst(taxable_total, payload.gst_rate, company.state, payload.supplier_state)
    grand_total = taxable_total + total_tax

    bill = PurchaseBill(
        company_id=company.id,
        **payload.model_dump(exclude={"items"}),
        taxable_amount=taxable_total, cgst=cgst, sgst=sgst, igst=igst,
        total_tax=total_tax, total_amount=grand_total, due_amount=grand_total,
        items=bill_items,
    )
    db.add(bill)
    db.flush()

    if not payload.is_draft:
        # Increase stock + post StockMovement
        for it in bill_items:
            if it.product_id:
                prod = db.get(Product, it.product_id)
                if prod and prod.company_id == company.id:
                    prod.stock += it.qty
                    db.add(StockMovement(
                        company_id=company.id, product_id=prod.id,
                        movement_date=payload.bill_date, movement_type="purchase",
                        quantity=it.qty, reference_no=payload.bill_no,
                    ))
        # Increase supplier payable balance
        if payload.party_id:
            party = db.get(Party, payload.party_id)
            if party and party.company_id == company.id:
                party.balance += grand_total

    db.commit()
    db.refresh(bill)
    return bill


@router.post("/returns", response_model=PurchaseReturnOut, status_code=201)
def create_purchase_return(payload: PurchaseReturnCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    orig = db.execute(
        select(PurchaseBill).where(PurchaseBill.company_id == company.id, PurchaseBill.bill_no == payload.original_bill_no)
    ).scalar_one_or_none()

    taxable_total = Decimal("0.00")
    ret_items = []
    for it in payload.items:
        disc_mult = (Decimal("100") - it.discount_pct) / Decimal("100")
        line_taxable = (it.qty * it.rate * disc_mult).quantize(Decimal("0.01"))
        taxable_total += line_taxable
        ret_items.append(PurchaseReturnItem(
            product_id=it.product_id, name=it.name, hsn=it.hsn,
            qty=it.qty, unit=it.unit, rate=it.rate,
            discount_pct=it.discount_pct, taxable_value=line_taxable,
        ))

    state_ref = orig.supplier_state if orig else (company.state or "")
    cgst, sgst, igst, total_tax = _split_gst(taxable_total, payload.gst_rate, company.state, state_ref)
    grand_total = taxable_total + total_tax

    ret = PurchaseReturn(
        company_id=company.id,
        original_bill_id=orig.id if orig else None,
        party_id=orig.party_id if orig else None,
        **payload.model_dump(exclude={"items"}),
        taxable_amount=taxable_total, cgst=cgst, sgst=sgst, igst=igst,
        total_tax=total_tax, total_amount=grand_total,
        items=ret_items,
    )
    db.add(ret)
    db.flush()

    if not payload.is_draft:
        # Reverse stock (-qty) and reduce supplier payable
        for it in ret_items:
            if it.product_id:
                prod = db.get(Product, it.product_id)
                if prod and prod.company_id == company.id:
                    prod.stock = max(Decimal("0.00"), prod.stock - it.qty)
                    db.add(StockMovement(
                        company_id=company.id, product_id=prod.id,
                        movement_date=payload.return_date, movement_type="purchase_return",
                        quantity=-it.qty, reference_no=payload.debit_note_no,
                    ))
        if orig and orig.party_id:
            party = db.get(Party, orig.party_id)
            if party and party.company_id == company.id:
                party.balance = max(Decimal("0.00"), party.balance - grand_total)

    db.commit()
    db.refresh(ret)
    return ret