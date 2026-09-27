from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.party import Party
from app.schemas.party import PartyCreate, PartyUpdate, PartyOut, PartySummary

router = APIRouter(prefix="/parties", tags=["Parties"])


@router.get("", response_model=List[PartyOut])
def list_parties(
    q: Optional[str] = Query(None, description="पार्टी नाम, मोबाइल, GSTIN से खोजें"),
    party_type: Optional[str] = Query(None, description="customer | supplier"),
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    query = db.query(Party).filter(Party.company_id == company.id)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Party.name.ilike(like), Party.mobile.ilike(like), Party.gstin.ilike(like)))
    if party_type:
        query = query.filter(Party.party_type == party_type)
    if status:
        query = query.filter(Party.status == status)
    return query.order_by(Party.name).all()


@router.get("/summary", response_model=PartySummary)
def party_summary(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    parties = db.query(Party).filter(Party.company_id == company.id).all()
    customers = [p for p in parties if p.party_type == "customer"]
    suppliers = [p for p in parties if p.party_type == "supplier"]
    inactive = sum(1 for p in parties if p.status == "inactive")
    return PartySummary(
        total=len(parties),
        customers=len(customers),
        suppliers=len(suppliers),
        inactive=inactive,
        total_receivable=sum((p.balance or Decimal(0)) for p in customers if p.balance and p.balance > 0),
        total_payable=sum((p.balance or Decimal(0)) for p in suppliers if p.balance and p.balance > 0),
    )


@router.post("", response_model=PartyOut, status_code=201)
def create_party(payload: PartyCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    if payload.party_type not in ("customer", "supplier"):
        raise HTTPException(status_code=400, detail="पार्टी प्रकार customer या supplier होना चाहिए।")
    party = Party(company_id=company.id, balance=payload.opening_balance, **payload.model_dump())
    db.add(party)
    db.commit()
    db.refresh(party)
    return party


@router.put("/{party_id}", response_model=PartyOut)
def update_party(
    party_id: int, payload: PartyUpdate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)
):
    party = db.query(Party).filter(Party.id == party_id, Party.company_id == company.id).first()
    if not party:
        raise HTTPException(status_code=404, detail="पार्टी नहीं मिली।")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(party, field, value)
    db.add(party)
    db.commit()
    db.refresh(party)
    return party


@router.delete("/{party_id}", status_code=204)
def delete_party(party_id: int, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    party = db.query(Party).filter(Party.id == party_id, Party.company_id == company.id).first()
    if not party:
        raise HTTPException(status_code=404, detail="पार्टी नहीं मिली।")
    party.status = "inactive"
    db.add(party)
    db.commit()
    return None
