"""
Static preview charts for the README (the interactive version is the Power BI dashboard).

Run after run_sql.py:  python src/make_figures.py
Output: reports/figures/*.png
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "reports" / "sql_results"
FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
SOURCE = "Source: ABS, Retail Trade, Australia (8501.0), Table 11, final release June 2025. Current prices, original series."

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
    "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "figure.facecolor": "white", "axes.facecolor": "white",
})


def finish(fig, ax, title, subtitle, name):
    ax.set_title(subtitle, loc="left", fontsize=10, color=MUTED, pad=8)
    fig.suptitle(title, x=0.02, ha="left", fontsize=13, fontweight="bold", y=0.98)
    fig.text(0.02, 0.01, SOURCE, fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


def annual():
    d = pd.read_csv(RES / "01_national_turnover_by_fy.csv")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(d["financial_year"], d["turnover_bn"], color=BLUE, linewidth=2)
    last = d.iloc[-1]
    ax.scatter([last["financial_year"]], [last["turnover_bn"]], s=40, color=BLUE, zorder=3,
               edgecolor="white", linewidth=2)
    ax.annotate(f"FY{int(last['financial_year'])}: ${last['turnover_bn']:.0f}bn",
                (last["financial_year"], last["turnover_bn"]), xytext=(-8, 8),
                textcoords="offset points", ha="right", fontsize=9)
    ax.set_ylim(0, d["turnover_bn"].max() * 1.12)
    ax.set_ylabel("Turnover ($bn)")
    ax.grid(axis="x", visible=False)
    finish(fig, ax, "Australian retail turnover has grown almost six-fold since FY1989",
           "National retail turnover per financial year (Jul-Jun), $ billions", "01_annual_turnover.png")


def hbar(df, label_col, value_col, title, subtitle, name, fmt, xlabel):
    df = df.sort_values(value_col)
    fig, ax = plt.subplots(figsize=(9, 0.38 * len(df) + 1.6))
    colors = [ORANGE if v < 0 else BLUE for v in df[value_col]]
    ax.barh(df[label_col], df[value_col], color=colors, height=0.62, edgecolor="white", linewidth=2)
    span = df[value_col].abs().max()
    for y, v in enumerate(df[value_col]):
        ax.text(v + (span * 0.01 if v >= 0 else -span * 0.01), y, fmt(v), va="center",
                ha="left" if v >= 0 else "right", fontsize=9, color=TEXT)
    ax.axvline(0, color=MUTED, linewidth=0.8)
    lo = min(0, df[value_col].min()) * 1.25
    ax.set_xlim(lo, df[value_col].max() * 1.15)
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)
    finish(fig, ax, title, subtitle, name)


def covid():
    d = pd.read_csv(RES / "05_covid_shift.csv")
    keep = {"Cafes, restaurants and catering services": ("Cafes and restaurants", BLUE),
            "Supermarket and grocery stores": ("Supermarkets", ORANGE),
            "Hardware, building and garden supplies retailing": ("Hardware and garden", AQUA),
            "Department stores": ("Department stores", YELLOW)}
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ends = []
    for sub, (label, color) in keep.items():
        s = d[d["industry_subgroup"] == sub]
        ax.plot(s["year"], s["index_2019_100"], color=color, linewidth=2, marker="o", markersize=5,
                markeredgecolor="white", markeredgewidth=1.5)
        ends.append([s["index_2019_100"].iloc[-1], label])
    ends.sort()
    for i in range(1, len(ends)):            # keep end labels at least 5 points apart
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 5)
    for y, label in ends:
        ax.text(2024.12, y, label, va="center", fontsize=9, color=TEXT)
    ax.axhline(100, color=MUTED, linewidth=0.8, linestyle="--")
    ax.set_xlim(2018.8, 2025.6)
    ax.set_xticks(range(2019, 2025))
    ax.set_ylabel("Index (2019 = 100)")
    ax.grid(axis="x", visible=False)
    finish(fig, ax, "Cafes lost a quarter of sales in 2020, then overtook every other category",
           "Calendar-year turnover indexed to 2019 = 100", "04_covid_shift.png")


annual()
g = pd.read_csv(RES / "03_subgroup_growth_10yr.csv")
g["label"] = g["industry_subgroup"].str.replace(" retailing", "").str.replace(
    "Furniture, floor coverings, houseware and textile goods", "Furniture and houseware").str.replace(
    "Footwear and other personal accessory", "Footwear and accessories").str.replace(
    "Cafes, restaurants and catering services", "Cafes and restaurants").str.replace(
    "Pharmaceutical, cosmetic and toiletry goods", "Pharmacy and cosmetics").str.replace(
    "Hardware, building and garden supplies", "Hardware and garden")
hbar(g, "label", "cagr_10yr_pct", "Pharmacy and cosmetics led the named categories; books shrank",
     "Compound annual growth in turnover, FY2015 to FY2025 (%)", "02_subgroup_growth.png",
     lambda v: f"{v:+.1f}%", "Annual growth (%)")
s = pd.read_csv(RES / "04_december_seasonality.csv")
s["label"] = s["industry_group"].str.replace(" retailing", "").str.replace(
    "Clothing, footwear and personal accessory", "Clothing and footwear").str.replace(
    "Cafes, restaurants and takeaway food services", "Cafes and takeaway")
hbar(s, "label", "december_uplift_pct", "Department stores sell 70% more in December than an average month",
     "December turnover vs the average month, FY2021 to FY2025 (%)", "03_december_uplift.png",
     lambda v: f"+{v:.0f}%", "December uplift (%)")
covid()
st = pd.read_csv(RES / "06_state_growth_5yr.csv")
hbar(st, "state_code", "growth_5yr_pct", "Western Australia led retail growth over the last five years",
     "Growth in turnover, FY2020 to FY2025 (%)", "05_state_growth.png",
     lambda v: f"+{v:.1f}%", "Growth (%)")
print("figures written to", FIG)
