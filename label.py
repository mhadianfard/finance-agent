"""Label transactions by hand. Your answers become the ground truth for evals.py.

Run: python label.py
Answers are saved to eval_cases.json after each one, so you can stop and resume.
"""

import json
import os
import re
from datetime import date

from rich.console import Console
from rich.table import Table

from categories import CATEGORIES
from receipts import RECEIPTS
from transactions import TRANSACTIONS

CASES_FILE = "eval_cases.json"
RECEIPT_DAYS = 10
FIRST_CASES = [
    {"transaction_id": "T-083", "expected_category": "Restaurants"},
    {"transaction_id": "T-103", "expected_category": "Coffee"},
    {"transaction_id": "T-105", "expected_category": "Books"},
    {"transaction_id": "T-106", "expected_category": None},
]
console = Console()


def load_cases():
    if not os.path.exists(CASES_FILE):
        return list(FIRST_CASES)
    with open(CASES_FILE, encoding="utf-8") as file:
        return json.load(file)


def save_cases(cases):
    with open(CASES_FILE, "w", encoding="utf-8") as file:
        json.dump(cases, file, indent=2)


def show(t_id, position, total):
    t = TRANSACTIONS[t_id]
    console.rule(f"{t_id}  ({position} of {total})")
    console.print(f"[bold]{t['merchant']}[/bold]   {t['amount']:.2f}   {t['date']}   {t['account']}   note: {t['note'] or '-'}\n")

    word = max(re.findall(r"[A-Za-z]+", t["merchant"]), key=len)
    others = Table(title=f'Other charges containing "{word}"', title_justify="left")
    for column in ("ID", "Date", "Merchant", "Amount", "Category", "Note"):
        others.add_column(column)
    for o_id, o in TRANSACTIONS.items():
        if o_id != t_id and word.lower() in o["merchant"].lower():
            others.add_row(o_id, o["date"], o["merchant"], f"{o['amount']:.2f}", o["category"] or "-", o["note"] or "-")
    console.print(others if others.row_count else f'No other charges containing "{word}".')

    nearby = Table(title=f"Receipts within {RECEIPT_DAYS} days", title_justify="left")
    for column in ("ID", "Date", "Seller", "Total", "Items"):
        nearby.add_column(column)
    for r_id, r in RECEIPTS.items():
        if abs((date.fromisoformat(r["date"]) - date.fromisoformat(t["date"])).days) <= RECEIPT_DAYS:
            nearby.add_row(r_id, r["date"], r["seller"], f"{r['total']:.2f}", ", ".join(r["items"]))
    console.print(nearby if nearby.row_count else f"No receipts within {RECEIPT_DAYS} days.")


def main():
    names = list(CATEGORIES)
    cases = load_cases()
    save_cases(cases)
    to_label = [t_id for t_id in TRANSACTIONS if t_id >= "T-107"]

    while True:
        done = {case["transaction_id"] for case in cases}
        remaining = [t_id for t_id in to_label if t_id not in done]
        if not remaining:
            console.print(f"\n[green]All done. {len(cases)} cases are in {CASES_FILE}.[/green]")
            return

        show(remaining[0], len(to_label) - len(remaining) + 1, len(to_label))
        console.print("\n" + "  ".join(f"[cyan]{i}[/cyan] {name}" for i, name in enumerate(names, 1)))
        answer = console.input("[bold]Number, ? for not sure, u to undo the last one, q to quit: [/bold]").strip().lower()

        if answer == "q":
            return
        if answer == "u":
            if len(cases) > len(FIRST_CASES):
                cases.pop()
        elif answer == "?":
            cases.append({"transaction_id": remaining[0], "expected_category": None})
        elif answer.isdigit() and 1 <= int(answer) <= len(names):
            cases.append({"transaction_id": remaining[0], "expected_category": names[int(answer) - 1]})
        else:
            console.print("[red]I didn't understand that, try again.[/red]")
        save_cases(cases)


if __name__ == "__main__":
    main()
