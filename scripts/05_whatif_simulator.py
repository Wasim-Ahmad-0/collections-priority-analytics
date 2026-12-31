import argparse
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv()

# Default transparent what-if assumptions (edit here or override via CLI flags)
SCENARIOS = [
    {"scenario": "Conservative", "contact_rate": 0.25, "cure_rate": 0.10},
    {"scenario": "Base Case", "contact_rate": 0.35, "cure_rate": 0.15},
    {"scenario": "Optimistic", "contact_rate": 0.45, "cure_rate": 0.25},
]


def parse_args():
    parser = argparse.ArgumentParser(description="3-Month Collections What-If Simulator")
    parser.add_argument("--monthly-calls", type=int, default=500, help="Agent call capacity per month")
    parser.add_argument("--contact-rate", type=float, default=None, help="Optional custom contact rate (e.g. 0.40)")
    parser.add_argument("--cure-rate", type=float, default=None, help="Optional custom cure rate if contacted (e.g. 0.20)")
    return parser.parse_args()


def main():
    args = parse_args()

    scenarios = list(SCENARIOS)
    if args.contact_rate is not None and args.cure_rate is not None:
        scenarios.append({
            "scenario": "Custom CLI",
            "contact_rate": args.contact_rate,
            "cure_rate": args.cure_rate,
        })

    db_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 5432)),
        database=os.getenv("DB_NAME"),
    )
    engine = create_engine(db_url)

    query = """
    SELECT
        s.borrower_id,
        s.serious_dlq_2yrs,
        s.priority_rank_no_age,
        c.has_late_placeholder_code,
        c.times_30_59_clean,
        c.times_60_89_clean,
        c.times_90_clean
    FROM scored_test_borrowers s
    JOIN clean_credit_data c ON s.borrower_id = c.borrower_id;
    """
    df = pd.read_sql(query, engine)
    df["total_late_events"] = (
        df["times_90_clean"] + df["times_60_89_clean"] + df["times_30_59_clean"]
    )
    base_rate = df["serious_dlq_2yrs"].mean()

    strategies = {
        "Model B (Without Age)": df.sort_values("priority_rank_no_age", ascending=True).reset_index(drop=True),
        "Simple Rule (Most Late First)": df.sort_values(
            by=["total_late_events", "times_90_clean", "has_late_placeholder_code", "borrower_id"],
            ascending=[False, False, False, True],
        ).reset_index(drop=True),
        "Random Baseline": None,
    }

    rows = []
    cap = args.monthly_calls

    for sc in scenarios:
        for strat_name, ordered in strategies.items():
            cum_defaulters = 0.0
            cum_stabilized = 0.0
            for month in [1, 2, 3]:
                start = (month - 1) * cap
                end = month * cap
                if ordered is None:
                    actual_defaulters = round(cap * base_rate, 1)
                else:
                    actual_defaulters = float(ordered.iloc[start:end]["serious_dlq_2yrs"].sum())

                assumed_contacted = round(actual_defaulters * sc["contact_rate"], 1)
                assumed_stabilized = round(assumed_contacted * sc["cure_rate"], 1)

                cum_defaulters += actual_defaulters
                cum_stabilized += assumed_stabilized

                rows.append({
                    "scenario": sc["scenario"],
                    "contact_rate_assumption": sc["contact_rate"],
                    "cure_rate_assumption": sc["cure_rate"],
                    "strategy": strat_name,
                    "month": month,
                    "calls_planned": cap,
                    "real_defaulters_in_batch": actual_defaulters,
                    "assumed_defaulters_contacted": assumed_contacted,
                    "assumed_defaulters_stabilized": assumed_stabilized,
                    "cum_real_defaulters": round(cum_defaulters, 1),
                    "cum_assumed_stabilized": round(cum_stabilized, 1),
                })

    sim_df = pd.DataFrame(rows)

    print(f"\n=== 3-MONTH WHAT-IF SIMULATOR ({cap} CALLS/MONTH = {cap * 3:,} TOTAL CALLS) ===")
    print("Note: 'real_defaulters_in_batch' comes from unseen test labels; stabilized counts are what-if assumptions.\n")
    summary_m3 = sim_df[sim_df["month"] == 3][
        [
            "scenario",
            "contact_rate_assumption",
            "cure_rate_assumption",
            "strategy",
            "cum_real_defaulters",
            "cum_assumed_stabilized",
        ]
    ]
    print(summary_m3.to_string(index=False))

    sim_df.to_sql("sim_whatif_3month", engine, if_exists="replace", index=False)
    print(f"\nSaved {len(sim_df)} scenario-month rows to PostgreSQL (sim_whatif_3month).")


if __name__ == "__main__":
    main()