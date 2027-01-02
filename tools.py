import json

from typing import Any
from datetime import date, datetime

from rich.prompt import Prompt
from rich.console import Console
from rich.markdown import Markdown

from categories import CATEGORIES
from transactions import TRANSACTIONS
from receipts import RECEIPTS


IN_TEST_MODE = False;
test_mode_settings = {
    "subject_transaction_id": None
}

def get_transaction(transaction_id: str) -> dict[str, Any]:
    """Get a transaction by its id. Will set category to None if transaction is subject in test mode."""
    transaction = TRANSACTIONS.get(transaction_id)
    if transaction is None:
        return {"error": f"No transaction with ID {transaction_id}"}

    return_object = {"id": transaction_id, **transaction}
    if transaction_id == test_mode_settings["subject_transaction_id"]:
        return_object["category"] = None

    return return_object


def find_similar_transactions(merchant_substring: str) -> list[dict[str, Any]]:
    """Will return a list of transactions that contain the supplied merchant_substring in its merchant attribute. Will replace the category on the transaction (if any) that are the subject of a test."""
    return_list = [{"id": t_id, **t} for t_id, t in TRANSACTIONS.items() if merchant_substring.lower() in t["merchant"].lower()]

    if test_mode_settings["subject_transaction_id"]:
        for subject in (t for t in return_list if t["id"] == test_mode_settings["subject_transaction_id"]):                                 
            subject["category"] = None

    return return_list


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


def propose_category(transaction_id: str, category: str, confidence: str, explanation: str) -> dict[str, Any]:
    """Prompts the user to approve a transaction."""
    transaction = TRANSACTIONS.get(transaction_id)
    if transaction is None:
        return {"status": "error", "error":f"Transaction {transaction_id} not found."}
    if category not in CATEGORIES:
        return {"status": "error", "error":f"Unrecognized category: {category}"}
    if confidence not in ("low", "medium", "high"):
        return {"status": "error", "error":f"Confidence is not accepted: {confidence}"}
    
    console = Console()
    console.print(Markdown("## Category Proposal"))
    console.print(Markdown("### Original Transaction:"))
    console.print_json(json.dumps({"id": transaction_id, **transaction}))
    console.print(Markdown(f"**Proposed Category:** _{category}_"))
    console.print(Markdown(f"**Confidence:** _{confidence}_"))
    console.print(Markdown(f"**Reason:** _{explanation}_"))
    if not IN_TEST_MODE:
        answer = Prompt.ask("Approve?", choices=["y", "n"], default="n")
    else:
        console.print(Markdown(f"Approve?  Y _(test mode)_"))
        answer = "y"
    

    decision = {
        "type": "transaction_category_proposal",
        "timestamp": datetime.now().isoformat(),
        "transaction_id": transaction_id,
        "category": category,
        "confidence": confidence,
        "explanation": explanation
    }
    if answer == "y":
        if not IN_TEST_MODE: 
            console.print("Saving...", style="green")
        response = {"status": "approved"}
    else:
        console.print("Rejected!", style="red")
        rejection_reason = Prompt.ask("Why did you not like that proposal?")
        response = {"status": "rejected", "rejection_reason":rejection_reason}
    console.print()

    if not IN_TEST_MODE:
        try:
            with open("decisions.jsonl", "a") as file:
                file.write(json.dumps(decision|response)+"\n")
        except OSError:
            return {"status": "error", "error": "Your decision could not be saved. Do not retry. Tell the user."}
    
    return response