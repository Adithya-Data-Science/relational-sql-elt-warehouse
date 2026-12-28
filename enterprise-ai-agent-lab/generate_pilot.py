"""Regenerate a reproducible synthetic 8-week enterprise AI pilot and inventory snapshot."""
import csv, random
from datetime import date, timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
def generate():
    rng=random.Random(2027)
    users=[{'user_id':f'U{i:03}','department':['Operations','Quality','Finance'][(i-1)%3]} for i in range(1,61)]
    write(ROOT/'adoption_dashboard/cohort.csv',users)
    events=[]
    for week in range(1,9):
        available_users=users[:min(56,15+week*5)]
        for i in range(75):
            u=rng.choice(available_users)
            task=rng.choice(['knowledge','inventory','exception_review']) if u['department']=='Operations' else 'knowledge'
            baseline=rng.randint(5,20)
            success=rng.random()<(.72+week*.025)
            duration=rng.randint(1,max(2,baseline-1)) if success else baseline+rng.randint(0,5)
            feedback=rng.randint(3,5) if success else rng.randint(1,3)
            events.append({'event_id':f'E{len(events)+1:04}','date':(date(2027,5,24)+timedelta(days=(week-1)*7+i%5)).isoformat(),'week':week,**u,'task':task,'completed':int(success),'baseline_minutes':baseline,'actual_minutes':duration,'feedback':feedback})
    write(ROOT/'adoption_dashboard/pilot_events.csv',events)
    # Retain the five hand-checkable fixtures; add additional reproducible sample inventory and QA records.
    with (ROOT/'workflow_agent/data.csv').open() as f:fixtures=list(csv.DictReader(f))
    rows=fixtures.copy()
    for i in range(105,220):
        rows.append({'lot_id':f'LOT-{i}','material':f'Fictional Ingredient {1+i%12:02}','stock_units':rng.randint(0,250),'status':'HOLD' if i%9==0 else 'AVAILABLE','expiry_date':(date(2027,6,1)+timedelta(days=rng.randint(0,120))).isoformat()})
    write(ROOT/'workflow_agent/inventory_snapshot.csv',rows)
    write(ROOT/'workflow_agent/quality_events.csv',[{'lot_id':r['lot_id'],'reason':'Inspection pending' if i%2==0 else 'Document review pending','owner':'Quality team','review_status':'OPEN'} for i,r in enumerate(rows) if r['status']=='HOLD'])
if __name__=='__main__':generate()
