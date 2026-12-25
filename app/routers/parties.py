from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.party import Party
from app.schemas.party import PartyCreate, PartyUpdate, PartyOut, PartyListResponse

router = APIRouter(prefix="/parties", tags=["Parties (SCR-007)"])


@router.get("", response_model=PartyListResponse)
def list_parties(
    q: Optional[str] = None,
    party_type: Optional[str] = None,
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    all_rows = db.execute(select(Party).where(Party.company_id == company.id)).scalars().all()
    summary = {
        "total": len(all_rows),
        "customers": sum(1 for p in all_rows if p.party_type == "ग्राहक"),
        "suppliers": sum(1 for p in all_rows if p.party_type == "सप्लायर"),
        "inactive": sum(1 for p in all_rows if p.status == "निष्क्रिय"),
        "total_receivable": sum((p.balance for p in all_rows if p.ledger_type == "वकाया"), 0),
        "total_payable": sum((p.balance for p in all_rows if p.ledger_type == "देय"), 0),
    }

    stmt = select(Party).where(Party.company_id == company.id)
    if q:
        stmt = stmt.where(or_(Party.name.ilike(f"%{q}%"), Party.mobile.ilike(f"%{q}%"), Party.gstin.ilike(f"%{q}%")))
    if party_type and party_type not in ("सभी प्रकार", "all"):
        stmt = stmt.where(Party.party_type == party_type)
    if status and status != "सभी स्थिति":
        stmt = stmt.where(Party.status == status)

    filtered = db.execute(stmt.order_by(Party.id.desc())).scalars().all()
    start = (page - 1) * limit
    return PartyListResponse(summary=summary, items=filtered[start:start + limit], total=len(filtered))


@router.post("", response_model=PartyOut, status_code=201)
def create_party(payload: PartyCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    ledger = "देय" if payload.party_type == "सप्लायर" else "वकाया"
    party = Party(company_id=company.id, ledger_type=ledger, **payload.model_dump())
    db.add(party)
    db.commit()
    db.refresh(party)
    return party


@router.put("/{party_id}", response_model=PartyOut)
def update_party(party_id: int, payload: PartyUpdate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    party = db.execute(select(Party).where(Party.id == party_id, Party.company_id == company.id)).scalar_one_or_none()
    if not party:
        raise HTTPException(404, "पार्टी नहीं मिली।")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(party, k, v)
    db.commit()
    db.refresh(party)
    return party


@router.delete("/{party_id}")
def deactivate_party(party_id: int, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    party = db.execute(select(Party).where(Party.id == party_id, Party.company_id == company.id)).scalar_one_or_none()
    if not party:
        raise HTTPException(404, "पार्टी नहीं मिली।")
    party.status = "निष्क्रिय"
    db.commit()
    return {"detail": "पार्टी निष्क्रिय कर दी गई।"}