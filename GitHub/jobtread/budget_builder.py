# jobtread/budget_builder.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Bulk budget line item builder for JobTread jobs.
# Reads a list of line items and posts them to a job's budget via the API.
#
# Usage:
#   python budget_builder.py --job-id JOB_ID --file line_items.json
#   python budget_builder.py --job-id JOB_ID --template home_remodel
#
# Line item JSON format:
# [
#   {
#     "name": "Demo - Existing Tile Floor",
#     "group": "Demolition",
#     "subgroup": "Labor",
#     "cost_type": "subcontractor",
#     "quantity": 1,
#     "unit": "LS",
#     "unit_cost": 850.00,
#     "unit_price": 1214.29,
#     "notes": ""
#   }, ...
# ]
# ────────────────────────────────────────────────────────────────────────────

import requests
import json
import argparse
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))
from jobtread_config import JOBTREAD_API_URL, get_headers, COST_TYPE_MATERIALS, COST_TYPE_SUBCONTRACTOR

# ── Cost type lookup ──────────────────────────────────────────────────────────
COST_TYPE_MAP = {
    "materials":     COST_TYPE_MATERIALS,
    "material":      COST_TYPE_MATERIALS,
    "subcontractor": COST_TYPE_SUBCONTRACTOR,
    "labor":         COST_TYPE_SUBCONTRACTOR,
    "sub":           COST_TYPE_SUBCONTRACTOR,
}

# ── GraphQL mutation to add a budget line item ────────────────────────────────
ADD_BUDGET_ITEM_MUTATION = """
mutation AddBudgetItem(
  $jobId: ID!,
  $name: String!,
  $groupName: String,
  $subgroupName: String,
  $costTypeId: ID,
  $quantity: Float,
  $unit: String,
  $unitCost: Float,
  $unitPrice: Float,
  $notes: String
) {
  createJobCostItem(input: {
    jobId: $jobId
    name: $name
    groupName: $groupName
    subgroupName: $subgroupName
    costTypeId: $costTypeId
    quantity: $quantity
    unit: $unit
    unitCost: $unitCost
    unitPrice: $unitPrice
    notes: $notes
    simpleSelections: false
  }) {
    id
    name
  }
}
"""

def add_line_item(job_id: str, item: dict, dry_run: bool = False) -> dict:
    """Post a single budget line item to a JobTread job."""
    cost_type_key = item.get("cost_type", "materials").lower()
    cost_type_id  = COST_TYPE_MAP.get(cost_type_key, COST_TYPE_MATERIALS)

    variables = {
        "jobId":        job_id,
        "name":         item["name"],
        "groupName":    item.get("group", ""),
        "subgroupName": item.get("subgroup", ""),
        "costTypeId":   cost_type_id,
        "quantity":     float(item.get("quantity", 1)),
        "unit":         item.get("unit", "LS"),
        "unitCost":     float(item.get("unit_cost", 0)),
        "unitPrice":    float(item.get("unit_price", 0)),
        "notes":        item.get("notes", ""),
    }

    if dry_run:
        print(f"  [DRY RUN] Would add: {item['name']} | ${variables['unitCost']} cost / ${variables['unitPrice']} sell")
        return {"dry_run": True, "name": item["name"]}

    payload  = {"query": ADD_BUDGET_ITEM_MUTATION, "variables": variables}
    response = requests.post(JOBTREAD_API_URL, headers=get_headers(), json=payload)
    response.raise_for_status()
    result = response.json()

    if "errors" in result:
        raise ValueError(f"GraphQL error on '{item['name']}': {result['errors']}")

    return result.get("data", {}).get("createJobCostItem", {})


def build_budget(job_id: str, line_items: list, dry_run: bool = False, delay: float = 0.3):
    """
    Post all line items to a job budget.
    delay: seconds between requests to avoid rate limiting.
    """
    print(f"\n{'[DRY RUN] ' if dry_run else ''}Building budget for Job ID: {job_id}")
    print(f"Total line items: {len(line_items)}\n")

    success, failed = [], []

    for i, item in enumerate(line_items, 1):
        try:
            result = add_line_item(job_id, item, dry_run=dry_run)
            success.append(item["name"])
            print(f"  ✓ [{i}/{len(line_items)}] {item['name']}")
        except Exception as e:
            failed.append({"name": item["name"], "error": str(e)})
            print(f"  ✗ [{i}/{len(line_items)}] FAILED: {item['name']} — {e}")

        if not dry_run:
            time.sleep(delay)

    print(f"\n── Summary ──────────────────────────────")
    print(f"  ✓ Success: {len(success)}")
    print(f"  ✗ Failed:  {len(failed)}")

    if failed:
        print("\nFailed items:")
        for f in failed:
            print(f"  - {f['name']}: {f['error']}")

    return success, failed


def calculate_totals(line_items: list) -> dict:
    """Calculate total cost, price, and GPM for a list of line items."""
    total_cost  = sum(float(i.get("unit_cost", 0)) * float(i.get("quantity", 1)) for i in line_items)
    total_price = sum(float(i.get("unit_price", 0)) * float(i.get("quantity", 1)) for i in line_items)
    gpm         = (total_price - total_cost) / total_price if total_price else 0

    return {
        "total_cost":  round(total_cost, 2),
        "total_price": round(total_price, 2),
        "gross_profit": round(total_price - total_cost, 2),
        "gpm_pct":     round(gpm * 100, 2),
    }


# ── CLI ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — JobTread Budget Builder")
    parser.add_argument("--job-id",  required=True, help="JobTread Job ID")
    parser.add_argument("--file",    required=True, help="Path to line items JSON file")
    parser.add_argument("--dry-run", action="store_true", help="Preview without posting")
    parser.add_argument("--delay",   type=float, default=0.3, help="Delay between API calls (seconds)")
    args = parser.parse_args()

    with open(args.file, "r") as f:
        line_items = json.load(f)

    # Show totals before posting
    totals = calculate_totals(line_items)
    print(f"\n── Budget Preview ───────────────────────")
    print(f"  Total Cost:   ${totals['total_cost']:,.2f}")
    print(f"  Total Price:  ${totals['total_price']:,.2f}")
    print(f"  Gross Profit: ${totals['gross_profit']:,.2f}")
    print(f"  GPM:          {totals['gpm_pct']}%")

    build_budget(args.job_id, line_items, dry_run=args.dry_run, delay=args.delay)
