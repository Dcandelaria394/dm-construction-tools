# quickbooks/transaction_review.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Interactive QBO transaction review helper.
# Reads a categorization review spreadsheet (CSV) and walks you through
# each flagged transaction one-by-one, letting you mark decisions.
#
# Usage:
#   python transaction_review.py --file BofA_Categorization_Review.csv
#   python transaction_review.py --file review.csv --output decisions.csv
# ────────────────────────────────────────────────────────────────────────────

import csv
import argparse
import os
from datetime import datetime

# ── Known QBO category mappings for DM Construction ─────────────────────────
CATEGORY_MAP = {
    # Correct categories for common transactions
    "paymentus":          "Utilities",
    "affirm":             "Equipment Financing",
    "builders insurance": "Insurance - Builders Risk",
    "truss":              "Job Materials - COGS",
    "cc payment":         "Credit Card Payment (liability reduction)",
    "mobile deposit":     "Job Income - needs job tag",
    "owner draw":         "Owner's Draw / Distributions",
    "subcontractor":      "Subcontractors - COGS",
    "materials":          "Job Materials - COGS",
    "fuel":               "Vehicle & Fuel",
    "home depot":         "Job Materials - COGS",
    "lowes":              "Job Materials - COGS",
    "abc supply":         "Job Materials - COGS",
    "raymond lumber":     "Job Materials - COGS",
}

DECISIONS = ["post", "fix", "skip", "delete", "question"]

def suggest_category(description: str) -> str:
    desc_lower = description.lower()
    for keyword, category in CATEGORY_MAP.items():
        if keyword in desc_lower:
            return category
    return ""

def load_transactions(filepath: str) -> list:
    transactions = []
    with open(filepath, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            row["_id"] = i
            row["_suggestion"] = suggest_category(row.get("Description", ""))
            transactions.append(row)
    return transactions

def interactive_review(transactions: list) -> list:
    decisions = []
    total = len(transactions)

    print(f"\n── Interactive Review ────────────────────────────────────────")
    print(f"   {total} transactions to review")
    print(f"   Commands: post | fix | skip | delete | question | quit\n")

    for i, txn in enumerate(transactions, 1):
        date   = txn.get("Date", "")
        desc   = txn.get("Description", "")[:50]
        amount = txn.get("Amount", "")
        cat    = txn.get("Category", "Uncategorized")
        suggest = txn.get("_suggestion", "")

        print(f"\n  [{i}/{total}] {date} | {amount:>12} | {desc}")
        print(f"  Current category: {cat}")
        if suggest:
            print(f"  Suggested:        {suggest}")

        while True:
            decision = input("  Decision [post/fix/skip/question/quit]: ").strip().lower()
            if decision == "quit":
                print("\n  Review paused. Progress saved.")
                return decisions
            if decision in DECISIONS:
                note = ""
                if decision in ("fix", "question"):
                    note = input("  Note (new category or question): ").strip()
                txn["_decision"] = decision
                txn["_note"]     = note
                decisions.append(txn)
                break
            else:
                print(f"  Invalid. Use: {' | '.join(DECISIONS)} | quit")

    return decisions

def print_summary(decisions: list):
    by_decision = {}
    for d in decisions:
        key = d.get("_decision", "unknown")
        by_decision.setdefault(key, []).append(d)

    print(f"\n── Review Summary ───────────────────────────────────────────")
    for decision, items in sorted(by_decision.items()):
        print(f"  {decision.upper():>10}: {len(items)} transactions")

    fixes = by_decision.get("fix", [])
    if fixes:
        print(f"\n  Items to fix in QBO:")
        for item in fixes:
            print(f"    - {item.get('Date', '')} | {item.get('Amount', '')} | {item.get('Description', '')[:40]}")
            if item.get("_note"):
                print(f"      → {item['_note']}")

def save_decisions(decisions: list, output_path: str):
    if not decisions:
        return
    fieldnames = [k for k in decisions[0].keys() if not k.startswith("_")]
    fieldnames += ["Decision", "Note"]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for d in decisions:
            row = {k: v for k, v in d.items() if not k.startswith("_")}
            row["Decision"] = d.get("_decision", "")
            row["Note"]     = d.get("_note", "")
            writer.writerow(row)

    print(f"\n  Decisions saved to: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — QBO Transaction Review")
    parser.add_argument("--file",   required=True, help="Input CSV file")
    parser.add_argument("--output", help="Save decisions to this CSV file")
    parser.add_argument("--auto",   action="store_true", help="Auto-apply suggestions without interactive review")
    args = parser.parse_args()

    print(f"\nDM Construction Services — QBO Transaction Review")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    transactions = load_transactions(args.file)
    print(f"Loaded {len(transactions)} transactions from {args.file}")

    if args.auto:
        # Auto-apply suggestions
        decisions = []
        for txn in transactions:
            txn["_decision"] = "fix" if txn["_suggestion"] else "question"
            txn["_note"]     = txn["_suggestion"]
            decisions.append(txn)
        print(f"Auto-mode: applied suggestions to {len(decisions)} transactions")
    else:
        decisions = interactive_review(transactions)

    print_summary(decisions)

    if args.output:
        save_decisions(decisions, args.output)
