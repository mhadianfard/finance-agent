import json
import anthropic

from typing import Any
from transactions import TRANSACTIONS

def main() -> None:
    print(get_transaction("T-103"))
    print(get_transaction("T-999"))


def ask(question: str) -> str:
    """ask the model a question"""
    messages = []

def get_transaction(transaction_id: str) -> dict[str, Any]:
    """get a transaction by its id"""
    transaction = TRANSACTIONS.get(transaction_id)
    if transaction is None:
        return {"error": f"No transaction with ID {transaction_id}"}
    return transaction

if __name__ == '__main__':
    main()