import os
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss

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

# 1. Load cleaned data from PostgreSQL
print("Loading clean_credit_data from PostgreSQL...")
df = pd.read_sql("SELECT * FROM clean_credit_data ORDER BY borrower_id;", engine)
print(f"Loaded {len(df):,} rows.")

FEATURES_WITH_AGE = [
    "revolving_utilization_clean",
    "is_util_capped",
    "age",
    "has_late_placeholder_code",
    "times_30_59_clean",
    "times_60_89_clean",
    "times_90_clean",
    "monthly_income",
    "is_income_missing",
    "is_income_zero",
    "debt_ratio_clean",
    "is_debt_ratio_invalid",
    "open_credit_lines",
    "real_estate_loans",
    "dependents_clean",
    "is_dependents_missing",
]

FEATURES_NO_AGE = [f for f in FEATURES_WITH_AGE if f != "age"]

REASON_LABELS = {
    "revolving_utilization_clean": "High credit utilization",
    "is_util_capped": "Extreme over-limit utilization (>200%)",
    "age": "Younger borrower age",
    "has_late_placeholder_code": "Severe delinquency flag (96/98 code)",
    "times_30_59_clean": "Past 30-59 days late history",
    "times_60_89_clean": "Past 60-89 days late history",
    "times_90_clean": "Past 90+ days late history",
    "monthly_income": "Lower monthly income",
    "is_income_missing": "Missing income information",
    "is_income_zero": "Zero reported income",
    "debt_ratio_clean": "High debt-to-income ratio",
    "is_debt_ratio_invalid": "Unverified debt ratio (no income)",
    "open_credit_lines": "Credit line count profile",
    "real_estate_loans": "Real estate loan profile",
    "dependents_clean": "Higher number of dependents",
    "is_dependents_missing": "Missing dependents information",
}

# 2. Stratified 80/20 Train / Test Split
train_df, test_df = train_test_split(
    df,
    test_size=0.20,
    stratify=df["serious_dlq_2yrs"],
    random_state=42,
)
print(f"Train split: {len(train_df):,} rows | Unseen Test split: {len(test_df):,} rows")


def build_pipeline():
    # Unweighted logistic regression keeps probabilities aligned to the ~6.68% base rate
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000, random_state=42)),
    ])


def train_and_evaluate(feature_cols, label):
    X_train = train_df[feature_cols]
    y_train = train_df["serious_dlq_2yrs"]
    X_test = test_df[feature_cols]
    y_test = test_df["serious_dlq_2yrs"]

    # Base explainable model
    base_pipe = build_pipeline()
    base_pipe.fit(X_train, y_train)
    raw_probs = base_pipe.predict_proba(X_test)[:, 1]

    # Isotonic calibration check (5-fold CV on train split only)
    cal_model = CalibratedClassifierCV(estimator=build_pipeline(), method="isotonic", cv=5)
    cal_model.fit(X_train, y_train)
    cal_probs = cal_model.predict_proba(X_test)[:, 1]

    raw_auc = roc_auc_score(y_test, raw_probs)
    cal_auc = roc_auc_score(y_test, cal_probs)
    raw_pr = average_precision_score(y_test, raw_probs)
    cal_pr = average_precision_score(y_test, cal_probs)
    raw_brier = brier_score_loss(y_test, raw_probs)
    cal_brier = brier_score_loss(y_test, cal_probs)

    print(f"\n--- {label} (Unseen Test Set) ---")
    print(f"Raw Logistic      | ROC-AUC: {raw_auc:.4f} | PR-AUC: {raw_pr:.4f} | Brier: {raw_brier:.5f}")
    print(f"Isotonic Calib.   | ROC-AUC: {cal_auc:.4f} | PR-AUC: {cal_pr:.4f} | Brier: {cal_brier:.5f}")

    # Pick calibrated probabilities if Brier score improves
    use_cal = cal_brier < raw_brier
    final_probs = cal_probs if use_cal else raw_probs
    print(f"Selected probabilities: {'Isotonic Calibrated' if use_cal else 'Raw Logistic'}")

    return base_pipe, final_probs


