"""
analyze_donors.py

Donor segmentation, small-dollar share over time, geographic/monthly
aggregation, and a donor-retention cohort table — the "universe /
segmentation" analysis a fundraising-analyst role asks for.

Requires scripts/load_to_sqlite.py to have been run first.

Produces:
    data/processed/donor_segments.csv
    data/processed/small_dollar_trend.csv
    data/processed/geographic_totals.csv
    data/processed/monthly_totals.csv
    data/processed/retention_cohort.csv   (donor count per cohort x active month)
    data/processed/retention_cohort_pct.csv  (same, as % of cohort size)

Usage:
    python scripts/analyze_donors.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("fec_contributions.db")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(exist_ok=True, parents=True)


def load(conn) -> pd.DataFrame:
    return pd.read_sql(
        "SELECT contributor_name, contributor_state, contribution_receipt_date, "
        "contribution_receipt_amount, is_small_dollar, contribution_month, "
        "committee_id, committee_name FROM contributions",
        conn,
        parse_dates=["contribution_receipt_date"],
    )


def donor_segments(df: pd.DataFrame) -> pd.DataFrame:
    seg = (
        df.assign(segment=df["is_small_dollar"].map({1: "small_dollar", 0: "large_dollar"}))
        .groupby("segment")
        .agg(
            num_contributions=("contribution_receipt_amount", "count"),
            unique_donors=("contributor_name", "nunique"),
            total_raised=("contribution_receipt_amount", "sum"),
        )
        .reset_index()
    )
    return seg


def small_dollar_trend(df: pd.DataFrame) -> pd.DataFrame:
    grp = df.groupby("contribution_month").apply(
        lambda g: pd.Series({
            "small_dollar_total": g.loc[g["is_small_dollar"] == 1, "contribution_receipt_amount"].sum(),
            "total": g["contribution_receipt_amount"].sum(),
        }),
        include_groups=False,
    ).reset_index()
    grp["small_dollar_pct"] = 100 * grp["small_dollar_total"] / grp["total"]
    return grp.sort_values("contribution_month")


def geographic_totals(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("contributor_state")
        .agg(
            num_contributions=("contribution_receipt_amount", "count"),
            unique_donors=("contributor_name", "nunique"),
            total_raised=("contribution_receipt_amount", "sum"),
        )
        .reset_index()
        .sort_values("total_raised", ascending=False)
    )


def monthly_totals(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("contribution_month")
        .agg(num_contributions=("contribution_receipt_amount", "count"), total_raised=("contribution_receipt_amount", "sum"))
        .reset_index()
        .sort_values("contribution_month")
    )


def retention_cohort(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Classic cohort table: for each donor, find their first-gift month
    ("cohort"). Then count how many donors from that cohort are still
    active in each subsequent month. Also express as % of the original
    cohort size — this is the retention-curve view fundraising teams use."""
    first_month = df.groupby("contributor_name")["contribution_month"].min().rename("cohort_month")
    merged = df.merge(first_month, on="contributor_name")

    cohort_counts = (
        merged.groupby(["cohort_month", "contribution_month"])["contributor_name"]
        .nunique()
        .reset_index(name="active_donors")
    )

    cohort_sizes = first_month.value_counts().rename("cohort_size").reset_index()
    cohort_sizes.columns = ["cohort_month", "cohort_size"]

    pct = cohort_counts.merge(cohort_sizes, on="cohort_month")
    pct["pct_retained"] = 100 * pct["active_donors"] / pct["cohort_size"]

    return cohort_counts, pct


def main():
    conn = sqlite3.connect(DB_PATH)
    df = load(conn)
    conn.close()

    donor_segments(df).to_csv(OUT_DIR / "donor_segments.csv", index=False)
    small_dollar_trend(df).to_csv(OUT_DIR / "small_dollar_trend.csv", index=False)
    geographic_totals(df).to_csv(OUT_DIR / "geographic_totals.csv", index=False)
    monthly_totals(df).to_csv(OUT_DIR / "monthly_totals.csv", index=False)

    cohort_counts, cohort_pct = retention_cohort(df)
    cohort_counts.to_csv(OUT_DIR / "retention_cohort.csv", index=False)
    cohort_pct.to_csv(OUT_DIR / "retention_cohort_pct.csv", index=False)

    print("Wrote donor_segments.csv, small_dollar_trend.csv, geographic_totals.csv,")
    print("monthly_totals.csv, retention_cohort.csv, retention_cohort_pct.csv")


if __name__ == "__main__":
    main()
