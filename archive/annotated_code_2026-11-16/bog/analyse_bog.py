"""Review Arran aquatic records, preserving original values and unresolved keys.
Run with Python + openpyxl, numpy, matplotlib. No workbook is rewritten.
"""
from pathlib import Path
import argparse, collections, csv, datetime, hashlib, json, re, warnings, itertools
import openpyxl
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--input-dir',type=Path,default=ROOT/'input')
ap.add_argument('--output-dir',type=Path,default=ROOT/'results')
args=ap.parse_args(); OUT=args.output_dir; OUT.mkdir(parents=True,exist_ok=True)
issues=[];changes=[]
def write(name,rows,fields=None):
    fields=fields or list(dict.fromkeys(k for r in rows for k in r))
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def val(v):
    return v.isoformat() if isinstance(v,(datetime.datetime,datetime.date)) else v
def trim(v):return v.strip() if isinstance(v,str) else v
def issue(sheet,row,field,kind,evidence,action):
    issues.append(dict(sheet=sheet,source_row=row,field=field,issue=kind,evidence=evidence,next_action=action))
def change(sheet,row,field,old,new,basis):
    changes.append(dict(sheet=sheet,source_row=row,field=field,original=old,reviewed=new,basis=basis))
def coord(v):
    if not v:return None
    m=re.search(r'-?\d+(?:\.\d+)?',str(v))
    if not m:return None
    n=float(m[0]);return -abs(n) if re.search('[SW]\\s*$',str(v),re.I) else n
def date(v):return str(v)[:10] if v else ''
with warnings.catch_warnings():
    warnings.simplefilter('ignore',UserWarning)
    wb=openpyxl.load_workbook(args.input_dir/'bog.xlsx',data_only=True)
def read(sheet):
    rows=list(wb[sheet].values);headers=rows[0]
    return [dict(zip(headers,map(val,r)))|{'source_row':i} for i,r in enumerate(rows[1:],2) if any(trim(v) not in (None,'') for v in r)]
events=read('Sampling Events'); allobs=read('Associated Occurrences')
obs=[r for r in allobs if r.get('occurrenceID')]; notes=[r for r in allobs if not r.get('occurrenceID')]
index={trim(e['eventID']):e for e in events}
assert len(index)==len(events)==12
for e in events:
    key=trim(e['eventID']); e['event_key']=key
    e['source_row_key']=f'bog-event-row-{e["source_row"]}'
    e['protocol_reviewed']=trim(e['samplingProtocol'])
    if e['samplingProtocol']!=e['protocol_reviewed']:
        change('Sampling Events',e['source_row'],'samplingProtocol',e['samplingProtocol'],e['protocol_reviewed'],'trim whitespace in added field')
    e['site_code_reported']=key[:2]
    e['event_date_reviewed']=date(e['eventDate'])
    e['latitude_parsed']=coord(e.get('decimalLatitude'));e['longitude_parsed']=coord(e.get('decimalLongitude'))
    e['effort_validated']=False
    if '-PD-' in key:
        e['method']='pond_dipping';e['effort_status']='120_actions_per_site_methods_v2_user_confirmed';e['reported_actions_methods_v2']=120
        issue('Sampling Events',e['source_row'],'samplingEffort','source_effort_conflict','Workbook: 6 x 10 pond dips; methods summary v2 section 6.2: two samplers x10 x6 =120 actions/site','Resolved method interpretation: two samplers x10 x6 =120/site per methods v2 and user confirmation; retain workbook text; effective effort not independently measured')
    elif '-KS-' in key:
        e['method']='kick_sampling';e['effort_status']='60_actions_reported_not_independently_verified'
    else:
        e['method']='phase1_placeholder';e['effort_status']='not_reported'
        issue('Sampling Events',e['source_row'],'eventID','phase1_placeholder_without_vegetation_records',key,'Obtain actual plant/DAFOR/target-note records; do not treat placeholder as completed habitat survey')
    if key=='NS-INV-KS-149-1':
        e['site_assignment_status']='NS_SS_conflict';e['site_for_comparison']='unresolved'
        issue('Sampling Events',e['source_row'],'eventID','NS_SS_conflict','Event NS-INV-KS-149-1; occurrence SS-INV-KS-149-1. Dates/method/parsed coordinates match','Confirm event site/key from field sheet; keep both original keys')
    else:
        e['site_assignment_status']='as_reported_not_independently_verified';e['site_for_comparison']=key[:2]
