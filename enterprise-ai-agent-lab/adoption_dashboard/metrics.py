"""Validated adoption and business-value metrics from synthetic pilot telemetry."""
import csv,json,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EVENTS=ROOT/'pilot_events.csv'
COHORT=ROOT/'cohort.csv'
FIXTURE=ROOT/'events.csv'
def read(path):
    with Path(path).open(newline='') as f:return list(csv.DictReader(f))
def calculate(path=EVENTS,eligible_users=None,department=None,week=None):
    rows=read(path)
    full=Path(path).name=='pilot_events.csv'
    cohort=read(COHORT) if full else []
    if full:
        ids={r['user_id']:r['department'] for r in cohort}
        if len(ids)!=len(cohort) or len({r['event_id'] for r in rows})!=len(rows):raise ValueError('Duplicate event or cohort key')
        if any(ids.get(r['user_id'])!=r['department'] for r in rows):raise ValueError('Unknown user or department mismatch')
        if department and department not in set(ids.values()):raise ValueError('Unknown department')
        if week is not None and week not in range(1,9):raise ValueError('Unknown week')
    if eligible_users is None:eligible_users=sum(not department or u['department']==department for u in cohort) if full else 12
    if any(int(r['completed']) not in (0,1) or int(r['baseline_minutes'])<0 or int(r['actual_minutes'])<0 or not 1<=int(r['feedback'])<=5 for r in rows):raise ValueError('Invalid event')
    rows=[r for r in rows if (not department or r['department']==department) and (week is None or int(r.get('week',0))==week)]
    n=len(rows);active=len({r['user_id'] for r in rows})
    if eligible_users<active or eligible_users<=0:raise ValueError('Invalid eligible cohort')
    def saved(r):return int(r['baseline_minutes'])-int(r['actual_minutes'])
    def summary(rs):
        return {'sessions':len(rs),'active_users':len({r['user_id'] for r in rs}),'completion_rate_pct':round(100*sum(int(r['completed']) for r in rs)/len(rs),2) if rs else 0,'net_minutes_saved':sum(saved(r) for r in rs)}
    depts={d:sum(r['department']==d for r in rows) for d in sorted({r['department'] for r in rows})}
    trends=[{'week':w,**summary([r for r in rows if int(r.get('week',0))==w])} for w in sorted({int(r.get('week',0)) for r in rows})]
    return {**summary(rows),'eligible_users':eligible_users,'adoption_rate_pct':round(100*active/eligible_users,2),'mean_feedback':round(statistics.mean(int(r['feedback']) for r in rows),2) if n else None,'department_sessions':depts,'weekly_trend':trends,'synthetic':True}
if __name__=='__main__':print(json.dumps(calculate(),indent=2))
