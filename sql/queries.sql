-- queries.sql
-- Run against fec_contributions.db (created by scripts/load_to_sqlite.py)
-- sqlite3 fec_contributions.db < sql/queries.sql

-- ============================================================
-- 1. DONOR SEGMENTS: small-dollar (<=$200) vs. large-dollar
-- ============================================================
SELECT
    CASE WHEN is_small_dollar = 1 THEN 'small_dollar' ELSE 'large_dollar' END AS segment,
    COUNT(*) AS num_contributions,
    COUNT(DISTINCT contributor_name) AS unique_donors,
    ROUND(SUM(contribution_receipt_amount), 2) AS total_raised
FROM contributions
GROUP BY segment;

-- ============================================================
-- 2. SMALL-DOLLAR SHARE OVER TIME
-- ============================================================
SELECT
    contribution_month,
    ROUND(SUM(CASE WHEN is_small_dollar = 1 THEN contribution_receipt_amount ELSE 0 END), 2) AS small_dollar_total,
    ROUND(SUM(contribution_receipt_amount), 2) AS total,
    ROUND(100.0 * SUM(CASE WHEN is_small_dollar = 1 THEN contribution_receipt_amount ELSE 0 END)
          / NULLIF(SUM(contribution_receipt_amount), 0), 1) AS small_dollar_pct
FROM contributions
GROUP BY contribution_month
ORDER BY contribution_month;

-- ============================================================
-- 3. REPEAT vs. ONE-TIME DONORS
-- ============================================================
WITH donor_counts AS (
    SELECT contributor_name, COUNT(*) AS n_contributions, SUM(contribution_receipt_amount) AS total_given
    FROM contributions
    GROUP BY contributor_name
)
SELECT
    CASE WHEN n_contributions > 1 THEN 'repeat' ELSE 'one_time' END AS donor_type,
    COUNT(*) AS num_donors,
    ROUND(SUM(total_given), 2) AS total_raised,
    ROUND(AVG(total_given), 2) AS avg_per_donor
FROM donor_counts
GROUP BY donor_type;

-- ============================================================
-- 4. GEOGRAPHIC BREAKDOWN (by state)
-- ============================================================
SELECT
    contributor_state,
    COUNT(*) AS num_contributions,
    COUNT(DISTINCT contributor_name) AS unique_donors,
    ROUND(SUM(contribution_receipt_amount), 2) AS total_raised
FROM contributions
WHERE contributor_state IS NOT NULL
GROUP BY contributor_state
ORDER BY total_raised DESC;

-- ============================================================
-- 5. MONTHLY FUNDRAISING TOTALS
-- ============================================================
SELECT
    contribution_month,
    COUNT(*) AS num_contributions,
    ROUND(SUM(contribution_receipt_amount), 2) AS total_raised
FROM contributions
GROUP BY contribution_month
ORDER BY contribution_month;

-- ============================================================
-- 6. TOP COMMITTEES (only useful if you pulled from more than one)
-- ============================================================
SELECT
    committee_id,
    committee_name,
    COUNT(*) AS num_contributions,
    ROUND(SUM(contribution_receipt_amount), 2) AS total_raised
FROM contributions
GROUP BY committee_id, committee_name
ORDER BY total_raised DESC;

-- ============================================================
-- 7. DONOR RETENTION COHORT: donors from month 1, do they give again later?
-- ============================================================
WITH first_month AS (
    SELECT contributor_name, MIN(contribution_month) AS cohort_month
    FROM contributions
    GROUP BY contributor_name
)
SELECT
    f.cohort_month,
    c.contribution_month AS active_month,
    COUNT(DISTINCT c.contributor_name) AS active_donors
FROM contributions c
JOIN first_month f ON c.contributor_name = f.contributor_name
GROUP BY f.cohort_month, c.contribution_month
ORDER BY f.cohort_month, c.contribution_month;
