import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

# URL.create safely handles special characters (like @ or #) in passwords
db_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME"),
)
engine = create_engine(db_url)

csv_path = "data/raw/cs-training.csv"
print(f"Reading {csv_path}...")
df = pd.read_csv(csv_path, na_values=["NA"])

df.columns = [
    "borrower_id",
    "serious_dlq_2yrs",
    "revolving_utilization",
    "age",
    "times_30_59_days_late",
    "debt_ratio",
    "monthly_income",
    "open_credit_lines",
    "times_90_days_late",
    "real_estate_loans",
    "times_60_89_days_late",
    "dependents",
]

print(f"CSV rows: {len(df):,}")

# Clear existing rows so the script can be re-run safely while keeping your PRIMARY KEY
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE raw_credit_data;"))

print("Loading into PostgreSQL (this takes ~15–30 seconds)...")
df.to_sql("raw_credit_data", engine, if_exists="append", index=False, chunksize=5000)

with engine.connect() as conn:
    db_count = conn.execute(text("SELECT COUNT(*) FROM raw_credit_data;")).scalar()

print(f"PostgreSQL rows: {db_count:,}")
assert len(df) == db_count, "Row count mismatch!"
print("Phase 1 check passed: row count matches the file.")