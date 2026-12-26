from typing import Any
from transactions import TRANSACTIONS

def get_transaction(transaction_id: str) -> dict[str, Any]:
    """get a transaction by its id"""
    transaction = TRANSACTIONS.get(transaction_id)
    if transaction is None:
        return {"error": f"No transaction with ID {transaction_id}"}

    return {"id": transaction_id, **transaction}


def find_similar_transactions(merchant_substring: str) -> list[dict[str, Any]]:
    """Will return a list of transactions that contain the supplied merchant_substring in its merchant attribute"""
    return [{"id": t_id, **t} for t_id, t in TRANSACTIONS.items() if merchant_substring.lower() in t["merchant"].lower()]
