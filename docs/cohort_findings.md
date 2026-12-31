# Cohort Analysis Findings (Phase 3)

Baseline portfolio (`clean_credit_data`): **149,999** borrowers | **10,026** defaults (**6.68%** 2-year serious delinquency rate).
Late-history share: **15.81%** have 30–59d late history, **4.89%** have 60–89d, **5.38%** have 90+d, and **0.18%** carry 96/98 placeholder codes.

## Key Findings

1. **Late-payment severity drives a 20x spread in default risk.**
   - Never late (79.76% of portfolio): **2.73%** default rate
   - 30–59 days late max (11.48%): **11.99%**
   - 60–89 days late max (3.21%): **25.50%**
   - 90+ days late (5.38%): **41.21%**
   - 96/98 placeholder code (0.18%): **54.65%**

2. **Credit utilization adds independent risk signal (verified via cross-check).**
   - Utilization 1%–30% defaults at **2.12%**, rising to **19.40%** at 91%–100% and **37.25%** over 100%.
   - Cross-check (Prior Late x Utilization >80%):
     - No prior lates + Normal util (<=80%): **1.96%** (2,069 / 105,648)
     - No prior lates + High util (>80%): **8.54%** (1,195 / 13,989)
     - Prior lates + Normal util (<=80%): **13.84%** (2,659 / 19,219)
     - Prior lates + High util (>80%): **36.82%** (4,103 / 11,143)
   - *Implication for collections:* A simple "most late payments first" rule misses the 1,195 defaulters in the "no prior lates + high utilization" group.

3. **Age and income show clear gradients; missing income is below-average risk.**
   - Age: default rate falls monotonically from **11.73%** (18–29) to **2.32%** (70+). We will run a fairness check and test model performance with and without age.
   - Income: lowest earners ($1–$2,999) default at **9.41%** vs. **4.33%** for $10,000+. Missing income (19.82% of rows) defaults at **5.61%**, below the 6.68% portfolio average.