# jobtread/file_organizer.py
# DM Construction Services
# ────────────────────────────────────────────────────────────────────────────
# Ensures all active JobTread jobs have the standard folder structure.
# Creates any missing folders across all active jobs.
#
# Usage:
#   python file_organizer.py              # Apply to all active jobs
#   python file_organizer.py --job-id X  # Apply to one specific job
#   python file_organizer.py --dry-run   # Preview without changes
# ────────────────────────────────────────────────────────────────────────────

import requests
import json
import argparse
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))
from jobtread_config import JOBTREAD_API_URL, get_headers, STANDARD_FOLDERS

GET_ACTIVE_JOBS_QUERY = """
query GetActiveJobs {
  jobs(filter: { status: { eq: "active" } }) {
    nodes {
      id
      name
      number
    }
  }
}
"""

GET_JOB_FOLDERS_QUERY = """
query GetJobFolders($jobId: ID!) {
  job(id: $jobId) {
    folders {
      name
    }
  }
}
"""

CREATE_FOLDER_MUTATION = """
mutation CreateFolder($jobId: ID!, $name: String!) {
  createJobFolder(input: { jobId: $jobId, name: $name }) {
    name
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

def get_active_jobs():
    result = graphql(GET_ACTIVE_JOBS_QUERY)
    return result.get("data", {}).get("jobs", {}).get("nodes", [])

def get_existing_folders(job_id):
    result = graphql(GET_JOB_FOLDERS_QUERY, {"jobId": job_id})
    folders = result.get("data", {}).get("job", {}).get("folders", [])
    return {f["name"] for f in folders}

def create_folder(job_id, folder_name, dry_run=False):
    if dry_run:
        print(f"      [DRY RUN] Would create: {folder_name}")
        return
    result = graphql(CREATE_FOLDER_MUTATION, {"jobId": job_id, "name": folder_name})
    if "errors" in result:
        raise ValueError(f"Error creating folder '{folder_name}': {result['errors']}")

def organize_job(job, dry_run=False):
    job_id   = job["id"]
    job_name = job.get("name", "Unknown")
    job_num  = job.get("number", "")

    print(f"\n  Job #{job_num} — {job_name} ({job_id})")

    try:
        existing = get_existing_folders(job_id)
        missing  = [f for f in STANDARD_FOLDERS if f not in existing]

        if not missing:
            print("    ✓ All folders present")
            return 0

        for folder in missing:
            create_folder(job_id, folder, dry_run=dry_run)
            if not dry_run:
                print(f"    + Created: {folder}")
                time.sleep(0.2)

        return len(missing)

    except Exception as e:
        print(f"    ✗ Error: {e}")
        return 0

def run(job_id=None, dry_run=False):
    print(f"\n{'[DRY RUN] ' if dry_run else ''}DM Construction — Job File Organizer")
    print(f"Standard folders: {STANDARD_FOLDERS}\n")

    if job_id:
        jobs = [{"id": job_id, "name": "Specified Job", "number": "?"}]
    else:
        jobs = get_active_jobs()
        print(f"Found {len(jobs)} active jobs")

    total_created = 0
    for job in jobs:
        total_created += organize_job(job, dry_run=dry_run)
        time.sleep(0.3)

    print(f"\n── Complete ──────────────────────────────")
    print(f"  Jobs processed: {len(jobs)}")
    print(f"  Folders created: {total_created}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DM Construction — JobTread File Organizer")
    parser.add_argument("--job-id",  help="Apply to a single job ID only")
    parser.add_argument("--dry-run", action="store_true", help="Preview without making changes")
    args = parser.parse_args()
    run(job_id=args.job_id, dry_run=args.dry_run)
