"""A bounded read-only workflow tool router over an approved synthetic CSV."""
import csv, re
from pathlib import Path
DATA=Path(__file__).with_name('data.csv')
def records():
    with DATA.open(newline='') as f:return list(csv.DictReader(f))
def execute(question, role='operations'):
    if role not in {'operations','finance'}:return {'status':'denied','tool':None,'message':'Unknown role'}
    q=question.lower()
    if any(re.search(r'\b'+w+r'\b',q) for w in ['release','delete','modify','change','send','approve','update','override']):
        return {'status':'blocked','tool':None,'message':'Write requests require human approval in the real system. This demo cannot perform writes.'}
    if role!='operations':return {'status':'denied','tool':None,'message':'Inventory tools require operations role.'}
    rows=records()
    if 'hold' in q:
        return {'status':'answered','tool':'list_held_lots','data':[r for r in rows if r['status']=='HOLD']}
    lot=re.search(r'\blot-\d{3}\b',q)
    if lot:
        matched=[r for r in rows if r['lot_id']==lot.group().upper()]
        return {'status':'answered' if matched else 'not_found','tool':'lookup_lot','data':matched}
    if 'stock' in q or 'inventory' in q:
        return {'status':'answered','tool':'inventory_summary','data':{'total_units':sum(int(r['stock_units']) for r in rows),'available_units':sum(int(r['stock_units']) for r in rows if r['status']=='AVAILABLE')}}
    return {'status':'abstain','tool':None,'message':'Unsupported workflow; route to human owner.'}
