import enum


class CompanyType(str, enum.Enum):
    proprietorship = "proprietorship"
    partnership = "partnership"
    private_limited = "private_limited"
    other = "other"


class BusinessType(str, enum.Enum):
    trading = "trading"
    service = "service"
    manufacturing = "manufacturing"


class UserRole(str, enum.Enum):
    owner = "owner"
    staff = "staff"
    accountant = "accountant"


class PartyType(str, enum.Enum):
    customer = "customer"
    supplier = "supplier"


class PartyStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"


class ProductStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"


class AccountType(str, enum.Enum):
    cash = "cash"
    bank = "bank"


class BillType(str, enum.Enum):
    tax_invoice = "tax_invoice"
    retail = "retail"
    exempt = "exempt"
    sez = "sez"
    export = "export"


class DocStatus(str, enum.Enum):
    draft = "draft"
    saved = "saved"
    cancelled = "cancelled"


class ExpenseType(str, enum.Enum):
    operational = "operational"
    capital = "capital"
    personal = "personal"


class ReceiptType(str, enum.Enum):
    customer_receipt = "customer_receipt"
    other_income = "other_income"
    loan_received = "loan_received"
    owner_fund_addition = "owner_fund_addition"


class PaymentType(str, enum.Enum):
    supplier_payment = "supplier_payment"
    customer_refund = "customer_refund"
    salary_payment = "salary_payment"
    other_payment = "other_payment"


class TransferType(str, enum.Enum):
    cash_deposit = "cash_deposit"
    cash_withdrawal = "cash_withdrawal"
    bank_transfer = "bank_transfer"
    cheque_deposit = "cheque_deposit"
    cheque_withdrawal = "cheque_withdrawal"


class StockMovementType(str, enum.Enum):
    opening = "opening"
    purchase = "purchase"
    sale = "sale"
    sale_return = "sale_return"
    purchase_return = "purchase_return"
    transfer_in = "transfer_in"
    transfer_out = "transfer_out"
    adjustment = "adjustment"


class ReturnMode(str, enum.Enum):
    credit_note = "credit_note"
    sales_return = "sales_return"
