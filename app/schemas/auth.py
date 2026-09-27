from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class RegisterRequest(BaseModel):
    company_name: str
    company_type: str = "proprietorship"
    owner_name: str
    owner_mobile: str = Field(min_length=10, max_length=15)
    password: str = Field(min_length=4)


class LoginRequest(BaseModel):
    mobile: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"
    company: "CompanyBrief"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    mobile: str
    role: str


class CompanyBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    owner_name: str
    onboarding_completed: bool
    license_valid_until: Optional[date] = None


TokenResponse.model_rebuild()
