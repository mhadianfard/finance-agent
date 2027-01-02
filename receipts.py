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
    "R-06": {
        "date": "2026-11-14",
        "seller": "Harbour View Pharmacy",
        "total": 31.20,
        "items": ["Shampoo", "Hand cream"],
    },
    "R-07": {
        "date": "2026-11-17",
        "seller": "Megamart",
        "total": 118.40,
        "items": ["Desk lamp", "Storage bins x3", "Light bulbs"],
    },
    "R-08": {
        "date": "2026-11-22",
        "seller": "Online Marketplace",
        "total": 45.99,
        "items": ["Yoga mat", "Resistance bands"],
    },
    "R-09": {
        "date": "2026-11-26",
        "seller": "Megamart",
        "total": -39.99,
        "items": ["Return: rain jacket"],
    },
    "R-10": {
        "date": "2026-11-27",
        "seller": "The Nightjar Bistro",
        "total": 72.00,
        "items": ["Tasting menu x2", "Tip"],
    },
    "R-11": {
        "date": "2026-12-05",
        "seller": "Parkview Hotel",
        "total": 34.00,
        "items": ["Lobby cafe: sandwich x2", "Soup"],
    },
    "R-12": {
        "date": "2026-12-06",
        "seller": "Hope Shelter Thrift Store",
        "total": 55.00,
        "items": ["Winter coat, used"],
    },
    "R-13": {
        "date": "2026-12-10",
        "seller": "Greenleaf Market",
        "total": 88.45,
        "items": ["Streambox gift card 50.00", "Cheese", "Bread", "Bananas", "Coffee beans"],
    },
    "R-14": {
        "date": "2026-12-13",
        "seller": "Pine & Paper Books",
        "total": 54.00,
        "items": ["Cookbook", "Wall calendar"],
    },
    "R-15": {
        "date": "2026-12-17",
        "seller": "Airlink",
        "total": 412.60,
        "items": ["Return flight, 1 passenger"],
    },
    "R-16": {
        "date": "2026-12-12",
        "seller": "Oak & Iron Hardware",
        "total": 96.50,
        "items": ["Steel-toe boots"],
    },
}
