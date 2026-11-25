import getpass
from pathlib import Path
import oracledb
import pandas as pd

DSN = "localhost:1521/XEPDB1"
DW_USER = "RETAIL_DW"
DW_PASS = "RetailDW_2026"
CSV_PATH = Path("data/cleaned/retail_sales_cleaned.csv")
DDL_PATH = Path("sql/01_create_tables.sql")


def setup_dw_schema(sys_password: str) -> None:
    """Create or unlock dedicated RETAIL_DW schema user in XEPDB1."""
    with oracledb.connect(user="system", password=sys_password, dsn=DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM all_users WHERE username = :u", u=DW_USER)
            exists = cur.fetchone()[0] > 0
            if not exists:
                cur.execute(
                    f'CREATE USER {DW_USER} IDENTIFIED BY "{DW_PASS}" '
                    "DEFAULT TABLESPACE users TEMPORARY TABLESPACE temp "
                    "QUOTA UNLIMITED ON users"
                )
            else:
                cur.execute(f'ALTER USER {DW_USER} IDENTIFIED BY "{DW_PASS}" ACCOUNT UNLOCK')
                cur.execute(f"ALTER USER {DW_USER} QUOTA UNLIMITED ON users")
            cur.execute(f"GRANT CONNECT, RESOURCE, CREATE VIEW TO {DW_USER}")
        conn.commit()
    print(f"[OK] Schema user '{DW_USER}' is ready.")


def reset_and_create_tables(conn: oracledb.Connection) -> None:
    """Drop old Star Schema tables if present and execute DDL script."""
    tables = ["FACT_SALES", "DIM_DATE", "DIM_CUSTOMER", "DIM_PRODUCT", "DIM_LOCATION"]
    with conn.cursor() as cur:
        for tbl in tables:
            try:
                cur.execute(f"DROP TABLE {tbl} CASCADE CONSTRAINTS PURGE")
            except oracledb.DatabaseError as exc:
                if exc.args[0].code != 942:  # Ignore ORA-00942 (table does not exist)
                    raise

        raw_sql = DDL_PATH.read_text(encoding="utf-8")
        cleaned_lines = [line for line in raw_sql.splitlines() if not line.strip().startswith("--")]
        statements = [stmt.strip() for stmt in "\n".join(cleaned_lines).split(";") if stmt.strip()]
        for stmt in statements:
            cur.execute(stmt)
    conn.commit()
    print("[OK] Star Schema tables and indexes created from sql/01_create_tables.sql.")


def derive_age_group(age) -> str:
    if pd.isna(age):
        return "Unknown"
    age_val = int(age)
    if age_val <= 25:
        return "18-25"
    if age_val <= 35:
        return "26-35"
    if age_val <= 45:
        return "36-45"
    if age_val <= 60:
        return "46-60"
    return "60+"


def load_warehouse() -> None:
    sys_pw = getpass.getpass("Oracle SYSTEM Password: ")
    setup_dw_schema(sys_pw)

    df = pd.read_csv(CSV_PATH)
    df["order_date_dt"] = pd.to_datetime(df["order_date"])

    with oracledb.connect(user=DW_USER, password=DW_PASS, dsn=DSN) as conn:
        reset_and_create_tables(conn)

        with conn.cursor() as cur:
            # 1. Load DIM_DATE
            unique_dates = pd.Series(df["order_date_dt"].unique()).sort_values()
            date_rows = []
            for dt in unique_dates:
                ts = pd.Timestamp(dt)
                q_num = (ts.month - 1) // 3 + 1
                date_rows.append((
                    int(ts.strftime("%Y%m%d")),
                    ts.date(),
                    int(ts.day),
                    ts.strftime("%A"),
                    int(ts.month),
                    ts.strftime("%B"),
                    int(q_num),
                    f"Q{q_num}",
                    int(ts.year),
                    "Yes" if ts.dayofweek >= 5 else "No",
                ))
            cur.executemany(
                """
                INSERT INTO dim_date (
                    date_key, full_date, day_num, day_name, month_num,
                    month_name, quarter_num, quarter_label, year_num, is_weekend
                ) VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10)
                """,
                date_rows,
            )

            # 2. Load DIM_CUSTOMER (prefer non-null age if duplicate customer_id exists)
            cust_df = (
                df[["customer_id", "customer_name", "age", "gender"]]
                .sort_values(by=["customer_id", "age"], na_position="last")
                .drop_duplicates(subset=["customer_id"])
            )
            cust_rows = [
                (
                    str(r.customer_id),
                    str(r.customer_name),
                    None if pd.isna(r.age) else int(round(r.age)),
                    derive_age_group(r.age),
                    str(r.gender),
                )
                for r in cust_df.itertuples(index=False)
            ]
            cur.executemany(
                """
                INSERT INTO dim_customer (customer_id, customer_name, age, age_group, gender)
                VALUES (:1, :2, :3, :4, :5)
                """,
                cust_rows,
            )

            # 3. Load DIM_PRODUCT & fetch generated surrogate keys
            prod_df = df[["product_category", "product_name"]].drop_duplicates()
            prod_rows = [(str(r.product_category), str(r.product_name)) for r in prod_df.itertuples(index=False)]
            cur.executemany(
                "INSERT INTO dim_product (product_category, product_name) VALUES (:1, :2)",
                prod_rows,
            )
            cur.execute("SELECT product_key, product_category, product_name FROM dim_product")
            product_map = {(cat, name): key for key, cat, name in cur.fetchall()}

            # 4. Load DIM_LOCATION & fetch generated surrogate keys
            loc_df = df[["region", "city"]].drop_duplicates()
            loc_rows = [(str(r.region), str(r.city)) for r in loc_df.itertuples(index=False)]
            cur.executemany(
                "INSERT INTO dim_location (region, city) VALUES (:1, :2)",
                loc_rows,
            )
            cur.execute("SELECT location_key, region, city FROM dim_location")
            location_map = {(reg, cty): key for key, reg, cty in cur.fetchall()}

            # 5. Load FACT_SALES
            fact_rows = []
            for r in df.itertuples(index=False):
                d_key = int(pd.Timestamp(r.order_date_dt).strftime("%Y%m%d"))
                p_key = product_map[(str(r.product_category), str(r.product_name))]
                l_key = location_map[(str(r.region), str(r.city))]
                fact_rows.append((
                    str(r.order_id),
                    d_key,
                    str(r.customer_id),
                    int(p_key),
                    int(l_key),
                    int(round(r.quantity)),
                    round(float(r.unit_price), 2),
                    round(float(r.discount_pct), 4),
                    round(float(r.sales_amount), 2),
                    round(float(r.profit), 2),
                    round(float(r.shipping_cost), 2),
                    str(r.payment_method),
                    None if pd.isna(r.customer_satisfaction) else round(float(r.customer_satisfaction), 1),
                    1 if bool(r.return_flag) else 0,
                    str(r.order_status),
                    None if pd.isna(r.days_to_ship) else int(round(r.days_to_ship)),
                ))

            cur.executemany(
                """
                INSERT INTO fact_sales (
                    order_id, date_key, customer_id, product_key, location_key,
                    quantity, unit_price, discount_pct, sales_amount, profit,
                    shipping_cost, payment_method, customer_satisfaction,
                    return_flag, order_status, days_to_ship
                ) VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14, :15, :16)
                """,
                fact_rows,
            )
            conn.commit()

            # 6. Reconciliation Summary
            print("\n--- ORACLE DATA WAREHOUSE RECONCILIATION ---")
            for tbl in ["DIM_DATE", "DIM_CUSTOMER", "DIM_PRODUCT", "DIM_LOCATION", "FACT_SALES"]:
                cur.execute(f"SELECT COUNT(*) FROM {tbl}")
                print(f"{tbl:<15}: {cur.fetchone()[0]:,} rows")

            cur.execute("SELECT ROUND(SUM(sales_amount), 2), ROUND(SUM(profit), 2) FROM fact_sales")
            db_sales, db_profit = cur.fetchone()
            csv_sales = round(float(df["sales_amount"].sum()), 2)
            csv_profit = round(float(df["profit"].sum()), 2)
            print(f"Total Sales    : CSV = {csv_sales:,.2f} | Oracle = {db_sales:,.2f}")
            print(f"Total Profit   : CSV = {csv_profit:,.2f} | Oracle = {db_profit:,.2f}")


if __name__ == "__main__":
    load_warehouse()