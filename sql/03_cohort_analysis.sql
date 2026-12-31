-- ============================================================
-- Phase 3: Cohort Analysis on clean_credit_data
-- ============================================================

-- 1. Portfolio Baseline & Late-History Share
--    (Reports borrower share with 30, 60, or 90+ day late history)
SELECT
    COUNT(*) AS total_borrowers,
    SUM(serious_dlq_2yrs) AS total_defaults,
    ROUND(100.0 * AVG(serious_dlq_2yrs), 2) AS overall_default_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN times_30_59_clean > 0 THEN 1 ELSE 0 END), 2) AS pct_with_30_59_late,
    ROUND(100.0 * AVG(CASE WHEN times_60_89_clean > 0 THEN 1 ELSE 0 END), 2) AS pct_with_60_89_late,
    ROUND(100.0 * AVG(CASE WHEN times_90_clean > 0 THEN 1 ELSE 0 END), 2) AS pct_with_90_plus_late,
    ROUND(100.0 * AVG(has_late_placeholder_code), 2) AS pct_with_96_98_code
FROM clean_credit_data;

-- 2. Credit Utilization Cohorts
SELECT
    CASE
        WHEN revolving_utilization_clean = 0 THEN '1. 0% (Unused)'
        WHEN revolving_utilization_clean <= 0.30 THEN '2. 1% - 30%'
        WHEN revolving_utilization_clean <= 0.60 THEN '3. 31% - 60%'
        WHEN revolving_utilization_clean <= 0.90 THEN '4. 61% - 90%'
        WHEN revolving_utilization_clean <= 1.00 THEN '5. 91% - 100%'
        ELSE '6. Over 100% (Over-limit)'
    END AS util_bucket,
    COUNT(*) AS borrowers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_portfolio_pct,
    SUM(serious_dlq_2yrs) AS defaults,
    ROUND(100.0 * AVG(serious_dlq_2yrs), 2) AS default_rate_pct
FROM clean_credit_data
GROUP BY 1
ORDER BY 1;

-- 3. Worst Past Late-Payment Severity Cohorts
SELECT
    CASE
        WHEN has_late_placeholder_code = 1 THEN '5. 96/98 Placeholder Code'
        WHEN times_90_clean > 0 THEN '4. 90+ Days Late'
        WHEN times_60_89_clean > 0 THEN '3. 60-89 Days Late (Max)'
        WHEN times_30_59_clean > 0 THEN '2. 30-59 Days Late (Max)'
        ELSE '1. Never Late'
    END AS worst_late_bucket,
    COUNT(*) AS borrowers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_portfolio_pct,
    SUM(serious_dlq_2yrs) AS defaults,
    ROUND(100.0 * AVG(serious_dlq_2yrs), 2) AS default_rate_pct
FROM clean_credit_data
GROUP BY 1
ORDER BY 1;

-- 4. Monthly Income Cohorts
SELECT
    CASE
        WHEN is_income_missing = 1 THEN '1. Missing (NULL)'
        WHEN is_income_zero = 1 THEN '2. $0 Reported'
        WHEN monthly_income < 3000 THEN '3. $1 - $2,999'
        WHEN monthly_income < 6000 THEN '4. $3,000 - $5,999'
        WHEN monthly_income < 10000 THEN '5. $6,000 - $9,999'
        ELSE '6. $10,000+'
    END AS income_bucket,
    COUNT(*) AS borrowers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_portfolio_pct,
    SUM(serious_dlq_2yrs) AS defaults,
    ROUND(100.0 * AVG(serious_dlq_2yrs), 2) AS default_rate_pct
FROM clean_credit_data
GROUP BY 1
ORDER BY 1;

-- 5. Age Cohorts
SELECT
    CASE
        WHEN age < 30 THEN '1. 18 - 29'
        WHEN age < 40 THEN '2. 30 - 39'
        WHEN age < 50 THEN '3. 40 - 49'
        WHEN age < 60 THEN '4. 50 - 59'
        WHEN age < 70 THEN '5. 60 - 69'
        ELSE '6. 70+'
    END AS age_bucket,
    COUNT(*) AS borrowers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_portfolio_pct,
    SUM(serious_dlq_2yrs) AS defaults,
    ROUND(100.0 * AVG(serious_dlq_2yrs), 2) AS default_rate_pct
FROM clean_credit_data
GROUP BY 1
ORDER BY 1;

-- 6. Cross-Check Query: High Utilization vs. Prior Late History
--    (Tests whether high utilization still predicts default even with zero prior late payments)
SELECT
    CASE
        WHEN times_30_59_clean = 0 AND times_60_89_clean = 0
         AND times_90_clean = 0 AND has_late_placeholder_code = 0
        THEN 'No Prior Late History'
        ELSE 'Has Prior Late History'
    END AS late_history_flag,
    CASE
        WHEN revolving_utilization_clean > 0.80 THEN 'High Util (>80%)'
        ELSE 'Normal Util (<=80%)'
    END AS util_flag,
    COUNT(*) AS borrowers,
    SUM(serious_dlq_2yrs) AS defaults,
    ROUND(100.0 * AVG(serious_dlq_2yrs), 2) AS default_rate_pct
FROM clean_credit_data
GROUP BY 1, 2
ORDER BY 1, 2;