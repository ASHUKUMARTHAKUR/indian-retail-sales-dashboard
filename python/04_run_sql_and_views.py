from pathlib import Path
import oracledb
import pandas as pd

DSN = "localhost:1521/XEPDB1"
DW_USER = "RETAIL_DW"
DW_PASS = "RetailDW_2026"

QUERIES_PATH = Path("sql/02_analytical_queries.sql")
VIEWS_PATH = Path("sql/03_create_views.sql")


def parse_sql_statements(sql_path: Path) -> list[str]:
    raw = sql_path.read_text(encoding="utf-8")
    lines = [line for line in raw.splitlines() if not line.strip().startswith("--")]
    return [stmt.strip() for stmt in "\n".join(lines).split(";") if stmt.strip()]


def main() -> None:
    with oracledb.connect(user=DW_USER, password=DW_PASS, dsn=DSN) as conn:
        with conn.cursor() as cur:
            # 1. Create Power BI reporting views
            for stmt in parse_sql_statements(VIEWS_PATH):
                cur.execute(stmt)
            conn.commit()
            print("[OK] All 5 reporting views created in RETAIL_DW.\n")

            # 2. Verify row counts in each view
            views = [
                "VW_SALES_MASTER",
                "VW_MONTHLY_KPI_SUMMARY",
                "VW_PRODUCT_CATEGORY_PERF",
                "VW_REGIONAL_CITY_PERF",
                "VW_CUSTOMER_SEGMENT_PERF",
            ]
            print("--- REPORTING VIEWS ROW COUNT ---")
            for v in views:
                cur.execute(f"SELECT COUNT(*) FROM {v}")
                print(f"{v:<26}: {cur.fetchone()[0]:,} rows")

            # 3. Execute Analytical Queries & print sample outputs
            print("\n--- ANALYTICAL QUERIES VERIFICATION ---")
            queries = parse_sql_statements(QUERIES_PATH)
            for idx, q in enumerate(queries, start=1):
                cur.execute(q)
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                df_res = pd.DataFrame(rows, columns=cols)
                print(f"\n[Query {idx}] Returned {len(df_res)} rows:")
                print(df_res.head(5).to_string(index=False))


if __name__ == "__main__":
    main()