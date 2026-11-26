"""Audit the 26-Nov bird/bat online value extraction against preserved XLSX."""
from pathlib import Path
import csv
import datetime
import json
import warnings
import openpyxl
from insect_source import load_table

ROOT=Path(__file__).resolve().parents[1]
def norm(value):
    if value is None:return ''
    if isinstance(value,datetime.datetime):return value.date().isoformat()
    try:return str(float(value))
    except (TypeError,ValueError):return str(value)

with warnings.catch_warnings():
    warnings.simplefilter('ignore');wb=openpyxl.load_workbook(ROOT/'data/raw/birds_bats.xlsx',data_only=True)
differences=[];summary={}
for name in ['Sampling Events','Associated Occurrences']:
    raw=list(wb[name].values);headers=[str(v).strip() if v is not None and str(v).strip() else f'unnamed_{i+1}' for i,v in enumerate(raw[0])]
    previous={i:dict(zip(headers,row)) for i,row in enumerate(raw[1:],2) if any(v is not None for v in row)}
    current={r['source_row']:r for r in load_table(name,'bird_bat')}
    assert previous.keys()==current.keys(),(name,'source row set changed')
    for row in sorted(current):
        for field in headers:
            a,b=previous[row].get(field),current[row].get(field)
            if norm(a)!=norm(b):
                differences.append({'sheet':name,'source_row':row,'eventID':current[row].get('eventID',''),
                                    'field':field,'old':str(a),'new':str(b)})
    summary[name]={'old_nonempty_rows':len(previous),'new_nonempty_rows':len(current),
                   'changed_cells':sum(d['sheet']==name for d in differences)}
assert len(differences)==2 and all(d['sheet']=='Sampling Events' and d['source_row'] in [63,65]
                                  and d['field']=='locality' and d['old']=='///requiring.spread.cyber'
                                  and d['new']=='///requiring.speared.cyber' for d in differences)
obs={r['source_row']:r for r in load_table('Associated Occurrences','bird_bat')}
events={r['eventID'] for r in load_table('Sampling Events','bird_bat')}
targets=[]
for row,key in [(516,'SS-BBS-AUBI-E159-2'),(517,'SS-BBS-AUBI-M169-1'),(360,'SS-BBS-AUBA-E139-1')]:
    assert obs[row]['eventID']==key
    if row in [516,517]:assert obs[row]['scientificName']=='NA' and obs[row]['occurrenceStatus']=='NA'
    else:assert key not in events and obs[row]['scientificName']=='Nyctalus leisleri' and norm(obs[row]['occurrenceStatus'])=='1.0'
    targets.append({'source_row':row,'eventID':key,'scientificName':obs[row]['scientificName'],
                    'occurrenceStatus':obs[row]['occurrenceStatus'],'event_definition_present':key in events})
report={'read_date':'2026-11-26','listed_modified_at':'2026-11-25 20:04 Europe/London',
        'complete_xlsx_downloaded':False,'summary':summary,'online_targets_read_this_round':targets,
        'scope':'Online cell-value extracts at declared ranges, not a full workbook download or a retrospective 25-Nov target check',
        'passed':True}
out=ROOT/'results/verification'
with (out/'bird_bat_source_diff_2026-11-26.csv').open('w',newline='',encoding='utf-8') as stream:
    writer=csv.DictWriter(stream,list(differences[0]),lineterminator='\n');writer.writeheader();writer.writerows(differences)
(out/'bird_bat_source_diff_2026-11-26.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
