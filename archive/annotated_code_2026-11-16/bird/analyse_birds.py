"""Rebuild event-level reported detections; no abundance inference from audio flags.
Run python analyse_birds.py. Requires pandas, openpyxl (read only), matplotlib.
"""
from pathlib import Path
import re,json,hashlib,warnings
import pandas as pd
import openpyxl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;O=R/'results';O.mkdir(exist_ok=True)
raw=R/'input/bird.xlsx';before=hashlib.sha256(raw.read_bytes()).hexdigest()
def read(sheet):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore');w=openpyxl.load_workbook(raw,data_only=True)
    rows=list(w[sheet].values);h=[str(x).strip() if x is not None and str(x).strip() else f'blank_{i}' for i,x in enumerate(rows[0])]
    return pd.DataFrame([dict(zip(h,row))|{'source_row':i,'source_sheet':sheet} for i,row in enumerate(rows[1:],2) if any(x is not None and str(x).strip() for x in row)]).fillna('')
def save(name,d):d.to_csv(O/(name+'.csv'),index=False,encoding='utf-8-sig')
events=read('Sampling Events');occ=read('Associated Occurrences')
save('event_rows_without_key',events[events.eventID.eq('')]);events=events[events.eventID.ne('')].copy()
assert not events.eventID.duplicated().any()
changes=[]
for d in [events,occ]:
    for c in ['eventID','scientificName','family','order','class','taxonRank','samplingEffort','locality']:
        if c not in d:continue
        d[c+'_analysis']=d[c].map(lambda x:re.sub(r'\s+',' ',str(x)).strip())
        for _,r in d[d[c].ne(d[c+'_analysis'])].iterrows():changes.append(dict(source_sheet=r.source_sheet,source_row=r.source_row,field=c,original=r[c],derived=r[c+'_analysis'],basis='whitespace only; original retained'))
idx=events.set_index('eventID_analysis')
pcmap={
 'BBS-PC-149-1':('NS','N1','morning'), 'BBS-PC-149-2':('NS','N2','morning'),
 'BBS-PC-159-1':('SS','S1','morning'), 'BBS-PC-159-2':('SS','S2','morning'), 'BBS-PC-159-3':('SS','S3','morning'),
 'BBS-PC-159-4':('NS','N3','morning'), 'BBS-PC-159-5':('NS','N1','afternoon'), 'BBS-PC-159-6':('NS','N2','afternoon'),
 'BBS-PC-159-7':('NS','N3','afternoon'), 'BBS-PC-159-8':('SS','S1','afternoon'), 'BBS-PC-159-9':('SS','S2','afternoon'), 'BBS-PC-159-10':('SS','S3','afternoon')}
mapping=pd.DataFrame([{'eventID':k,'site_code':v[0],'station':v[1],'period':v[2],'basis':'Birds & Bats Protocol.pdf pp1-4; ID and what3words cross-check; not inferred from date code'} for k,v in pcmap.items()]);save('point_count_site_mapping',mapping)
def method(k):
    if k in pcmap:return 'point_count'
    if '-AUBI-' in k:return 'audio_bird'
    if '-AUBA-' in k:return 'audio_bat'
    return 'unknown'
def time_minutes(t):
    m=re.findall(r'(\d\d):(\d\d):\d\d',str(t))
    if len(m)!=2:return None
    a,b=[int(h)*60+int(n) for h,n in m];return (b-a)%1440
