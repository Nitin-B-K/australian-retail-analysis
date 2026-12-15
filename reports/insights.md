# Key insights

All figures are current-price turnover from the ABS original (not seasonally adjusted) series. The final release covers data to June 2025. Financial years run July to June (FY2025 = Jul 2024 to Jun 2025). The queries are in `sql/02_analysis.sql` and the results in `reports/sql_results/`.

## 1. Retail grew almost six-fold in 36 years, with a sharp jump after COVID
National turnover rose from **$75.6bn in FY1989 to $443.7bn in FY2025**, about 5% a year on average. Growth ran at 2.5-3.3% a year from FY2017 to FY2020, then jumped to **8.9% in FY2021** and **9.0% in FY2023** (stimulus, reopening and inflation). It then slowed to **1.8% in FY2024**, as higher interest rates squeezed household budgets. These are nominal figures, so part of the 2022-23 surge is price inflation rather than volume.

![Annual turnover](figures/01_annual_turnover.png)

## 2. The east coast dominates, but WA grew fastest
NSW (30.9%), VIC (25.9%) and QLD (20.6%) made up **77% of FY2025 turnover**. Over the five years from FY2020 to FY2025, **WA grew 41.3%**, well ahead of NSW (29.8%), likely reflecting WA's population growth and mining-driven income.

![State growth](figures/05_state_growth.png)

## 3. Health, beauty and dining out are the growth categories
Over ten years (FY2015 to FY2025), the catch-all "Other retailing n.e.c." grew fastest (7.3% a year), but it is a mixed bag of smaller store types. Among the named categories:
- Pharmaceutical, cosmetic and toiletry goods grew **6.5% a year**, from $15.4bn to $28.8bn.
- Cafes and restaurants grew **5.6% a year**, from $24.0bn to $41.2bn.
- Newspaper and book retailing was the only category to shrink, falling **5.5% a year**.
- Department stores grew slowest of the rest, at **2.4% a year**, losing share to specialists and online.

Supermarkets remain the largest single category at **$145.4bn**, about a third of all retail.

![Subgroup growth](figures/02_subgroup_growth.png)

## 4. December matters most for department stores and clothing
In FY2021-FY2025, department stores averaged **70% more turnover in December** than in an average month, and clothing and footwear **55% more**. Food (+16%) and cafes (+11%) are much steadier. For staffing, stock and cash-flow planning, discretionary retailers carry far more seasonal risk.

![December uplift](figures/03_december_uplift.png)

## 5. COVID-19 reshuffled spending, then reversed
Indexed to 2019 = 100:
- Cafes and restaurants fell to **74.9 in 2020**, then recovered to **148.0 by 2024**, the strongest of the categories tracked.
- Hardware and garden (116.3) and electrical goods (117.3) boomed in 2020 as people stayed home. Electrical goods then plateaued (120.6 in 2024).
- Supermarkets rose 10% in 2020 and kept climbing steadily, to 126.4.

![COVID shift](figures/04_covid_shift.png)

## Business takeaways
1. **Category strategy:** health and beauty and food service are the structural growth areas. Department-store and electrical formats need differentiation.
2. **Seasonal planning:** discretionary retailers should plan inventory and casual staffing around a December peak that can run 50-70% above normal.
3. **Regional focus:** WA's outperformance suggests looking beyond the east coast when planning store openings.
4. **Caveat:** the figures are nominal. Deflating with the CPI (or using the ABS chain-volume series) would separate real growth from inflation, which is a natural next step.
