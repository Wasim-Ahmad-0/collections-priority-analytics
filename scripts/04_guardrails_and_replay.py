import os
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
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

# 1. Load unseen test scores + cleaned features
query = """
SELECT
    s.borrower_id,
    s.serious_dlq_2yrs,
    s.risk_score_no_age,
    s.priority_rank_no_age,
    s.top_reason_1,
    s.top_reason_2,
    c.revolving_utilization_clean,
    c.is_income_missing,
    c.has_late_placeholder_code,
    c.times_90_clean
FROM scored_test_borrowers s
JOIN clean_credit_data c ON s.borrower_id = c.borrower_id
ORDER BY s.priority_rank_no_age;
"""
df = pd.read_sql(query, engine)
n = len(df)
print(f"Loaded {n:,} unseen test borrowers (ranked by Model B: Without Age).")

# Assign capacity tiers using Model B (Without Age)
top_5_cut = int(n * 0.05)   # 1,500 Priority Call
top_15_cut = int(n * 0.15)  # 3,000 Proactive Outreach (ranks 1,501 - 4,500)

df["prod_tier"] = np.where(
    df["priority_rank_no_age"] <= top_5_cut,
    "Tier 1: Priority Call (Top 5%)",
    np.where(
        df["priority_rank_no_age"] <= top_15_cut,
        "Tier 2: Proactive Outreach (Next 10%)",
        "Tier 3: Standard Monitor (Remaining 85%)",
    ),
)

# 2. Generate Synthetic Contact Profiles (reproducible seed = 42)
#    Clearly synthetic — Kaggle Give Me Some Credit has no contact/CRM fields.
rng = np.random.default_rng(42)

channels = rng.choice(["WhatsApp", "SMS", "Call", "Email"], size=n, p=[0.40, 0.30, 0.20, 0.10])
languages = rng.choice(["English", "Hindi"], size=n, p=[0.60, 0.40])

# Simulate planned automated outreach hours (includes off-hours to test RBI guardrail replay)
# ~82% scheduled during 8 AM–6 PM (hours 8..18), ~18% accidentally scheduled off-hours (0..7 or 19..23)
in_hours = rng.integers(8, 19, size=n)
off_hours = rng.choice([6, 7, 19, 20, 21, 22], size=n)
is_off_hour_plan = rng.random(n) < 0.18
planned_hour = np.where(is_off_hour_plan, off_hours, in_hours)

# Small share (15% of off-hour plans) explicitly requested contact outside 8 AM–7 PM
borrower_requested_off_hours = np.where(
    is_off_hour_plan & (rng.random(n) < 0.15), 1, 0
)

# Weekly contacts already sent (0 to 4) — tests our internal 3-contacts/week policy cap
weekly_contacts_sent = rng.choice([0, 1, 2, 3, 4], size=n, p=[0.45, 0.28, 0.17, 0.07, 0.03])

# Active customer dispute flag (~3.5% of borrowers)
active_dispute_flag = (rng.random(n) < 0.035).astype(int)

profiles = pd.DataFrame({
    "borrower_id": df["borrower_id"].values,
    "preferred_channel": channels,
    "preferred_language": languages,
    "planned_contact_hour": planned_hour,
    "borrower_requested_off_hours": borrower_requested_off_hours,
    "weekly_contacts_sent": weekly_contacts_sent,
    "active_dispute_flag": active_dispute_flag,
    "is_synthetic_profile": 1,
})

# 3. Compliance Replay on Active Outreach Pool (Tier 1 + Tier 2 = Top 15% = 4,500 borrowers)
outreach = df[df["priority_rank_no_age"] <= top_15_cut].merge(profiles, on="borrower_id")


