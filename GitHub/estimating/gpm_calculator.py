# estimating/gpm_calculator.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# GPM calculator and commission baking tool.
# Calculates sell price from cost at target margin, bakes in commission,
# and outputs Good / Better / Best tier pricing.
#
# Usage:
#   python gpm_calculator.py --cost 45000 --margin 0.30
#   python gpm_calculator.py --cost 45000 --tiers         # All 3 tiers
#   python gpm_calculator.py --price 64285 --calc-margin  # Reverse: margin from price
# ────────────────────────────────────────────────────────────────────────────

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))
from constants import (
    TARGET_GPM, COMMISSION_COST_FACTOR, COMMISSION_PRICE_MARGIN,
    TIER_GOOD_GPM, TIER_BETTER_GPM, TIER_BEST_GPM
)

def cost_to_price(cost: float, gpm: float) -> float:
    """Convert cost to sell price at a given GPM. Price = Cost / (1 - GPM)"""
    if gpm >= 1.0:
        raise ValueError("GPM must be less than 1.0 (e.g., 0.30 for 30%)")
    return cost / (1 - gpm)

def price_to_margin(cost: float, price: float) -> float:
    """Calculate GPM from cost and price."""
    if price == 0:
        return 0
    return (price - cost) / price

def bake_commission(job_cost: float) -> dict:
    """
    Calculate the commission line item to bake into the job budget.
    Commission cost = job_cost × COMMISSION_COST_FACTOR
    Commission price = commission_cost / COMMISSION_PRICE_MARGIN
    """
    commission_cost  = job_cost * COMMISSION_COST_FACTOR
    commission_price = commission_cost / COMMISSION_PRICE_MARGIN
    return {
        "commission_cost":   round(commission_cost, 2),
        "commission_price":  round(commission_price, 2),
        "commission_margin": round(price_to_margin(commission_cost, commission_price) * 100, 1),
    }

def full_calc(cost: float, gpm: float) -> dict:
    """Full job pricing calculation at a given GPM."""
    price       = cost_to_price(cost, gpm)
    gross_profit = price - cost
    commission  = bake_commission(cost)

    return {
        "cost":          round(cost, 2),
        "price":         round(price, 2),
        "gross_profit":  round(gross_profit, 2),
        "gpm_pct":       round(gpm * 100, 1),
        "commission":    commission,
    }

def tier_pricing(cost: float) -> dict:
    """Generate Good / Better / Best tier pricing."""
    return {
        "Good":   full_calc(cost, TIER_GOOD_GPM),
        "Better": full_calc(cost, TIER_BETTER_GPM),
        "Best":   full_calc(cost, TIER_BEST_GPM),
    }

def print_result(label: str, result: dict):
    c = result["commission"]
    print(f"\n  ── {label} ({result['gpm_pct']}% GPM) ─────────────────────────")
    print(f"     Cost:             ${result['cost']:>12,.2f}")
    print(f"     Sell Price:       ${result['price']:>12,.2f}")
    print(f"     Gross Profit:     ${result['gross_profit']:>12,.2f}")
    print(f"     Commission Cost:  ${c['commission_cost']:>12,.2f}  (baked into budget)")
    print(f"     Commission Price: ${c['commission_price']:>12,.2f}  (on Administrative line)")

def run(cost=None, price=None, gpm=None, tiers=False, calc_margin=False):
    print("\nDM Construction Services — GPM Calculator\n")

    if calc_margin and cost and price:
        margin = price_to_margin(cost, price)
        profit = price - cost
        print(f"  Cost:         ${cost:,.2f}")
        print(f"  Price:        ${price:,.2f}")
        print(f"  Gross Profit: ${profit:,.2f}")
        print(f"  GPM:          {margin * 100:.1f}%")
        if margin < TARGET_GPM:
            print(f"  ⚠ WARNING: Below target GPM of {TARGET_GPM * 100:.0f}%")
        return

    if tiers and cost:
        tiers_result = tier_pricing(cost)
        print(f"  Base Cost: ${cost:,.2f}\n")
        for label, result in tiers_result.items():
            print_result(label, result)
        return

    if cost and gpm:
        result = full_calc(cost, gpm)
        print_result(f"Custom ({gpm * 100:.0f}% GPM)", result)
        if gpm < TARGET_GPM:
            print(f"\n  ⚠ WARNING: {gpm * 100:.0f}% is below target GPM of {TARGET_GPM * 100:.0f}%")
        return

    print("  Provide --cost and --margin, or --cost and --tiers, or --cost, --price, and --calc-margin")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — GPM Calculator")
    parser.add_argument("--cost",        type=float, help="Total job cost")
    parser.add_argument("--price",       type=float, help="Sell price (for reverse margin calc)")
    parser.add_argument("--margin",      type=float, help="Target GPM as decimal (e.g., 0.30)")
    parser.add_argument("--tiers",       action="store_true", help="Show Good/Better/Best tier pricing")
    parser.add_argument("--calc-margin", action="store_true", help="Calculate margin from cost + price")
    args = parser.parse_args()

    run(
        cost=args.cost,
        price=args.price,
        gpm=args.margin,
        tiers=args.tiers,
        calc_margin=args.calc_margin,
    )
