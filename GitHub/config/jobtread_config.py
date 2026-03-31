# config/jobtread_config.py
# DM Construction Services — JobTread API Configuration
# -------------------------------------------------------
# DO NOT commit real API keys. Use environment variables or .env file.
# Copy this file to jobtread_config_local.py and fill in your values.

import os

# ── API Credentials ──────────────────────────────────────────────────────────
JOBTREAD_API_URL = "https://app.jobtread.com/api"
JOBTREAD_API_KEY = os.environ.get("JOBTREAD_API_KEY", "YOUR_API_KEY_HERE")

# ── Organization ─────────────────────────────────────────────────────────────
ORG_ID = os.environ.get("JOBTREAD_ORG_ID", "YOUR_ORG_ID_HERE")

# ── Cost Type IDs ─────────────────────────────────────────────────────────────
COST_TYPE_MATERIALS   = "22NX5mHY9TDj"
COST_TYPE_SUBCONTRACTOR = "22NX5mHYBKhC"  # Also used for Labor

# ── Template Job IDs ──────────────────────────────────────────────────────────
TEMPLATE_HOME_REMODEL = "22PU4PekCWVX"   # Home Remodel Template (214 items)
TEMPLATE_BATH_REMODEL = "JOB_1713_ID"    # Bath Remodel Template (87 items)
TEMPLATE_BALLPARK     = "22PU4JZzjqtn"   # Ballpark Estimate Template

# ── Standard Folder Names (applied to all active jobs) ───────────────────────
STANDARD_FOLDERS = [
    "Subcontractor Estimates & Invoices",
    "Permit Files",
    "Material Invoices",
    "Financial Records",
    "Design Documents",
    "Drawings/Plans",
]

# ── API Request Headers ───────────────────────────────────────────────────────
def get_headers():
    return {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {JOBTREAD_API_KEY}",
    }
