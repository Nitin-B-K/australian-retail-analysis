"""
Load the cleaned CSVs into a local SQLite database and run the analysis queries.

Run:  python src/run_sql.py
Output: data/retail.db and reports/sql_results/*.csv
"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
DB = ROOT / "data" / "retail.db"
RESULTS = ROOT / "reports" / "sql_results"


def main():
    con = sqlite3.connect(DB)
    con.create_function("POWER", 2, lambda x, y: None if x is None else float(x) ** y)
    con.executescript((ROOT / "sql" / "01_schema.sql").read_text(encoding="utf-8"))
    for table in ["dim_date", "dim_state", "dim_industry", "fact_retail_turnover"]:
        df = pd.read_csv(PROCESSED / f"{table}.csv")
        df.to_sql(table, con, if_exists="append", index=False)

    RESULTS.mkdir(parents=True, exist_ok=True)
    blocks = (ROOT / "sql" / "02_analysis.sql").read_text(encoding="utf-8").split("-- name: ")[1:]
    for block in blocks:
        name, query = block.split("\n", 1)
        result = pd.read_sql_query(query, con)
        result.to_csv(RESULTS / f"{name.strip()}.csv", index=False)
        print(f"\n== {name.strip()} ==")
        print(result.to_string(index=False))
    con.close()


if __name__ == "__main__":
    main()
