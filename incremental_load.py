"""Incrementally merge validated source extracts into an existing SQLite star schema.

Run pipeline.py once to initialize the warehouse; subsequent batches may be partial.
"""
from __future__ import annotations
import argparse
import sqlite3
from pathlib import Path
from pipeline import CUSTOMER_COLS, ORDER_COLS, read_csv, validate

def merge_warehouse(db_path: Path, customers_path: Path, orders_path: Path) -> dict[str, int]:
    customers = read_csv(customers_path, CUSTOMER_COLS)
    orders = read_csv(orders_path, ORDER_COLS)
    validate(customers, orders)
    if not db_path.exists():
        raise FileNotFoundError("Initialize the warehouse with pipeline.py before incremental loading")
    with sqlite3.connect(db_path) as con:
        con.execute("PRAGMA foreign_keys=ON")
        existing = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"dim_customers", "fact_orders"} <= existing:
            raise ValueError("Warehouse schema is missing: run pipeline.py first")
        # A single transaction protects the dimension/fact relationship on any failure.
        con.execute("BEGIN")
        con.executemany(
            """INSERT INTO dim_customers(customer_id, customer_name, state)
            VALUES (?,?,?) ON CONFLICT(customer_id)
            DO UPDATE SET customer_name=excluded.customer_name, state=excluded.state""",
            [(c["customer_id"], c["customer_name"], c["state"]) for c in customers],
        )
        lookup = dict(con.execute("SELECT customer_id, customer_key FROM dim_customers"))
        con.executemany(
            """INSERT INTO fact_orders(order_id,customer_key,order_date,amount,status)
            VALUES (?,?,?,?,?)
            ON CONFLICT(order_id) DO UPDATE SET
              customer_key=excluded.customer_key, order_date=excluded.order_date,
              amount=excluded.amount, status=excluded.status""",
            [(o["order_id"], lookup[o["customer_id"]], o["order_date"],
              float(o["amount"]), o["status"]) for o in orders],
        )
        violations = list(con.execute("PRAGMA foreign_key_check"))
        if violations:
            raise ValueError(f"Foreign key violations: {violations[:3]}")
    return {"source_customers": len(customers), "source_orders": len(orders)}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Incremental, idempotent warehouse merge")
    p.add_argument("--customers", default="data/customers.csv")
    p.add_argument("--orders", default="data/orders.csv")
    p.add_argument("--db", default="data/warehouse.db")
    a = p.parse_args()
    print(merge_warehouse(Path(a.db), Path(a.customers), Path(a.orders)))
