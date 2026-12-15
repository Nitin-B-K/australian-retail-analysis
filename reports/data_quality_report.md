# Data quality report

Source: ABS, *Retail Trade, Australia* (cat. 8501.0), Table 11, June 2025 (final release).

## Coverage

- Series: 189 (9 geographies x 21 industry levels)
- Months: 519 (Apr 1982 to Jun 2025)
- Cells: 98,091

## Classification check

- Unmapped industry labels: none

## Missing values

- Missing or suppressed cells: 7,042 of 98,091 (7.18%)

| State | Industry | Missing months |
|---|---|---|
| Northern Territory | Liquor retailing | 519 |
| Northern Territory | Department stores | 519 |
| Northern Territory | Other specialised food retailing | 519 |
| Tasmania | Department stores | 519 |
| Northern Territory | Other retailing n.e.c. | 456 |
| Tasmania | Other retailing n.e.c. | 456 |
| Tasmania | Other retailing | 456 |
| Northern Territory | Other retailing | 456 |
| Tasmania | Liquor retailing | 412 |
| Tasmania | Other specialised food retailing | 412 |

- Negative values: 0

## Reconciliation

ABS rounds each series to $0.1m, so small differences are expected.

- Subgroups vs industry group (fully published groups only): 20,713 checks, max absolute difference $0.2m, 0.0% differ by more than $1m
- States vs Australia total: 519 checks, max absolute difference $60.4m (0.96% of the total)
- From Apr 1988 (when NT data begins) the largest gap is $0.3m; before then the gap is Northern Territory turnover, which ABS did not publish separately.

## Output

- fact_retail_turnover.csv: 58,059 rows, including 1,417 derived 'Not published separately' rows totalling $132.6bn (1.57% of all turnover)
- dim_date.csv: 519 months
- dim_state.csv: 8 states and territories
- dim_industry.csv: 16 rows (15 ABS subgroups in 6 groups, plus 'Not published separately')
