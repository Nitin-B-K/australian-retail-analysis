-- Analysis queries. Each block starts with "-- name:" so src/run_sql.py can export it to CSV.
-- Financial years: FY2025 = Jul 2024 to Jun 2025 (the last full year in the final ABS release).

-- name: 01_national_turnover_by_fy
-- National turnover per financial year with year-on-year growth (window function).
WITH fy AS (
    SELECT d.financial_year, SUM(f.turnover_m) AS turnover_m
    FROM fact_retail_turnover f
    JOIN dim_date d ON d.date_key = f.date_key
    WHERE d.financial_year BETWEEN 1989 AND 2025          -- full years with all states
    GROUP BY d.financial_year
)
SELECT financial_year,
       ROUND(turnover_m / 1000.0, 1)                                         AS turnover_bn,
       ROUND(100.0 * (turnover_m / LAG(turnover_m) OVER (ORDER BY financial_year) - 1), 1) AS yoy_growth_pct
FROM fy
ORDER BY financial_year;

-- name: 02_state_share_fy2025
-- Each state's share of national turnover in FY2025.
SELECT s.state_code,
       ROUND(SUM(f.turnover_m) / 1000.0, 1) AS turnover_bn,
       ROUND(100.0 * SUM(f.turnover_m) / SUM(SUM(f.turnover_m)) OVER (), 1) AS share_pct
FROM fact_retail_turnover f
JOIN dim_date  d ON d.date_key  = f.date_key
JOIN dim_state s ON s.state_key = f.state_key
WHERE d.financial_year = 2025
GROUP BY s.state_code
ORDER BY turnover_bn DESC;

-- name: 03_subgroup_growth_10yr
-- Ten-year compound annual growth by industry subgroup, FY2015 to FY2025.
WITH fy AS (
    SELECT i.industry_group, i.industry_subgroup, d.financial_year, SUM(f.turnover_m) AS turnover_m
    FROM fact_retail_turnover f
    JOIN dim_date d     ON d.date_key = f.date_key
    JOIN dim_industry i ON i.industry_key = f.industry_key
    WHERE d.financial_year IN (2015, 2025) AND i.is_published = 1
    GROUP BY i.industry_group, i.industry_subgroup, d.financial_year
)
SELECT a.industry_group, a.industry_subgroup,
       ROUND(a.turnover_m / 1000.0, 1) AS fy2015_bn,
       ROUND(b.turnover_m / 1000.0, 1) AS fy2025_bn,
       ROUND(100.0 * (POWER(b.turnover_m / a.turnover_m, 0.1) - 1), 1) AS cagr_10yr_pct
FROM fy a
JOIN fy b ON b.industry_subgroup = a.industry_subgroup AND b.financial_year = 2025
WHERE a.financial_year = 2015
ORDER BY cagr_10yr_pct DESC;

-- name: 04_december_seasonality
-- How much bigger December is than an average month, by industry group (FY2021-FY2025, national).
WITH m AS (
    SELECT i.industry_group, d.financial_year, d.month_number, SUM(f.turnover_m) AS turnover_m
    FROM fact_retail_turnover f
    JOIN dim_date d     ON d.date_key = f.date_key
    JOIN dim_industry i ON i.industry_key = f.industry_key
    WHERE d.financial_year BETWEEN 2021 AND 2025 AND i.is_published = 1
    GROUP BY i.industry_group, d.financial_year, d.month_number
)
SELECT industry_group,
       ROUND(100.0 * (AVG(CASE WHEN month_number = 12 THEN turnover_m END) / AVG(turnover_m) - 1), 1)
           AS december_uplift_pct
FROM m
GROUP BY industry_group
ORDER BY december_uplift_pct DESC;

-- name: 05_covid_shift
-- Calendar-year turnover for selected subgroups around COVID-19 (index 2019 = 100).
WITH y AS (
    SELECT i.industry_subgroup, d.year, SUM(f.turnover_m) AS turnover_m
    FROM fact_retail_turnover f
    JOIN dim_date d     ON d.date_key = f.date_key
    JOIN dim_industry i ON i.industry_key = f.industry_key
    WHERE d.year BETWEEN 2019 AND 2024
      AND i.industry_subgroup IN ('Supermarket and grocery stores', 'Cafes, restaurants and catering services',
                                  'Department stores', 'Clothing retailing',
                                  'Electrical and electronic goods retailing',
                                  'Hardware, building and garden supplies retailing')
    GROUP BY i.industry_subgroup, d.year
)
SELECT industry_subgroup, year,
       ROUND(100.0 * turnover_m / MAX(CASE WHEN year = 2019 THEN turnover_m END)
             OVER (PARTITION BY industry_subgroup), 1) AS index_2019_100
FROM y
ORDER BY industry_subgroup, year;

-- name: 06_state_growth_5yr
-- Five-year growth by state, FY2020 to FY2025.
WITH fy AS (
    SELECT s.state_code, d.financial_year, SUM(f.turnover_m) AS turnover_m
    FROM fact_retail_turnover f
    JOIN dim_date  d ON d.date_key  = f.date_key
    JOIN dim_state s ON s.state_key = f.state_key
    WHERE d.financial_year IN (2020, 2025)
    GROUP BY s.state_code, d.financial_year
)
SELECT a.state_code,
       ROUND(100.0 * (b.turnover_m / a.turnover_m - 1), 1) AS growth_5yr_pct
FROM fy a
JOIN fy b ON b.state_code = a.state_code AND b.financial_year = 2025
WHERE a.financial_year = 2020
ORDER BY growth_5yr_pct DESC;
