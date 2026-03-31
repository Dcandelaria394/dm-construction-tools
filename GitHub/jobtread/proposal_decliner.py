# jobtread/proposal_decliner.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Bulk-declines stale pending proposals older than a cutoff date.
# Useful for quarterly cleanup of dead leads in JobTread.
#
# Usage:
#   python proposal_decliner.py --before 2026-01-01          # Decline all pending before date
#   python proposal_decliner.py --before 2026-01-01 --dry-run
#   python proposal_decliner.py --ids "ID1,ID2,ID3"          # Decline specific proposal IDs
# ────────────────────────────────────────────────────────────────────────────

import requests
import argparse
import time
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))
from jobtread_config import JOBTREAD_API_URL, get_headers

GET_PENDING_PROPOSALS_QUERY = """
query GetPendingProposals {
  documents(filter: {
    type: { eq: "proposal" },
    status: { eq: "pending" }
  }) {
    nodes {
      id
      number
      name
      createdAt
      job {
        name
        number
      }
    }
  }
}
"""

DECLINE_PROPOSAL_MUTATION = """
mutation DeclineProposal($id: ID!) {
  updateDocument(input: { id: $id, status: "declined" }) {
    id
    status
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

def get_pending_proposals():
    result = graphql(GET_PENDING_PROPOSALS_QUERY)
    return result.get("data", {}).get("documents", {}).get("nodes", [])

def decline_proposal(proposal_id, dry_run=False):
    if dry_run:
        return True
    result = graphql(DECLINE_PROPOSAL_MUTATION, {"id": proposal_id})
    if "errors" in result:
        raise ValueError(result["errors"])
    return True

def run(before_date=None, proposal_ids=None, dry_run=False):
    print(f"\n{'[DRY RUN] ' if dry_run else ''}DM Construction — Proposal Decliner\n")

    proposals = get_pending_proposals()
    print(f"Total pending proposals found: {len(proposals)}")

    # Filter by specific IDs
    if proposal_ids:
        id_set    = set(proposal_ids)
        proposals = [p for p in proposals if p["id"] in id_set]
        print(f"Filtered to {len(proposals)} specified proposals")

    # Filter by date cutoff
    if before_date:
        cutoff    = datetime.fromisoformat(before_date)
        proposals = [
            p for p in proposals
            if datetime.fromisoformat(p["createdAt"].replace("Z", "+00:00").split("T")[0]) < cutoff
        ]
        print(f"Filtered to {len(proposals)} proposals before {before_date}")

    if not proposals:
        print("No proposals to decline.")
        return

    print(f"\nProposals to decline:")
    for p in proposals:
        job_name = p.get("job", {}).get("name", "Unknown")
        print(f"  - #{p.get('number', '?')} | {job_name} | Created: {p.get('createdAt', '?')[:10]}")

    if not dry_run:
        confirm = input(f"\nDecline {len(proposals)} proposals? (yes/no): ")
        if confirm.lower() != "yes":
            print("Aborted.")
            return

    success, failed = 0, 0

    for i, proposal in enumerate(proposals, 1):
        try:
            decline_proposal(proposal["id"], dry_run=dry_run)
            success += 1
            action = "[DRY RUN] Would decline" if dry_run else "✓ Declined"
            print(f"  {action} [{i}/{len(proposals)}]: #{proposal.get('number', '?')} — {proposal.get('job', {}).get('name', 'Unknown')}")
        except Exception as e:
            failed += 1
            print(f"  ✗ FAILED [{i}/{len(proposals)}]: {proposal.get('id')} — {e}")

        if not dry_run:
            time.sleep(0.25)

    print(f"\n── Summary ──────────────────────────────")
    print(f"  ✓ Declined: {success}")
    print(f"  ✗ Failed:   {failed}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — Bulk Proposal Decliner")
    parser.add_argument("--before",  help="Decline proposals created before this date (YYYY-MM-DD)")
    parser.add_argument("--ids",     help="Comma-separated list of specific proposal IDs to decline")
    parser.add_argument("--dry-run", action="store_true", help="Preview without making changes")
    args = parser.parse_args()

    ids = [i.strip() for i in args.ids.split(",")] if args.ids else None
    run(before_date=args.before, proposal_ids=ids, dry_run=args.dry_run)
