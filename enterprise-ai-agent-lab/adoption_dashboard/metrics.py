"""Value tracking from fictional pilot telemetry (not actual adoption)."""
import csv, json, statistics
from pathlib import Path
EVENTS=Path(__file__).with_name('events.csv')
def calculate(path=EVENTS, eligible_users=12):
    with Path(path).open(newline='') as f:rows=list(csv.DictReader(f))
    if not rows:return {'sessions':0,'active_users':0,'completion_rate_pct':0,'adoption_rate_pct':0,'net_minutes_saved':0,'mean_feedback':None,'department_sessions':{}}
    n=len(rows); active=len({r['user_id'] for r in rows})
    if eligible_users<active or eligible_users<=0:raise ValueError('Invalid eligible cohort')
    if any(int(r['completed']) not in (0,1) or int(r['baseline_minutes'])<0 or int(r['actual_minutes'])<0 or not 1<=int(r['feedback'])<=5 for r in rows):raise ValueError('Invalid event')
    depts={d:sum(r['department']==d for r in rows) for d in sorted({r['department'] for r in rows})}
    return {'sessions':n,'active_users':active,'completion_rate_pct':round(100*sum(int(r['completed']) for r in rows)/n,2),'adoption_rate_pct':round(100*active/eligible_users,2),'net_minutes_saved':sum(int(r['baseline_minutes'])-int(r['actual_minutes']) for r in rows),'mean_feedback':round(statistics.mean(int(r['feedback']) for r in rows),2),'department_sessions':depts}
if __name__=='__main__':print(json.dumps(calculate(),indent=2))
