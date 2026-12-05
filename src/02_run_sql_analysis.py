"""
02_run_sql_analysis.py
----------------------
Executes all named SQL queries in sql/analysis_queries.sql against
data/processed/courses.duckdb and exports structured CSV tables to outputs/tables/.
"""

from __future__ import annotations

import re
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "courses.duckdb"
SQL_PATH = ROOT / "sql" / "analysis_queries.sql"
TABLES_DIR = ROOT / "outputs" / "tables"


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split sql_text into (query_name, sql_statement) pairs using '-- name: <name>' tags."""
    pattern = re.compile(r"--\s*name:\s*([A-Za-z0-9_]+)\s*\n(.*?)(?=(?:--\s*Q\d+:|\Z))", re.DOTALL)
    queries = []
    for match in pattern.finditer(sql_text):
        name = match.group(1).strip()
        stmt = match.group(2).strip().rstrip(";")
        if stmt:
            queries.append((name, stmt))
    return queries


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    sql_text = SQL_PATH.read_text(encoding="utf-8")
    queries = parse_named_queries(sql_text)

    con = duckdb.connect(str(DB_PATH), read_only=True)
    for name, stmt in queries:
        df_res = con.execute(stmt).fetchdf()
        out_csv = TABLES_DIR / f"{name}.csv"
        df_res.to_csv(out_csv, index=False)
        print(f"\n--- {name} ({len(df_res)} rows) ---")
        print(df_res.to_string(index=False))

    con.close()
    print(f"\nExported {len(queries)} SQL summary tables to {TABLES_DIR}")


if __name__ == "__main__":
    main()
