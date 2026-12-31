import os
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv()

db_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME"),
)
engine = create_engine(db_url)

# 1. Load unseen test scores joined with cleaned features
query = """
SELECT
    s.borrower_id,
    s.serious_dlq_2yrs,
    s.risk_score_with_age,
    s.risk_score_no_age,
    s.priority_rank_with_age,
    s.priority_rank_no_age,
    s.capacity_tier,
    s.top_reason_1,
    s.top_reason_2,
    c.age,
    c.revolving_utilization_clean,
    c.monthly_income,
    c.debt_ratio_clean,
    c.has_late_placeholder_code,
    c.times_30_59_clean,
    c.times_60_89_clean,
    c.times_90_clean,
    c.open_credit_lines
FROM scored_test_borrowers s
JOIN clean_credit_data c ON s.borrower_id = c.borrower_id;
"""
df = pd.read_sql(query, engine)
print(f"Loaded {len(df):,} unseen test borrowers.")

# Simple rule: "most late payments first"
# Sort by: 96/98 flag, then 90+ days late, then total late count, then borrower_id (deterministic)
df["total_late_events"] = (
    df["times_90_clean"] + df["times_60_89_clean"] + df["times_30_59_clean"]
)

# 2. The 100-Calls Test (evaluated at 100, 500, and 1,500 calls = Top 5% capacity)
call_budgets = [100, 500, 1500]
base_rate = df["serious_dlq_2yrs"].mean()

strategies = {
    "Random Order (Baseline)": None,
    "Simple Rule (Most Late First)": df.sort_values(
        by=["total_late_events", "times_90_clean", "has_late_placeholder_code", "borrower_id"],
        ascending=[False, False, False, True],
    ),
    "Model B (Without Age)": df.sort_values("priority_rank_no_age", ascending=True),
    "Model A (With Age)": df.sort_values("priority_rank_with_age", ascending=True),
}

rows = []
for budget in call_budgets:
    for name, ordered_df in strategies.items():
        if ordered_df is None:
            defaulters_reached = round(budget * base_rate, 1)
        else:
            defaulters_reached = int(ordered_df.head(budget)["serious_dlq_2yrs"].sum())
        per_100 = round((defaulters_reached / budget) * 100, 2)
        rows.append({
            "call_budget": budget,
            "strategy": name,
            "defaulters_reached": defaulters_reached,
            "defaulters_per_100_calls": per_100,
        })

calls_df = pd.DataFrame(rows)
print("\n=== 100-CALLS TEST (UNSEEN TEST SET: 30,000 BORROWERS) ===")
print(calls_df.to_string(index=False))

# 3. Age Fairness Check (Top 5% Priority Call Queue = 1,500 calls)
df["age_bucket"] = pd.cut(
    df["age"],
    bins=[17, 29, 39, 49, 59, 69, 120],
    labels=["1. 18-29", "2. 30-39", "3. 40-49", "4. 50-59", "5. 60-69", "6. 70+"],
)

top_n = 1500
df["flagged_with_age"] = (df["priority_rank_with_age"] <= top_n).astype(int)
df["flagged_no_age"] = (df["priority_rank_no_age"] <= top_n).astype(int)

fairness_rows = []
for bucket, grp in df.groupby("age_bucket", observed=False):
    non_def = grp[grp["serious_dlq_2yrs"] == 0]
    fairness_rows.append({
        "age_bucket": str(bucket),
        "borrowers": len(grp),
        "actual_default_pct": round(grp["serious_dlq_2yrs"].mean() * 100, 2),
        "top5_rate_with_age_pct": round(grp["flagged_with_age"].mean() * 100, 2),
        "top5_rate_no_age_pct": round(grp["flagged_no_age"].mean() * 100, 2),
        "fpr_with_age_pct": round(non_def["flagged_with_age"].mean() * 100, 2),
        "fpr_no_age_pct": round(non_def["flagged_no_age"].mean() * 100, 2),
    })

fairness_df = pd.DataFrame(fairness_rows)
print("\n=== AGE FAIRNESS CHECK (TOP 5% PRIORITY CALL QUEUE) ===")
print(fairness_df.to_string(index=False))

# 4. Save evaluation tables to PostgreSQL for Power BI (Phase 8)
calls_df.to_sql("eval_100_calls_comparison", engine, if_exists="replace", index=False)
fairness_df.to_sql("eval_fairness_by_age", engine, if_exists="replace", index=False)
print("\nSaved eval_100_calls_comparison and eval_fairness_by_age to PostgreSQL.")

# 5. Export 50 Stratified Accounts for Manual Review (docs/manual_review_50.md)
#    15 True Positives, 15 False Positives, 10 False Negatives, 10 Borderline/96-98 cases
tp = df[(df["flagged_with_age"] == 1) & (df["serious_dlq_2yrs"] == 1)].sample(15, random_state=42).assign(review_group="True Positive (Top 5% & Defaulted)")
fp = df[(df["flagged_with_age"] == 1) & (df["serious_dlq_2yrs"] == 0)].sample(15, random_state=42).assign(review_group="False Positive (Top 5% & Paid)")
fn = df[(df["flagged_with_age"] == 0) & (df["serious_dlq_2yrs"] == 1)].sample(10, random_state=42).assign(review_group="False Negative (Missed Default)")
edge = df[(df["has_late_placeholder_code"] == 1) | ((df["priority_rank_with_age"] > 1450) & (df["priority_rank_with_age"] <= 1550))].sample(10, random_state=42).assign(review_group="Edge / 96-98 or Cutoff Borderline")

sample_50 = pd.concat([tp, fp, fn, edge], ignore_index=True)

md_lines = [
    "# 50-Account Manual Review (Phase 5)\n",
    "Fill in `My Action` and `Agree with Model?` after inspecting each borrower's profile and reason codes.\n",
    "| # | Group | Borrower ID | Age | Util | Income | 30-59d | 60-89d | 90+d | 96/98 | Risk Score | Actual Default | Top Reason 1 | Top Reason 2 | My Action | Agree with Model? |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
]

for idx, r in sample_50.iterrows():
    inc = "NULL" if pd.isna(r["monthly_income"]) else f"${int(r['monthly_income']):,}"
    md_lines.append(
        f"| {idx+1} | {r['review_group']} | {int(r['borrower_id'])} | {int(r['age'])} | "
        f"{r['revolving_utilization_clean']:.2f} | {inc} | {int(r['times_30_59_clean'])} | "
        f"{int(r['times_60_89_clean'])} | {int(r['times_90_clean'])} | {int(r['has_late_placeholder_code'])} | "
        f"{r['risk_score_with_age']:.3f} | {int(r['serious_dlq_2yrs'])} | {r['top_reason_1']} | "
        f"{r['top_reason_2']} | _TBD_ | _TBD_ |"
    )

with open("docs/manual_review_50.md", "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines) + "\n")

print("Exported 50 stratified accounts to docs/manual_review_50.md for your manual review.")