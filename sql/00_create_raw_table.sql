DROP TABLE IF EXISTS raw_credit_data;

CREATE TABLE raw_credit_data (
    borrower_id INT PRIMARY KEY,
    serious_dlq_2yrs SMALLINT,
    revolving_utilization NUMERIC,
    age INT,
    times_30_59_days_late INT,
    debt_ratio NUMERIC,
    monthly_income NUMERIC,
    open_credit_lines INT,
    times_90_days_late INT,
    real_estate_loans INT,
    times_60_89_days_late INT,
    dependents INT
);