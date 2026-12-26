"""Invented receipts. No real data belongs in this file.

Totals are in Canadian dollars, as printed on the receipt: purchases are positive,
refunds are negative. The date is the day of purchase, which can be a day or more
before the transaction date.
"""

RECEIPTS = {
    "R-01": {
        "date": "2026-09-26",
        "seller": "Heron Park Marina",
        "total": 54.00,
        "items": ["Kayak rental, 2 hours"],
    },
    "R-02": {
        "date": "2026-10-10",
        "seller": "Blue Heron Cafe",
        "total": 61.20,
        "items": ["Dinner special x2", "Sparkling water", "Tip"],
    },
    "R-03": {
        "date": "2026-11-04",
        "seller": "Blue Heron Cafe",
        "total": 54.00,
        "items": ["Coffee beans 1 kg x2", "Pour-over filter pack"],
    },
    "R-04": {
        "date": "2026-11-05",
        "seller": "Pine & Paper Books",
        "total": 31.75,
        "items": ["Hardcover novel"],
    },
    "R-05": {
        "date": "2026-11-08",
        "seller": "Pine & Paper Books",
        "total": -31.75,
        "items": ["Return: hardcover novel"],
    },
}
