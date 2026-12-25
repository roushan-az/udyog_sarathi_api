# app/routers/support.py
from typing import Literal
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.models.support import SupportTicket

router = APIRouter(prefix="/support", tags=["Support (SCR-015)"])


class TicketCreate(BaseModel):
    ticket_type: Literal["complaint", "suggestion"]
    subject: str = Field(..., min_length=3, max_length=200)
    message: str = Field(..., min_length=5, max_length=1000)


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_type: str
    subject: str
    message: str
    status: str


@router.get("", response_model=list[TicketOut])
def list_tickets(db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    return db.execute(
        select(SupportTicket).where(SupportTicket.company_id == company.id).order_by(SupportTicket.id.desc())
    ).scalars().all()


@router.post("", response_model=TicketOut, status_code=201)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db), company: Company = Depends(get_current_company)):
    ticket = SupportTicket(company_id=company.id, **payload.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket