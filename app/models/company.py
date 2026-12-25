from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Date, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PKMixin, TimestampMixin


class Company(Base, PKMixin, TimestampMixin):
    """
    Company Master table (SCR-002).
    One mobile number = one company (`owner_mobile` is unique).
    """

    __tablename__ = "companies"

    # Step 1: कंपनी जानकारी
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    company_type: Mapped[str] = mapped_column(String(80), default="एकल स्वामी (Proprietorship)", nullable=False)
    owner_name: Mapped[str] = mapped_column(String(255), nullable=False)
    owner_mobile: Mapped[str] = mapped_column(String(15), unique=True, index=True, nullable=False)

    # Step 2: पता जानकारी
    address: Mapped[Optional[str]] = mapped_column(String(500))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    district: Mapped[Optional[str]] = mapped_column(String(100))
    city: Mapped[Optional[str]] = mapped_column(String(100))
    pincode: Mapped[Optional[str]] = mapped_column(String(10))

    # Step 3: व्यवसाय विवरण
    business_type: Mapped[Optional[str]] = mapped_column(String(80))
    main_product: Mapped[Optional[str]] = mapped_column(String(255))
    business_start_date: Mapped[Optional[date]] = mapped_column(Date)
    gst_number: Mapped[Optional[str]] = mapped_column(String(15))

    # Step 4: अतिरिक्त जानकारी
    pan_number: Mapped[Optional[str]] = mapped_column(String(10))
    bank_name: Mapped[Optional[str]] = mapped_column(String(100))
    fy_start_month: Mapped[str] = mapped_column(String(20), default="अप्रैल", nullable=False)

    # License (SCR-003 Home Screen)
    license_valid_until: Mapped[Optional[date]] = mapped_column(Date)

    # Bill settings (SCR-014 > बिल सेटिंग)
    logo_url: Mapped[Optional[str]] = mapped_column(String(500))
    bill_prefix: Mapped[str] = mapped_column(String(20), default="INV-", nullable=False)
    purchase_bill_prefix: Mapped[str] = mapped_column(String(20), default="PB-", nullable=False)
    tagline: Mapped[str] = mapped_column(
        String(255),
        default="आपके व्यवसाय के तरक्की में भरोसेमंद साथी",
        nullable=False,
    )

    # Onboarding state
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    setup_confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    users = relationship("User", back_populates="company", cascade="all, delete-orphan")
    accounts = relationship("FundAccount", back_populates="company", cascade="all, delete-orphan")