# 3. Train both models
pipe_with_age, probs_with_age = train_and_evaluate(FEATURES_WITH_AGE, "Model A: With Age")
pipe_no_age, probs_no_age = train_and_evaluate(FEATURES_NO_AGE, "Model B: Without Age")

# 4. Calibration Decile Table (Model A)
cal_check = pd.DataFrame({
    "actual": test_df["serious_dlq_2yrs"].values,
    "pred_prob": probs_with_age,
})
cal_check["decile"] = pd.qcut(cal_check["pred_prob"], q=10, labels=False, duplicates="drop") + 1
cal_summary = cal_check.groupby("decile").agg(
    borrowers=("actual", "count"),
    avg_pred_pct=("pred_prob", lambda s: round(s.mean() * 100, 2)),
    actual_default_pct=("actual", lambda s: round(s.mean() * 100, 2)),
).reset_index()

print("\n--- Calibration Check by Risk Decile (Model A: With Age) ---")
print(cal_summary.to_string(index=False))

# 5. Extract Top 2 Plain-English Reason Codes per Unseen Borrower
#    Contribution = standardized_feature_value * logistic_coefficient
X_test_imputed = pipe_with_age.named_steps["imputer"].transform(test_df[FEATURES_WITH_AGE])
X_test_scaled = pipe_with_age.named_steps["scaler"].transform(X_test_imputed)
coefs = pipe_with_age.named_steps["model"].coef_[0]
contributions = X_test_scaled * coefs

top_reason_1 = []
top_reason_2 = []
for row_contrib in contributions:
    sorted_idx = np.argsort(row_contrib)[::-1]
    pos_reasons = [
        REASON_LABELS[FEATURES_WITH_AGE[i]]
        for i in sorted_idx
        if row_contrib[i] > 0.05
    ]
    top_reason_1.append(pos_reasons[0] if len(pos_reasons) >= 1 else "Low overall risk profile")
    top_reason_2.append(pos_reasons[1] if len(pos_reasons) >= 2 else "No secondary risk driver")

# 6. Build Scored Unseen Borrowers Table with Capacity-Based Call Priority Ranks
scored_test = pd.DataFrame({
    "borrower_id": test_df["borrower_id"].values,
    "serious_dlq_2yrs": test_df["serious_dlq_2yrs"].values,
    "risk_score_with_age": np.round(probs_with_age, 6),
    "risk_score_no_age": np.round(probs_no_age, 6),
    "top_reason_1": top_reason_1,
    "top_reason_2": top_reason_2,
})

# Rank 1 = highest risk borrower to call first
scored_test["priority_rank_with_age"] = (
    scored_test["risk_score_with_age"].rank(method="first", ascending=False).astype(int)
)
scored_test["priority_rank_no_age"] = (
    scored_test["risk_score_no_age"].rank(method="first", ascending=False).astype(int)
)

# Capacity-based tiers (example: top 5% Priority Call, next 10% Proactive Outreach, rest Monitor)
n_test = len(scored_test)
top_5_cut = int(n_test * 0.05)
top_15_cut = int(n_test * 0.15)

scored_test["capacity_tier"] = np.where(
    scored_test["priority_rank_with_age"] <= top_5_cut,
    "Tier 1: Priority Call (Top 5%)",
    np.where(
        scored_test["priority_rank_with_age"] <= top_15_cut,
        "Tier 2: Proactive Outreach (Next 10%)",
        "Tier 3: Standard Monitor (Remaining 85%)",
    ),
)

# 7. Save to PostgreSQL
print("\nWriting scored_test_borrowers to PostgreSQL...")
scored_test.to_sql("scored_test_borrowers", engine, if_exists="replace", index=False, chunksize=5000)
with engine.begin() as conn:
    conn.execute(text("ALTER TABLE scored_test_borrowers ADD PRIMARY KEY (borrower_id);"))

print(f"Saved {len(scored_test):,} unseen borrower scores to PostgreSQL (scored_test_borrowers).")
print("\nSample Top 5 Highest-Risk Borrowers:")
print(
    scored_test.sort_values("priority_rank_with_age")
    .head(5)[["borrower_id", "risk_score_with_age", "top_reason_1", "top_reason_2", "serious_dlq_2yrs"]]
    .to_string(index=False)
)