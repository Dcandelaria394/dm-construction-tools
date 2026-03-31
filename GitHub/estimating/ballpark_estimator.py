# estimating/ballpark_estimator.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Quick ballpark estimator by project type and square footage.
# Based on DM Construction's 2026 SW Florida market benchmarks.
#
# Usage:
#   python ballpark_estimator.py --type kitchen --sqft 200
#   python ballpark_estimator.py --type bathroom --sqft 80 --tier better
#   python ballpark_estimator.py --type addition --sqft 248
#   python ballpark_estimator.py --list   # Show all project types
# ────────────────────────────────────────────────────────────────────────────

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))
from constants import TIER_GOOD_GPM, TIER_BETTER_GPM, TIER_BEST_GPM

# ── SW Florida 2026 Cost Benchmarks (cost per sqft or per unit) ───────────────
# Format: { low_cost_per_sqft, mid_cost_per_sqft, high_cost_per_sqft, note }
PROJECT_BENCHMARKS = {
    "kitchen": {
        "label": "Kitchen Remodel",
        "unit": "sqft",
        "tiers": {
            "good":   {"cost_per_unit": 150, "label": "Good — Stock cabinets, standard finishes"},
            "better": {"cost_per_unit": 225, "label": "Better — Semi-custom cabinets, upgraded appliances"},
            "best":   {"cost_per_unit": 350, "label": "Best — Custom cabinets, luxury appliances, full scope"},
        },
        "note": "Excludes structural changes. Add $5K–$15K for layout reconfigurations.",
    },
    "bathroom": {
        "label": "Bathroom Remodel",
        "unit": "sqft",
        "tiers": {
            "good":   {"cost_per_unit": 200, "label": "Good — Standard tile, vanity swap, fixtures"},
            "better": {"cost_per_unit": 300, "label": "Better — Tile shower, freestanding tub, upgraded vanity"},
            "best":   {"cost_per_unit": 450, "label": "Best — Spa bath, custom tile, steam shower, full scope"},
        },
        "note": "Master bath ranges higher. Hall bath / guest bath on lower end.",
    },
    "whole_home": {
        "label": "Whole Home Remodel",
        "unit": "sqft",
        "tiers": {
            "good":   {"cost_per_unit": 75,  "label": "Good — Cosmetic updates, flooring, paint, fixtures"},
            "better": {"cost_per_unit": 125, "label": "Better — Kitchen + baths + flooring full scope"},
            "best":   {"cost_per_unit": 200, "label": "Best — Full gut renovation, structural, high-end finishes"},
        },
        "note": "Highly variable — scope drives price more than sqft at this level.",
    },
    "addition": {
        "label": "Addition (Attached Garage / Room)",
        "unit": "sqft",
        "tiers": {
            "good":   {"cost_per_unit": 130, "label": "Good — CBS attached garage, standard finishes"},
            "better": {"cost_per_unit": 145, "label": "Better — CBS with HVAC rough-in, upgraded doors"},
            "best":   {"cost_per_unit": 160, "label": "Best — Full CBS, conditioned space, premium finishes"},
        },
        "note": "SW Florida CBS construction. Add $8K–$15K for permitting & engineering.",
    },
    "outdoor_living": {
        "label": "Outdoor Living / Patio Roof",
        "unit": "sqft",
        "tiers": {
            "good":   {"cost_per_unit": 25,  "label": "Good — Flat panel aluminum patio roof"},
            "better": {"cost_per_unit": 40,  "label": "Better — Elite insulated panel system"},
            "best":   {"cost_per_unit": 65,  "label": "Best — Full outdoor kitchen + insulated roof + lighting"},
        },
        "note": "Patio roof only on lower tiers. Best tier includes full outdoor kitchen buildout.",
    },
    "fireplace_wall": {
        "label": "Feature Fireplace / Accent Wall",
        "unit": "lump_sum",
        "tiers": {
            "good":   {"cost_per_unit": 8500,  "label": "Good — Shiplap/board & batten accent wall, electric insert"},
            "better": {"cost_per_unit": 15000, "label": "Better — Stone/tile surround, built-ins, electric fireplace"},
            "best":   {"cost_per_unit": 28000, "label": "Best — Custom built-ins, stone floor-to-ceiling, gas insert"},
        },
        "note": "Lump sum estimate — not sqft based. Gas line adds $1,500–$3,000.",
    },
}

def cost_to_price(cost, gpm):
    return cost / (1 - gpm)

def format_currency(val):
    return f"${val:,.0f}"

def estimate(project_type: str, sqft: float = None, tier: str = "better") -> dict:
    if project_type not in PROJECT_BENCHMARKS:
        raise ValueError(f"Unknown project type: {project_type}. Use --list to see options.")

    spec      = PROJECT_BENCHMARKS[project_type]
    tier_data = spec["tiers"].get(tier.lower())

    if not tier_data:
        raise ValueError(f"Unknown tier '{tier}'. Use: good, better, best")

    cost_per_unit = tier_data["cost_per_unit"]

    if spec["unit"] == "lump_sum":
        total_cost = cost_per_unit
    else:
        if not sqft:
            raise ValueError(f"--sqft is required for {spec['label']}")
        total_cost = cost_per_unit * sqft

    gpm_map = {"good": TIER_GOOD_GPM, "better": TIER_BETTER_GPM, "best": TIER_BEST_GPM}
    gpm     = gpm_map[tier.lower()]
    price   = cost_to_price(total_cost, gpm)

    return {
        "project":    spec["label"],
        "tier":       tier.title(),
        "tier_label": tier_data["label"],
        "sqft":       sqft,
        "cost":       round(total_cost, 0),
        "price":      round(price, 0),
        "profit":     round(price - total_cost, 0),
        "gpm_pct":    round(gpm * 100, 1),
        "note":       spec["note"],
    }

def print_estimate(r: dict):
    print(f"\n── {r['project']} — {r['tier']} Tier ──────────────────────────")
    print(f"   {r['tier_label']}")
    if r["sqft"]:
        print(f"   Square Footage: {r['sqft']:,.0f} SF")
    print(f"\n   Estimated Cost:  {format_currency(r['cost'])}")
    print(f"   Sell Price:      {format_currency(r['price'])}")
    print(f"   Gross Profit:    {format_currency(r['profit'])}")
    print(f"   GPM:             {r['gpm_pct']}%")
    print(f"\n   Note: {r['note']}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — Ballpark Estimator")
    parser.add_argument("--type",  help="Project type (e.g., kitchen, bathroom, addition)")
    parser.add_argument("--sqft",  type=float, help="Square footage")
    parser.add_argument("--tier",  default="better", choices=["good", "better", "best"], help="Pricing tier")
    parser.add_argument("--all-tiers", action="store_true", help="Show all 3 tiers")
    parser.add_argument("--list",  action="store_true", help="List all project types")
    args = parser.parse_args()

    print("\nDM Construction Services — Ballpark Estimator")

    if args.list:
        print("\nAvailable project types:\n")
        for key, val in PROJECT_BENCHMARKS.items():
            print(f"  {key:<20} {val['label']}")
        print()
    elif args.type:
        if args.all_tiers:
            for tier in ["good", "better", "best"]:
                try:
                    r = estimate(args.type, sqft=args.sqft, tier=tier)
                    print_estimate(r)
                except Exception as e:
                    print(f"  Error ({tier}): {e}")
        else:
            r = estimate(args.type, sqft=args.sqft, tier=args.tier)
            print_estimate(r)
    else:
        parser.print_help()
