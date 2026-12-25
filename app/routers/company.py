from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_company
from app.models.fund_account import FundAccount
from app.models.company import Company

from app.schemas.company import (
    CompanySetupRequest,
    CompanyUpdateRequest,
    CompanyOut,
    CompanySetupStatusOut,
)

router = APIRouter(prefix="/company", tags=["Company"])


@router.get("/me", response_model=CompanyOut)
def get_my_company(company: Company = Depends(get_current_company)):
    return company


@router.get("/setup-status", response_model=CompanySetupStatusOut)
def get_setup_status(company: Company = Depends(get_current_company)):
    """Used on app launch to route between SCR-002 (Company Setup) and SCR-003 (Home)."""
    return CompanySetupStatusOut(
        onboarding_completed=company.onboarding_completed,
        next_screen="SCR-003" if company.onboarding_completed else "SCR-002",
    )


@router.put("/setup", response_model=CompanyOut)
def complete_setup(
    payload: CompanySetupRequest,
    db: Session = Depends(get_db),
    company: Company = Depends(get_current_company),
):
      # Enforce "one company = one mobile number" if mobile was changed during setup
    if payload.mobile != company.owner_mobile:
        existing = db.execute(
            select(Company).where(
                Company.owner_mobile == payload.mobile,
                Company.id != company.id,
            )
        ).scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="यह मोबाइल नंबर पहले से किसी अन्य कंपनी के साथ पंजीकृत है।",
            )
        company.owner_mobile = payload.mobile

    # Apply validated fields
    setup_data = payload.model_dump(exclude={"mobile", "confirm"})
    for field, value in setup_data.items():
        setattr(company, field, value)

    company.onboarding_completed = True
    company.setup_confirmed_at = datetime.now(timezone.utc)
    db.add(company)

    # Provision default Cash account if none exists for this company
    has_cash = db.execute(
        select(FundAccount).where(
            FundAccount.company_id == company.id,
            FundAccount.account_type == "cash",
        )
    ).scalar_one_or_none()

    if not has_cash:
        db.add(
            FundAccount(
                company_id=company.id,
                name="नकद (Cash)",
                account_type="cash",
                opening_balance=0,
                current_balance=0,
            )
        )

    # Provision Bank account if user selected a bank in Step 4
    if payload.bank_name:
        has_bank = db.execute(
            select(FundAccount).where(
                FundAccount.company_id == company.id,
                FundAccount.name == payload.bank_name,
            )
        ).scalar_one_or_none()

        if not has_bank:
            db.add(
                FundAccount(
                    company_id=company.id,
                    name=payload.bank_name,
                    account_type="bank",
                    balance=0,
                    opening_balance=0,
                    current_balance=0,
                )
            )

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