events['method']=events.eventID_analysis.map(method)
events['declared_site_code']=events.eventID_analysis.map(lambda x:pcmap[x][0] if x in pcmap else x.split('-')[0])
events['interval_minutes']=events.eventTime.map(time_minutes)
events['effort_text_minutes']=events.samplingEffort_analysis.str.extract(r'for ([0-9.]+) hours',expand=False).astype(float)*60
events['effort_text_interval_conflict']=events.effort_text_minutes.notna() & events.effort_text_minutes.ne(events.interval_minutes)
events['date_day_from_id']=pd.to_numeric(events.eventID_analysis.str.extract(r'-(?:E|M|A)(\d{2})9-',expand=False),errors='coerce')
events['date_id_conflict']=events.date_day_from_id.notna() & events.date_day_from_id.ne(pd.to_datetime(events.eventDate,errors='coerce').dt.day)
events['effective_recorded_minutes']=''
events['effort_status']=events.method.map(lambda x:'10 minute interval documented; observation completeness unverified' if x=='point_count' else 'effective audio duration unknown; protocol duty cycle 5 min on / 2 off and faults documented; actual file manifest/processing coverage unverified')
events['time_zone_status']='workbook says UTC; point-count clock times match protocol local-looking times; timezone not reconciled'
events['placement_status']=events.method.map(lambda x:'protocol north/south mapping and repeated station verified' if x=='point_count' else 'NS/SS is source code only; protocol contains placement conflicts; not independently geolocated')
occ['row_key']=occ.source_row.map(lambda x:f'bird-bat-row-{x}')
occ['event_key']=occ.eventID_analysis
occ['marker_suffix']=occ.event_key.str.contains(r'\*',regex=True)
occ['diagnostic_event_key_without_marker']=occ.event_key.str.replace(r'\s*\*+$','',regex=True)
occ['event_match']=occ.event_key.isin(idx.index)
occ['method']=occ.event_key.map(method)
occ['status_numeric']=pd.to_numeric(occ.occurrenceStatus,errors='coerce')
occ['quantity_numeric']=pd.to_numeric(occ.organismQuantity,errors='coerce')
occ['valid_taxon_label']=~occ.scientificName_analysis.isin(['','N/A']) & occ.class_analysis.isin(['Aves','Mammalia'])
occ['detection_state']=occ.status_numeric.map({0:'source_zero_not_absence',1:'reported_positive'}).fillna('unknown_marker')
occ.loc[~occ.valid_taxon_label,'detection_state']='unknown_marker'
occ['duplicate_occurrenceID']=occ.occurrenceID.duplicated(False)&~occ.occurrenceID.isin(['','N/A'])
occ['source_count_disagrees_with_status']=occ.method.eq('audio_bat') & occ.status_numeric.eq(0) & occ.quantity_numeric.gt(0)
occ['taxon_label_review']=occ.scientificName_analysis.map(lambda x: 'unresolved_crow_pair' if '/' in x else ('possible_spelling_variant_do_not_autocorrect' if re.search(r'Fringillia|Fingillia|familaris|Tachybatus|Plectous|Plectos|Phyloscopus',x) else 'identification_not_independently_verified'))
occ['summary_rule']='one event + exact whitespace-normalized taxon label + class; any consistent source 1 = reported detection; never sum audio individuals'
save('occurrences_reviewed',occ);save('changes',pd.DataFrame(changes))
valid=occ[occ.valid_taxon_label & occ.status_numeric.isin([0,1]) & ~occ.marker_suffix].copy()
cells=valid.groupby(['event_key','method','class_analysis','scientificName_analysis'],sort=True).agg(source_rows=('source_row',lambda x:';'.join(str(v) for v in x)),source_row_count=('source_row','size'),min_flag=('status_numeric','min'),max_flag=('status_numeric','max'),event_match=('event_match','first'),taxon_label_review=('taxon_label_review','first')).reset_index()
cells['flag_conflict']=cells.min_flag.ne(cells.max_flag)
cells['reported_positive']=cells.max_flag.eq(1)&~cells.flag_conflict
cells['recorded_zero']=cells.max_flag.eq(0)&~cells.flag_conflict
cells['count_interpretation']='event-label detection cell; not individual, independent sample or confirmed species'
save('event_taxon_detection_cells',cells)
save('repeated_event_taxon_cells',cells[cells.source_row_count.gt(1)])
unmatched=occ[~occ.event_match].copy();save('unmatched_observations',unmatched)
allkeys=sorted(set(events.eventID_analysis)|set(occ.event_key))
rows=[]
for key in allkeys:
    a=occ[occ.event_key.eq(key)];c=cells[cells.event_key.eq(key)];m=method(key)
    er=idx.loc[key] if key in idx.index else None
    rows.append(dict(eventID=key,method=m,source_event_defined=er is not None,source_observation_rows=len(a),positive_label_cells=int(c.reported_positive.sum()),zero_label_cells=int(c.recorded_zero.sum()),unknown_marker_rows=int(a.detection_state.eq('unknown_marker').sum()),repeated_label_cells=int(c.source_row_count.gt(1).sum()),declared_site_code=pcmap[key][0] if key in pcmap else key.split('-')[0],station=pcmap[key][1] if key in pcmap else '',period=pcmap[key][2] if key in pcmap else '',source_event_date=str(er.eventDate)[:10] if er is not None else '',source_event_row=int(er.source_row) if er is not None else '',date_id_conflict=bool(events.loc[events.eventID_analysis.eq(key),'date_id_conflict'].any()),interval_minutes=time_minutes(er.eventTime) if er is not None else '',effective_recorded_minutes='',effort_status='no event definition' if er is None else ('documented interval; no independent completeness check' if m=='point_count' else 'effective audio effort unverified')))
