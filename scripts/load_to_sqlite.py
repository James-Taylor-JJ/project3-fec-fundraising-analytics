"""
load_to_sqlite.py

Loads the contributions CSV (from fetch_fec_data.py, or FEC bulk data you
downloaded and reshaped to matching columns) into SQLite so
sql/queries.sql can run against it.

Usage:
    python scripts/load_to_sqlite.py --input data/raw/contributions.csv
"""

import argparse
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("fec_contributions.db")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/raw/contributions.csv")
    args = ap.parse_args()

    df = pd.read_csv(args.input, low_memory=False)
    df["contribution_receipt_date"] = pd.to_datetime(df["contribution_receipt_date"], errors="coerce")
    df["contribution_receipt_amount"] = pd.to_numeric(df["contribution_receipt_amount"], errors="coerce")
    df = df.dropna(subset=["contribution_receipt_amount"])

    # Small-dollar flag: FEC/DNC convention is typically <= $200
    df["is_small_dollar"] = df["contribution_receipt_amount"] <= 200
    df["contribution_month"] = df["contribution_receipt_date"].dt.to_period("M").astype(str)

    conn = sqlite3.connect(DB_PATH)
    df.to_sql("contributions", conn, if_exists="replace", index=False)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_contributor ON contributions(contributor_name)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_month ON contributions(contribution_month)")
    conn.commit()

    print(f"Loaded {len(df)} contribution rows into {DB_PATH.resolve()}")
    conn.close()


if __name__ == "__main__":
    main()
