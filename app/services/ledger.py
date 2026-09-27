from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.fund_account import FundAccount
from app.models.party import Party


def apply_fund_account_delta(db: Session, account: FundAccount, delta: Decimal, *, allow_negative: bool = True) -> None:
    """
    delta > 0 => money coming in (Receipt, or the 'to' side of a transfer)
    delta < 0 => money going out (Expense, Payment, or the 'from' side of a transfer)
    """
    new_balance = (account.balance or Decimal(0)) + delta
    if not allow_negative and new_balance < 0:
        raise HTTPException(status_code=400, detail=f"{account.name} में पर्याप्त शेष राशि नहीं है।")
    account.balance = new_balance
    db.add(account)


def apply_party_balance_delta(db: Session, party: Party, delta: Decimal) -> None:
    """
    For customers: delta > 0 increases वकाया (they owe us more, e.g. new sales bill);
                    delta < 0 decreases it (e.g. receipt collected).
    For suppliers: delta > 0 increases देय (we owe them more, e.g. new purchase bill);
                    delta < 0 decreases it (e.g. payment made).
    """
    party.balance = (party.balance or Decimal(0)) + delta
    db.add(party)
