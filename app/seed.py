"""
Seeds a demo company so the frontend can be browsed against real data
immediately, mirroring the numbers used in the screen designs.

Usage:
    .venv/bin/python -m app.seed
"""
from datetime import date, timedelta
from decimal import Decimal

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.company import Company
from app.models.user import User
from app.models.fund_account import FundAccount
from app.models.product import Product
from app.models.party import Party

DEMO_MOBILE = "9876543210"
DEMO_PASSWORD = "demo1234"


def run():
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.mobile == DEMO_MOBILE).first()
        if existing:
            print(f"Demo user {DEMO_MOBILE} already exists (company_id={existing.company_id}). Skipping.")
            return

        company = Company(
            name="श्री कृष्णा ट्रेडर्स",
            owner_name="विकास जी",
            owner_mobile=DEMO_MOBILE,
            address="MG Road",
            state="Bihar",
            district="Patna",
            city="Patna",
            pincode="800001",
            business_type="trading",
            gst_number="10ABCDE1234F1Z5",
            license_valid_until=date.today() + timedelta(days=180),
            onboarding_completed=True,
        )
        db.add(company)
        db.flush()

        user = User(
            company_id=company.id, name="विकास जी", mobile=DEMO_MOBILE,
            password_hash=hash_password(DEMO_PASSWORD), role="owner",
        )
        db.add(user)

        cash = FundAccount(company_id=company.id, account_type="cash", name="नकद (Cash)", is_default=True, balance=15750)
        bank = FundAccount(
            company_id=company.id, account_type="bank", name="SBI Current A/c - 12345678901",
            bank_name="SBI", account_number="12345678901", opening_balance=125780, balance=125780,
        )
        db.add_all([cash, bank])

        products = [
            Product(company_id=company.id, name="सीमेंट 50kg", hsn_code="2523", category="Building Material", unit="BAG", sale_rate=350, purchase_rate=310, default_gst_pct=5, opening_stock=152, current_stock=152, low_stock_threshold=20),
            Product(company_id=company.id, name="सरिया 10mm", hsn_code="7214", category="Iron & Steel", unit="KG", sale_rate=60, purchase_rate=52, default_gst_pct=18, opening_stock=420, current_stock=420, low_stock_threshold=50),
            Product(company_id=company.id, name="ईंट (Bricks)", hsn_code="6904", category="Building Material", unit="PCS", sale_rate=7, purchase_rate=5.5, default_gst_pct=5, opening_stock=1250, current_stock=1250, low_stock_threshold=100),
            Product(company_id=company.id, name="पेंट 20L", hsn_code="3208", category="Paints", unit="PCS", sale_rate=1450, purchase_rate=1250, default_gst_pct=18, opening_stock=5, current_stock=5, low_stock_threshold=10),
            Product(company_id=company.id, name="वायर 1.5mm", hsn_code="8544", category="Electrical", unit="MTR", sale_rate=12, purchase_rate=9.5, default_gst_pct=18, opening_stock=85, current_stock=85, low_stock_threshold=20),
        ]
        db.add_all(products)

        parties = [
            Party(company_id=company.id, name="Shiv Traders", party_type="customer", mobile="9876543210", gstin="10ABCDE1234F1Z5", state="Bihar", city="Patna", balance=125680),
            Party(company_id=company.id, name="Rohit Kumar", party_type="customer", mobile="7001234567", state="Bihar", city="Ara", balance=85250),
            Party(company_id=company.id, name="Ganesh Supply Co.", party_type="supplier", mobile="9123456780", gstin="10FGHJK5678K1Z3", state="Bihar", city="Gaya", balance=145600),
            Party(company_id=company.id, name="Bharat Steel Works", party_type="supplier", mobile="9933445566", gstin="10BSWPS1234L1Z8", state="Bihar", city="Muzaffarpur", balance=98450),
        ]
        db.add_all(parties)

        db.commit()
        print(f"Seeded demo company '{company.name}' (id={company.id}).")
        print(f"Login with mobile={DEMO_MOBILE} password={DEMO_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    run()
