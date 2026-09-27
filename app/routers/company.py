from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.company import Company
from app.schemas.company import CompanySetupRequest, CompanyUpdateRequest, CompanyOut

router = APIRouter(prefix="/company", tags=["Company"])


@router.get("/me", response_model=CompanyOut)
def get_my_company(company: Company = Depends(get_current_company)):
    return company


@router.put("/setup", response_model=CompanyOut)
def complete_setup(
    payload: CompanySetupRequest,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    """Finishes the SCR-002 wizard (steps 2-5) for the already-registered company."""
    for field, value in payload.model_dump(exclude={"mobile"}).items():
        if value is not None:
            setattr(company, field, value)
    company.onboarding_completed = True
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@router.put("", response_model=CompanyOut)
def update_settings(
    payload: CompanyUpdateRequest,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
    """SCR-014 Settings > व्यवसाय की जानकारी / बिल सेटिंग."""
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(company, field, value)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company
