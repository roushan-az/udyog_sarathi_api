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
from app.models.sales_bill import SalesBill, SalesBillItem, SalesReturn, SalesReturnItem
from app.schemas.sales_bill import SalesBillCreate, SalesBillOut, SalesReturnCreate, SalesReturnOut

router = APIRouter(prefix="/sales-bills", tags=["Sales Bills (SCR-004 & SCR-004A)"])


@router.get("", response_model=list[SalesBillOut])
def list_sales_bills(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(
        select(SalesBill).where(SalesBill.company_id == company.id).order_by(SalesBill.bill_date.desc())
    ).scalars().all()


@router.get("/lookup/{bill_no}", response_model=SalesBillOut)
def lookup_sales_bill(bill_no: str, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    bill = db.execute(
        select(SalesBill).where(SalesBill.company_id == company.id, SalesBill.bill_no == bill_no)
    ).scalar_one_or_none()
    if not bill:
        raise HTTPException(404, "मूल इनवॉइस नहीं मिला।")
    return bill


@router.post("", response_model=SalesBillOut, status_code=201)
def create_sales_bill(payload: SalesBillCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    intra = bool(company.state and company.state.lower() in payload.place_of_supply.lower())
    taxable_total = Decimal("0.00")
    tax_total = Decimal("0.00")
    bill_items = []

    for it in payload.items:
        line_taxable = (it.qty * it.rate).quantize(Decimal("0.01"))
        line_tax = (line_taxable * it.gst_rate / Decimal("100")).quantize(Decimal("0.01"))
        taxable_total += line_taxable
        tax_total += line_tax
        bill_items.append(SalesBillItem(
            product_id=it.product_id, name=it.name, hsn=it.hsn,
            qty=it.qty, unit=it.unit, rate=it.rate, gst_rate=it.gst_rate,
            taxable_value=line_taxable, tax_amount=line_tax,
        ))

    cgst = (tax_total / 2).quantize(Decimal("0.01")) if intra else Decimal("0.00")
    sgst = (tax_total - cgst) if intra else Decimal("0.00")
    igst = Decimal("0.00") if intra else tax_total
    grand_total = taxable_total + tax_total

    bill = SalesBill(
        company_id=company.id,
        **payload.model_dump(exclude={"items"}),
        taxable_amount=taxable_total, cgst=cgst, sgst=sgst, igst=igst,
        total_tax=tax_total, total_amount=grand_total, due_amount=grand_total,
        items=bill_items,
    )
    db.add(bill)
    db.flush()

    if not payload.is_draft:
        for it in bill_items:
            if it.product_id:
                prod = db.get(Product, it.product_id)
                if prod and prod.company_id == company.id:
                    prod.stock = max(Decimal("0.00"), prod.stock - it.qty)
                    if prod.stock <= prod.low_stock_threshold and prod.status != "निष्क्रिय":
                        prod.status = "कम स्टॉक"
                    db.add(StockMovement(
                        company_id=company.id, product_id=prod.id,
                        movement_date=payload.bill_date, movement_type="sale",
                        quantity=-it.qty, reference_no=payload.bill_no,
                    ))
        if payload.party_id:
            party = db.get(Party, payload.party_id)
            if party and party.company_id == company.id:
                party.balance += grand_total

    db.commit()
    db.refresh(bill)
    return bill


@router.post("/returns", response_model=SalesReturnOut, status_code=201)
def create_sales_return(payload: SalesReturnCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    orig = db.execute(
        select(SalesBill).where(SalesBill.company_id == company.id, SalesBill.bill_no == payload.original_invoice_no)
    ).scalar_one_or_none()

    intra = True if not orig else bool(company.state and company.state.lower() in orig.place_of_supply.lower())
    taxable_total = Decimal("0.00")
    tax_total = Decimal("0.00")
    ret_items = []

    for it in payload.items:
        gross = it.qty * it.rate
        net = max(Decimal("0.00"), gross - min(it.discount, gross))
        divisor = Decimal("1") + (it.gst_rate / Decimal("100"))
        line_taxable = (net / divisor).quantize(Decimal("0.01"))
        line_tax = (net - line_taxable).quantize(Decimal("0.01"))
        taxable_total += line_taxable
        tax_total += line_tax
        ret_items.append(SalesReturnItem(
            product_id=it.product_id, name=it.name, hsn=it.hsn,
            qty=it.qty, unit=it.unit, rate=it.rate, discount=it.discount,
            gst_rate=it.gst_rate, taxable_value=line_taxable, net_amount=net,
        ))

    grand_total = taxable_total + tax_total
    if orig and grand_total > orig.total_amount:
        raise HTTPException(400, "रिटर्न राशि मूल बिल राशि से ज़्यादा नहीं हो सकती।")

    cgst = (tax_total / 2).quantize(Decimal("0.01")) if intra else Decimal("0.00")
    sgst = (tax_total - cgst) if intra else Decimal("0.00")
    igst = Decimal("0.00") if intra else tax_total

    ret = SalesReturn(
        company_id=company.id,
        original_bill_id=orig.id if orig else None,
        party_id=orig.party_id if orig else None,
        **payload.model_dump(exclude={"items"}),
        taxable_amount=taxable_total, cgst=cgst, sgst=sgst, igst=igst,
        total_tax=tax_total, total_amount=grand_total,
        items=ret_items,
    )
    db.add(ret)
    db.flush()

    if not payload.is_draft:
        for it in ret_items:
            if it.product_id:
                prod = db.get(Product, it.product_id)
                if prod and prod.company_id == company.id:
                    prod.stock += it.qty
                    db.add(StockMovement(
                        company_id=company.id, product_id=prod.id,
                        movement_date=payload.return_date, movement_type="sales_return",
                        quantity=it.qty, reference_no=payload.return_no,
                    ))
        if orig and orig.party_id:
            party = db.get(Party, orig.party_id)
            if party and party.company_id == company.id:
                party.balance = max(Decimal("0.00"), party.balance - grand_total)

    db.commit()
    db.refresh(ret)
    return ret