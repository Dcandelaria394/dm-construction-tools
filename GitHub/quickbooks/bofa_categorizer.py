# quickbooks/bofa_categorizer.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Parses a BofA transaction export (CSV) and flags transactions that need
# QBO review — miscoded items, unmatched checks, uncategorized transactions.
#
# Usage:
#   python bofa_categorizer.py --file BofA_export.csv
#   python bofa_categorizer.py --file BofA_export.csv --output review.csv
# ────────────────────────────────────────────────────────────────────────────

import csv
import argparse
import re
from datetime import datetime

# ── Known problem patterns ────────────────────────────────────────────────────
# Format: (regex pattern, suspected wrong category, correct category, note)
PROBLEM_PATTERNS = [
    (r"paymentus",        "Subcontractors",  "Utilities / Bank Fees",    "Paymentus = utility payment processor, not sub"),
    (r"affirm",           None,              "Financing / Equipment",     "Affirm payments should be categorized"),
    (r"truss|trusses",    "Wages",           "COGS - Materials",          "Truss deposits are material costs, not wages"),
    (r"builders.?ins",    "Subcontractors",  "Insurance - Builders Risk", "Builders insurance ≠ subcontractor expense"),
    (r"check\s*#?(1144)", None,              "UNMATCHED CHECK",           "Check #1144 $240 — needs job match"),
    (r"check\s*#?(1941)", None,              "UNMATCHED CHECK",           "Check #1941 $100 — needs job match"),
    (r"check\s*#?(1956)", None,              "UNMATCHED CHECK",           "Check #1956 $12,985 — needs job match"),
    (r"owner.?draw|distribution", "Distributions", "CC Payment",         "CC payments miscoded as owner distributions"),
    (r"mobile.?deposit",  None,              "NEEDS JOB MATCH",           "Mobile deposit — confirm which job"),
]

# ── Categories that are always suspicious ────────────────────────────────────
SUSPICIOUS_CATEGORIES = {
    "uncategorized",
    "ask my accountant",
    "",
}

def flag_transaction(row: dict) -> list:
    """Return a list of flags for a transaction row."""
    flags = []
    description = (row.get("Description", "") or "").lower()
    category    = (row.get("Category", "") or "").lower().strip()
    amount_str  = row.get("Amount", "0").replace("$", "").replace(",", "").strip()

    try:
        amount = float(amount_str)
    except ValueError:
        amount = 0.0

    # Check uncategorized
    if category in SUSPICIOUS_CATEGORIES:
        flags.append(("UNCATEGORIZED", "", "Assign a QBO category", ""))

    # Check against known patterns
    for pattern, wrong_cat, correct_cat, note in PROBLEM_PATTERNS:
        if re.search(pattern, description, re.IGNORECASE):
            if wrong_cat and wrong_cat.lower() in category:
                flags.append(("MISCODED", wrong_cat, correct_cat, note))
            elif wrong_cat is None:
                flags.append(("REVIEW", category, correct_cat, note))

    return flags

def parse_and_flag(filepath: str) -> tuple:
    """Parse a BofA CSV export and return flagged and clean transactions."""
    flagged = []
    clean   = []
    errors  = []

    with open(filepath, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            row["_row"] = i
            flags = flag_transaction(row)
            if flags:
                row["_flags"] = flags
                flagged.append(row)
            else:
                clean.append(row)

    return flagged, clean

def print_report(flagged: list, clean: list, filepath: str):
    print(f"\nDM Construction — BofA QBO Categorization Review")
    print(f"File: {filepath}")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    print(f"  Total transactions: {len(flagged) + len(clean)}")
    print(f"  ✓ Clean:            {len(clean)}")
    print(f"  ⚠ Needs review:     {len(flagged)}\n")

    if not flagged:
        print("All transactions look clean!")
        return

    print("── Transactions Needing Review ──────────────────────────────────────")
    for row in flagged:
        date   = row.get("Date", "")
        desc   = row.get("Description", "")[:50]
        amount = row.get("Amount", "")
        print(f"\n  Row {row['_row']:>3} | {date} | {amount:>12} | {desc}")
        for flag_type, wrong, correct, note in row["_flags"]:
            print(f"           [{flag_type}] {note}")
            if wrong and correct:
                print(f"           Currently: {wrong} → Should be: {correct}")

def save_flagged_csv(flagged: list, output_path: str):
    if not flagged:
        return
    fieldnames = [k for k in flagged[0].keys() if not k.startswith("_")]
    fieldnames += ["Flag Type", "Current Category", "Suggested Category", "Note"]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in flagged:
            for flag_type, wrong, correct, note in row["_flags"]:
                out_row = {k: v for k, v in row.items() if not k.startswith("_")}
                out_row["Flag Type"]          = flag_type
                out_row["Current Category"]   = wrong or row.get("Category", "")
                out_row["Suggested Category"] = correct
                out_row["Note"]               = note
                writer.writerow(out_row)

    print(f"\n  Flagged transactions saved to: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — BofA QBO Categorization Helper")
    parser.add_argument("--file",   required=True, help="Path to BofA CSV export")
    parser.add_argument("--output", help="Save flagged transactions to this CSV file")
    args = parser.parse_args()

    flagged, clean = parse_and_flag(args.file)
    print_report(flagged, clean, args.file)

    if args.output:
        save_flagged_csv(flagged, args.output)
