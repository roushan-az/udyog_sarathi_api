from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.models.company import Company

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="कृपया दोबारा लॉगिन करें (Invalid or expired session)",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exception
    payload = decode_access_token(token)
    if not payload:
        raise credentials_exception
    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    user = db.get(User, int(user_id))
    if user is None or not user.is_active:
        raise credentials_exception
    return user


def get_current_company(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Company:
    """Every screen scopes its data to the logged-in user's company (multi-tenant isolation)."""
    company = db.get(Company, user.company_id)
    if not company:
        raise HTTPException(status_code=404, detail="व्यवसाय की जानकारी नहीं मिली। कृपया पहले Company Setup पूरा करें।")
    return company
