"""Invented transactions for milestone 1. No real data belongs in this file.

Amounts are in Canadian dollars. Negative means money out, positive means money in.
"""

TRANSACTIONS = {
    "T-101": {
        "date": "2026-11-02",
        "merchant": "MAPLE LANE GROCERS #14",
        "amount": -86.42,
        "account": "Joint chequing",
        "category": "Groceries",
        "note": None,
    },
    "T-102": {
        "date": "2026-11-03",
        "merchant": "NORTHWIND HYDRO",
        "amount": -124.10,
        "account": "Joint chequing",
        "category": "Utilities",
        "note": "October bill",
    },
    "T-103": {
        "date": "2026-11-05",
        "merchant": "SQ *BLUE HERON 0092",
        "amount": -54.00,
        "account": "Credit card",
        "category": None,
        "note": None,
    },
    "T-104": {
        "date": "2026-11-06",
        "merchant": "PINE & PAPER BOOKS",
        "amount": -31.75,
        "account": "Credit card",
        "category": "Books",
        "note": "Birthday gift",
    },
    "T-105": {
        "date": "2026-11-09",
        "merchant": "PINE & PAPER BOOKS",
        "amount": 31.75,
        "account": "Credit card",
        "category": None,
        "note": None,
    },
}
