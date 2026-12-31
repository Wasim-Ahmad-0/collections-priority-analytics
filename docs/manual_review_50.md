# 50-Account Manual Review (Phase 5)

Manual inspection of 50 stratified unseen test borrowers (15 True Positives, 15 False Positives, 10 False Negatives, and 10 Edge/Borderline cases) to audit where the model's Top 5% Priority Call queue aligns with—or diverges from—practical collections judgment.

| # | Group | Borrower ID | Age | Util | Income | 30-59d | 60-89d | 90+d | 96/98 | Risk Score | Actual Default | Top Reason 1 | Top Reason 2 | My Action | Agree with Model? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | True Positive (Top 5% & Defaulted) | 111779 | 35 | 0.59 | $4,330 | 0 | 0 | 3 | 0 | 0.395 | 1 | Past 90+ days late history | High credit utilization | Priority Call | Yes |
| 2 | True Positive (Top 5% & Defaulted) | 88438 | 49 | 0.68 | $2,924 | 5 | 2 | 0 | 0 | 0.590 | 1 | Past 30-59 days late history | Past 60-89 days late history | Priority Call | Yes |
| 3 | True Positive (Top 5% & Defaulted) | 44607 | 48 | 0.01 | $13,000 | 2 | 2 | 9 | 0 | 0.777 | 1 | Past 90+ days late history | Past 60-89 days late history | Priority Call | Yes |
| 4 | True Positive (Top 5% & Defaulted) | 53797 | 53 | 0.97 | $4,192 | 2 | 0 | 0 | 0 | 0.320 | 1 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | No |
| 5 | True Positive (Top 5% & Defaulted) | 98032 | 25 | 1.00 | NULL | 0 | 0 | 0 | 1 | 0.539 | 1 | Severe delinquency flag (96/98 code) | High credit utilization | Human Review / Verify | Yes |
| 6 | True Positive (Top 5% & Defaulted) | 97898 | 33 | 1.00 | $2,628 | 1 | 0 | 1 | 0 | 0.357 | 1 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 7 | True Positive (Top 5% & Defaulted) | 49500 | 47 | 1.00 | $5,600 | 2 | 1 | 0 | 0 | 0.367 | 1 | High credit utilization | Past 30-59 days late history | Priority Call | Yes |
| 8 | True Positive (Top 5% & Defaulted) | 46238 | 52 | 1.06 | $3,300 | 1 | 2 | 1 | 0 | 0.539 | 1 | High credit utilization | Past 60-89 days late history | Priority Call | Yes |
| 9 | True Positive (Top 5% & Defaulted) | 20365 | 36 | 1.02 | $8,925 | 1 | 1 | 1 | 0 | 0.486 | 1 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 10 | True Positive (Top 5% & Defaulted) | 98569 | 32 | 1.13 | $2,333 | 0 | 0 | 1 | 0 | 0.325 | 1 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 11 | True Positive (Top 5% & Defaulted) | 11358 | 38 | 1.01 | $6,750 | 2 | 0 | 0 | 0 | 0.320 | 1 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | No |
| 12 | True Positive (Top 5% & Defaulted) | 27955 | 23 | 1.12 | $1,534 | 2 | 0 | 0 | 0 | 0.371 | 1 | High credit utilization | Past 30-59 days late history | Priority Call | Yes |
| 13 | True Positive (Top 5% & Defaulted) | 20996 | 31 | 1.00 | NULL | 0 | 2 | 4 | 0 | 0.652 | 1 | Past 90+ days late history | High credit utilization | Human Review / Verify | Yes |
| 14 | True Positive (Top 5% & Defaulted) | 136781 | 33 | 0.89 | $8,300 | 4 | 1 | 2 | 0 | 0.644 | 1 | Past 30-59 days late history | Past 90+ days late history | Priority Call | Yes |
| 15 | True Positive (Top 5% & Defaulted) | 113452 | 52 | 0.94 | $13,075 | 0 | 2 | 3 | 0 | 0.590 | 1 | Past 90+ days late history | High credit utilization | Priority Call | Yes |
| 16 | False Positive (Top 5% & Paid) | 109206 | 46 | 0.84 | $6,700 | 3 | 1 | 1 | 0 | 0.539 | 0 | Past 30-59 days late history | High credit utilization | Priority Call | Yes |
| 17 | False Positive (Top 5% & Paid) | 9241 | 45 | 1.00 | $3,208 | 2 | 2 | 1 | 0 | 0.571 | 0 | High credit utilization | Past 60-89 days late history | Priority Call | Yes |
| 18 | False Positive (Top 5% & Paid) | 35786 | 45 | 1.00 | $3,416 | 0 | 0 | 2 | 0 | 0.344 | 0 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 19 | False Positive (Top 5% & Paid) | 32711 | 42 | 0.87 | $10,462 | 1 | 0 | 1 | 0 | 0.319 | 0 | High credit utilization | Past 90+ days late history | Soft Reminder / Plan Offer | No |
| 20 | False Positive (Top 5% & Paid) | 41829 | 44 | 1.05 | $5,675 | 0 | 2 | 0 | 0 | 0.382 | 0 | High credit utilization | Past 60-89 days late history | Soft Reminder / Plan Offer | No |
| 21 | False Positive (Top 5% & Paid) | 36784 | 49 | 0.62 | $10,135 | 4 | 0 | 0 | 0 | 0.337 | 0 | Past 30-59 days late history | High credit utilization | Soft Reminder / Plan Offer | No |
| 22 | False Positive (Top 5% & Paid) | 105586 | 58 | 0.00 | NULL | 6 | 2 | 0 | 0 | 0.469 | 0 | Past 30-59 days late history | Past 60-89 days late history | Human Review / Verify | No |
| 23 | False Positive (Top 5% & Paid) | 67318 | 33 | 0.00 | $11,000 | 0 | 0 | 11 | 0 | 0.770 | 0 | Past 90+ days late history | Younger borrower age | Human Review / Verify | Yes |
| 24 | False Positive (Top 5% & Paid) | 55533 | 49 | 1.12 | $2,833 | 1 | 0 | 1 | 0 | 0.357 | 0 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 25 | False Positive (Top 5% & Paid) | 24318 | 56 | 1.00 | $2,200 | 3 | 0 | 0 | 0 | 0.367 | 0 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | No |
| 26 | False Positive (Top 5% & Paid) | 120892 | 43 | 0.88 | $7,680 | 1 | 1 | 3 | 0 | 0.571 | 0 | Past 90+ days late history | High credit utilization | Priority Call | Yes |
| 27 | False Positive (Top 5% & Paid) | 37118 | 46 | 1.00 | $2,400 | 0 | 0 | 1 | 0 | 0.322 | 0 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 28 | False Positive (Top 5% & Paid) | 29027 | 62 | 1.01 | $5,000 | 4 | 2 | 1 | 0 | 0.639 | 0 | Past 30-59 days late history | High credit utilization | Priority Call | Yes |
| 29 | False Positive (Top 5% & Paid) | 85121 | 43 | 1.05 | $2,875 | 2 | 0 | 1 | 0 | 0.469 | 0 | High credit utilization | Past 30-59 days late history | Priority Call | Yes |
| 30 | False Positive (Top 5% & Paid) | 28604 | 52 | 0.91 | NULL | 3 | 0 | 0 | 0 | 0.329 | 0 | Past 30-59 days late history | High credit utilization | Human Review / Verify | No |
| 31 | False Negative (Missed Default) | 41114 | 55 | 0.87 | $1,200 | 2 | 0 | 0 | 0 | 0.281 | 1 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | Yes |
| 32 | False Negative (Missed Default) | 58419 | 58 | 1.03 | $1,544 | 0 | 0 | 1 | 0 | 0.219 | 1 | High credit utilization | Past 90+ days late history | Priority Call | No |
| 33 | False Negative (Missed Default) | 73023 | 52 | 0.64 | $8,500 | 1 | 0 | 0 | 0 | 0.128 | 1 | High credit utilization | Credit line count profile | Monitor Only | Yes |
| 34 | False Negative (Missed Default) | 52769 | 52 | 0.23 | $3,000 | 2 | 1 | 0 | 0 | 0.113 | 1 | Past 30-59 days late history | Past 60-89 days late history | Soft Reminder / Plan Offer | Yes |
| 35 | False Negative (Missed Default) | 32285 | 54 | 0.93 | $5,600 | 1 | 0 | 0 | 0 | 0.133 | 1 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | Yes |
| 36 | False Negative (Missed Default) | 119540 | 36 | 0.60 | $3,600 | 0 | 0 | 0 | 0 | 0.076 | 1 | High credit utilization | Younger borrower age | Monitor Only | Yes |
| 37 | False Negative (Missed Default) | 13794 | 50 | 0.27 | $3,283 | 2 | 0 | 1 | 0 | 0.112 | 1 | Past 30-59 days late history | Past 90+ days late history | Soft Reminder / Plan Offer | Yes |
| 38 | False Negative (Missed Default) | 65436 | 86 | 0.00 | $4,696 | 1 | 0 | 0 | 0 | 0.007 | 1 | Past 30-59 days late history | No secondary risk driver | Monitor Only | Yes |
| 39 | False Negative (Missed Default) | 62565 | 44 | 0.89 | $1,600 | 1 | 0 | 0 | 0 | 0.219 | 1 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | Yes |
| 40 | False Negative (Missed Default) | 47744 | 39 | 0.93 | $3,400 | 1 | 0 | 0 | 0 | 0.281 | 1 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | Yes |
| 41 | Edge / 96-98 or Cutoff Borderline | 15007 | 41 | 0.97 | $11,250 | 2 | 0 | 0 | 0 | 0.319 | 0 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | No |
| 42 | Edge / 96-98 or Cutoff Borderline | 88033 | 48 | 0.96 | NULL | 2 | 0 | 0 | 0 | 0.316 | 1 | High credit utilization | Past 30-59 days late history | Human Review / Verify | Yes |
| 43 | Edge / 96-98 or Cutoff Borderline | 146754 | 38 | 0.95 | $7,400 | 2 | 0 | 0 | 0 | 0.311 | 1 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | Yes |
| 44 | Edge / 96-98 or Cutoff Borderline | 98032 | 25 | 1.00 | NULL | 0 | 0 | 0 | 1 | 0.539 | 1 | Severe delinquency flag (96/98 code) | High credit utilization | Human Review / Verify | Yes |
| 45 | Edge / 96-98 or Cutoff Borderline | 101489 | 37 | 0.89 | $3,076 | 1 | 0 | 1 | 0 | 0.316 | 1 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 46 | Edge / 96-98 or Cutoff Borderline | 60014 | 45 | 0.77 | $2,650 | 0 | 0 | 2 | 0 | 0.311 | 0 | Past 90+ days late history | High credit utilization | Priority Call | Yes |
| 47 | Edge / 96-98 or Cutoff Borderline | 18365 | 23 | 1.00 | $1,427 | 0 | 0 | 1 | 0 | 0.319 | 0 | High credit utilization | Past 90+ days late history | Priority Call | Yes |
| 48 | Edge / 96-98 or Cutoff Borderline | 37674 | 67 | 0.64 | NULL | 2 | 2 | 0 | 0 | 0.314 | 0 | Past 60-89 days late history | Past 30-59 days late history | Human Review / Verify | Yes |
| 49 | Edge / 96-98 or Cutoff Borderline | 27420 | 66 | 1.00 | $4,040 | 3 | 0 | 0 | 0 | 0.311 | 0 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | Yes |
| 50 | Edge / 96-98 or Cutoff Borderline | 47260 | 31 | 0.79 | $5,018 | 2 | 0 | 0 | 0 | 0.311 | 0 | High credit utilization | Past 30-59 days late history | Soft Reminder / Plan Offer | Yes |

