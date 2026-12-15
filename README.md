# Australian Retail Turnover Analysis (1982-2025)

An end-to-end analytics project on 43 years of official Australian retail data. Python cleans and validates the raw ABS workbook, SQL answers the business questions, and an interactive Power BI dashboard presents the results.

**Tools:** Python (pandas) · SQL (SQLite) · Power BI (Power Query, DAX, star schema) · matplotlib · Git

![Rolling turnover](reports/figures/01_annual_turnover.png)

## Business questions
1. How has retail turnover grown over time, and how did COVID-19 change it?
2. Which states and categories are growing fastest?
3. How seasonal is retail, and which categories rely most on December?
4. Where should a retailer focus its growth and planning?

Findings are summarised in **[reports/insights.md](reports/insights.md)**. Headlines:
- Turnover grew from **$75.6bn (FY1989) to $443.7bn (FY2025)**.
- **WA** grew fastest over five years (+41.3%).
- **Pharmacy and cosmetics** was the fastest-growing named category over ten years (+6.5% a year).
- **Department stores** earn 70% more in December than in an average month.
- **Cafes** fell 25% in 2020, then finished 48% above 2019 levels by 2024.

## Data
- **Source:** Australian Bureau of Statistics, *Retail Trade, Australia* (cat. 8501.0), Table 11: *Retail turnover, state by industry subgroup, original* ($ millions, current prices), final release for June 2025. The ABS discontinued the series after this release and replaced it with the Monthly Household Spending Indicator.
- **Licence:** © Commonwealth of Australia, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project is not endorsed by the ABS.
- **Scope:** 189 series (8 states plus the Australian total × 15 subgroups, 6 groups and the all-industry total) × 519 months (Apr 1982 to Jun 2025).

## Pipeline

```
data/raw/8501011.xlsx
   │  src/clean_abs_retail.py   reshape wide→long, parse labels, validate, build star schema
   ▼
data/processed/  fact_retail_turnover.csv + dim_date / dim_state / dim_industry
   │  src/run_sql.py            load into SQLite, run sql/02_analysis.sql
   ▼
reports/sql_results/*.csv  →  src/make_figures.py  →  reports/figures/*.png
   │
   ▼
powerbi/  Power BI dashboard (star schema, DAX measures, theme)
```

### Data model
| Table | Grain | Rows |
|---|---|---|
| `fact_retail_turnover` | month × state × industry subgroup | 58,059 |
| `dim_date` | month (incl. Australian financial year, December and COVID flags) | 519 |
| `dim_state` | state / territory | 8 |
| `dim_industry` | subgroup → group (+ food and published flags) | 16 |

Only the lowest level (state × subgroup) is stored. Group, state and national totals are calculated in SQL and DAX, so they cannot double-count.

## Data quality and cleaning decisions
All checks are in `clean_abs_retail.py`, and the results are written to [reports/data_quality_report.md](reports/data_quality_report.md).

- **Reconciliation:** where every subgroup is published, subgroups sum to their group within $0.2m across 20,713 checks. From Apr 1988, states sum to the Australian total within $0.3m.
- **Confidentiality suppression:** 7.2% of cells are blank because the ABS suppresses small-state figures, mostly in NT and TAS (for example, department stores in both). Dropping them would understate state totals. Instead, a derived **"Not published separately"** row is added: the state total minus the published subgroups. This is 1,417 rows, worth $132.6bn (1.6% of turnover). With it, every state total matches the ABS.
- **NT before Apr 1988:** the ABS does not publish NT totals for this period, so no residual can be calculated. National figures before FY1989 therefore slightly understate the true total (by under 1%), and the year-on-year analyses start at FY1989.
- **Nominal values:** turnover is in current prices, so growth includes inflation.

## How to run

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/clean_abs_retail.py    # → data/processed/*.csv, reports/data_quality_report.md
python src/run_sql.py             # → data/retail.db, reports/sql_results/*.csv
python src/make_figures.py        # → reports/figures/*.png
```

Then build the dashboard by following **[powerbi/dashboard_build_guide.md](powerbi/dashboard_build_guide.md)**.

## Dashboard
Five pages: Overview · Industry mix · Seasonality · COVID-19 impact · Data quality. Built in Power BI Desktop: `powerbi/Australian_Retail_Turnover.pbix`.

### Overview
![Overview](reports/figures/dashboard_overview.png)

### Industry mix
![Industry mix](reports/figures/dashboard_industry_mix.png)

### Seasonality
![Seasonality](reports/figures/dashboard_seasonality.png)

### COVID-19 impact
![COVID-19 impact](reports/figures/dashboard_covid.png)

### Data quality
![Data quality](reports/figures/dashboard_data_quality.png)

## Repository structure
```
├── data/
│   ├── raw/                 ABS source workbook
│   └── processed/           star-schema CSVs
├── powerbi/                 DAX measures, build guide, theme (+ .pbix)
├── reports/
│   ├── figures/             charts
│   ├── sql_results/         query outputs
│   ├── insights.md
│   └── data_quality_report.md
├── sql/                     schema + analysis queries
└── src/                     Python pipeline
```

## Author
**Nitin Bhargav Kolloju** · Master of Analytics, RMIT University
