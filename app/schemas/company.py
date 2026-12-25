import re
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

MOBILE_RE = re.compile(r"^[6-9]\d{9}$")
PINCODE_RE = re.compile(r"^\d{6}$")
GSTIN_RE = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$")
PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$")


def _clean_optional(v: Optional[str]) -> Optional[str]:
    if v is None:
        return None
    v = v.strip()
    return v if v else None


class CompanySetupRequest(BaseModel):
    """SCR-002 Company Setup wizard payload (all 4 input steps submitted together)."""

    # Step 1 (Required)
    name: str = Field(..., min_length=2, max_length=255)
    company_type: str = Field(..., min_length=2, max_length=80)
    owner_name: str = Field(..., min_length=2, max_length=255)
    mobile: str = Field(..., min_length=10, max_length=15)

    # Step 2 (Required)
    address: str = Field(..., min_length=5, max_length=500)
    state: str = Field(..., min_length=2, max_length=100)
    district: str = Field(..., min_length=2, max_length=100)
    city: str = Field(..., min_length=2, max_length=100)
    pincode: str = Field(..., min_length=6, max_length=6)

    # Step 3
    business_type: str = Field(..., min_length=2, max_length=80)
    main_product: Optional[str] = Field(default=None, max_length=255)
    business_start_date: date
    gst_number: Optional[str] = Field(default=None, max_length=15)

    # Step 4
    pan_number: Optional[str] = Field(default=None, max_length=10)
    bank_name: Optional[str] = Field(default=None, max_length=100)
    fy_start_month: str = Field(default="अप्रैल", min_length=2, max_length=20)
    confirm: bool = Field(..., description="पुष्टि चेकबॉक्स (must be True)")

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, v: str) -> str:
        digits = re.sub(r"\D", "", v)
        if digits.startswith("91") and len(digits) == 12:
            digits = digits[2:]
        if not MOBILE_RE.match(digits):
            raise ValueError("कृपया 10 अंकों का वैध मोबाइल नंबर दर्ज करें।")
        return digits

    @field_validator("pincode")
    @classmethod
    def validate_pincode(cls, v: str) -> str:
        v = v.strip()
        if not PINCODE_RE.match(v):
            raise ValueError("कृपया 6 अंकों का वैध पिन कोड दर्ज करें।")
        return v

    @field_validator("gst_number")
    @classmethod
    def validate_gst(cls, v: Optional[str]) -> Optional[str]:
        v = _clean_optional(v)
        if v is None:
            return None
        v = v.upper()
        if not GSTIN_RE.match(v):
            raise ValueError("कृपया 15 अंकों का वैध GST नंबर दर्ज करें।")
        return v

    @field_validator("pan_number")
    @classmethod
    def validate_pan(cls, v: Optional[str]) -> Optional[str]:
        v = _clean_optional(v)
        if v is None:
            return None
        v = v.upper()
        if not PAN_RE.match(v):
            raise ValueError("कृपया 10 अंकों का वैध PAN नंबर दर्ज करें।")
        return v

    @field_validator("main_product", "bank_name")
    @classmethod
    def clean_optional_strings(cls, v: Optional[str]) -> Optional[str]:
        return _clean_optional(v)

    @field_validator("confirm")
    @classmethod
    def must_confirm(cls, v: bool) -> bool:
        if not v:
            raise ValueError("कृपया आगे बढ़ने से पहले जानकारी की पुष्टि करें।")
        return v


class CompanyUpdateRequest(BaseModel):
    """SCR-014 Settings > व्यवसाय की जानकारी / बिल सेटिंग."""

    name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    company_type: Optional[str] = Field(default=None, max_length=80)
    owner_name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    address: Optional[str] = Field(default=None, max_length=500)
    state: Optional[str] = Field(default=None, max_length=100)
    district: Optional[str] = Field(default=None, max_length=100)
    city: Optional[str] = Field(default=None, max_length=100)
    pincode: Optional[str] = Field(default=None, max_length=6)
    business_type: Optional[str] = Field(default=None, max_length=80)
    main_product: Optional[str] = Field(default=None, max_length=255)
    business_start_date: Optional[date] = None
    gst_number: Optional[str] = Field(default=None, max_length=15)
    pan_number: Optional[str] = Field(default=None, max_length=10)
    bank_name: Optional[str] = Field(default=None, max_length=100)
    fy_start_month: Optional[str] = Field(default=None, max_length=20)
    logo_url: Optional[str] = Field(default=None, max_length=500)
    bill_prefix: Optional[str] = Field(default=None, max_length=20)
    purchase_bill_prefix: Optional[str] = Field(default=None, max_length=20)
    tagline: Optional[str] = Field(default=None, max_length=255)

    @field_validator("pincode")
    @classmethod
    def validate_pincode(cls, v: Optional[str]) -> Optional[str]:
        v = _clean_optional(v)
        if v is not None and not PINCODE_RE.match(v):
            raise ValueError("कृपया 6 अंकों का वैध पिन कोड दर्ज करें।")
        return v

    @field_validator("gst_number")
    @classmethod
    def validate_gst(cls, v: Optional[str]) -> Optional[str]:
        v = _clean_optional(v)
        if v is not None:
            v = v.upper()
            if not GSTIN_RE.match(v):
                raise ValueError("कृपया 15 अंकों का वैध GST नंबर दर्ज करें।")
        return v

    @field_validator("pan_number")
    @classmethod
    def validate_pan(cls, v: Optional[str]) -> Optional[str]:
        v = _clean_optional(v)
        if v is not None:
            v = v.upper()
            if not PAN_RE.match(v):
                raise ValueError("कृपया 10 अंकों का वैध PAN नंबर दर्ज करें।")
        return v


class CompanySetupStatusOut(BaseModel):
    onboarding_completed: bool
    next_screen: str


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
    bank_name: Optional[str] = None
    fy_start_month: str
    license_valid_until: Optional[date] = None
    logo_url: Optional[str] = None
    bill_prefix: str
    purchase_bill_prefix: str
    tagline: str
    onboarding_completed: bool
    setup_confirmed_at: Optional[datetime] = None