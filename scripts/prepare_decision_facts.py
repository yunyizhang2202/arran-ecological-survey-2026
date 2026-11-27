"""D27-1/2/3 source-linked facts only; no ecological ranking or source edits.

python scripts/prepare_decision_facts.py --font-dir /path/to/genuine/TNR
Needs openpyxl, reportlab, pypdf, fontTools and the QGIS Python interpreter.
The QGIS subprocess reads the boundary GPKG via SQLite mode=ro.
Run after prepare_review.py if rebuilding the original 20-number index.
"""
from pathlib import Path
import argparse
import collections
import csv
import hashlib
import json
import os
import subprocess
import warnings
from functools import partial
from xml.sax.saxutils import escape
import openpyxl
from fontTools.ttLib import TTFont as FontInfo
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/report_preparation'
DAY = '2026-11-27'
BASE = '0694eb5d952fe156e74fa96885dffcc8448000db'
def read(path, delimiter=','):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=delimiter))
def write(name, rows, fields=None):
    with (OUT / f'{name}_{DAY}.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(rows)
def digest(path): return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
def unique(values): return ' | '.join(dict.fromkeys(str(x) for x in values if str(x)))
def rawrow(book, sheet, row):
    s = book[sheet]
    return {str(k.value).strip(): v.value for k, v in zip(s[1], s[int(row)]) if k.value is not None}
def text(value): return '' if value is None else str(value).strip()

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--font-dir', type=Path, default=Path.home()/'.local/share/fonts/ArranCoreFonts')
parser.add_argument('--qgis-python', default='/usr/bin/python3')
args = parser.parse_args()
OUT.mkdir(exist_ok=True, parents=True)
protected = [str(p.relative_to(ROOT)) for p in (ROOT/'data/raw').glob('*.xlsx')]
protected += ['mapping/phase1_working/Arran_Phase1_Working.qgz',
              'mapping/report_candidates/Arran_Report_Candidates.qgz',
              'mapping/report_candidates/exports/C1_Habitat_Evidence.pdf',
              'mapping/report_candidates/exports/C2_Management_Access.pdf',
              'mapping/vegetation/data/arran_vegetation.gpkg',
              'mapping/phase1_working/data/phase1_working.gpkg',
              'mapping/management_and_coverage/data/management_and_coverage.gpkg']
before = {p: digest(p) for p in protected}
subprocess.run([args.qgis_python, str(ROOT/'scripts/check_decision_locations.py')],
               env=dict(os.environ, QT_QPA_PLATFORM='offscreen'), check=True)
spatial = read(f'results/report_preparation/source_location_boundary_checks_{DAY}.csv')
distance = {(x['source_location_key'], x['plot']): x for x in spatial}
occ = read('results/current/birds_bats/occurrences.csv')
events = {x['eventID']: x for x in read('results/current/birds_bats/event_inventory.csv')}
loc = {x['record_id']: x for x in read('mapping/management_and_coverage/tables/survey_event_location_inventory.csv')}
photos = read('results/current/mammal/photo_occurrence_records.csv')
camera = {x['eventID']: x for x in read('results/current/mammal/events.csv')}
veg = read('mapping/vegetation/tables/vegetation_occurrences_prepared.csv')
points = {x['point_id']: x for x in read('mapping/vegetation/tables/vegetation_positions_spatial_checked.csv')}
notes = {x['point_id']: x for x in read('mapping/phase1_working/tables/target_note_index.csv')}
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    mammal_book = openpyxl.load_workbook(ROOT/'data/raw/mammals.xlsx', data_only=True)
    plant_book = openpyxl.load_workbook(ROOT/'data/raw/vegetation.xlsx', data_only=True)
raw_birds = read('data/raw_snapshots/bird_bat_online_2026-11-26/Associated_Occurrences.tsv', '\t')
raw_events = read('data/raw_snapshots/bird_bat_online_2026-11-26/Sampling_Events.tsv', '\t')
links = []
def link(id, x, method):
    if method in ('point_count', 'automatic_acoustic'):
        e = events[x['eventID']]; g = loc[x['eventID']]
        source = x['source_file']; site = {'NS':'North','SS':'South'}[e['site']]
        raw = raw_birds[int(x['source_row'])-2]
        assert text(raw['eventID']) == x['eventID']
        assert text(raw['scientificName']) == x['taxon_label']
        assert text(raw['occurrenceStatus']) == x['occurrenceStatus']
        assert text(raw_events[int(e['source_event_row'])-2]['eventID']) == e['eventID']
        row = dict(evidence_id=id, method=method, source_file=source,
                   source_sheet=x['source_sheet'], source_row=x['source_row'], eventID=x['eventID'],
                   source_event_row=e['source_event_row'], occurrenceID=x['occurrenceID'],
                   taxon_label_source=x['scientificName'], status_source=x['occurrenceStatus'],
                   quantity_source=x['organismQuantity'], quantity_unit_source=x['organismQuantityType'],
                   site_reported=site, station=e['station'], date=e['event_date'], photo_reference='',
                   latitude=g['latitude'], longitude=g['longitude'], coordinate_plot=g['coordinate_plot'],
                   location_type='Observer/count station; not bird location' if method=='point_count' else 'Converted recording address; not animal/device identity',
                   behavior_source='Unknown; no behavior/distance/direction supplied in occurrence table',
                   plot_use_evidence='Unknown: observer/recorder position does not locate the bird',
                   breeding_nest_evidence='Unknown; no breeding or nest evidence supplied',
                   id_review='Source label checked; no original observation/audio re-identification',
                   independence_limit='Repeated visits/periods may repeat individuals; no total individual abundance',
                   effective_effort='Unknown; nominal protocol retained in source event table')
    elif method == 'camera_photo_reference':
        e = camera[x['eventID']]; raw=rawrow(mammal_book,x['source_sheet'],x['source_row'])
        assert text(raw['eventID'])==x['eventID'] and text(raw['ImageID'])==x['ImageID']
        assert text(raw['ScientificName'])==x['taxon_label']
        g = loc[x['eventID']]; unresolved=x['camera_id']=='Camera3'
        row = dict(evidence_id=id,method=method,source_file='data/raw/mammals.xlsx',
                   source_sheet=x['source_sheet'],source_row=x['source_row'],eventID=x['eventID'],
                   source_event_row=e['source_row'],occurrenceID=x['occurrenceID'],
                   taxon_label_source=x['ScientificName'],status_source='No separate occurrenceStatus field',
                   quantity_source=x['QuantityIndividuals'],quantity_unit_source='Reported animals in this photograph',
                   site_reported=e['site'],station=x['camera_id'],date=e['date_analysis'],photo_reference=x['photo_key'],
                   latitude='' if unresolved else e['latitude_analysis'],longitude='' if unresolved else e['longitude_analysis'],
                   coordinate_plot='Unresolved Camera3 position' if unresolved else g['coordinate_plot'],
                   location_type='Camera source position; column-order repair only; Camera3 unresolved',
                   behavior_source=f"{x['DayOrNight']}; {x['OccurenceTimeStamp']}; habitat label: {x['HabitatType']}; event note: {e['LocationNotes']}",
                   plot_use_evidence='Unknown: Camera1/2 source coordinates outside both supplied plots; Camera3 unresolved',
                   breeding_nest_evidence='Unknown; no breeding/nest evidence supplied',
                   id_review='Workbook label and image reference checked; original photograph not supplied in current repository',
                   independence_limit='Photographs may repeat animals; duplicated occurrenceIDs retained; camera+ImageID is reference key',
                   effective_effort='Unknown; nominal days are not effective operation')
    else:
        assert method=='incidental_vegetation_note'
        raw=rawrow(plant_book,x['source_sheet'],x['source_row'])
        assert text(raw['TargetNotes'])==x['target_note']
        row = dict(evidence_id=id,method=method,source_file='data/raw/vegetation.xlsx',source_sheet=x['source_sheet'],
                   source_row=x['source_row'],eventID=x['eventID'],source_event_row='',occurrenceID=x['occurrenceID'],
                   taxon_label_source=x['target_note'],status_source='Incidental target note; not bird occurrenceStatus',
                   quantity_source='',quantity_unit_source='No count supplied',site_reported=x['site'],station='S23 / TN27',
                   date=x['date_2026'],photo_reference='',latitude=x['latitude'],longitude=x['longitude'],coordinate_plot='South',
                   location_type='Vegetation record position; not bird location',behavior_source=x['target_note'],
                   plot_use_evidence='Unknown: incidental sighting lacks bird position, distance and behavior',
                   breeding_nest_evidence='Unknown; no breeding/nest evidence supplied',
                   id_review='Literal Golden Eagle note retained; not a scientific-name record or re-identification',
                   independence_limit='Not pooled with North point count; independence unknown',effective_effort='Incidental observation; bird effort not defined')
    links.append(row)

groups=[('A27-01','Cervus elaphus','Red deer','camera_photo_reference'),
        ('A27-02','Sciurus vulgaris','Red squirrel','camera_photo_reference'),
        ('A27-03','Anthus pratensis','Meadow pipit','point_count'),
        ('A27-04','Saxicola rubicola','Stonechat','point_count'),
        ('A27-05','Aquila chrysaetos','Golden eagle','point_count'),
        ('A27-06','Numenius arquata','Curlew','point_count')]
for id,taxon,common,method in groups:
    rows=[x for x in (photos if method=='camera_photo_reference' else occ)
          if x['taxon_label']==taxon and (method=='camera_photo_reference' or
             (x['method']=='point_count' and x['status_analysis']=='present'))]
    for x in rows:link(id,x,method)
eagle_notes=[x for x in veg if x['target_note']=='Golden Eagle spotted']
assert len(eagle_notes)==1 and eagle_notes[0]['source_row']=='89'
link('A27-07',eagle_notes[0],'incidental_vegetation_note')
for x in occ:
    if x['method']=='audio_bird' and x['taxon_label'] in {g[1] for g in groups[2:]}:
        link('A27-08',x,'automatic_acoustic')
assert len(links)==34
byid={id:[x for x in links if x['evidence_id']==id] for id in ['A27-0'+str(i) for i in range(1,9)]}
assert len(byid['A27-03'])==5 and {x['station'] for x in byid['A27-03']}=={'N1','N2','N3','S2'}
assert {(x['site_reported'],x['station'],x['source_row']) for x in byid['A27-05']}=={('North','N3','64')}
assert len(byid['A27-02'])==3 and len({x['eventID'] for x in byid['A27-02']})==2
assert len(byid['A27-08'])==7 and all(x['status_source']=='1' for x in byid['A27-08'])
assert collections.Counter(x['site_reported'] for x in byid['A27-01'])=={'North Hill':14,'South Hill':1}
assert max(float(x['quantity_source']) for x in byid['A27-01'])==2
assert {x['date'] for x in byid['A27-02']}=={'2026-09-15','2026-09-16'}
assert {x['station'] for x in byid['A27-02']}=={'Camera1'}
assert [(x['station'],x['source_row']) for x in byid['A27-04']]==[('N1','17')]
assert [(x['station'],x['source_row']) for x in byid['A27-06']]==[('N1','7')]
assert collections.Counter((x['taxon_label_source'].strip(),x['site_reported']) for x in byid['A27-08'])=={
    ('Anthus pratensis','South'):3,('Saxicola rubicola','North'):2,('Saxicola rubicola','South'):2}
assert all(distance[('Camera1',s)]['inside']=='False' for s in ('North','South'))
assert distance[('Camera1','North')]['distance_m']=='347.06' and distance[('Camera1','South')]['distance_m']=='89.34'
write('animal_source_links',links)
facts={
 'A27-01':('15 photograph references; 14 North-labelled, one South-labelled; maximum reported in one photo: 2.',
            'Camera1/2 outside supplied plots; Camera3 unresolved. No deer density, plot use, or attribution of plant browsing to deer.'),
 'A27-02':('3 photograph references at Camera1 on 15 and 16 Sep; two camera-date events; source Woodland label.',
            'Camera1 is 347.06 m from North and 89.34 m from South boundary, outside both. Surrounding-context record; no in-plot use, breeding or 3-animal claim.'),
 'A27-03':('5 positive point-count visits: North N1, N2, N3 twice; South S2. Four stations on 14-15 Sep.',
            'Visit positives may repeat birds. Stations are observer locations; no bird positions, plot dependence or breeding evidence.'),
 'A27-04':('One positive point-count visit: North N1, 14 Sep; source reported quantity 2.',
            'One source visit; no behavior or bird position. Source identification not independently reviewed.'),
 'A27-05':('One positive point-count visit: North N3, 15 Sep afternoon, BBS-PC-159-7, source row 64.',
            'North assignment comes from event/station join, not date. No behavior, flight path, bird position or nest evidence.'),
 'A27-06':('One positive point-count visit: North N1, 14 Sep, BBS-PC-149-1, source row 7.',
            'No bird position, behavior, breeding or regular-use evidence. Source label is retained without re-identification.'),
 'A27-07':('Golden Eagle spotted: South vegetation S23 / TN27, source row 89, source date 13 Sep.',
            'Incidental common-name note, separate from North bird count. Vegetation position is not an eagle location; no count, behavior or nest supplied.'),
 'A27-08':('7 positive automatic taxon-event cells: meadow pipit 3 South; stonechat 2 North and 2 South.',
            'Unreviewed acoustic predictions, separate from manual observations. Not independent animals; effective duration and raw-audio validation unknown.')}
register=[]
for id, rows in byid.items():
    first=rows[0]
    register.append(dict(evidence_id=id,focus=next((g[2] for g in groups if g[0]==id),
                         'Golden eagle incidental note' if id=='A27-07' else 'Focal automatic acoustic labels'),
                         taxon_label_source=unique(x['taxon_label_source'] for x in rows),method=first['method'],
                         source_file=unique(x['source_file'] for x in rows),source_sheet=unique(x['source_sheet'] for x in rows),
                         source_rows=unique(x['source_row'] for x in rows),photo_references=unique(x['photo_reference'] for x in rows),
                         eventIDs=unique(x['eventID'] for x in rows),sites_reported=unique(x['site_reported'] for x in rows),
                         stations=unique(x['station'] for x in rows),dates=unique(x['date'] for x in rows),
                         location_type=first['location_type'],behavior_notes=unique(x['behavior_source'] for x in rows),
                         plot_use_evidence=first['plot_use_evidence'],breeding_nest_evidence=first['breeding_nest_evidence'],
                         source_reference_count=len(rows),event_count=len({x['eventID'] for x in rows}),
                         independent_animal_count='Unknown',identification_review=first['id_review'],
                         independence_limit=first['independence_limit'],effective_effort=first['effective_effort'],
                         supported_fact=facts[id][0],still_unknown_or_not_supported=facts[id][1],
                         source_version='24-Nov complete mammal/vegetation XLSX; 26-Nov bird/bat online cell extract; no 27-Nov external refresh'))
write('animal_evidence_register',register)

# Six source-linked fact rows; original twelve-row scenario matrix is never edited.
specs=[
 ('N-0','North','Low-intervention reference',['N03','N09','N13','N14','N17','N20'],['A27-01','A27-02','A27-03','A27-04','A27-05','A27-06','A27-08'],
  'N03/TN02 soft-rush understory contrasts with N14/TN08 no understory; N13/TN07 woodland source label; N17/TN10 heath/bog mosaic, bare peat, wool and deer-disturbance notes. N20/TN11 deer scat note.',
  'Existing management history, persistence of impacts, baseline change and recipient condition unknown. Reference means record management, not assume no management.'),
 ('N-1','North','Local woody-regeneration support',['N09','N13','N17','N20'],['A27-01','A27-02','A27-03','A27-04','A27-05','A27-06','A27-08'],
  'N13/TN07 records trees/beech and woodland; N17/TN10 and N20/TN11 record herbivore-related signs; N09/TN04 and N17/TN10 mention rhododendron. Signs do not identify the cause of seedling failure.',
  'No measured seed supply, seedling survival, browsing fraction, deer/sheep attribution or treatment response. No whole-plot woody-suitability inference.'),
 ('N-2','North','Open/wet habitat protection',['N03','N09','N14','N17','N20'],['A27-01','A27-03','A27-04','A27-05','A27-06','A27-08'],
  'N17/TN10 records heath/bog mosaic and bare peat; N03/TN02 and N14/TN08 contrast in bracken understory. Five meadow-pipit visits overall include four North visits; other focal manual labels are at North observer stations.',
  'Peat depth, hydrological condition, bare-peat cause, animal positions, plot dependence and nesting unknown. Pond dips do not diagnose a water-table mechanism.'),
 ('S-0','South','Low-intervention reference',['S05','S12','S13','S23','S29','S32','S33','S43','S47','S52','S53','S54'],['A27-01','A27-02','A27-03','A27-07','A27-08'],
  'S12/TN19 and S13/TN20 note grazed hawthorn; S53/TN47 hawthorn appears ungrazed beside a garden; S05/TN16, S29/TN29 and S43/TN37 wet habitat notes. S32/TN30 and S47/TN41 deer/sheep signs coexist.',
  'Historical management and trajectories unknown. Garden influence prevents treating S53 as a natural grazing-control experiment; no plot ranking from note frequency.'),
 ('S-1','South','Local woody-regeneration support',['S12','S13','S32','S33','S36','S39','S44','S47','S52','S53','S54'],['A27-01','A27-02','A27-03','A27-07','A27-08'],
  'Grazed hawthorn source rows: S12 row14, S13 row38; additional S36/S39/S44 notes. S53 row56 appears ungrazed; row55 warns of garden influence. S33/TN31 broadleaved woodland. Deer and sheep signs are both reported; S52/TN46 and S54/TN48 mention sheep.',
  'Cause, repeated damage fraction, establishment constraints, seed source and response to exclusion unknown. Red-squirrel Camera1 outside both plots cannot establish South woodland occupancy.'),
 ('S-2','South','Open/wet habitat protection',['S05','S23','S29','S32','S43','S47','S52','S54'],['A27-01','A27-03','A27-07','A27-08'],
  'S05/TN16 inundated areas/puddles; S29/TN29 and S43/TN37 wet-modified-bog labels; seven separate Bog Phase1 plant sites support the provisional wet complex. South S2 has one positive manual meadow-pipit visit. TN27 eagle note is incidental.',
  'No measured peat condition or drainage cause, bird-use extent, nests, treatment benefit or visitor pressure. Wet-patch outline is not a hydrological boundary.')]
matrix={x['strategy_id']:x for x in read('report/references/snapshot_2026-11-26/Arran_Site_Strategy_Matrix.csv')}
sitefacts=[]; plantlinks=[]; crosswalk=[]
for sid,site,label,pids,aids,direct,unknown in specs:
    assert sid in matrix and matrix[sid]['site']==site
    selected=[notes[p] for p in pids]
    for p in pids:
        # Exact source sheet/row links from the prepared position, never nearest-point transfer.
        keys={tuple(part.rsplit(':',1)) for part in points[p]['source_rows'].split(' | ')}
        for x in veg:
            if (x['source_sheet'],x['source_row']) not in keys:continue
            raw=rawrow(plant_book,x['source_sheet'],x['source_row'])
            assert text(raw['scientificName'])==x['scientificName']
            assert text(raw['TargetNotes'])==x['target_note']
            plantlinks.append(dict(strategy_id=sid,point_id=p,note_id=notes[p]['note_id'],
                source_file='data/raw/vegetation.xlsx',source_sheet=x['source_sheet'],source_row=x['source_row'],
                eventID=x['eventID'],date_source=x['date_source'],date_2026=x['date_2026'],
                scientificName_source=x['scientificName'],target_note_source=x['target_note'],
                habitat_label_source=x['habitat_source'],phase1_label_source=x['phase1_source'],dafor_source=x['dafor'],
                coordinate_plot_check=unique(z['plot'] for z in spatial if z['source_location_key']==p and z['inside']=='True') or 'Outside supplied polygons',
                interpretation='Record at source position; not extent, independent quadrat, animal habitat assignment or causal impact'))
    code='NS' if site=='North' else 'SS'
    pcs=[x for x in events.values() if x['method']=='point_count' and x['site']==code]
    au=collections.Counter(x['method'] for x in events.values() if x['site']==code and x['method']!='point_count')
    insects=[x for x in read('results/current/insect/events.csv') if x['site']==code]
    bog=collections.Counter(x['method'] for x in read('results/current/bog/events.csv') if x['site']==code)
    cam=[x for x in camera.values() if x['site']==site+' Hill']
    coverage=f"{len(pcs)} point-count visits; {au['audio_bird']} bird-audio and {au['audio_bat']} bat-audio events; {sum(x['method']!='moth_trap' for x in insects)} non-moth insect events (woodland branch-beating distinct from sweep-netting), {sum(x['method']=='moth_trap' for x in insects)} moth trap-night; {dict(bog)} separate aquatic/Phase1 sites; {len(cam)} source-labelled camera-date events. Units not pooled; effective effort unknown."
    sitefacts.append(dict(strategy_id=sid,site=site,alternative=label,original_strategy_label=matrix[sid]['strategy'],
        vegetation_point_ids=' | '.join(pids),target_note_ids=unique(x['note_id'] for x in selected),
        vegetation_source_rows=unique(x['source_rows'] for x in selected),animal_evidence_ids=' | '.join(aids),
        direct_field_facts=direct,
        map_interpretation=('N-B01 bracken candidate; N-M01/N-M02 mixed; N-W01 unresolved woody envelope; N13 field label retained.' if site=='North' else
                            'S-W01 A1.1 candidate; S-M01 mixed; S-BG01 E1.7 candidate, six of seven Bog Phase1 points inside and BP2 ~17 m outside.'),
        map_limit='All boundaries provisional and low confidence; no verified area, animal range or intervention boundary.',
        method_coverage=coverage,
        method_sources='results/current/birds_bats/event_inventory.csv | results/current/insect/events.csv | results/current/bog/events.csv | results/current/mammal/events.csv | mapping/management_and_coverage/tables/method_effort_and_completeness.csv',
        access_sources='mapping/management_and_coverage/tables/route_plot_relationships.csv | mapping/vegetation_field_evidence/source_manifest.json | mapping/management_and_coverage/exports/Arran_Management_and_Access.pdf',
        access_facts=('AR12 473.67 m and AR13 road 280.26 m intersect supplied North polygon; geometry only.' if site=='North' else
                     'No adopted-core-route intersection with supplied South polygon; A1/A2 group-reported field entry and stream/access sketches do not imply no access or legal rights.'),
        rhododendron_condition='Source labels/notes retained, including genus-only Rhododendron and an unverified invasive label. Identity, extent and response not established; control conditional.',
        bracken_condition='Source structures and accessible sampling differ; do not infer blanket clearance benefit or transfer nearby plant habitat to other methods.',
        animal_location_condition='Camera1/2 outside supplied plots; Camera3 unresolved. Bird stations and TN27 vegetation point are not bird locations; North/South source labels retained.',
        still_unknown=unknown,
        evaluation_status='Fact base only; ecological significance, geographic value and site/action ranking not assessed.',
        source_version='Main 0694eb5; 24-Nov complete XLSX, 26-Nov bird/insect extracts and accepted address package v1; 25-Nov imagery/route acquisition; no new 27-Nov external data'))
write('site_strategy_factbase',sitefacts)
write('site_strategy_source_links',plantlinks)
for p in dict.fromkeys(p for s in specs for p in s[3]):
    n=notes[p];pos=points[p]
    shownC1=p in ['N08','N13','S33']
    shownC2=any(x['point_id']==p for x in read('mapping/management_and_coverage/tables/management_evidence.csv'))
    crosswalk.append(dict(source_id=p+' / '+n['note_id'],source_type='Vegetation/target note',site=n['site'],
        latitude=pos['latitude'],longitude=pos['longitude'],
        C1='Selected labelled support point' if shownC1 else 'Detailed field point in appendix, not selected C1 support',
        C2='Combined evidence-position symbol; point ID in detailed management atlas' if shownC2 else 'Not a selected management-position symbol',
        exact_locator='mapping/phase1_working/exports/Arran_Phase1_Working_Maps_and_Notes.pdf; mapping/management_and_coverage/exports/Arran_Management_and_Access.pdf; target_note_index.csv; source_location_boundary_checks_2026-11-27.csv',
        decision='No correction: selected support and simplified labels are explicitly declared; use exact source ID/coordinates in table, not infer extent.'))
for id,rows in byid.items():
    crosswalk.append(dict(source_id=id,source_type=rows[0]['method'],site=unique(x['site_reported'] for x in rows),
        latitude='See per-source animal_source_links',longitude='See per-source animal_source_links',
        C1='Habitat context only; not an animal survey-location map',C2='Management/access context only; no animal distribution implied',
        exact_locator='mapping/management_and_coverage/exports/Arran_Survey_Locations.pdf; animal_source_links_2026-11-27.csv',
        decision='No animal points/ranges added. Camera1/2 outside supplied plots; Camera3 unresolved; bird position unknown.'))
write('figure_evidence_crosswalk',crosswalk)

# Append only: preserve every pre-existing index row and its values.
index_path='mapping/report_candidates/core_numbers_and_sources.csv'
index=read(index_path); old=[x for x in index if not x['evidence_id'].startswith('D27-')]
new=[]
for n,measure,north,south,total,unit,scope,selector,support,limit in [
 ('01','Manual meadow-pipit positive visits',4,1,5,'positive point-count visit','12 visits overall; repeated North N3 retained','A27-03','Source-labelled detections at four observer stations','Not five independent birds, breeding evidence or plot dependence'),
 ('02','Manual stonechat positive visits',1,0,1,'positive point-count visit','Focal source-label screening; zero South means no positive row in this subset','A27-04','One North N1 manual visit','Zero subset entries is not species absence; automatic labels separate'),
 ('03','Manual golden-eagle positive visits',1,0,1,'positive point-count visit','North N3 BBS-PC-159-7; source row64','A27-05','Correct station/event assignment','No flight path, bird location, nesting or regular use'),
 ('04','Manual curlew positive visits',1,0,1,'positive point-count visit','North N1 BBS-PC-149-1; source row7','A27-06','Literal Numenius arquata manual label','No breeding, bird location or regular-use claim'),
 ('05','Red-squirrel photograph references',3,0,3,'camera+image reference','North-labelled Camera1; two dates; outside BOTH supplied plots','A27-02','Surrounding-context record at Camera1','Not three animals, North plot occupancy or South plot occupancy'),
 ('06','Red-deer photograph references',14,1,15,'camera+image reference','Source slope labels; Camera1/2 outside polygons; Camera3 unresolved','A27-01','Workbook photograph references','Not animal abundance, effective rate or attribution of browsed stems'),
 ('07','Focal automatic positive taxon-event cells',2,5,7,'automatic taxon-event cell','Stonechat 2N+2S; meadow pipit3S; separate from human labels','A27-08','Current status1 prediction cells','No raw-audio validation, independent animal count or pooled manual total'),
 ('08','South incidental eagle target note',0,1,1,'literal source-note row','South S23/TN27 source89 dated13Sep; not pooled with manual point-count row64','A27-07','Golden Eagle spotted note at vegetation record','Not scientific-name bird record, bird position or independent second bird')]:
    new.append(dict(evidence_id='D27-'+n,measure=measure,North=str(north),South=str(south),overall=str(total),unit=unit,
        denominator_or_scope=scope,source_path=f'results/report_preparation/animal_source_links_{DAY}.csv',source_selector=selector,
        input_version='24-Nov mammal/vegetation XLSX; 26-Nov bird/bat online values; no27-Nov external refresh',
        supports=support,does_not_support=limit,candidate_use='Animal/method facts table; C1/C2 context, no new animal map'))
with (ROOT/index_path).open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(index[0]),lineterminator='\n');w.writeheader();w.writerows(old+new)
assert read(index_path)[:len(old)]==old

