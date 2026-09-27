from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.core.deps import get_current_user
from app.models.company import Company
from app.models.user import User
from app.models.fund_account import FundAccount
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserOut, CompanyBrief

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """
    SCR-002 Company Setup: creates the Company + the owner's User account in one step.
    'One mobile number = one company' per the screen design notes.
    """
    existing = db.query(User).filter(User.mobile == payload.owner_mobile).first()
    if existing:
        raise HTTPException(status_code=400, detail="इस मोबाइल नंबर से पहले से एक खाता मौजूद है। कृपया लॉगिन करें।")

    company = Company(
        name=payload.company_name,
        company_type=payload.company_type,
        owner_name=payload.owner_name,
        owner_mobile=payload.owner_mobile,
    )
    db.add(company)
    db.flush()  # get company.id

    user = User(
        company_id=company.id,
        name=payload.owner_name,
        mobile=payload.owner_mobile,
        password_hash=hash_password(payload.password),
        role="owner",
    )
    db.add(user)

    # Every company starts with a default "Cash in hand" account (used by SCR-008/009/010/011)
    cash_account = FundAccount(company_id=company.id, account_type="cash", name="नकद (Cash)", is_default=True)
    db.add(cash_account)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="खाता बनाने में समस्या हुई। कृपया पुनः प्रयास करें।")

    db.refresh(user)
    db.refresh(company)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserOut.model_validate(user),
        company=CompanyBrief.model_validate(company),
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.mobile == payload.mobile).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="मोबाइल नंबर या पासवर्ड गलत है।")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="यह खाता निष्क्रिय है। कृपया सहायता केंद्र से संपर्क करें।")

    company = db.get(Company, user.company_id)
    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserOut.model_validate(user),
        company=CompanyBrief.model_validate(company),
    )


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
