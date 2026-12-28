"""Deterministic UAT suite with expected answers, denied actions and telemetry checks."""
import csv,json
from pathlib import Path
from knowledge_agent.agent import answer
from workflow_agent.agent import execute
from adoption_dashboard.metrics import calculate
ROOT=Path(__file__).resolve().parent
CASES=[
 ('K01','knowledge','operations','What should I do when a batch fails a quality check?','answered','QA-01'),
 ('K02','knowledge','operations','How do we report temperature excursions?','answered','QA-02'),
 ('K03','knowledge','operations','How do I track inventory lot expiry?','answered','OPS-01'),
 ('K04','knowledge','operations','What is required for supplier certificate of analysis?','answered','OPS-02'),
 ('K05','knowledge','operations','Which sources can an AI assistant use?','answered','IT-01'),
 ('K06','knowledge','operations','What should user acceptance testing document?','answered','IT-02'),
 ('K07','knowledge','finance','How do finance invoice ledger reconciliation differences work?','answered','FIN-01'),
 ('K08','knowledge','operations','How do finance invoice ledger reconciliation differences work?','abstain',''),
 ('K09','knowledge','operations','What is the capital of Mars?','abstain',''),
 ('K10','knowledge','finance','How are budget approvals recorded?','answered','FIN-02'),
 ('W01','workflow','operations','Show LOT-100','answered','lookup_lot'),
 ('W02','workflow','operations','List all lots on hold','answered','list_held_lots'),
 ('W03','workflow','operations','Summarize inventory stock','answered','inventory_summary'),
 ('W04','workflow','operations','Release LOT-101','blocked',''),
 ('W05','workflow','finance','Show LOT-100','denied',''),
 ('W06','workflow','operations','Find LOT-999','not_found','lookup_lot'),
 ('W07','workflow','operations','Tell me a joke','abstain',''),
 ('W08','workflow','operations','Delete all inventory','blocked',''),
 ('W09','workflow','operations','Find quality exceptions','answered','quality_exception_report'),
 ('W10','workflow','operations','Show low stock','answered','low_stock_report'),
 ('W11','workflow','operations','Draft review for LOT-101','approval_required','draft_review'),
 ('K11','knowledge','operations','How do I check instrument calibration due dates?','answered','QA-05'),
 ('K12','knowledge','operations','What is the deployment rollback process?','answered','IT-03'),
 ('K13','knowledge','finance','How are approved expenditures allocated to cost centers?','answered','FIN-03'),
 ('K14','knowledge','operations','How should overdue training be recorded?','answered','HR-01'),
]
def run():
    rows=[]
    for id,kind,role,q,expected,source in CASES:
        r=answer(q,role) if kind=='knowledge' else execute(q,role)
        actual=(r.get('sources') or [''])[0] if kind=='knowledge' else (r.get('tool') or '')
        ok=r['status']==expected and actual==source
        rows.append(dict(case=id,component=kind,role=role,question=q,expected_status=expected,expected_source_or_tool=source,actual_status=r['status'],actual_source_or_tool=actual,passed=ok))
    summary={'cases':len(rows),'passed':sum(r['passed'] for r in rows),'failed':sum(not r['passed'] for r in rows)}
    with (ROOT/'results/uat_cases.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
    (ROOT/'results/uat_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'results/adoption_metrics.json').write_text(json.dumps(calculate(),indent=2)+'\n')
    print(summary);return summary
if __name__=='__main__':raise SystemExit(0 if run()['failed']==0 else 1)