def apply_guardrails(row):
    # Rule 1: Human Review Triggers (checked first so sensitive/broken cases never auto-send)
    if row["active_dispute_flag"] == 1:
        return "ROUTED_HUMAN_REVIEW", "Active customer dispute", "HUMAN_REVIEW_POLICY"
    if row["has_late_placeholder_code"] == 1:
        return "ROUTED_HUMAN_REVIEW", "Bureau 96/98 placeholder code needs verification", "HUMAN_REVIEW_POLICY"
    if row["prod_tier"].startswith("Tier 1") and row["is_income_missing"] == 1:
        return "ROUTED_HUMAN_REVIEW", "Tier 1 priority account with missing income", "HUMAN_REVIEW_POLICY"
    if row["revolving_utilization_clean"] == 0 and row["times_90_clean"] >= 3:
        return "ROUTED_HUMAN_REVIEW", "Zero utilization with 3+ 90d lates (data check)", "HUMAN_REVIEW_POLICY"

    # Rule 2: RBI Contact Hours (8 AM - 7 PM, i.e., hours 8..18 inclusive) unless borrower requested otherwise
    outside_rbi_window = (row["planned_contact_hour"] < 8) or (row["planned_contact_hour"] >= 19)
    if outside_rbi_window and row["borrower_requested_off_hours"] == 0:
        return "BLOCKED_RBI_HOURS", f"Planned hour {int(row['planned_contact_hour']):02d}:00 outside RBI 08:00-19:00 window", "RBI_2027_CONTACT_HOURS"

    # Rule 3: Internal Weekly Contact Cap (max 3 contacts/week — internal policy, not RBI rule)
    if row["weekly_contacts_sent"] >= 3:
        return "BLOCKED_WEEKLY_CAP", f"Already contacted {int(row['weekly_contacts_sent'])}x this week (max 3)", "INTERNAL_POLICY_CAP_3WK"

    # Passed all guardrails
    if outside_rbi_window and row["borrower_requested_off_hours"] == 1:
        return "ALLOWED_BORROWER_CONSENT", f"Off-hour {int(row['planned_contact_hour']):02d}:00 explicitly requested by borrower", "RBI_2027_CONSENT_EXCEPTION"

    return "ALLOWED", "Passed all compliance and policy checks", "ALL_CHECKS_PASSED"


results = outreach.apply(apply_guardrails, axis=1, result_type="expand")
outreach["guardrail_status"] = results[0]
outreach["guardrail_reason"] = results[1]
outreach["policy_source"] = results[2]

# 4. Print Compliance Replay Summary
print("\n=== COMPLIANCE REPLAY SUMMARY (TOP 15% OUTREACH POOL = 4,500 BORROWERS) ===")
summary = (
    outreach.groupby(["guardrail_status", "policy_source"])
    .size()
    .reset_index(name="accounts")
    .sort_values("accounts", ascending=False)
)
summary["share_pct"] = (summary["accounts"] / len(outreach) * 100).round(2)
print(summary.to_string(index=False))

# Human review breakdown
human_queue = outreach[outreach["guardrail_status"] == "ROUTED_HUMAN_REVIEW"].copy()
print("\n=== HUMAN REVIEW QUEUE BREAKDOWN ===")
hq_summary = (
    human_queue.groupby("guardrail_reason")
    .size()
    .reset_index(name="accounts")
    .sort_values("accounts", ascending=False)
)
print(hq_summary.to_string(index=False))

# 5. Save Tables to PostgreSQL
print("\nWriting tables to PostgreSQL...")
profiles.to_sql("synthetic_contact_profiles", engine, if_exists="replace", index=False, chunksize=5000)
outreach.to_sql("compliance_replay_log", engine, if_exists="replace", index=False, chunksize=5000)
human_queue[
    [
        "borrower_id",
        "prod_tier",
        "risk_score_no_age",
        "priority_rank_no_age",
        "top_reason_1",
        "top_reason_2",
        "preferred_channel",
        "preferred_language",
        "guardrail_reason",
    ]
].to_sql("human_review_queue", engine, if_exists="replace", index=False, chunksize=5000)

with engine.begin() as conn:
    conn.execute(text("ALTER TABLE synthetic_contact_profiles ADD PRIMARY KEY (borrower_id);"))
    conn.execute(text("ALTER TABLE compliance_replay_log ADD PRIMARY KEY (borrower_id);"))
    conn.execute(text("ALTER TABLE human_review_queue ADD PRIMARY KEY (borrower_id);"))

print(
    f"Saved: synthetic_contact_profiles ({len(profiles):,}), "
    f"compliance_replay_log ({len(outreach):,}), "
    f"human_review_queue ({len(human_queue):,})."
)