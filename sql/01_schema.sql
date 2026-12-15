-- Star schema for ABS retail turnover (SQLite syntax; runs on SQL Server with minor type changes).
DROP TABLE IF EXISTS fact_retail_turnover;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_state;
DROP TABLE IF EXISTS dim_industry;

CREATE TABLE dim_date (
    date_key             INTEGER PRIMARY KEY,   -- YYYYMM
    month_start          DATE NOT NULL,
    year                 INTEGER NOT NULL,
    month_number         INTEGER NOT NULL,
    month_name           TEXT NOT NULL,
    quarter              TEXT NOT NULL,
    financial_year       INTEGER NOT NULL,      -- Australian FY ending 30 June
    financial_year_label TEXT NOT NULL,
    is_december          INTEGER NOT NULL,
    is_covid_period      INTEGER NOT NULL
);

CREATE TABLE dim_state (
    state_key  INTEGER PRIMARY KEY,
    state_name TEXT NOT NULL,
    state_code TEXT NOT NULL
);

CREATE TABLE dim_industry (
    industry_key      INTEGER PRIMARY KEY,
    industry_subgroup TEXT NOT NULL,
    industry_group    TEXT NOT NULL,
    is_published      INTEGER NOT NULL,
    is_food_related   INTEGER NOT NULL
);

CREATE TABLE fact_retail_turnover (
    date_key     INTEGER NOT NULL REFERENCES dim_date(date_key),
    state_key    INTEGER NOT NULL REFERENCES dim_state(state_key),
    industry_key INTEGER NOT NULL REFERENCES dim_industry(industry_key),
    series_id    TEXT NOT NULL,                 -- ABS series ID, or 'derived'
    turnover_m   REAL NOT NULL,                 -- $ millions, current prices, original
    PRIMARY KEY (date_key, state_key, industry_key)
);