## What I Noticed (Manual Review Summary)
* **Agreement rate:** I agreed with the model's Top 5% / non-Top 5% decision on **40 / 50 (80%)** accounts. *(Note: Borrower `98032` appeared in both the True Positive and 96/98 Edge groups during stratified sampling.)*
* **Where the model over-escalated (False Positives):** Higher-income borrowers with only 30–59 day late history and no 90+ day lates (e.g., `32711`, `36784`, `15007`) were pushed into the Top 5% Priority Call queue when a lower-cost soft reminder or payment-plan offer makes more sense first.
* **Age penalty showed up in a missed default:** Borrower `58419` (age 58, 103% utilization, $1,544 income, 1 prior 90+d late) scored only `0.219` under Model A and was missed—supporting our Phase 5 decision to switch to **Model B (Without Age)** for the production call queue.
* **Limits of static snapshot data:** Missed defaulters like `119540` (0 prior lates, 60% util) and `65436` (0% util, 1 minor late) looked stable at snapshot time, showing that a static 2011 snapshot cannot foresee sudden income or medical shocks.
* **Operational takeaway:** Accounts with `96/98` placeholder codes (`98032`), `NULL` income (`20996`, `105586`, `88033`), or strange `0%` utilization paired with heavy past lates (`67318` with 11x 90+d lates) should route to a quick human verification queue rather than automated calling.