from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Date, DateTime, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Company(Base, PKMixin, TimestampMixin):
    """
    One business / company. In this app "one mobile number = one company"
    (see SCR-002 design note), so `owner_mobile` is unique.
    """

    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    company_type: Mapped[str] = mapped_column(String(40), default="proprietorship")
    owner_name: Mapped[str] = mapped_column(String(255), nullable=False)
    owner_mobile: Mapped[str] = mapped_column(String(15), unique=True, index=True, nullable=False)

    address: Mapped[Optional[str]] = mapped_column(String(500))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    district: Mapped[Optional[str]] = mapped_column(String(100))
    city: Mapped[Optional[str]] = mapped_column(String(100))
    pincode: Mapped[Optional[str]] = mapped_column(String(10))

    business_type: Mapped[Optional[str]] = mapped_column(String(40))
    main_product: Mapped[Optional[str]] = mapped_column(String(255))
    business_start_date: Mapped[Optional[date]] = mapped_column(Date)

    gst_number: Mapped[Optional[str]] = mapped_column(String(20))
    pan_number: Mapped[Optional[str]] = mapped_column(String(20))
    fy_start_month: Mapped[str] = mapped_column(String(20), default="अप्रैल")

    # License (SCR-003 Home Screen shows license validity banner)
    license_valid_until: Mapped[Optional[date]] = mapped_column(Date)

    # Bill settings (SCR-014 > बिल सेटिंग)
    logo_url: Mapped[Optional[str]] = mapped_column(String(500))
    bill_prefix: Mapped[str] = mapped_column(String(20), default="INV-")
    purchase_bill_prefix: Mapped[str] = mapped_column(String(20), default="PB-")
    tagline: Mapped[str] = mapped_column(String(255), default="आपके व्यवसाय के तरक्की में भरोसेमंद साथी")

    onboarding_completed: Mapped[bool] = mapped_column(default=False)

    users = relationship("User", back_populates="company", cascade="all, delete-orphan")
    accounts = relationship("FundAccount", back_populates="company", cascade="all, delete-orphan")
