# estimating/good_better_best.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Generates a client-facing Good / Better / Best pricing table
# from a base cost and project type. Outputs a formatted table
# suitable for use in proposals or client presentations.
#
# Usage:
#   python good_better_best.py --type bathroom --sqft 100
#   python good_better_best.py --type kitchen --sqft 180
#   python good_better_best.py --base-cost 35000  # Use your own cost
# ────────────────────────────────────────────────────────────────────────────

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))
from constants import TIER_GOOD_GPM, TIER_BETTER_GPM, TIER_BEST_GPM

# Import ballpark benchmarks
sys.path.insert(0, os.path.dirname(__file__))
from ballpark_estimator import PROJECT_BENCHMARKS, cost_to_price

TIER_DESCRIPTIONS = {
    "kitchen": {
        "good":   {
            "headline": "Good — Clean & Functional",
            "includes": ["Stock cabinetry (RTA or builder-grade)", "Laminate or entry-level quartz countertops",
                        "Standard faucet & hardware", "Tile backsplash (allowance)", "Standard appliance package"],
        },
        "better": {
            "headline": "Better — Upgraded Style",
            "includes": ["Semi-custom cabinetry with soft-close", "Quartz countertops (mid-range)",
                        "Upgraded faucet & hardware", "Custom tile backsplash", "Mid-range appliance package",
                        "Under-cabinet lighting"],
        },
        "best": {
            "headline": "Best — Luxury Finish",
            "includes": ["Custom cabinetry with full overlay", "Premium quartz or natural stone countertops",
                        "Designer fixtures & hardware", "Full custom tile backsplash", "High-end appliance package",
                        "Under-cabinet + accent lighting", "Custom range hood"],
        },
    },
    "bathroom": {
        "good": {
            "headline": "Good — Fresh & Clean",
            "includes": ["Vanity swap (stock)", "Standard tile shower or tub surround",
                        "New toilet & fixtures", "Basic tile floor", "Standard mirror & accessories"],
        },
        "better": {
            "headline": "Better — Spa-Inspired",
            "includes": ["Semi-custom vanity with quartz top", "Custom tile shower (floor-to-ceiling)",
                        "Frameless glass shower door", "Upgraded fixtures & faucets",
                        "Heated floor option", "Custom mirror & lighting"],
        },
        "best": {
            "headline": "Best — Resort-Level Bath",
            "includes": ["Custom vanity or floating cabinet", "Freestanding soaking tub",
                        "Large-format tile throughout", "Rainfall showerhead + body sprays",
                        "Steam shower option", "Designer fixtures", "Custom built-in niche & storage"],
        },
    },
}

def generate_table(project_type: str, sqft: float = None, base_cost: float = None):
    tiers_gpm = {
        "good":   TIER_GOOD_GPM,
        "better": TIER_BETTER_GPM,
        "best":   TIER_BEST_GPM,
    }

    results = {}
    for tier_name, gpm in tiers_gpm.items():
        if base_cost:
            cost = base_cost
        elif project_type in PROJECT_BENCHMARKS and sqft:
            bench     = PROJECT_BENCHMARKS[project_type]
            cost_unit = bench["tiers"][tier_name]["cost_per_unit"]
            cost      = cost_unit * sqft if bench["unit"] != "lump_sum" else cost_unit
        else:
            raise ValueError("Provide --base-cost or a valid --type with --sqft")

        price = cost_to_price(cost, gpm)
        results[tier_name] = {
            "cost":   round(cost, 0),
            "price":  round(price, 0),
            "profit": round(price - cost, 0),
            "gpm":    round(gpm * 100, 1),
        }

    return results

def print_table(project_type: str, sqft: float, results: dict):
    print(f"\n{'='*65}")
    title = PROJECT_BENCHMARKS.get(project_type, {}).get("label", project_type.title())
    print(f"  DM Construction — {title} Pricing")
    if sqft:
        print(f"  {sqft:,.0f} SF | SW Florida Market | 2026")
    print(f"{'='*65}\n")

    print(f"  {'Tier':<12} {'Investment':>14}  {'What's Included'}")
    print(f"  {'-'*62}")

    descriptions = TIER_DESCRIPTIONS.get(project_type, {})

    for tier_name in ["good", "better", "best"]:
        r    = results[tier_name]
        desc = descriptions.get(tier_name, {})
        headline = desc.get("headline", tier_name.title())
        includes = desc.get("includes", [])

        print(f"\n  ✦ {headline}")
        print(f"    Investment: ${r['price']:>10,.0f}")
        print(f"    GPM Target: {r['gpm']}%")
        if includes:
            print(f"    Includes:")
            for item in includes:
                print(f"      • {item}")

    print(f"\n{'='*65}")
    print(f"  All tiers include: Demolition, debris removal, permits (if required),")
    print(f"  project management, and DM Construction's workmanship warranty.")
    print(f"{'='*65}\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — Good / Better / Best Pricing")
    parser.add_argument("--type",      help="Project type (kitchen, bathroom, etc.)")
    parser.add_argument("--sqft",      type=float, help="Square footage")
    parser.add_argument("--base-cost", type=float, help="Use a specific base cost instead of benchmarks")
    args = parser.parse_args()

    results = generate_table(
        project_type=args.type or "custom",
        sqft=args.sqft,
        base_cost=args.base_cost,
    )
    print_table(args.type or "custom", args.sqft, results)
