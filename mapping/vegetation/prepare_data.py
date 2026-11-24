"""Prepare traceable map inputs without changing the group workbooks."""
from pathlib import Path
import csv, json, re, hashlib, shutil, collections, warnings
import openpyxl

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'source'
OUT = ROOT / 'tables'
OUT.mkdir(exist_ok=True)
veg = SOURCE / 'Vegetation_SharePoint_2026-11-24_1512.xlsx'
if not veg.exists():
    raise FileNotFoundError('Restore source/Vegetation_SharePoint_2026-11-24_1512.xlsx before running')
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    vw = openpyxl.load_workbook(veg, data_only=True)
bw = openpyxl.load_workbook(SOURCE / 'Birds_Bats_SharePoint_2026-11-24_1900.xlsx', data_only=True)

def read(w, sheet):
    rows = list(w[sheet].values)
    heads = [str(v).strip() if v is not None else f'unnamed_{i}' for i,v in enumerate(rows[0])]
    return [dict(zip(heads,r)) | {'source_sheet':sheet, 'source_row':i}
            for i,r in enumerate(rows[1:],2) if any(v is not None for v in r)]

def save(name, rows, fields=None):
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with (OUT / (name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f, fields); w.writeheader(); w.writerows(rows)

def text(x): return '' if x is None else str(x).strip()

rows=[]
for side,sheet in [('South','Associated Occurances - South ^'),('North','Associated Occurrences - North ')]:
    for r in read(vw,sheet):
        original=text(r.get('eventDate'))
        normalized=re.sub(r'/20\d{2}$','/2026',original)
        code=text(r.get('Phase.1.Habitat.Code..JNCC.',r.get('Phase 1 Habitat Code (JNCC)')))
        habitat=text(r.get('Habitat.type',r.get('Habitat type')))
        d={'site':side,'eventID':text(r.get('eventID')),'occurrenceID':text(r.get('occurrenceID')),
           'date_source':original,'date_2026':normalized,'habitat_source':habitat,
           'phase1_source':code,'phase1_display':code.upper(),
           'scientificName':text(r.get('scientificName')),
           'dafor':text(r.get('Abundance..DAFOR.',r.get('Abundance (DAFOR)'))),
           'what3words':text(r.get('What3Words',r.get('what3words'))),
           'latitude_source':text(r.get('decimalLatitude')),'longitude_source':text(r.get('decimalLongitude')),
           'target_note':text(r.get('TargetNotes')),'source_sheet':sheet,'source_row':r['source_row']}
        try:
            d['latitude']=float(r['decimalLatitude']);d['longitude']=float(r['decimalLongitude'])
            d['coordinate_status']='numeric'
        except (ValueError,TypeError):
            d['latitude']='';d['longitude']='';d['coordinate_status']='missing_or_question_mark'
        rows.append(d)
save('vegetation_occurrences_prepared',rows)
save('vegetation_missing_coordinates',[r for r in rows if r['coordinate_status']!='numeric'])

# One point per exact source coordinate pair and declared slope. This is a mapping
# position, not an independent quadrat, survey event, or replicate.
groups=collections.defaultdict(list)
for r in rows:
    if r['coordinate_status']=='numeric':groups[(r['site'],r['latitude'],r['longitude'])].append(r)
points=[]
names={'A':'Woodland / scrub','B':'Grassland','C':'Bracken','D':'Heath / mosaic','E':'Bog / mire'}
for side in ['North','South']:
    seq=0
    for (s,lat,lon),rs in sorted(groups.items()):
        if s!=side:continue
        seq+=1
        def join(k):return ' | '.join(sorted({text(r[k]) for r in rs if text(r[k])}))
        codes=join('phase1_display');broad={part[0] for r in rs for part in re.split(r'[-/]',r['phase1_display']) if part and part[0].isalpha()}
        category=names.get(next(iter(broad)),'Other') if len(broad)==1 else 'Mixed habitat groups'
        points.append({'point_id':side[0]+f'{seq:02d}','site':side,'latitude':lat,'longitude':lon,
                       'phase1_codes':codes,'habitat_names':join('habitat_source'),'category':category,
                       'multiple_habitat_labels':len({r['habitat_source'].lower() for r in rs})>1,
                       'eventIDs':join('eventID'),'what3words':join('what3words'),
                       'taxon_labels':join('scientificName'),'target_notes':join('target_note'),
                       'source_rows':' | '.join(f"{r['source_sheet']}:{r['source_row']}" for r in rs),
                       'occurrence_rows':len(rs)})
save('vegetation_positions',points)

events=read(bw,'Sampling Events');occ=read(bw,'Associated Occurrences')
valid=lambda r:bool(re.match(r'^(?:BBS-PC-|[NS]S-BBS-AU)',text(r.get('eventID'))))
events=[r for r in events if valid(r)]
occ=[r for r in occ if valid(r)]
for d in events+occ:
    d['eventID']=text(d['eventID'])
    d['method']='point_count' if '-PC-' in d['eventID'] else 'audio_bird' if '-AUBI-' in d['eventID'] else 'audio_bat'
eids={r['eventID'] for r in events}
issues=[]
inventory=[]
missing_values={'','NA','N/A','NONE'}
for e in events:
    os=[r for r in occ if r['eventID']==e['eventID']]
    named=[r for r in os if text(r.get('scientificName')).upper() not in missing_values]
    known=[r for r in named if text(r.get('occurrenceStatus')) in {'0','1','0.0','1.0','present','absent'}]
    inventory.append({'eventID':e['eventID'],'method':e['method'],'occurrence_rows':len(os),
                      'named_taxon_rows':len(named),'known_status_rows':len(known),
                      'status':'NA_or_blank_only' if not named else 'taxon_rows_present',
                      'latitude':text(e.get('decimalLatitude')),'longitude':text(e.get('decimalLongitude')),
                      'locality':text(e.get('locality')),'source_event_row':e['source_row']})
for key in ['SS-BBS-AUBI-E159-2','SS-BBS-AUBI-M169-1']:
    rs=[r for r in inventory if r['eventID']==key]
    issues.append({'issue':'previously_confirmed_omission','eventID':key,
                   'finding':rs[0]['status'] if rs else 'event_missing',
                   'action':'Group previously said entry was omitted; latest source still contains NA. Do not interpret as no detection.'})
for r in occ:
    if r['eventID'] not in eids:issues.append({'issue':'occurrence_without_sampling_event','eventID':r['eventID'],
        'finding':f"Associated Occurrences row {r['source_row']}",'action':'Check the intended event identifier before linking.'})
save('bird_bat_event_inventory',inventory)
save('bird_bat_current_issues',issues)
save('bird_bat_occurrences_snapshot',occ)
save('bird_bat_events_snapshot',events)
bird_na=[r for r in inventory if r['method']=='audio_bird' and r['status']=='NA_or_blank_only']
summary={'vegetation_occurrence_rows':len(rows),'vegetation_numeric_coordinate_rows':sum(r['coordinate_status']=='numeric' for r in rows),
         'vegetation_missing_coordinate_rows':sum(r['coordinate_status']!='numeric' for r in rows),
         'vegetation_unique_source_positions':len(points),'vegetation_date_year_adjustments':sum(r['date_source']!=r['date_2026'] for r in rows),
         'bird_bat_defined_events':len(events),'bird_bat_occurrence_rows':len(occ),
         'events_by_method':dict(collections.Counter(r['method'] for r in events)),
         'occurrences_by_method':dict(collections.Counter(r['method'] for r in occ)),
         'audio_bird_NA_only_events':[r['eventID'] for r in bird_na],
         'bird_bat_orphan_occurrence_rows':sum(r['eventID'] not in eids for r in occ)}
(ROOT/'checks.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
(ROOT/'source_manifest.json').write_text(json.dumps({p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in SOURCE.glob('*.xlsx')},indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))
