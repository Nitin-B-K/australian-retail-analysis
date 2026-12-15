# Power BI dashboard build guide

Roughly 2 to 3 hours in Power BI Desktop (free, Windows). Run `python src/clean_abs_retail.py` first so the four CSVs exist in `data/processed/`.

## 1. Load the data

1. **Home > Get data > Text/CSV**, then load each of the four files in `data/processed/`.
2. In **Power Query (Transform data)** check the column types:
   - `dim_date[month_start]` is **Date**; `date_key`, `year`, `month_number`, `financial_year` are **Whole number**.
   - `fact_retail_turnover[turnover_m]` is **Decimal number**; the three `_key` columns are **Whole number**.
   - `is_*` flag columns are **Whole number** (0/1).
3. **Close & Apply**.

## 2. Model (star schema)

In **Model view**, create three relationships, all *many-to-one, single direction* from the fact table:

| From (many) | To (one) |
|---|---|
| `fact_retail_turnover[date_key]` | `dim_date[date_key]` |
| `fact_retail_turnover[state_key]` | `dim_state[state_key]` |
| `fact_retail_turnover[industry_key]` | `dim_industry[industry_key]` |

Then:
- Do **not** mark `dim_date` as a date table: it is monthly and Power BI rejects it ("can't have gaps in dates"). The measures handle this themselves.
- `dim_date[month_name]`: **Sort by column** > `month_number`.
- `dim_date[financial_year_label]`: **Sort by column** > `financial_year`.
- Hide every `_key` column and `series_id` in report view (right-click > Hide in report view).
- Create an industry hierarchy in `dim_industry`: `industry_group` > `industry_subgroup`.

## 3. Measures

Create an empty `_Measures` table (**Home > Enter data**, name it `_Measures`, Load) and add each measure from `dax_measures.dax`. Format:
- `$m` measures: Whole number, thousands separator.
- `$bn` measure: 1 decimal place, prefix `$`, suffix `bn`.
- `%` measures: Percentage, 1 decimal place.

## 4. Theme

**View > Themes > Browse for themes** > `powerbi/theme.json`. It sets the colour palette, fonts and background to match the README charts.

## 5. Pages

### Page 1 - Overview
- **Slicers (top row):** `dim_date[financial_year_label]` (dropdown), `dim_state[state_code]` (tile buttons), `dim_industry[industry_group]` (dropdown).
- **KPI cards:** `Turnover ($bn)`, `YoY Growth %`, `Share of National %`, `Food Share %`.
- **Line chart:** X = `dim_date[month_start]`, Y = `Turnover Rolling 12M ($m)`. Title: "Rolling 12-month turnover".
- **Clustered bar:** Y = `dim_state[state_code]`, X = `Turnover ($bn)`, sorted descending.
- **Text box / card:** `Latest Month Label`, with a footnote: "Source: ABS Retail Trade, Australia (8501.0), Table 11. Series ceased June 2025."

### Page 2 - Industry mix
- **Bar chart:** Y = `industry_subgroup`, X = `Turnover ($bn)`; tooltip `YoY Growth %`.
- **Matrix:** rows = industry hierarchy, columns = `financial_year_label` (filter to the last 5 FYs), values = `Turnover ($bn)`; conditional formatting > Background colour on `YoY Growth %`.
- **100% stacked column:** X = `financial_year_label`, Y = `Turnover ($m)`, Legend = `industry_group`.

### Page 3 - Seasonality
- **Line chart:** X = `month_name`, Y = `Avg Monthly Turnover ($m)`, Legend = `industry_group` (filter to FY2021-FY2025).
- **Bar chart:** Y = `industry_group`, X = `December Uplift %`.
- **Heatmap matrix:** rows = `year`, columns = `month_name`, values = `Turnover ($m)`, background colour scale (single hue, light to dark).

### Page 4 - COVID-19 impact
- Page filter: `dim_date[year]` between 2019 and 2024.
- **Line chart:** X = `year`, Y = `Index vs 2019`, Legend = `industry_subgroup`; filter to 4-6 subgroups (cafes, supermarkets, hardware, department stores, clothing, electrical). Add a constant line at 100 (Analytics pane).
- **Card + text:** brief narrative (copy from `reports/insights.md`).

### Page 5 - Data quality (optional; recruiters like it)
- **Card:** `Derived (Not Published) Share %`.
- **Table:** `state_code`, `industry_subgroup`, `Turnover ($m)` filtered to `is_published = 0`.
- Text box explaining the suppression handling (see README).

## 6. Finishing touches
- Add a **tooltip page** (Page information > Allow use as tooltip) showing `Turnover ($bn)` and `YoY Growth %` for the hovered state.
- Sync slicers across pages: **View > Sync slicers**.
- Turn on **Edit interactions** so the state bar filters the line chart.
- Save as `powerbi/Australian_Retail_Turnover.pbix`.
- Take one screenshot per page (Windows: Win+Shift+S), save to `reports/figures/dashboard_*.png` and reference them in the README.
- Optional: **Publish** to Power BI Service and use **File > Embed report > Publish to web** to get a public link for your CV (only if the account allows; school accounts often block it).