# Compact one-page A4 review. Fail on substituted font identity.
font_evidence=[]
for name,file,ps in [('TNR','Times.TTF','TimesNewRomanPSMT'),('TNRB','Timesbd.TTF','TimesNewRomanPS-BoldMT')]:
    p=args.font_dir/file; info=FontInfo(p)
    assert info['name'].getDebugName(6)==ps, (p,'Not genuine TNR')
    pdfmetrics.registerFont(TTFont(name,str(p)))
    font_evidence.append(dict(postscript_name=ps,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
style=ParagraphStyle('body',fontName='TNR',fontSize=10,leading=12.1,textColor=colors.HexColor('#17242a'))
head=ParagraphStyle('head',parent=style,fontName='TNRB',fontSize=17,leading=19)
small=ParagraphStyle('small',parent=style,fontSize=9.5,leading=11.4)
bold=ParagraphStyle('bold',parent=style,fontName='TNRB')
P=lambda s,st=style:Paragraph(escape(s).replace('\n','<br/>'),st)
compact=[]
short=[('Red deer','Camera references'),('Red squirrel','Camera references'),('Meadow pipit','Manual point counts'),
       ('Stonechat','Manual point count'),('Golden eagle','Manual point count'),('Curlew','Manual point count'),
       ('Golden Eagle note','Incidental vegetation note'),('Pipit / stonechat','Automatic acoustic labels')]
for i,r in enumerate(register):
    compact.append(dict(evidence_id=r['evidence_id'],focus=short[i][0],method=short[i][1],
                        recorded_fact=r['supported_fact'],interpretation_limit=r['still_unknown_or_not_supported'],
                        source_locator='Source rows '+r['source_rows']+'; detail in animal_source_links_'+DAY+'.csv'))
write('animal_method_facts',compact)
pdf=OUT/f'Arran_Animal_Baseline_Review_{DAY}.pdf'
story=[P('Arran | Focal animal evidence',head),Spacer(1,5),
       P('27 November 2026 | Source-linked review table, not a submitted report. Manual labels, photograph references and automatic predictions remain separate.',small),Spacer(1,9)]
table=[[P('Focus / method',bold),P('Recorded fact',bold),P('Limits that affect interpretation',bold)]]
for x in compact:
    table.append([P(x['evidence_id']+'\n'+x['focus']+'\n'+x['method']),P(x['recorded_fact']),P(x['interpretation_limit'])])
t=Table(table,colWidths=[100,197,226],hAlign='LEFT')
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8edec')),('VALIGN',(0,0),(-1,-1),'TOP'),
    ('LINEBELOW',(0,0),(-1,0),0.7,colors.HexColor('#6c7e7a')),('LINEBELOW',(0,1),(-1,-1),0.3,colors.HexColor('#c1cbc8')),
    ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story += [t,Spacer(1,9),P('Method context: 12 point-count visits at six stations; 9 camera-date events across 3 camera IDs; 32 bird-audio and 21 bat-audio events. These units are not pooled. Effective acoustic/camera effort and independent animal totals remain unknown.',small),Spacer(1,5),
 P('Traceability: animal_source_links_2026-11-27.csv holds all 34 source links, event joins, dates and coordinates. Source versions: 24-Nov complete mammal/vegetation workbooks; 26-Nov bird/bat online values. No new external-source check on 27 Nov. No original focal photos/audio in the current repository; source labels were checked, not independently re-identified.',small),Spacer(1,5),
 P('Map use: C1 provides provisional habitat context; C2 provides management/access context. Use the existing survey-location and management atlases for exact source positions. No animal range, nesting area, disturbance buffer or verified intervention boundary is inferred.',small)]
SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=36,rightMargin=36,topMargin=29,bottomMargin=29,
                  title='Arran focal animal evidence | 27 November 2026',author='Arran data preparation',invariant=1).build(
                      story,canvasmaker=partial(Canvas,initialFontName='TNR'))
reader=PdfReader(pdf);assert len(reader.pages)==1,'Review must be one A4 page'
rendered_fonts=[]
def check_font(t,cm,tm,font,size):
    if t.strip():
        name=str(font['/BaseFont'])
        assert 'TimesNewRomanPS' in name
        descriptor=font['/FontDescriptor'].get_object()
        assert '/FontFile2' in descriptor
        rendered_fonts.append((name,float(size)))
reader.pages[0].extract_text(visitor_text=check_font)
assert min(size for name,size in rendered_fonts)==9.5
assert all(digest(p)==before[p] for p in protected),'Protected source/map changed'
used=['results/current/birds_bats/occurrences.csv','results/current/birds_bats/event_inventory.csv',
      'results/current/mammal/photo_occurrence_records.csv','results/current/mammal/events.csv',
      'mapping/vegetation/tables/vegetation_occurrences_prepared.csv','mapping/phase1_working/tables/target_note_index.csv',
      'mapping/vegetation/tables/vegetation_positions_spatial_checked.csv',
      'report/references/snapshot_2026-11-26/Arran_Site_Strategy_Matrix.csv',
      'mapping/management_and_coverage/tables/survey_event_location_inventory.csv',
      'mapping/management_and_coverage/tables/route_plot_relationships.csv',
      'data/raw_snapshots/bird_bat_online_2026-11-26/Associated_Occurrences.tsv',
      'data/raw_snapshots/bird_bat_online_2026-11-26/Sampling_Events.tsv']
checks=dict(dispatch_key='ARRAN-DISPATCH-2026-11-27-EVIDENCE-TO-DECISION',baseline_main=BASE,
    external_source_refresh=False,source_label_reidentification=False,animal_register_entries=len(register),
    animal_source_links=len(links),site_strategy_rows=len(sitefacts),site_strategy_source_links=len(plantlinks),
    source_ids_verified_against_raw=True,meadow_pipit_positive_visits=5,meadow_pipit_stations=4,
    golden_eagle_manual_site='North N3; source64',eagle_incidental_note='South S23/TN27; source89; 13Sep',
    squirrel_photo_references=3,squirrel_camera_date_events=2,camera1_outside_both_plots=True,
    original_index_rows_preserved=len(old),appended_index_rows=len(new),pdf_pages=len(reader.pages),pdf_minimum_font_pt=9.5,
    page_mm=[210,297],font_identity=font_evidence,pdf_text_fonts=sorted(set(name for name,size in rendered_fonts)),
    protected_hashes_unchanged=before,
    source_hashes={p:digest(p) for p in used},maps_reexported=False,
    map_review='C1/C2 existing selection and simplification explicit; crosswalk to detailed atlases; no actual map error found',
    independent_animal_counts='Unknown',ecological_ranking='Not performed')
(OUT/f'checks_{DAY}.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps({k:checks[k] for k in ['animal_register_entries','animal_source_links','site_strategy_rows','site_strategy_source_links','pdf_pages','original_index_rows_preserved','appended_index_rows','maps_reexported']},indent=2))
