-- ============================================================
-- Phase 2.1: Raw Data Quality Audit (raw_credit_data)
-- ============================================================

-- 1. Null counts and percentages
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (WHERE monthly_income IS NULL) AS income_nulls,
    ROUND(100.0 * COUNT(*) FILTER (WHERE monthly_income IS NULL) / COUNT(*), 2) AS income_null_pct,
    COUNT(*) FILTER (WHERE monthly_income = 0) AS income_zero,
    COUNT(*) FILTER (WHERE dependents IS NULL) AS dependents_nulls,
    ROUND(100.0 * COUNT(*) FILTER (WHERE dependents IS NULL) / COUNT(*), 2) AS dependents_null_pct
FROM raw_credit_data;

-- 2. Placeholder codes (96 and 98) in late-payment columns + their default rate
SELECT
    CASE
        WHEN times_30_59_days_late IN (96, 98)
          OR times_60_89_days_late IN (96, 98)
          OR times_90_days_late IN (96, 98)
        THEN 'Has 96/98 code'
        ELSE 'Normal late counts'
    END AS late_code_group,
    COUNT(*) AS borrowers,
    SUM(serious_dlq_2yrs) AS defaults,
    ROUND(100.0 * AVG(serious_dlq_2yrs), 2) AS default_rate_pct
FROM raw_credit_data
GROUP BY 1;

-- 3. Age anomalies
SELECT
    MIN(age) AS min_age,
    MAX(age) AS max_age,
    COUNT(*) FILTER (WHERE age < 18) AS under_18,
    COUNT(*) FILTER (WHERE age > 100) AS over_100
FROM raw_credit_data;

-- 4. How missing/zero income breaks debt_ratio
SELECT
    CASE
        WHEN monthly_income IS NULL THEN 'Income is NULL'
        WHEN monthly_income = 0 THEN 'Income is 0'
        ELSE 'Income > 0'
    END AS income_status,
    COUNT(*) AS borrowers,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY debt_ratio)::NUMERIC, 2) AS p50_debt_ratio,
    ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY debt_ratio)::NUMERIC, 2) AS p95_debt_ratio,
    ROUND(PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY debt_ratio)::NUMERIC, 2) AS p99_debt_ratio,
    ROUND(MAX(debt_ratio), 2) AS max_debt_ratio
FROM raw_credit_data
GROUP BY 1;

-- 5. Revolving utilization extremes
SELECT
    COUNT(*) FILTER (WHERE revolving_utilization > 1) AS over_100_pct,
    COUNT(*) FILTER (WHERE revolving_utilization > 2) AS over_200_pct,
    COUNT(*) FILTER (WHERE revolving_utilization > 10) AS over_1000_pct,
    ROUND(PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY revolving_utilization)::NUMERIC, 4) AS p99_util,
    ROUND(MAX(revolving_utilization), 2) AS max_util
FROM raw_credit_data;