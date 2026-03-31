# config/constants.py
# DM Construction Services — Shared Business Constants

# ── Pricing & Margins ─────────────────────────────────────────────────────────
TARGET_GPM              = 0.30    # 30% target gross profit margin
MIN_ACCEPTABLE_GPM      = 0.25   # Floor — don't go below this
COMMISSION_COST_FACTOR  = 0.1290  # Total Job Cost × this = commission cost line
COMMISSION_PRICE_MARGIN = 0.70    # Commission cost ÷ this = sell price

# ── Good / Better / Best Tier Margins ────────────────────────────────────────
TIER_GOOD_GPM   = 0.28
TIER_BETTER_GPM = 0.32
TIER_BEST_GPM   = 0.38

# ── Salespeople ───────────────────────────────────────────────────────────────
SALESPEOPLE = {
    "stephen_maier": {
        "name": "Stephen Maier",
        "draw_cap": 6000,           # Max monthly draw
        "commission_rate": 0.05,    # 5% of job revenue
        "gpm_bonus_tiers": {
            0.30: 0.00,  # Base — no bonus
            0.35: 0.01,  # +1% bonus commission
            0.40: 0.02,  # +2% bonus commission
        },
    },
    "owen_gilleland": {
        "name": "Owen Gilleland IV (P3D)",
        "role": "Design-Build Sales",
    },
}

# ── Company Info ──────────────────────────────────────────────────────────────
COMPANY = {
    "name":        "DM Construction Services",
    "license":     "CGC1535031",
    "address":     "3515 Del Prado Blvd S, Cape Coral, FL 33904",
    "phone":       "",   # Fill in
    "email":       "",   # Fill in
    "website":     "dmconstructionco.com",
    "service_area": ["Lee County", "Collier County", "Bonita Springs", "Naples"],
}

# ── Brand Colors ──────────────────────────────────────────────────────────────
BRAND = {
    "primary_teal":  "#2aa8a8",
    "warm_stone":    "#f5f0eb",
    "fonts": {
        "heading": "Playfair Display",
        "body":    "DM Sans",
    },
}

# ── Annual Revenue Projections (as of March 2026) ────────────────────────────
REVENUE_PROJECTIONS = {
    "conservative": 4_400_000,
    "base":         5_500_000,
    "strong":       6_800_000,
}
