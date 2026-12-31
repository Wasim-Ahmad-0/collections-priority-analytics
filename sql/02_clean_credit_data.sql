-- ============================================================
-- Phase 2.2: Build Cleaned Analytical Table (clean_credit_data)
-- ============================================================

DROP TABLE IF EXISTS clean_credit_data;

CREATE TABLE clean_credit_data AS
SELECT
    borrower_id,
    serious_dlq_2yrs,

    -- 1. Age (1 row with age = 0 dropped in WHERE clause below)
    age,

    -- 2. Revolving utilization: p99 is 1.0930, max is 50,708.
    --    Cap at 2.0 (200%) to preserve over-limit signal while removing 371 extreme errors.
    LEAST(revolving_utilization, 2.0) AS revolving_utilization_clean,
    CASE WHEN revolving_utilization > 2.0 THEN 1 ELSE 0 END AS is_util_capped,

    -- 3. Late-payment placeholder codes (96, 98):
    --    Flag as their own group (54.65% default rate) and zero out the placeholder count
    --    so linear models do not treat 96/98 as literal late counts.
    CASE
        WHEN times_30_59_days_late IN (96, 98)
          OR times_60_89_days_late IN (96, 98)
          OR times_90_days_late IN (96, 98)
        THEN 1 ELSE 0
    END AS has_late_placeholder_code,
    CASE WHEN times_30_59_days_late IN (96, 98) THEN 0 ELSE times_30_59_days_late END AS times_30_59_clean,
    CASE WHEN times_60_89_days_late IN (96, 98) THEN 0 ELSE times_60_89_days_late END AS times_60_89_clean,
    CASE WHEN times_90_days_late IN (96, 98) THEN 0 ELSE times_90_days_late END AS times_90_clean,

    -- 4. Income & Debt Ratio:
    --    Keep monthly_income nullable here so Python imputes on the train split only (no leakage).
    --    Set debt_ratio_clean to NULL when income is NULL/0 (where it is raw dollars, not a ratio),
    --    and cap valid ratios at 3.0 (p99 is 2.99).
    monthly_income,
    CASE WHEN monthly_income IS NULL THEN 1 ELSE 0 END AS is_income_missing,
    CASE WHEN monthly_income = 0 THEN 1 ELSE 0 END AS is_income_zero,
    CASE
        WHEN monthly_income IS NULL OR monthly_income = 0 THEN NULL
        ELSE LEAST(debt_ratio, 3.0)
    END AS debt_ratio_clean,
    CASE
        WHEN monthly_income IS NULL OR monthly_income = 0 THEN 1
        ELSE 0
    END AS is_debt_ratio_invalid,

    -- 5. Credit lines & Dependents (3,924 nulls = 2.62%)
    open_credit_lines,
    real_estate_loans,
    COALESCE(dependents, 0) AS dependents_clean,
    CASE WHEN dependents IS NULL THEN 1 ELSE 0 END AS is_dependents_missing

FROM raw_credit_data
WHERE age >= 18;

ALTER TABLE clean_credit_data ADD PRIMARY KEY (borrower_id);