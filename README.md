# DM Construction Tools

**Owner:** David Candelaria  
**Company:** DM Construction Services — CGC1535031  
**Location:** Cape Coral, FL | SW Florida Market (Lee/Collier County, Bonita Springs, Naples)  
**Website:** dmconstructionco.com

---

## Overview

This repository contains scripts, tools, prompt templates, and website code for running DM Construction Services. It is designed to work with Claude (claude.ai) as the primary AI assistant — syncing this repo into a Claude Project gives Claude full business context across every session.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **JobTread** | Project management, budgeting, proposals |
| **QuickBooks Online** | Accounting, P&L, categorization |
| **CompanyCam** | Job site photos |
| **Gmail** | Supplier/vendor correspondence |
| **Canva** | Marketing graphics and flyers |

---

## Repository Structure

```
dm-construction-tools/
│
├── README.md                          ← This file
│
├── jobtread/
│   ├── budget_builder.py              ← Bulk budget line item adder via API
│   ├── budget_builder.js              ← JS version of budget builder
│   ├── file_organizer.py              ← Standardize folders across all jobs
│   ├── proposal_decliner.py           ← Bulk decline stale proposals
│   └── job_financial_snapshot.py      ← Pull margin/pipeline summary
│
├── quickbooks/
│   ├── bofa_categorizer.py            ← Parse BofA exports, flag issues
│   └── transaction_review.py          ← QBO categorization helper
│
├── estimating/
│   ├── gpm_calculator.py              ← GPM & commission baking formula
│   ├── gpm_calculator.js              ← JS version
│   ├── good_better_best.py            ← Tiered pricing generator
│   └── ballpark_estimator.py          ← Quick ballpark from scope inputs
│
├── proposals/
│   ├── scopewriter_prompts.md         ← Scopewriter prompt templates
│   └── selections_allowances.md       ← Selections & Allowances section template
│
├── website/
│   └── dmconstructionco.com/          ← Full website HTML files
│
└── config/
    ├── jobtread_config.py             ← API keys, org ID, cost type IDs
    ├── jobtread_config.js             ← JS version
    └── constants.py                   ← Shared constants (margins, IDs, etc.)
```

---

## Key Business Constants

| Item | Value |
|------|-------|
| Target Blended GPM | 29–30% |
| Commission Baking Formula | `Total Job Cost × 0.1290` (cost), priced at `Cost ÷ 0.70` |
| Materials Cost Type ID | `22NX5mHY9TDj` |
| Subcontractor/Labor Cost Type ID | `22NX5mHYBKhC` |
| Home Remodel Template Job ID | `22PU4PekCWVX` |
| Bath Remodel Template Job ID | Job #1713 |
| Ballpark Estimate Template Job ID | `22PU4JZzjqtn` |
| Service Area | Lee County, Collier County, Bonita Springs, Naples |

---

## Using This Repo with Claude

For best results, sync this repository into a **Claude Project**. Claude will then have persistent access to all scripts, prompt templates, and business constants — no need to re-explain context each session.

**Steps:**
1. Go to claude.ai → Projects
2. Create a new project: "DM Construction Operations"
3. Sync this GitHub repo as the project source
4. Claude will have full context on every conversation in that project

---

## Setup & API Keys

Copy `config/jobtread_config.py` and fill in your credentials. **Never commit real API keys** — use environment variables or a `.env` file (already in `.gitignore`).

```bash
cp config/jobtread_config.py config/jobtread_config_local.py
# Edit jobtread_config_local.py with your real keys
```

---

## License

Private repository — DM Construction Services internal use only.
