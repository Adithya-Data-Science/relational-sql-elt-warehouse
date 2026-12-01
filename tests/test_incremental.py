import csv
import sqlite3
from pathlib import Path
import pytest
from pipeline import build_warehouse
from incremental_load import merge_warehouse

def write_csv(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

def test_incremental_upsert_is_idempotent(tmp_path):
    c, o, db = tmp_path/"customers.csv", tmp_path/"orders.csv", tmp_path/"warehouse.db"
    write_csv(c, ["customer_id","customer_name","state"],
              [{"customer_id":"c1","customer_name":"Initial","state":"NE"}])
    write_csv(o, ["order_id","customer_id","order_date","amount","status"],
              [{"order_id":"o1","customer_id":"c1","order_date":"2026-01-01","amount":"12","status":"completed"}])
    build_warehouse(db,c,o)
    write_csv(c, ["customer_id","customer_name","state"],
              [{"customer_id":"c1","customer_name":"Updated","state":"NE"}])
    write_csv(o, ["order_id","customer_id","order_date","amount","status"],
              [{"order_id":"o1","customer_id":"c1","order_date":"2026-01-01","amount":"15","status":"completed"}])
    merge_warehouse(db,c,o)
    merge_warehouse(db,c,o)
    with sqlite3.connect(db) as con:
        assert con.execute("SELECT count(*) FROM fact_orders").fetchone()[0] == 1
        assert con.execute("SELECT amount FROM fact_orders").fetchone()[0] == 15
        assert con.execute("SELECT customer_name FROM dim_customers").fetchone()[0] == "Updated"

def test_incremental_rejects_bad_reference_before_update(tmp_path):
    c, o, db = tmp_path/"customers.csv",tmp_path/"orders.csv",tmp_path/"warehouse.db"
    write_csv(c,["customer_id","customer_name","state"],[{"customer_id":"c1","customer_name":"A","state":"NE"}])
    write_csv(o,["order_id","customer_id","order_date","amount","status"],
              [{"order_id":"o1","customer_id":"c1","order_date":"2026-01-01","amount":"5","status":"completed"}])
    build_warehouse(db,c,o)
    write_csv(o,["order_id","customer_id","order_date","amount","status"],
              [{"order_id":"o2","customer_id":"other","order_date":"2026-01-01","amount":"5","status":"completed"}])
    with pytest.raises(ValueError,match="Unknown customer_id"):
        merge_warehouse(db,c,o)
    with sqlite3.connect(db) as con:
        assert con.execute("SELECT count(*) FROM fact_orders").fetchone()[0] == 1
