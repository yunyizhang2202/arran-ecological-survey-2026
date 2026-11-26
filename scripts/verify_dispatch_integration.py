"""Targeted final-dispatch acceptance; no unchanged core-analysis rerun."""
from pathlib import Path
import collections,csv,hashlib,json,sqlite3,subprocess
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/verification/dispatch_final_integration_2026-11-26.json'
def read(p):return list(csv.DictReader((ROOT/p).open(encoding='utf-8-sig')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source='mapping/management_and_coverage/source/bird_bat_coordinates_2026-11-26/'
links=read(source+'Arran_Bird_Bat_Event_Location_Links_2026-11-26.csv')
actual=read('results/bird_bat_integration/event_location_and_recording_status.csv')
a={r['eventID']:r for r in actual};assert len(a)==len(links)==65
for row in links:
    got=a[row['eventID']]
    for field in ['decimalLatitude','decimalLongitude','coordinateUncertaintyInMeters','current_source_address','source_correction_applied','inside_declared_plot','distance_to_declared_plot_m']:
        assert got[field]==row[field],(row['eventID'],field)
assert all(r['coordinateUncertaintyInMeters']=='' and r['effective_audio_seconds']=='' for r in actual)
assert collections.Counter(r['recording_data_state'] for r in actual)=={'result_rows_available_runtime_unverified':60,'recording_data_unavailable':3,'entry_omission_unresolved':2}
assert {r['eventID'] for r in actual if r['recording_data_state']=='entry_omission_unresolved'}=={'SS-BBS-AUBI-E159-2','SS-BBS-AUBI-M169-1'}
assert 'SS-BBS-AUBA-E139-1' not in a
assert all(r['result_filled']=='False' for r in read('results/bird_bat_integration/target_record_review.csv'))
loc=read('results/bird_bat_integration/survey_location_summary.csv');assert len(loc)==18
assert sum(r['inside_declared_plot']=='False' for r in loc)==3
assert sum(r['inside_declared_plot']=='False' for r in actual)==13
assert 'requiring.spread.cyber' not in {r['what3words'] for r in loc}
assert sum(r['source_correction_applied']=='True' for r in actual)==2
inv=read('mapping/management_and_coverage/tables/survey_event_location_inventory.csv')
birds={r['record_id']:r for r in inv if r['method'] in ['bird_point_count','acoustic']}
assert birds.keys()==a.keys()
for key,row in birds.items():
    assert row['latitude']==a[key]['decimalLatitude'] and row['longitude']==a[key]['decimalLongitude']
    assert row['source_location_key'].lstrip('/')==a[key]['current_source_address']
# Rebuilt layers must retain source paths and corrected addresses present in the
# pre-existing uncommitted work; their byte backups are outside this repository.
backup=ROOT.parent/'incoming_final_20261126/preexisting/management_and_coverage.gpkg'
retention=None
if backup.exists():
    old=sqlite3.connect(backup);old.row_factory=sqlite3.Row
    before={r['record_id']:dict(r) for r in old.execute('SELECT * FROM "Survey records - location and result status"')};old.close()
    assert len(before)==244
    for key,row in birds.items():
        assert row['source']==before[key]['source']
        assert row['source_location_key']==before[key]['source_location_key']
    current=sqlite3.connect(ROOT/'mapping/management_and_coverage/data/management_and_coverage.gpkg');current.row_factory=sqlite3.Row
    for row in current.execute('SELECT * FROM "Survey records - location and result status"'):
        if row['record_id'] in birds:continue
        for field,value in before[row['record_id']].items():
            assert row[field]==value,(row['record_id'],field)
    current.close()
    retention={'all_65_preexisting_source_paths_and_addresses_preserved':True,'all_other_179_inventory_features_unchanged':True,'backup_sha256':sha(backup)}
# The unchanged core results and source bytes are checked against the accepted
# parent commit rather than regenerated.
parent='0d80ac77d6003138762111063af4ef9ab1ae5c3c'
files=subprocess.check_output(['git','ls-tree','-r','--name-only',parent,'results/current','data/raw','data/raw_snapshots'],cwd=ROOT,text=True).splitlines()
checked=[]
for file in files:
    if file.endswith('.md'):continue
    previous=subprocess.check_output(['git','show',parent+':'+file],cwd=ROOT)
    assert (ROOT/file).read_bytes()==previous,file
    checked.append(file)
# Both pre-existing habitat/vegetation GPKGs retain all logical table values.
logical=[]
for file in ['mapping/phase1_working/data/phase1_working.gpkg','mapping/vegetation/data/arran_vegetation.gpkg']:
    import tempfile
    with tempfile.NamedTemporaryFile(suffix='.gpkg') as temp:
        temp.write(subprocess.check_output(['git','show',parent+':'+file],cwd=ROOT));temp.flush()
        original=sqlite3.connect(temp.name);current=sqlite3.connect(ROOT/file)
        names=[r[0] for r in original.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        for table in names:
            q='SELECT * FROM "'+table.replace('"','""')+'"'
            assert set(original.execute(q))==set(current.execute(q)),(file,table)
        original.close();current.close();logical.append(file)
port=json.loads((ROOT/'mapping/phase1_working/portability_checks.json').read_text())
assert port['all_layers_valid_after_relocation'] and len(port['layouts'])==17
assert port['habitat_polygon_features']==7 and port['persisted_boundary_checks']['field_verified_boundaries']==0
fig=read('results/report_evidence/figure_inventory_2026-11-26.csv');assert len(fig)==23
assert all('buffer' not in r['file'].lower() for r in fig)
paths={
'mapping/management_and_coverage/exports/Survey_Locations_bird_point_count.pdf':1,
'mapping/management_and_coverage/exports/Survey_Locations_acoustic.pdf':1,
'mapping/management_and_coverage/exports/Arran_Survey_Locations.pdf':9,
'mapping/management_and_coverage/exports/Arran_Survey_Methods_and_Gaps.pdf':2,
'results/report_evidence/Arran_Descriptive_Evidence_2026-11-26.pdf':5}
pdfs={}
for file,pages in paths.items():
    doc=PdfReader(ROOT/file);assert len(doc.pages)==pages
    text='\n'.join(p.extract_text() or '' for p in doc.pages)
    if 'Evidence_' in file:assert 'unavailable' in text
    pdfs[file]={'pages':pages,'sha256':sha(ROOT/file)}
result={'dispatch_key':'ARRAN-DISPATCH-FINAL-2026-11-26','verification_date':'2026-11-26','passed':True,
'events_joined':65,'unique_addresses':18,'outside_locations':3,'outside_events':13,'NA_recording_unavailable':3,'NA_prior_entry_omission':2,
'no_snapping_or_uncertainty_imputation':True,'orphan_not_assigned':True,'preexisting_edit_retention':retention,
'unchanged_core_and_source_files_checked_against_parent':len(checked),'parent_commit':parent,
'unchanged_logical_GPKGs':logical,'project_relocation_valid':True,'layouts':17,'provisional_habitat_units':7,
'current_figure_inventory_entries':23,'buffer_figure_2_archive_only':True,'pdfs':pdfs,
'scope':'Targeted coordinate/status/source/relocated-project/PDF checks. Core analyses were not rerun. Visual inspection is recorded separately in the handoff.'}
OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
