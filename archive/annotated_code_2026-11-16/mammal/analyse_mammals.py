"""Arran camera-table review. Source workbook values remain authoritative.
Run: python analyse_mammals.py [--input-dir input] [--output-dir results]
"""
from pathlib import Path
import argparse,csv,json,datetime,collections,hashlib,warnings,re
from fractions import Fraction
import openpyxl
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--input-dir',type=Path,default=ROOT/'input');ap.add_argument('--output-dir',type=Path,default=ROOT/'results')
ap.add_argument('--metadata-only',action='store_true',help='Use saved photo annotations; skip unavailable original photo bytes')
args=ap.parse_args();IN=args.input_dir;OUT=args.output_dir;OUT.mkdir(exist_ok=True,parents=True)
def write(name,rows,fields=None):
    fields=fields or list(dict.fromkeys(k for r in rows for k in r))
    with (OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def readcsv(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def trim(v):return v.strip() if isinstance(v,str) else v
def parse_date(v):return datetime.datetime.strptime(v,'%d/%m/%y').date().isoformat()
issues=[];changes=[]
def issue(sheet,row,field,kind,note,action):issues.append(dict(sheet=sheet,source_row=row,field=field,issue=kind,evidence=note,next_action=action))
def change(sheet,row,field,old,new,basis):changes.append(dict(sheet=sheet,source_row=row,field=field,original=old,reviewed=new,basis=basis))
with warnings.catch_warnings():
    warnings.simplefilter('ignore',UserWarning);wb=openpyxl.load_workbook(IN/'mammal.xlsx',data_only=True)
def read(sheet):
    rr=list(wb[sheet].values)
    return [dict(zip(rr[0],[v.isoformat() if isinstance(v,(datetime.time,datetime.datetime,datetime.date)) else v for v in r]))|{'source_row':i} for i,r in enumerate(rr[1:],2) if any(trim(x) not in (None,'') for x in r)]
events=read('Sampling Events');obs=read('Associated Occurences');ix={e['eventID']:e for e in events}
photos=readcsv(IN/'archive_image_inventory.csv');reviews=readcsv(IN/'listed_photo_visual_review.csv');rv={int(r['source_row']):r for r in reviews}
manifest=json.loads((IN/'source_manifest.json').read_text());screen=json.loads((IN/'thumbnail_screening_decisions.json').read_text())
assert len(events)==9 and len(ix)==9 and len(obs)==19 and len(photos)==185
efforts={}
for e in events:
    e['source_row_key']=f'mammal-event-{e["source_row"]}';e['date_parsed']=parse_date(e['eventDate'])
    e['site_reported']=e['locationID (which hill)'];e['latitude_reviewed']=e['decimalLongitude'];e['longitude_reviewed']=e['decimalLatitude']
    change('Sampling Events',e['source_row'],'coordinate_columns',f'{e["decimalLongitude"]},{e["decimalLatitude"]}',f'{e["longitude_reviewed"]},{e["latitude_reviewed"]}','Event columns reversed; corroborated by associated occurrence coordinates')
    efforts[e['eventID']]=Fraction(e['Sampling Effort'].split()[0]);e['declared_camera_days']=float(efforts[e['eventID']]);e['effective_camera_days']=None
    e['location_status']='south_sign_and_location_unresolved' if e['CameraID']=='Camera3' else 'source_coordinate_column_order_repaired'
    e['view_segment_status']='multiple_views_exact_position_and_change_times_unresolved' if e['CameraID']=='Camera3' else 'single_reported_location'
    if e['CameraID']=='Camera3':issue('Sampling Events',e['source_row'],'coordinates','south_location_unresolved','Positive longitude remains after column swap; identical coordinate despite changing LocationNotes and photograph views','Confirm position(s) and deployment/reorientation log; do not guess negative sign or map a replacement')
    linked=[o for o in obs if o['eventID']==e['eventID']]
    e['referenced_image_rows']=len(linked)
    e['record_coverage']='table_has_records' if linked else 'no_table_records_not_verified_absence'
duplicates=collections.Counter(o['occurrenceID'] for o in obs)
for oid,n in duplicates.items():
    if n>1:issue('Associated Occurences',';'.join(str(o['source_row']) for o in obs if o['occurrenceID']==oid),'occurrenceID','repeated_ID_distinct_photos',oid,'Retain all image records; use camera_id + ImageID for photo identity')
matches=[]
for o in obs:
    row=o['source_row'];e=ix[o['eventID']];r=rv[row]
    o['source_row_key']=f'mammal-occurrence-{row}';o['camera_id']=e['CameraID'];o['date_parsed']=parse_date(o['eventDate'])
    o['photo_key']=o['camera_id']+'/'+o['ImageID'];o['scientific_name_reviewed']=trim(o['ScientificName']);o['source_timestamp']=o['date_parsed']+'T'+o['OccurenceTimeStamp']
    if o['ScientificName']!=o['scientific_name_reviewed']:change('Associated Occurences',row,'ScientificName',o['ScientificName'],o['scientific_name_reviewed'],'Trim trailing whitespace in added field; identification unchanged')
    assert o['date_parsed']==e['date_parsed']
    assert o['decimalatitude']==e['latitude_reviewed'] and o['decimallongitdue']==e['longitude_reviewed']
    pp=[p for p in photos if p['camera_id']==o['camera_id'] and p['image_id']==o['ImageID']];assert len(pp)==1;p=pp[0]
    if not args.metadata_only:
        assert hashlib.sha256((IN/r['image_relative_path']).read_bytes()).hexdigest()==p['sha256']
    o['archive_image_member']=p['archive_member'];o['photo_match']='unique_camera_and_image_id';o['photo_viewed']=True
    o['photo_visible_group']=r['visible_broad_group'];o['photo_visible_animals']=int(r['visible_animals']);o['identification_basis']='Source identification retained; photo supports recorded broad animal group'
    # Source timestamps govern results. Small EXIF/write-time offsets are accepted.
    if r['time_check']=='possible_two_minute_transcription_keep_table':
        issue('Associated Occurences',row,'OccurenceTimeStamp','possible_time_transcription','Single reference image differs from table by about two minutes; same date and event','Keep table timestamp as requested; only revisit if timing analysis needs it. No correction field created')
    matches.append(dict(source_row=row,eventID=o['eventID'],camera_id=o['camera_id'],ImageID=o['ImageID'],photo_key=o['photo_key'],archive_member=p['archive_member'],photo_sha256=p['sha256'],visual_group=r['visible_broad_group'],visible_animals=int(r['visible_animals']),photo_viewed=True))
cells=[]
for (key,taxon),rr in __import__('itertools').groupby(sorted(obs,key=lambda o:(o['eventID'],o['scientific_name_reviewed'])),key=lambda o:(o['eventID'],o['scientific_name_reviewed'])):
    rr=list(rr);e=ix[key]
    cells.append(dict(eventID=key,camera_id=e['CameraID'],site_reported=e['site_reported'],date=e['date_parsed'],reported_taxon=taxon,detected=True,referenced_image_rows=len(rr),max_animals_in_one_referenced_image=max(o['photo_visible_animals'] for o in rr),source_rows=';'.join(str(o['source_row']) for o in rr)))
summary=[]
for cam in sorted({e['CameraID'] for e in events}):
    ee=[e for e in events if e['CameraID']==cam];oo=[o for o in obs if o['camera_id']==cam]
    nom=sum((efforts[e['eventID']] for e in ee),Fraction(0))
    summary.append(dict(camera_id=cam,site_reported=ee[0]['site_reported'],source_date_events=len(ee),referenced_image_rows=len(oo),archive_jpegs=sum(p['camera_id']==cam for p in photos),declared_camera_days_fraction=str(nom),declared_camera_days=float(nom),effective_camera_days=None,reported_taxa=';'.join(sorted({o['scientific_name_reviewed'] for o in oo})),max_animals_in_one_referenced_image=max(o['photo_visible_animals'] for o in oo)))
classes={i:cat for cat,ii in screen['categories_by_one_based_inventory_order'].items() for i in ii}
allphotos=[]
for i,p in enumerate(photos,1):
    match=[m for m in matches if m['camera_id']==p['camera_id'] and m['ImageID']==p['image_id']]
    allphotos.append(p|{'inventory_index':i,'thumbnail_reviewed':True,'screened_class':classes.get(i,'unresolved_at_thumbnail_no_absence_inference'),'referenced_in_workbook':bool(match),'source_rows':';'.join(str(m['source_row']) for m in match)})
collision_names={n for n,c in collections.Counter(p['image_id'] for p in photos).items() if c>1}
write('events_reviewed.csv',events);write('occurrences_reviewed.csv',obs);write('referenced_photo_matches.csv',matches)
write('event_taxon_detections.csv',cells);write('camera_summary.csv',summary);write('archive_screening_inventory.csv',allphotos)
write('image_names_reused_across_cameras.csv',[p for p in allphotos if p['image_id'] in collision_names])
write('issues.csv',issues);write('changes.csv',changes)
write('additional_image_review_queue.csv',[p for p in allphotos if not p['referenced_in_workbook']])
assert len({o['photo_key'] for o in obs})==19
assert len([k for k,n in duplicates.items() if n>1])==3
assert sum(len([o for o in obs if o['eventID']==e['eventID']]) for e in events)==19
assert collections.Counter(o['scientific_name_reviewed'] for o in obs)=={'Cervus elaphus':15,'Sciurus vulgaris':3,'Felis catus':1}
assert len(cells)==9 and sum(c['referenced_image_rows'] for c in cells)==19
assert len([e for e in events if e['referenced_image_rows']==0])==2
assert sum(efforts.values(),Fraction(0))==Fraction(13,2)
assert len(set(p['sha256'] for p in photos))==185
validation={'event_rows':9,'occurrence_rows':19,'distinct_camera_image_keys':19,'archived_19_photo_review_annotations_available':True,'raw_photo_bytes_checked_this_run':not args.metadata_only,'repeated_occurrenceID_groups':3,'camera_taxon_date_detection_cells':9,'date_events_with_table_records':7,'date_events_without_table_records_not_absences':2,'source_label_image_rows':dict(collections.Counter(o['scientific_name_reviewed'] for o in obs)),'archive_jpegs':185,'all_archive_jpegs_thumbnail_screened':True,'archive_jpegs_not_referenced_in_table':166,'declared_camera_days_only':6.5,'effective_effort_available':False,'source_timestamps_retained':True,'timestamp_correction_fields_created':False,'small_second_offsets_accepted':True,'source_workbook_unchanged':hashlib.sha256((IN/'mammal.xlsx').read_bytes()).hexdigest()==manifest['workbook_hash'],'historical_photograph_CRC_result':manifest['crc_test_passed']}
assert validation['source_workbook_unchanged']
(OUT/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
hashes={str(p.relative_to(IN)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(IN.rglob('*')) if p.is_file()}
(OUT/'input_sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
ee=sorted(events,key=lambda e:(e['CameraID'],e['date_parsed']));taxa=['Cervus elaphus','Sciurus vulgaris','Felis catus']
arr=np.full((len(ee),3),np.nan)
for i,e in enumerate(ee):
    for j,t in enumerate(taxa):
        cc=[c for c in cells if c['eventID']==e['eventID'] and c['reported_taxon']==t]
        if cc:arr[i,j]=cc[0]['referenced_image_rows']
fig,ax=plt.subplots(figsize=(9.4,6.5));cmap=plt.get_cmap('Blues').copy();cmap.set_bad('#eceeef')
ax.imshow(np.ma.masked_invalid(arr),cmap=cmap,vmin=0,vmax=4,aspect='auto')
ax.set_xticks(range(3),['Red deer','Red squirrel','Domestic cat'])
ax.set_yticks(range(9),[f'{e["CameraID"]}  {e["date_parsed"][5:]}  ({"N" if e["site_reported"]=="North Hill" else "S"})' for e in ee])
for i in range(9):
    for j in range(3):
        if not np.isnan(arr[i,j]):ax.text(j,i,str(int(arr[i,j])),ha='center',va='center',color='white' if arr[i,j]>=3 else '#172c43',fontweight='bold',fontsize=12)
ax.set_xticks(np.arange(-.5,3,1),minor=True);ax.set_yticks(np.arange(-.5,9,1),minor=True);ax.grid(which='minor',color='white',linewidth=2);ax.tick_params(which='both',length=0,pad=8)
for sp in ax.spines.values():sp.set_visible(False)
fig.suptitle('Camera records in the submitted table',x=.03,y=.97,ha='left',fontsize=15,fontweight='bold')
fig.text(.03,.91,'19 table-referenced photograph records | 3 cameras | 13–16 September 2026',fontsize=11,color='#42515f')
fig.subplots_adjust(left=.28,right=.97,top=.85,bottom=.22)
fig.text(.03,.12,'Numbers count table-referenced photographs, not independent animals or capture rates.',fontsize=9)
fig.text(.03,.085,'Grey: no named table entry. This is not confirmed absence. The archive contains 185 photos.',fontsize=9)
fig.text(.03,.05,'Source identifications retained. Camera 3 has several views; exact positions and active durations remain unresolved.',fontsize=9)
fig.savefig(OUT/'camera_table_records.png',dpi=180);fig.savefig(OUT/'camera_table_records.pdf',metadata={'CreationDate':None});plt.close(fig)
print(json.dumps(validation))
