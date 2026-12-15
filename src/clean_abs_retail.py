"""
Clean ABS Retail Trade, Australia (cat. 8501.0), Table 11:
Retail turnover, state by industry subgroup, original ($ millions).

Input : data/raw/8501011.xlsx  (final ABS release, reference period June 2025)
Output: data/processed/  - a star schema ready for Power BI
          fact_retail_turnover.csv   one row per month x state x industry subgroup
          dim_date.csv               calendar table (month grain)
          dim_state.csv              states and territories
          dim_industry.csv           15 subgroups mapped to 6 industry groups
        reports/data_quality_report.md

Run:  python src/clean_abs_retail.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "8501011.xlsx"
OUT = ROOT / "data" / "processed"
REPORT = ROOT / "reports" / "data_quality_report.md"

# ABS industry hierarchy (ANZSIC-based retail classification).
# Department stores is both an industry group and its only subgroup.
INDUSTRY_HIERARCHY = {
    "Food retailing": [
        "Supermarket and grocery stores",
        "Liquor retailing",
        "Other specialised food retailing",
    ],
    "Household goods retailing": [
        "Furniture, floor coverings, houseware and textile goods retailing",
        "Electrical and electronic goods retailing",
        "Hardware, building and garden supplies retailing",
    ],
    "Clothing, footwear and personal accessory retailing": [
        "Clothing retailing",
        "Footwear and other personal accessory retailing",
    ],
    "Department stores": ["Department stores"],
    "Other retailing": [
        "Newspaper and book retailing",
        "Other recreational goods retailing",
        "Pharmaceutical, cosmetic and toiletry goods retailing",
        "Other retailing n.e.c.",
    ],
    "Cafes, restaurants and takeaway food services": [
        "Cafes, restaurants and catering services",
        "Takeaway food services",
    ],
}
SUBGROUP_TO_GROUP = {s: g for g, subs in INDUSTRY_HIERARCHY.items() for s in subs}
GROUPS = set(INDUSTRY_HIERARCHY)
NOT_PUBLISHED = "Not published separately"

STATES = {
    "New South Wales": "NSW", "Victoria": "VIC", "Queensland": "QLD",
    "South Australia": "SA", "Western Australia": "WA", "Tasmania": "TAS",
    "Northern Territory": "NT", "Australian Capital Territory": "ACT",
}


def load_raw(path: Path) -> pd.DataFrame:
    """Read the ABS time-series sheet: 10 metadata rows, then one row per month."""
    raw = pd.read_excel(path, sheet_name="Data1", header=None)
    headers = raw.iloc[0, 1:].tolist()
    series_ids = raw.iloc[9, 1:].tolist()
    data = raw.iloc[10:].copy()
    data.columns = ["month"] + series_ids
    data["month"] = pd.to_datetime(data["month"])

    meta = []
    for sid, h in zip(series_ids, headers):
        parts = [p.strip() for p in str(h).split(";") if p.strip()]
        measure, state, industry = parts
        meta.append({"series_id": sid, "measure": measure, "state": state, "industry": industry})
    meta = pd.DataFrame(meta)

    long = data.melt(id_vars="month", var_name="series_id", value_name="turnover_m")
    long["turnover_m"] = pd.to_numeric(long["turnover_m"], errors="coerce")
    return long.merge(meta, on="series_id", how="left")


def validate(long: pd.DataFrame) -> list[str]:
    """Data-quality checks. Returns markdown lines for the report."""
    lines = ["# Data quality report", "",
             "Source: ABS, *Retail Trade, Australia* (cat. 8501.0), Table 11, June 2025 (final release).", ""]

    n_series = long["series_id"].nunique()
    months = long["month"].nunique()
    lines += ["## Coverage", "",
              f"- Series: {n_series} (9 geographies x 21 industry levels)",
              f"- Months: {months} ({long['month'].min():%b %Y} to {long['month'].max():%b %Y})",
              f"- Cells: {len(long):,}", ""]

    unknown = set(long["industry"]) - set(SUBGROUP_TO_GROUP) - GROUPS - {"Total (Industry)"}
    lines += ["## Classification check", "",
              f"- Unmapped industry labels: {sorted(unknown) if unknown else 'none'}", ""]
    assert not unknown, unknown

    miss = long[long["turnover_m"].isna()]
    lines += ["## Missing values", "",
              f"- Missing or suppressed cells: {len(miss):,} of {len(long):,} "
              f"({len(miss)/len(long):.2%})"]
    if len(miss):
        top = (miss.groupby(["state", "industry"]).size().sort_values(ascending=False).head(10))
        lines += ["", "| State | Industry | Missing months |", "|---|---|---|"]
        lines += [f"| {s} | {i} | {n} |" for (s, i), n in top.items()]
    lines.append("")

    neg = long[long["turnover_m"] < 0]
    lines += [f"- Negative values: {len(neg)}", ""]

    # Reconciliation: subgroups should add up to their group, and states to Australia.
    sub = long[long["industry"].isin(SUBGROUP_TO_GROUP) & ~long["industry"].isin(GROUPS)].copy()
    sub["group"] = sub["industry"].map(SUBGROUP_TO_GROUP)
    g = sub.groupby(["month", "state", "group"])["turnover_m"]
    sub_sum = g.sum(min_count=1)[g.count() == g.size()]  # only where every subgroup is published
    grp = (long[long["industry"].isin(GROUPS)]
           .set_index(["month", "state", "industry"])["turnover_m"])
    grp.index.names = ["month", "state", "group"]
    diff = (sub_sum - grp).dropna()
    multi = [g for g, s in INDUSTRY_HIERARCHY.items() if len(s) > 1]
    diff = diff[diff.index.get_level_values("group").isin(multi)]

    st = long[(long["state"].isin(STATES)) & (long["industry"] == "Total (Industry)")]
    st_sum = st.groupby("month")["turnover_m"].sum(min_count=1)
    aus = long[(long["state"] == "Total (State)") & (long["industry"] == "Total (Industry)")].set_index("month")["turnover_m"]
    sdiff = (st_sum - aus).dropna()

    lines += ["## Reconciliation", "",
              "ABS rounds each series to $0.1m, so small differences are expected.", "",
              f"- Subgroups vs industry group (fully published groups only): {len(diff):,} checks, "
              f"max absolute difference ${diff.abs().max():.1f}m, "
              f"{(diff.abs() > 1).mean():.1%} differ by more than $1m",
              f"- States vs Australia total: {len(sdiff):,} checks, "
              f"max absolute difference ${sdiff.abs().max():.1f}m "
              f"({(sdiff.abs()/aus.reindex(sdiff.index)).max():.2%} of the total)",
              f"- From Apr 1988 (when NT data begins) the largest gap is "
              f"${sdiff[sdiff.index >= '1988-04-01'].abs().max():.1f}m; before then the gap is "
              "Northern Territory turnover, which ABS did not publish separately.", ""]
    return lines


def build_star(long: pd.DataFrame):
    """Keep the lowest grain (8 states x 15 subgroups); totals are calculated in Power BI."""
    fact = long[long["state"].isin(STATES) &
                long["industry"].isin(SUBGROUP_TO_GROUP)].copy()
    # Department stores appears once as group and subgroup: same series, keep once.
    fact = fact.drop_duplicates(["month", "state", "industry"])

    dim_state = (pd.DataFrame({"state_name": list(STATES), "state_code": list(STATES.values())})
                 .reset_index(names="state_key"))
    dim_state["state_key"] += 1
    ind = [(s, g) for g, subs in INDUSTRY_HIERARCHY.items() for s in subs] + [(NOT_PUBLISHED, NOT_PUBLISHED)]
    dim_industry = pd.DataFrame(ind, columns=["industry_subgroup", "industry_group"]).reset_index(names="industry_key")
    dim_industry["industry_key"] += 1
    dim_industry["is_published"] = dim_industry["industry_subgroup"] != NOT_PUBLISHED
    dim_industry["is_food_related"] = dim_industry["industry_group"].isin(
        ["Food retailing", "Cafes, restaurants and takeaway food services"])

    months = pd.date_range(long["month"].min(), long["month"].max(), freq="MS")
    dim_date = pd.DataFrame({"month_start": months})
    dim_date["date_key"] = dim_date["month_start"].dt.strftime("%Y%m").astype(int)
    dim_date["year"] = dim_date["month_start"].dt.year
    dim_date["month_number"] = dim_date["month_start"].dt.month
    dim_date["month_name"] = dim_date["month_start"].dt.strftime("%b")
    dim_date["quarter"] = "Q" + dim_date["month_start"].dt.quarter.astype(str)
    # Australian financial year ends 30 June: Jul 2024 - Jun 2025 is FY2025.
    dim_date["financial_year"] = dim_date["year"] + (dim_date["month_number"] >= 7)
    dim_date["financial_year_label"] = "FY" + dim_date["financial_year"].astype(str)
    dim_date["is_december"] = dim_date["month_number"] == 12
    dim_date["is_covid_period"] = dim_date["month_start"].between("2020-03-01", "2021-12-01")

    # ABS suppresses some small-state subgroups for confidentiality. Add one
    # "Not published separately" row per state-month so state and national
    # totals in Power BI still match the published ABS totals.
    tot = (long[long["state"].isin(STATES) & (long["industry"] == "Total (Industry)")]
           .set_index(["month", "state"])["turnover_m"])
    pub = fact.groupby(["month", "state"])["turnover_m"].sum()
    has_gap = fact.groupby(["month", "state"])["turnover_m"].apply(lambda x: x.isna().any())
    resid = (tot - pub)[has_gap.reindex(tot.index, fill_value=False)].round(1).reset_index()
    resid.columns = ["month", "state", "turnover_m"]
    resid["industry"] = NOT_PUBLISHED
    resid["series_id"] = "derived"
    # Where even the state total is unpublished (NT, Apr 1982 - Mar 1988) nothing can be derived.
    fact = pd.concat([fact.dropna(subset=["turnover_m"]), resid.dropna(subset=["turnover_m"])],
                     ignore_index=True)

    fact = (fact.merge(dim_state, left_on="state", right_on="state_name")
                .merge(dim_industry, left_on="industry", right_on="industry_subgroup"))
    fact["date_key"] = fact["month"].dt.strftime("%Y%m").astype(int)
    fact = fact[["date_key", "state_key", "industry_key", "series_id", "turnover_m"]]
    fact = fact.sort_values(["date_key", "state_key", "industry_key"]).reset_index(drop=True)
    return fact, dim_date, dim_state, dim_industry


def main():
    long = load_raw(RAW)
    report = validate(long)
    fact, dim_date, dim_state, dim_industry = build_star(long)

    OUT.mkdir(parents=True, exist_ok=True)
    fact.to_csv(OUT / "fact_retail_turnover.csv", index=False)
    dim_date.to_csv(OUT / "dim_date.csv", index=False, date_format="%Y-%m-%d")
    dim_state.to_csv(OUT / "dim_state.csv", index=False)
    dim_industry.to_csv(OUT / "dim_industry.csv", index=False)

    report += ["## Output", "",
               f"- fact_retail_turnover.csv: {len(fact):,} rows, including "
               f"{(fact['series_id'] == 'derived').sum():,} derived 'Not published separately' rows "
               f"totalling ${fact.loc[fact['series_id'] == 'derived', 'turnover_m'].sum()/1000:,.1f}bn "
               f"({fact.loc[fact['series_id'] == 'derived', 'turnover_m'].sum() / fact['turnover_m'].sum():.2%} of all turnover)",
               f"- dim_date.csv: {len(dim_date)} months",
               f"- dim_state.csv: {len(dim_state)} states and territories",
               f"- dim_industry.csv: {len(dim_industry)} rows (15 ABS subgroups in 6 groups, plus 'Not published separately')", ""]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
