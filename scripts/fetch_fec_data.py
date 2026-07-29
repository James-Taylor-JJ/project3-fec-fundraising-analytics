"""
fetch_fec_data.py

Pulls individual-contribution records (Schedule A) from the OpenFEC API for
one committee and election cycle — kept narrow on purpose so this stays a
weekend-sized dataset instead of the full national firehose.

Get a free API key (instant, no approval wait) at https://api.data.gov/signup/
then either:
  export FEC_API_KEY=your_key_here
or put it in a .env file in the repo root: FEC_API_KEY=your_key_here
(DEMO_KEY works too, but is rate-limited to ~30 req/hr — fine for testing,
not for a full pull.)

Usage:
    python scripts/fetch_fec_data.py --committee-id C00401224 --cycle 2024 \
        --max-pages 50 --output data/raw/contributions.csv

Find a committee_id by searching https://www.fec.gov/data/committees/ or the
candidate/committee search endpoint: https://api.open.fec.gov/v1/names/committees/?q=<name>
"""

import argparse
import csv
import os
import time
from pathlib import Path

import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_URL = "https://api.open.fec.gov/v1/schedules/schedule_a/"
FIELDS = [
    "contributor_name", "contributor_state", "contributor_city", "contributor_zip",
    "contributor_employer", "contributor_occupation", "contribution_receipt_date",
    "contribution_receipt_amount", "committee_id", "committee",
    "entity_type", "memo_text", "transaction_id", "two_year_transaction_period",
]


def flatten(record: dict) -> dict:
    row = {}
    for f in FIELDS:
        val = record.get(f)
        if f == "committee" and isinstance(val, dict):
            row["committee_name"] = val.get("name")
            continue
        row[f] = val
    return row


def fetch(committee_id: str, cycle: int, api_key: str, max_pages: int, per_page: int = 100):
    last_index = None
    last_date = None
    page = 0
    while page < max_pages:
        params = {
            "api_key": api_key,
            "committee_id": committee_id,
            "two_year_transaction_period": cycle,
            "per_page": per_page,
            "sort": "-contribution_receipt_date",
            "is_individual": "true",
        }
        if last_index is not None:
            params["last_index"] = last_index
            params["last_contribution_receipt_date"] = last_date

        resp = requests.get(BASE_URL, params=params, timeout=30)
        if resp.status_code == 429:
            print("Rate limited, sleeping 30s...")
            time.sleep(30)
            continue
        resp.raise_for_status()
        payload = resp.json()
        results = payload.get("results", [])
        if not results:
            break

        for r in results:
            yield flatten(r)

        last_indexes = payload.get("pagination", {}).get("last_indexes", {})
        last_index = last_indexes.get("last_index")
        last_date = last_indexes.get("last_contribution_receipt_date")
        if last_index is None:
            break

        page += 1
        time.sleep(0.3)  # be polite to the API


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--committee-id", required=True, help="FEC committee ID, e.g. C00401224")
    ap.add_argument("--cycle", type=int, required=True, help="Two-year election cycle, e.g. 2024")
    ap.add_argument("--max-pages", type=int, default=50, help="Safety cap on pagination (100 rows/page)")
    ap.add_argument("--output", default="data/raw/contributions.csv")
    args = ap.parse_args()

    api_key = os.environ.get("FEC_API_KEY", "DEMO_KEY")
    if api_key == "DEMO_KEY":
        print("WARNING: using DEMO_KEY (rate-limited). Set FEC_API_KEY for a real pull.")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = None
        for row in fetch(args.committee_id, args.cycle, api_key, args.max_pages):
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(row.keys()))
                writer.writeheader()
            writer.writerow(row)
            count += 1
            if count % 500 == 0:
                print(f"...{count} contributions fetched")

    print(f"Wrote {count} contribution records to {out_path}")


if __name__ == "__main__":
    main()
