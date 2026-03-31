# jobtread/job_financial_snapshot.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Pulls a financial summary of all active jobs: contracted value, cost,
# GPM, and pipeline total. Useful for monthly reviews with QBO cross-check.
#
# Usage:
#   python job_financial_snapshot.py
#   python job_financial_snapshot.py --output snapshot.csv
# ────────────────────────────────────────────────────────────────────────────

import requests
import csv
import argparse
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))
from jobtread_config import JOBTREAD_API_URL, get_headers

from constants import TARGET_GPM

GET_ACTIVE_JOBS_FINANCIAL_QUERY = """
query ActiveJobsFinancial {
  jobs(filter: { status: { eq: "active" } }) {
    nodes {
      id
      name
      number
      budget {
        totalCost
        totalPrice
        totalProfit
        grossMarginPercent
      }
      customer {
        name
      }
    }
  }
}
"""

def graphql(query, variables=None):
    response = requests.post(
        JOBTREAD_API_URL,
        headers=get_headers(),
        json={"query": query, "variables": variables or {}}
    )
    response.raise_for_status()
    return response.json()

def get_snapshot():
    result = graphql(GET_ACTIVE_JOBS_FINANCIAL_QUERY)
    return result.get("data", {}).get("jobs", {}).get("nodes", [])

def format_currency(val):
    return f"${float(val or 0):,.2f}"

def format_pct(val):
    return f"{float(val or 0):.1f}%"

def run(output_file=None):
    print("\nDM Construction Services — Job Financial Snapshot")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    jobs = get_snapshot()

    if not jobs:
        print("No active jobs found.")
        return

    total_cost  = 0
    total_price = 0
    rows        = []

    for job in jobs:
        budget      = job.get("budget") or {}
        cost        = float(budget.get("totalCost", 0) or 0)
        price       = float(budget.get("totalPrice", 0) or 0)
        profit      = float(budget.get("totalProfit", 0) or 0)
        gpm         = float(budget.get("grossMarginPercent", 0) or 0)
        customer    = job.get("customer", {}).get("name", "Unknown")
        gpm_flag    = "⚠️ BELOW TARGET" if gpm < TARGET_GPM * 100 else ""

        total_cost  += cost
        total_price += price

        row = {
            "Job #":    job.get("number", ""),
            "Job Name": job.get("name", ""),
            "Customer": customer,
            "Cost":     format_currency(cost),
            "Price":    format_currency(price),
            "Profit":   format_currency(profit),
            "GPM %":    format_pct(gpm),
            "Flag":     gpm_flag,
        }
        rows.append(row)

        print(f"  Job #{row['Job #']:>4} | {row['Job Name'][:35]:<35} | {row['GPM %']:>6} | {row['Price']:>12} {gpm_flag}")

    total_profit = total_price - total_cost
    total_gpm    = (total_profit / total_price * 100) if total_price else 0

    print(f"\n── Pipeline Summary ─────────────────────────────────────────")
    print(f"  Active Jobs:     {len(jobs)}")
    print(f"  Total Pipeline:  {format_currency(total_price)}")
    print(f"  Total Cost:      {format_currency(total_cost)}")
    print(f"  Gross Profit:    {format_currency(total_profit)}")
    print(f"  Blended GPM:     {total_gpm:.1f}%")
    print(f"  Target GPM:      {TARGET_GPM * 100:.0f}%")

    if output_file:
        with open(output_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"\n  Saved to: {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — Job Financial Snapshot")
    parser.add_argument("--output", help="Save results to CSV file")
    args = parser.parse_args()
    run(output_file=args.output)
