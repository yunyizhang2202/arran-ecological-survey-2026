"""Export original workbook tables to UTF-8 CSV without filling missing values.

Source row numbers are included. Each worksheet is kept separate. Selection of
the final vegetation South tab occurs in mapping/vegetation/prepare_data.py,
not by merging the two versions exported here.
"""
from pathlib import Path
import csv,json,re,datetime,warnings
import openpyxl
R=Path(__file__).resolve().parents[1]
OUT=R/'data/tables';OUT.mkdir(exist_ok=True)
schema=[];inventory=[]
definitions={
'eventID':'Sampling event identifier. Blank occurrence cells remain blank in raw exports.',
'occurrenceID':'Source occurrence record identifier; preserve original value.',
'scientificName':'Reported taxon label; ranks and identification certainty may differ.',
'decimalLatitude':'Source latitude in decimal degrees; missing values remain missing.',
'decimalLongitude':'Source longitude in decimal degrees; missing values remain missing.',
'occurrenceStatus':'Reported detection status. Bird/bat README uses 1/0; NA is missing, not absence.',
'individualCount':'Source reported count; acoustic detections do not establish independent individuals.',
'organismQuantity':'Source reported quantity; use with quantity type and survey protocol.',
'organismQuantityType':'Unit/type associated with organismQuantity.',
'eventDate':'Source date; corrections are made only in explicit derived tables.',
'samplingProtocol':'Reported field method.',
'samplingEffort':'Reported effort description, not independently measured effective effort.',
'sampleSizeValue':'Reported sample size; interpret with sampleSizeUnit.',
'sampleSizeUnit':'Unit for source sampleSizeValue.',
'geodeticDatum':'Reported coordinate reference datum.',
'TargetNotes':'Original field-note text.',
'source_row':'Original Excel row number including header row.'}
for file in sorted((R/'data/raw').glob('*.xlsx')):
    with warnings.catch_warnings():warnings.simplefilter('ignore');w=openpyxl.load_workbook(file,data_only=True)
    for s in w:
        if s.title.lower() in {'readme','scientific names'}:continue
        rr=list(s.values)
        if not rr:continue
        heads=[];used={}
        for i,v in enumerate(rr[0]):
            h=str(v).strip() if v is not None and str(v).strip() else f'unnamed_{i+1}'
            used[h]=used.get(h,0)+1;heads.append(h if used[h]==1 else h+f'_{used[h]}')
        out=OUT/file.stem;out.mkdir(exist_ok=True)
        name=re.sub(r'[^A-Za-z0-9_-]+','_',s.title).strip('_')+'.csv';dest=out/name;count=0
        with dest.open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f);writer.writerow(['source_row']+heads)
            for i,row in enumerate(rr[1:],2):
                if not any(v is not None and str(v).strip() for v in row):continue
                writer.writerow([i]+[v.isoformat() if isinstance(v,(datetime.date,datetime.datetime)) else v for v in row]);count+=1
        rel=str(dest.relative_to(R));inventory.append({'table':rel,'source_workbook':file.name,'source_sheet':s.title,'nonempty_rows':count})
        for h in ['source_row']+heads:schema.append({'table':rel,'field':h,'meaning':definitions.get(h,'Original source field. See workbook and survey metadata; no semantic transformation.'),'missing_values':'Blank/NA retained as recorded; not automatically zero or absence.'})
for name,rows in [('table_inventory.csv',inventory),('field_dictionary.csv',schema)]:
    with (R/'metadata'/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]));writer.writeheader();writer.writerows(rows)
print(json.dumps({'tables':len(inventory),'source_workbooks':len(list((R/'data/raw').glob('*.xlsx'))),'source_rows':sum(r['nonempty_rows'] for r in inventory)},indent=2))
