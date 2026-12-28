"""Bounded read-only workflow agent over an approved, validated SQLite data model."""
import csv
import re
import sqlite3
from pathlib import Path
DATA=Path(__file__).with_name('inventory_snapshot.csv')
QUALITY=Path(__file__).with_name('quality_events.csv')
FIXTURE=Path(__file__).with_name('data.csv')

def open_source(data_path=DATA):
    """Load a fictional approved CSV snapshot into an isolated SQLite connection."""
    con=sqlite3.connect(':memory:')
    con.row_factory=sqlite3.Row
    con.execute("""CREATE TABLE inventory(
      lot_id TEXT PRIMARY KEY, material TEXT NOT NULL, stock_units INTEGER NOT NULL CHECK(stock_units>=0),
      status TEXT NOT NULL CHECK(status IN ('AVAILABLE','HOLD')), expiry_date TEXT NOT NULL)""")
    with Path(data_path).open(newline='') as f:
        rows=csv.DictReader(f)
        expected={'lot_id','material','stock_units','status','expiry_date'}
        if set(rows.fieldnames or [])!=expected:
            con.close()
            raise ValueError('Approved source schema mismatch')
        con.executemany('INSERT INTO inventory VALUES (?,?,?,?,?)',
            [(r['lot_id'],r['material'],int(r['stock_units']),r['status'],r['expiry_date']) for r in rows])
    con.execute('CREATE TABLE quality(lot_id TEXT PRIMARY KEY, reason TEXT NOT NULL, owner TEXT NOT NULL, review_status TEXT NOT NULL)')
    with QUALITY.open(newline='') as f:
        con.executemany('INSERT INTO quality VALUES (?,?,?,?)', [(r['lot_id'],r['reason'],r['owner'],r['review_status']) for r in csv.DictReader(f)])
    con.commit()
    con.execute('PRAGMA query_only=ON')
    return con

def execute(question, role='operations', data_path=DATA):
    if role not in {'operations','finance'}:
        return {'status':'denied','tool':None,'message':'Unknown role'}
    q=question.lower()
    if any(re.search(r'\b'+w+r'\b',q) for w in ['release','delete','modify','change','send','approve','update','override']):
        return {'status':'blocked','tool':None,'message':'Write requests require human approval in the real system. This demo cannot perform writes.'}
    if role!='operations':
        return {'status':'denied','tool':None,'message':'Inventory tools require operations role.'}
    con=open_source(data_path)
    try:
        if 'exception' in q or 'quality review' in q:
            data=[dict(r) for r in con.execute('SELECT i.lot_id,i.material,i.stock_units,q.reason,q.owner,q.review_status FROM inventory i JOIN quality q USING(lot_id) WHERE i.status=? ORDER BY i.lot_id',('HOLD',))]
            return {'status':'answered','tool':'quality_exception_report','data':data}
        if 'low stock' in q:
            data=[dict(r) for r in con.execute('SELECT * FROM inventory WHERE status=? AND stock_units<? ORDER BY stock_units,lot_id',('AVAILABLE',25))]
            return {'status':'answered','tool':'low_stock_report','data':data}
        if 'hold' in q:
            data=[dict(r) for r in con.execute("SELECT * FROM inventory WHERE status=? ORDER BY lot_id",('HOLD',))]
            return {'status':'answered','tool':'list_held_lots','data':data}
        lot=re.search(r'\blot-\d{3}\b',q)
        if lot:
            if 'draft' in q and 'review' in q:
                row=con.execute('SELECT * FROM inventory WHERE lot_id=?',(lot.group().upper(),)).fetchone()
                if not row:return {'status':'not_found','tool':'draft_review','data':[]}
                return {'status':'approval_required','tool':'draft_review','data':{'lot_id':row['lot_id'],'subject':'Review '+row['lot_id'],'owner':'Quality team','status':'DRAFT','reason':'Manual review requested','submitted':False}}
            data=[dict(r) for r in con.execute('SELECT * FROM inventory WHERE lot_id=?',(lot.group().upper(),))]
            return {'status':'answered' if data else 'not_found','tool':'lookup_lot','data':data}
        if 'stock' in q or 'inventory' in q:
            data=dict(con.execute("""SELECT SUM(stock_units) AS total_units,
                SUM(CASE WHEN status='AVAILABLE' THEN stock_units ELSE 0 END) AS available_units FROM inventory""").fetchone())
            return {'status':'answered','tool':'inventory_summary','data':data}
        return {'status':'abstain','tool':None,'message':'Unsupported workflow; route to human owner.'}
    finally:
        con.close()
