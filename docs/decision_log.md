# Decision Log

Every data cleaning, modeling, and policy choice is recorded here with the options considered and the reason for the final pick.

---

## 1. Missing and Zero Monthly Income (`monthly_income`)
* **Audit finding:** 29,731 rows (19.82%) have `NULL` income; 1,634 rows have `0` income.
* **Options:**
  1. Drop the ~20% of rows with missing income.
  2. Fill with the global median inside SQL.
  3. Keep `monthly_income` nullable in SQL, add `is_income_missing` and `is_income_zero` flags, and impute median only on the training split in Python.
* **Decision:** Option 3. Dropping 20% of borrowers would bias the portfolio, and filling a global median in SQL would leak test-set information into the model.

## 2. Broken Debt Ratio (`debt_ratio`)
* **Audit finding:** For borrowers with `monthly_income > 0` (118,635 rows), median `debt_ratio` is `0.29` and p99 is `2.99`. When income is `NULL` or `0`, median `debt_ratio` jumps to `1,159.00` and `930.00` (max `329,664.00`)—showing the field holds raw monthly debt dollars rather than a ratio.
* **Options:**
  1. Leave `debt_ratio` as-is and cap everything at p99.
  2. Set `debt_ratio_clean` to `NULL` whenever income is `NULL` or `0`, add an `is_debt_ratio_invalid` flag, and cap valid ratios at `3.0` (just above p99 of `2.99`).
* **Decision:** Option 2. Mixing dollar amounts and percentages in the same column breaks both cohort averages and logistic regression coefficients.

## 3. Placeholder Codes 96 and 98 in Late-Payment Counts
* **Audit finding:** 269 borrowers have `96` or `98` in `times_30_59_days_late`, `times_60_89_days_late`, or `times_90_days_late`. Their 2-year default rate is **54.65%** (147 defaults) vs. **6.60%** for normal borrowers.
* **Options:**
  1. Drop the 269 rows as bad data.
  2. Leave `96` and `98` as raw integers.
  3. Create a binary flag `has_late_placeholder_code = 1` and zero out the placeholder counts in the numeric columns.
* **Decision:** Option 3. Preserves the strong 54.65% default signal in its own group without distorting linear model weights.

## 4. Revolving Utilization Outliers (`revolving_utilization`)
* **Audit finding:** p99 is `1.0930`, while 3,321 rows exceed `1.0` (100%), 371 exceed `2.0` (200%), and max is `50,708.00`.
* **Options:**
  1. Cap at `1.0` (100%).
  2. Cap at `2.0` (200%) and add an `is_util_capped` flag.
* **Decision:** Option 2. Borrowers genuinely go over 100% credit limit due to fees and interest; capping at `2.0` keeps that over-limit risk signal while trimming the 371 extreme data errors.

## 5. Age Anomalies (`age`)
* **Audit finding:** Min age is `0` (1 row under 18); max age is `109` (13 rows over 100).
* **Options:**
  1. Drop `age < 18` and `age > 100`.
  2. Drop only `age < 18` (1 row).
* **Decision:** Option 2. `age = 0` is an obvious data-entry error; ages 101–109 (13 rows) are rare but possible, so they are kept.

## 6. Missing Dependents (`dependents`)
* **Audit finding:** 3,924 rows (2.62%) are `NULL`.
* **Decision:** Fill with `0` (`dependents_clean`) and add `is_dependents_missing` so the model can still test whether non-reporting carries risk.

## 7. Model Choice & Probability Calibration (Phase 4)
* **Options:**
  1. Black-box tree ensemble (XGBoost / Random Forest).
  2. Explainable Logistic Regression with median imputation inside the training split and 5-fold isotonic calibration.
* **Decision:** Option 2. Collections teams need plain-English reason codes per borrower and honest probabilities. On 30,000 unseen test borrowers, Isotonic-Calibrated Logistic Regression (with age) achieved **0.8575 ROC-AUC**, **0.3799 PR-AUC**, and **0.04970 Brier score** (improving on raw logistic's `0.05051`), with Decile 10 predicted risk (`35.53%`) closely matching actual defaults (`35.93%`).
* **Age sensitivity check:** Training without `age` achieved **0.8540 ROC-AUC** (a `0.0035` drop), which we will evaluate alongside age-group fairness in Phase 5.

## 8. Capacity-Based Risk Tiers (Phase 4)
* **Options:**
  1. Fixed probability cut-offs (e.g., `0.25` and `0.60`).
  2. Capacity-based ranking tiers (Top 5% Priority Call, Next 10% Proactive Outreach, Remaining 85% Standard Monitor).
* **Decision:** Option 2. With a `6.68%` base default rate, fixed cut-offs are arbitrary and ignore how many calls agents can actually make.

## 9. Model Evaluation & Dropping Age for Fairness (Phase 5)
* **100-Calls Test (30,000 unseen borrowers):**
  * At **100 calls**, the simple "most late payments first" rule nearly tied the model (**67** vs. **68** defaulters reached; random baseline = **6.7**).
  * At **500 calls**, Model B (Without Age) reached **304** defaulters (**60.80/100**) vs. **281** (**56.20/100**) for the simple rule and **300** for Model A (With Age).
  * At **1,500 calls (Top 5% capacity)**, Model A reached **712** (**47.47/100**) and Model B reached **703** (**46.87/100**) vs. **650** (**43.33/100**) for the simple rule.
* **Fairness Check:** Including `age` increased the false positive rate on 18–29 borrowers from **5.33% to 6.15%** and on 30–39 borrowers from **4.41% to 5.22%**.
* **Decision:** Use **Model B (Without Age)** for the collections priority queue. It reduces age-group false-positive disparity while outperforming Model A at 500 calls and losing only 9 defaulters at 1,500 calls.

## 10. Compliance Guardrails & Human Review Queue (Phase 6)
* **Synthetic CRM Layer:** Because *Give Me Some Credit* has no contact or CRM fields, we generated reproducible synthetic contact profiles (`seed=42`, flagged `is_synthetic_profile=1`) for the 30,000 unseen test borrowers.
* **Compliance Replay (Top 15% = 4,500 accounts ranked by Model B without age):**
  * **RBI Contact Hours (effective Jan 1, 2027):** Blocked **603** off-hour messages outside 8 AM–7 PM; allowed **113** off-hour messages where borrower consent was recorded.
  * **Internal Weekly Contact Cap (max 3/week):** Blocked **326** accounts. *Note: This is an internal policy choice, not an RBI rule.*
  * **Human Review Routing:** Routed **444** accounts before automated outreach—227 Tier 1 accounts with missing income, 158 active disputes, 50 bureau `96/98` placeholder codes, and 9 zero-utilization / 3+ 90d late anomalies.
  * **Allowed:** **3,014** standard + **113** consent-exception = **3,127** accounts cleared for outreach.

  ## 11. What-If Simulator & Gemini Drafts with Fallback (Phase 7)
* **What-If Simulator (`sim_whatif_3month`):** Over 3 months at 500 calls/month (1,500 calls total), Model B (Without Age) reaches **703** real unseen defaulters vs. **650** for the simple late-payment rule and **100.2** for random calling. Stabilized counts are shown strictly as adjustable what-if estimates (e.g., Base Case 35% contact / 15% cure: **36.9** vs. **34.0** vs. **5.4**).
* **Message Drafts (`outreach_message_drafts`):** Hand-written English and Hindi templates serve as the baseline and automatic fallback (`--no-api`). Gemini (`gemini-3.5-flash-lite`) only receives non-PII archetypes (tier, reason codes, channel, language) and every draft passes automated length, tone, and no-currency checks plus manual review.