import csv
import sqlite3
from pathlib import Path
from pipeline import build_warehouse

def test_end_to_end(tmp_path: Path):
    # Fixed input fixture matches the original Python warehouse schema.
    customers=tmp_path/"customers.csv"
    orders=tmp_path/"orders.csv"
    with customers.open("w", newline="", encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["customer_id","customer_name","state"])
        w.writerows([["c1","Alex","NE"],["c2","Sam","NY"],["c3","Jo","CA"]])
    with orders.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["order_id","customer_id","order_date","amount","status"])
        w.writerows([["o1","c1","2026-01-01",1000,"completed"],
                     ["o2","c2","2026-01-02",2000,"completed"],
                     ["o3","c3","2026-01-03",730.5,"completed"],
                     ["o4","c1","2026-01-04",50,"pending"]])
    db=tmp_path/"warehouse.db"
    build_warehouse(db,customers,orders)
    with sqlite3.connect(db) as con:
        assert con.execute("SELECT COUNT(*) FROM dim_customers").fetchone()[0]==3
        assert con.execute("SELECT COUNT(*) FROM fact_orders").fetchone()[0]==4
        assert con.execute("SELECT ROUND(SUM(amount),2) FROM fact_orders WHERE status='completed'").fetchone()[0]==3730.5
