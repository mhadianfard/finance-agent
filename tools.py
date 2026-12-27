from typing import Any
from datetime import date
from transactions import TRANSACTIONS
from receipts import RECEIPTS

def get_transaction(transaction_id: str) -> dict[str, Any]:
    """get a transaction by its id"""
    transaction = TRANSACTIONS.get(transaction_id)
    if transaction is None:
        return {"error": f"No transaction with ID {transaction_id}"}

    return {"id": transaction_id, **transaction}


def find_similar_transactions(merchant_substring: str) -> list[dict[str, Any]]:
    """Will return a list of transactions that contain the supplied merchant_substring in its merchant attribute"""
    return [{"id": t_id, **t} for t_id, t in TRANSACTIONS.items() if merchant_substring.lower() in t["merchant"].lower()]


def search_receipts(anchor_date: str, delta_days: int = 3, seller_keywords: list[str] | None = None) -> list[dict[str, Any]]:
    """Will find receipts `delta_days` days before and after the specified `anchor_date`, where the receipt's `seller` contains at least one of the `seller_keywords` specified (if any provided)."""

    anchor = date.fromisoformat(anchor_date)
    receipts = [{
            "id": r_id,
            **r
        } for r_id, r in RECEIPTS.items() if 
            abs((date.fromisoformat(r["date"])-anchor)).days <= abs(delta_days) and (
                not seller_keywords or 
                any(keyword.lower() in r["seller"].lower() for keyword in seller_keywords)
            )
    ]
    
    return receipts