reviewlinks=[]
for o in obs:
    row=o['source_row'];o['source_row_key']=f'bog-occurrence-row-{row}'
    key=trim(o.get('eventID'));derived=re.sub(r'-\d+$','',o['occurrenceID']) if '-PD-' in o['occurrenceID'] else None
    if not key and derived in index:
        key=derived;change('Associated Occurrences',row,'eventID',o.get('eventID'),key,'remove final observation suffix from occurrenceID; unique exact source-event match')
    o['event_key_reviewed']=key
    o['link_status']='exact_or_unique_derived' if key in index else 'unmatched_source_key'
    o['taxon_label_reported']=trim(o.get('scientificName'))
    o['taxon_status']='unverified_reported_label'
    o['method']='pond_dipping' if '-PD-' in key else 'kick_sampling' if '-KS-' in key else 'unknown'
    o['record_type']='unnamed_zero_marker' if o['taxon_label_reported'] in (None,'','N/A') else 'named_record'
    o['positive_named_record']=o['record_type']=='named_record' and trim(o['occurrenceStatus'])=='present' and isinstance(o['individualCount'],(float,int)) and o['individualCount']>0
    o['site_for_comparison']=index[key]['site_for_comparison'] if key in index else 'unresolved'
    o['life_stage_context']='Sheet note: all except beetles were larvae; not independently checked'
    if key in index:
        assert date(o['eventDate'])==date(index[key]['eventDate'])
        assert coord(o['decimalLatitude'])==index[key]['latitude_parsed'] and coord(o['decimalLongitude'])==index[key]['longitude_parsed']
    else:
        candidates=[e for e in events if e['method']==o['method'] and e['event_date_reviewed']==date(o['eventDate']) and e['latitude_parsed']==coord(o['decimalLatitude']) and e['longitude_parsed']==coord(o['decimalLongitude'])]
        assert len(candidates)==1
        reviewlinks.append(dict(source_row=row,source_eventID=key,candidate_eventID=candidates[0]['event_key'],basis='Exact date, method and parsed coordinates; site prefixes conflict',applied=False))
        issue('Associated Occurrences',row,'eventID','unmatched_NS_SS_key',key,'Candidate event listed separately; no source ID correction or zero imputation')
    if o['record_type']=='unnamed_zero_marker':
        issue('Associated Occurrences',row,'scientificName','unnamed_absence_marker','N/A name, absent status, count 0','Keep marker; no species-level absence or automatically resolved site')
    if o['taxon_label_reported']=='Emphermera':
        issue('Associated Occurrences',row,'scientificName','name_requires_verification','Source spelling Emphermera retained','Check original identification before correcting spelling or mapping taxon')
    assert o['organismQuantity']==o['individualCount']
    o['count_used_once']=o['individualCount'] if o['positive_named_record'] else None
pond=[e for e in events if e['method']=='pond_dipping']
positive=[o for o in obs if o['positive_named_record']]
cells=[]
sortkey=lambda o:(o['method'],o['event_key_reviewed'],o['taxon_label_reported'])
for (method,key,label),rr in itertools.groupby(sorted(positive,key=sortkey),key=sortkey):
    rr=list(rr);cells.append(dict(method=method,event_key=key,taxon_label_reported=label,reported_rank=';'.join(sorted({o['taxonRank'] for o in rr})),recorded_count=sum(o['count_used_once'] for o in rr),source_rows=';'.join(str(o['source_row']) for o in rr)))
inventory=[]
for e in events:
    rr=[o for o in obs if o['event_key_reviewed']==e['event_key']]
    pp=[o for o in rr if o['positive_named_record']]
    inventory.append(dict(event_key=e['event_key'],source_row=e['source_row'],method=e['method'],date=e['event_date_reviewed'],site_reported=e['site_code_reported'],site_for_comparison=e['site_for_comparison'],linked_observation_rows=len(rr),positive_named_rows=len(pp),recorded_named_count=sum(o['count_used_once'] for o in pp) if pp else None,reported_name_labels=len({o['taxon_label_reported'] for o in pp}) if pp else None,record_coverage='named_entries_available' if pp else 'no_linked_observations_not_zero',effort=e['samplingEffort'],effort_status=e['effort_status']))
labels=sorted({o['taxon_label_reported'] for o in positive if o['method']=='pond_dipping'})
matrix=[]
for e in pond:
    row={'event_key':e['event_key'],'date':e['event_date_reviewed']}
    for label in labels:
        cc=[c for c in cells if c['event_key']==e['event_key'] and c['taxon_label_reported']==label]
        row[label]=sum(c['recorded_count'] for c in cc) if cc else None
    matrix.append(row)
