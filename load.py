"""
load.py
-------
Load layer: persists the cleaned DataFrame to CSV and/or a SQL database
(SQLite here, but swapping to Postgres/MySQL only needs a different
connection string thanks to SQLAlchemy under the hood via pandas.to_sql).
"""

import sqlite3
import pandas as pd


def load_to_csv(df: pd.DataFrame, path: str = "products.csv") -> None:
    df.to_csv(path, index=False)
    print(f"[LOAD] Saved {len(df)} rows -> {path}")


def load_to_sqlite(df: pd.DataFrame, db_path: str = "products.db", table: str = "products") -> None:
    conn = sqlite3.connect(db_path)
    df.to_sql(table, conn, if_exists="replace", index=False)
    conn.close()
    print(f"[LOAD] Saved {len(df)} rows -> {db_path} (table: {table})")
