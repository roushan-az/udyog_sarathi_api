from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


class CompanySetupRequest(BaseModel):
    """SCR-002 Company Setup wizard payload (all 5 steps submitted together)."""

    name: str
    company_type: str = "proprietorship"
    owner_name: str
    mobile: str

    address: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None

    business_type: Optional[str] = None
    main_product: Optional[str] = None
    business_start_date: Optional[date] = None
    gst_number: Optional[str] = None

    pan_number: Optional[str] = None
    fy_start_month: str = "अप्रैल"


class CompanyUpdateRequest(BaseModel):
    name: Optional[str] = None
    owner_name: Optional[str] = None
    address: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None
    fy_start_month: Optional[str] = None
    logo_url: Optional[str] = None
    bill_prefix: Optional[str] = None
    purchase_bill_prefix: Optional[str] = None
    tagline: Optional[str] = None


class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    company_type: str
    owner_name: str
    owner_mobile: str
    address: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    business_type: Optional[str] = None
    main_product: Optional[str] = None
    business_start_date: Optional[date] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None
    fy_start_month: str
    license_valid_until: Optional[date] = None
    logo_url: Optional[str] = None
    bill_prefix: str
    purchase_bill_prefix: str
    tagline: str
    onboarding_completed: bool