summary=[]
for method in ['pond_dipping','kick_sampling','phase1_placeholder']:
    ee=[e for e in events if e['method']==method];oo=[o for o in obs if o['method']==method];pp=[o for o in oo if o['positive_named_record']]
    summary.append(dict(method=method,source_events=len(ee),source_observation_rows=len(oo),positive_named_rows=len(pp),unmatched_marker_rows=sum(o['link_status']=='unmatched_source_key' for o in oo),recorded_named_count=sum(o['count_used_once'] for o in pp) if pp else None,pooled_reported_name_labels=len({o['taxon_label_reported'] for o in pp}) if pp else None,interpretation='Raw recorded counts and mixed-rank names, not density or species richness' if pp else 'No associated biological records supplied; not an ecological zero'))
write('events_reviewed.csv',events);write('occurrences_reviewed.csv',obs);write('source_sheet_notes.csv',notes)
write('event_inventory.csv',inventory);write('event_taxon_records.csv',cells);write('pond_event_label_matrix.csv',matrix)
write('method_summary.csv',summary);write('candidate_marker_links_not_applied.csv',reviewlinks)
write('issues.csv',issues);write('changes.csv',changes)
assert len(events)==12 and len(pond)==9 and len(obs)==15 and len(notes)==1
assert len(positive)==14 and len(cells)==14 and len(labels)==7
assert sum(o['eventID'] is None for o in obs)==4 and sum(o['link_status']!='unmatched_source_key' for o in obs)==14
assert sum(o['count_used_once'] or 0 for o in obs)==30
assert sum(o['count_used_once'] for o in positive if o['method']=='pond_dipping')==26
assert len({o['source_row_key'] for o in obs})==15 and len({o['occurrenceID'] for o in obs})==15
assert all(e['site_code_reported']=='SS' for e in pond)
assert all(sum(c['recorded_count'] for c in cells if c['event_key']==e['event_key'])==sum(o['count_used_once'] for o in positive if o['event_key_reviewed']==e['event_key']) for e in events)
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(args.input_dir.iterdir()) if p.is_file()}
(OUT/'input_sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
validation=dict(source_events=12,pond_events=9,kick_events=2,phase1_placeholders=1,occurrence_rows=15,named_positive_rows=14,unnamed_zero_markers=1,retained_sheet_notes=1,derived_unique_event_links=4,matched_occurrence_rows=14,unmatched_marker_rows=1,pond_reported_count=26,kick_named_reported_count=4,pond_reported_name_labels=7,source_rows_retained=True,counts_and_event_taxon_cells_reconciled=True,source_dates_and_coordinates_match_for_all_applied_links=True,original_workbook_rewritten=False)
(OUT/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
arr=np.array([[r[label] if r[label] is not None else np.nan for label in labels] for r in matrix])
fig,ax=plt.subplots(figsize=(10.8,6.4));fig.patch.set_facecolor('white')
cmap=plt.get_cmap('Blues').copy();cmap.set_bad('#eeeeee')
ax.imshow(np.ma.masked_invalid(arr),cmap=cmap,vmin=0,vmax=6,aspect='auto')
ax.set_xticks(range(len(labels)),['Anisoptera','Coleoptera','Diptera','Dytiscidae','Dytiscus\nmarginalis','Emphermera*','Zygoptera'])
ax.set_yticks(range(len(matrix)),[r['event_key'].replace('SS-INV-','') for r in matrix])
for i in range(arr.shape[0]):
    for j in range(arr.shape[1]):
        if not np.isnan(arr[i,j]):ax.text(j,i,str(int(arr[i,j])),ha='center',va='center',color='white' if arr[i,j]>=4 else '#172c43',fontweight='bold')
ax.set_xticks(np.arange(-.5,len(labels),1),minor=True);ax.set_yticks(np.arange(-.5,len(matrix),1),minor=True)
ax.grid(which='minor',color='white',linewidth=2);ax.tick_params(which='both',length=0,pad=9)
for sp in ax.spines.values():sp.set_visible(False)
ax.set_ylabel('South-coded pond-dipping event')
fig.suptitle('Bog pond dipping: reported counts by sampling event',x=.03,y=.97,ha='left',fontsize=15,fontweight='bold')
fig.text(.03,.91,'9 events | 13 named entries | 26 recorded individuals | 13–14 September 2026',fontsize=11,color='#42515f')
fig.subplots_adjust(left=.18,right=.98,top=.85,bottom=.21)
fig.text(.03,.12,'Numbers are source counts, without effort standardisation. Grey cells have no named entry; absence is not established.',fontsize=9)
fig.text(.03,.085,'Labels mix taxonomic ranks. *Source spelling retained pending verification. They are not species-richness categories.',fontsize=9)
fig.text(.03,.05,'Pond method: 120 reported dips/site (v2); effective effort unverified. Stream key discrepancy is kept separately.',fontsize=9)
fig.savefig(OUT/'pond_reported_records.png',dpi=180);fig.savefig(OUT/'pond_reported_records.pdf',metadata={'CreationDate':None});plt.close(fig)
print(json.dumps(validation))