inventory=pd.DataFrame(rows);save('event_detection_inventory',inventory);save('event_effort_review',events)
summary=inventory.groupby('method').agg(event_keys=('eventID','size'),defined_event_keys=('source_event_defined','sum'),source_observation_rows=('source_observation_rows','sum'),positive_label_cells=('positive_label_cells','sum'),zero_label_cells=('zero_label_cells','sum'),unknown_marker_rows=('unknown_marker_rows','sum'),repeated_label_cells=('repeated_label_cells','sum')).reset_index();save('method_detection_summary',summary)
pc=inventory[inventory.method.eq('point_count')].sort_values(['declared_site_code','station','period']);save('point_count_events',pc)
tax=cells.groupby(['method','class_analysis','scientificName_analysis']).agg(events_with_reported_positive=('reported_positive','sum'),events_with_source_zero=('recorded_zero','sum'),source_rows=('source_row_count','sum'),event_cells=('event_key','size')).reset_index();tax['denominator_status']='no comparable surveyed-event denominator established; no detection probability';save('reported_taxon_detection_summary',tax)
issues=[]
for _,r in events.iterrows():
 for flag,reason in [('effort_text_interval_conflict','declared duration text differs from clock interval'),('date_id_conflict','eventDate day differs from eventID day')]:
  if r[flag]:issues.append(dict(kind=flag,eventID=r.eventID_analysis,source_rows=str(r.source_row),reason=reason,action='retain source values; no automatic correction'))
for _,r in cells[cells.source_row_count.gt(1)].iterrows():issues.append(dict(kind='repeated_event_taxon',eventID=r.event_key,source_rows=r.source_rows,reason=r.scientificName_analysis,action='one detection cell; all raw rows retained; abundance unresolved'))
for _,r in unmatched.iterrows():issues.append(dict(kind='unmatched_event',eventID=r.event_key,source_rows=str(r.source_row),reason='marker or missing source event definition',action='retain in occurrence-only summary; do not infer effort or date'))
issues+= [dict(kind='protocol_workbook_difference',eventID='BBS-PC-149-2',source_rows='protocol pp2; workbook occurrences',reason='protocol lists stonechat; workbook repeats robin and omits stonechat',action='do not replace repeated robin with stonechat'),dict(kind='protocol_workbook_difference',eventID='BBS-PC-159-8',source_rows='protocol pp3; workbook occurrences',reason='protocol includes 3 unidentified birds not in occurrence sheet',action='retain discrepancy; do not invent taxon rows'),dict(kind='acoustic_site_conflict',eventID='NS/SS audio codes',source_rows='protocol pp4-6',reason='round1 NA1 called north woodland but later note says NA1 at base of southern hillside; round3 placements/labels also conflict',action='keep declared code; no reliable north/south acoustic comparison')]
save('issues',pd.DataFrame(issues))
fig,ax=plt.subplots(figsize=(10,4.5));p=pc.assign(period_order=pc.period.map({'morning':0,'afternoon':1})).sort_values(['declared_site_code','station','period_order']);x=list(range(len(p)))
ax.bar(x,p.positive_label_cells,color=['#286786' if v=='NS' else '#a75937' for v in p.declared_site_code])
ax.set_xticks(x,[f'{r.station}\n'+('AM' if r.period=='morning' else 'PM') for r in p.itertuples()]);ax.set_ylabel('Reported positive taxon labels per event');ax.set_title('Point-count records: 12 documented visits at 6 stations')
ax.spines[['top','right']].set_visible(False)
fig.text(.5,.015,'Exact source labels after whitespace cleaning; repeats collapsed. Not validated species richness or independent birds.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.07,1,1]);fig.savefig(O/'point_count_reported_labels.png',dpi=200);fig.savefig(O/'point_count_reported_labels.pdf');plt.close(fig)
checks={'observation_rows':len(occ),'unique_row_keys':occ.row_key.nunique(),'defined_events':len(events),'point_count_visits':len(pc),'point_count_stations':pc.station.nunique(),'point_count_documented_interval_minutes':int(pc.interval_minutes.sum()),'cell_flag_conflicts':int(cells.flag_conflict.sum()),'duplicate_occurrenceID_values':int(occ[occ.duplicate_occurrenceID].occurrenceID.nunique()),'unknown_marker_rows':int(occ.detection_state.eq('unknown_marker').sum()),'bat_zero_rows_with_positive_quantity':int(occ.source_count_disagrees_with_status.sum()),'date_conflict_events':int(events.date_id_conflict.sum()),'effort_text_interval_conflict_events':int(events.effort_text_interval_conflict.sum()),'input_sha256':before}
assert len(occ)==620 and occ.row_key.nunique()==620 and len(events)==58 and len(pc)==12
assert len(valid)==int(cells.source_row_count.sum())
assert int(summary.source_observation_rows.sum())==620
assert hashlib.sha256(raw.read_bytes()).hexdigest()==before
checks['source_rows_reconcile']=True;checks['raw_workbook_unchanged']=True
(O/'validation.json').write_text(json.dumps(checks,indent=2))
(O/'input_sha256.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((R/'input').glob('*')) if f.is_file()},indent=2))
print(json.dumps(checks,indent=2));print(summary.to_string(index=False))
