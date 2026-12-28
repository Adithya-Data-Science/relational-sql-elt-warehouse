"""Reproducible synthetic corporate-client CRM migration and reconciliation."""
import csv, sqlite3, json, re, argparse
from collections import Counter
from datetime import date
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT=Path(__file__).resolve().parent
FIELDS=['entity_id','entity_name','client_id','jurisdiction','formation_date','super_client','balance_cents']
JURISDICTIONS={'NE','IA','DE','NY','TX'}
def write(path, fields, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def generate(root=ROOT):
    d=root/'data';d.mkdir(exist_ok=True)
    master=[dict(entity_id=f'E{i:04}',entity_name=f'Example Entity {i:03} LLC',client_id=f'C{(i-1)//3+1:03}',jurisdiction=['NE','IA','DE','NY','TX'][i%5],formation_date=f'201{5+i%5}-0{1+i%9}-15',super_client='YES' if i%9==0 else 'NO',balance_cents=10000+i*275) for i in range(1,61)]
    incoming=[dict(x) for x in master]
    # Introduce known missing fields, invalid values, conflicts and intentional changes.
    incoming[2]['entity_name']='';incoming[8]['formation_date']='2026-02-30'
    incoming[14]['jurisdiction']='XX';incoming[20]['client_id']='C999'
    incoming[35]['super_client']='?';incoming[49]['balance_cents']='invalid'
    incoming[5]['entity_name']='  Example Entity 006 LLC  '
    incoming[10]['balance_cents']=int(incoming[10]['balance_cents'])+500
    incoming[12]['entity_name']='Example Entity 013 Holdings LLC'
    incoming[22]['super_client']='YES'
    incoming.append(dict(incoming[6]));incoming.append(dict(incoming[18],entity_name='Conflicting Entity 019 LLC'))
    incoming.append(dict(entity_id='E0061',entity_name='Example New Entity 061 LLC',client_id='C001',jurisdiction='NE',formation_date='2026-09-01',super_client='NO',balance_cents=5000))
    incoming.append(dict(entity_id='BAD',entity_name='Example Invalid Entity',client_id='C001',jurisdiction='NE',formation_date='2026-09-01',super_client='NO',balance_cents=0))
    write(d/'master.csv',FIELDS,master);write(d/'incoming.csv',FIELDS,incoming)
    write(d/'clients.csv',['client_id','client_name'],[dict(client_id=f'C{i:03}',client_name=f'Example Client {i:03}') for i in range(1,21)])
    finance=[dict(entity_id=x['entity_id'],expected_balance_cents=x['balance_cents']) for x in master]
    finance.append(dict(entity_id='E0061',expected_balance_cents=5000))
    write(d/'finance.csv',['entity_id','expected_balance_cents'],finance)
def normalize(r):
    return {**r,'entity_name':' '.join(r['entity_name'].split()),'jurisdiction':r['jurisdiction'].strip().upper(),'super_client':r['super_client'].strip().upper()}
def validate(r,clients):
    reasons=[]
    if not re.fullmatch(r'E\d{4}',r['entity_id']):reasons.append('INVALID_ENTITY_ID')
    if not r['entity_name']:reasons.append('MISSING_ENTITY_NAME')
    if r['client_id'] not in clients:reasons.append('UNKNOWN_CLIENT')
    if r['jurisdiction'] not in JURISDICTIONS:reasons.append('INVALID_JURISDICTION')
    try: date.fromisoformat(r['formation_date'])
    except ValueError: reasons.append('INVALID_DATE')
    if r['super_client'] not in {'YES','NO'}:reasons.append('INVALID_SUPER_CLIENT')
    try:
        if int(r['balance_cents'])<0:raise ValueError()
    except ValueError: reasons.append('INVALID_BALANCE')
    return reasons
def run(root=ROOT):
    data=root/'data';out=root/'results';out.mkdir(exist_ok=True)
    master={r['entity_id']:r for r in read(data/'master.csv')}
    clients={r['client_id'] for r in read(data/'clients.csv')}
    receipts=[normalize(x) for x in read(data/'incoming.csv')]
    group={}
    for r in receipts:group.setdefault(r['entity_id'],[]).append(r)
    audit=[];accepted=[];quarantined=[];new=dict(master)
    seen=set()
    for number,r in enumerate(receipts,2):
        reasons=validate(r,clients);eid=r['entity_id'];variants=group[eid]
        if len({tuple(k[f] for f in FIELDS) for k in variants})>1:reasons.append('CONFLICTING_DUPLICATE')
        elif eid in seen:reasons.append('EXACT_DUPLICATE')
        if reasons:
            status='QUARANTINED';quarantined.append(dict(source_row=number,**r,reasons=';'.join(reasons)))
        else:
            previous=master.get(eid);status='INSERT' if previous is None else ('UPDATE' if previous!=r else 'UNCHANGED')
            accepted.append(dict(source_row=number,**r,action=status));new[eid]=r
        seen.add(eid);audit.append(dict(source_row=number,entity_id=eid,status=status,reasons=';'.join(reasons)))
    write(out/'audit_log.csv',['source_row','entity_id','status','reasons'],audit)
    write(out/'accepted.csv',['source_row',*FIELDS,'action'],accepted)
    write(out/'quarantine.csv',['source_row',*FIELDS,'reasons'],quarantined)
    write(out/'clean_entities.csv',FIELDS,sorted(new.values(),key=lambda r:r['entity_id']))
    db=out/'crm.sqlite';db.unlink(missing_ok=True)
    with sqlite3.connect(db) as c:
        c.executescript((ROOT/'sql/schema.sql').read_text())
        c.executemany('INSERT INTO clients VALUES (?,?)',[(r['client_id'],r['client_name']) for r in read(data/'clients.csv')])
        c.executemany('INSERT INTO entities VALUES (?,?,?,?,?,?,?)',[tuple(r[f] for f in FIELDS) for r in new.values()])
        c.executemany('INSERT INTO finance VALUES (?,?)',[(r['entity_id'],r['expected_balance_cents']) for r in read(data/'finance.csv')])
        c.executemany('INSERT INTO audit VALUES (?,?,?,?)',[(r['source_row'],r['entity_id'],r['status'],r['reasons']) for r in audit])
        for filename, query in [('reconciliation.csv','SELECT * FROM reconciliation ORDER BY entity_id'),('super_clients.csv','SELECT * FROM super_clients ORDER BY client_id'),('quality_summary.csv','SELECT * FROM quality_summary ORDER BY status')]:
            cursor=c.execute(query);fields=[x[0] for x in cursor.description];rows=[dict(zip(fields,row)) for row in cursor];write(out/filename,fields,rows)
        assert c.execute('PRAGMA foreign_key_check').fetchall()==[]
    statuses=Counter(x['status'] for x in audit)
    reconciliation=read(out/'reconciliation.csv')
    metrics={'incoming_rows':len(receipts),'accepted_rows':len(accepted),'quarantined_rows':len(quarantined),'clean_entities':len(new),'inserted':statuses['INSERT'],'updated':statuses['UPDATE'],'unchanged':statuses['UNCHANGED'],'finance_exceptions':sum(r['status']!='MATCHED' for r in reconciliation),'net_variance_cents':sum(int(r['variance_cents']) for r in reconciliation if r['variance_cents']!='')}
    assert metrics['incoming_rows']==metrics['accepted_rows']+metrics['quarantined_rows']
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    wb=Workbook();ws=wb.active;ws.title='Summary';ws.append(['Metric','Value'])
    for k,v in metrics.items():ws.append([k.replace('_',' ').title(),v])
    for filename in ['audit_log.csv','quarantine.csv','clean_entities.csv','reconciliation.csv','super_clients.csv','quality_summary.csv']:
        sheet=wb.create_sheet(Path(filename).stem);rows=read(out/filename)
        if rows:
            sheet.append(list(rows[0]))
            for r in rows:sheet.append([int(v) if (k.endswith('_cents') or k in {'source_row','count','entity_count'}) and re.fullmatch(r'-?\d+',v) else v for k,v in r.items()])
    for sheet in wb:
        sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
        for cell in sheet[1]:cell.fill=PatternFill('solid',fgColor='17365D');cell.font=Font(color='FFFFFF',bold=True);cell.alignment=Alignment(wrap_text=True)
        for col in sheet.columns:
            sheet.column_dimensions[get_column_letter(col[0].column)].width=min(60,max(15,max(len(str(c.value or '')) for c in col)+2))
    wb.save(out/'crm_audit.xlsx')
    print(json.dumps(metrics,indent=2));return metrics
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--generate',action='store_true',help='Regenerate synthetic inputs');args=parser.parse_args()
    if args.generate:generate()
    run()
