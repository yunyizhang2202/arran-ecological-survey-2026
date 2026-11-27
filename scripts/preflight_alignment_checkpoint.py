"""Check L27A's actual text delivery without releasing it as an aligned ZIP.

This stage is independent of the D27A final-release gate. It checks the eleven
Notion attachments and unchanged v6 bibliography, writes a reproducible readiness
record and an exact file mapping, and never writes a final snapshot/PDF/package.
"""
from pathlib import Path
import argparse
import collections
import csv
import hashlib
import io
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINT = 'L27A-ALIGN-TEXT-2026-11-27-1'
MANIFEST_HASH = '170c2eaf8ca2ce6bec2d15bcf0ffb6999359c64e85237c12ef4fedcc58f1170b'
V6_HASH = '667f545d7faaf4d44157e817c2a65e1c6ceb595ba0f54b71674a5117b056344c'
BASE = 'bb4a40f770afce79ac2821f43d7406124000f95c'
def sha(data): return hashlib.sha256(data).hexdigest()
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--checkpoint-dir', required=True, type=Path)
parser.add_argument('--v6-zip', required=True, type=Path)
parser.add_argument('--out', required=True, type=Path)
args = parser.parse_args()
source = args.checkpoint_dir
manifest_path = source/'alignment_checkpoint_manifest_2026-11-27.json'
assert sha(manifest_path.read_bytes()) == MANIFEST_HASH
manifest = json.loads(manifest_path.read_text())
assert manifest['checkpoint_id'] == CHECKPOINT and manifest['input_commit'] == BASE
assert manifest['D27A_final_publish_dependency_satisfied'] is False
checked = []
for artifact in manifest['artifacts']:
    name = artifact['filename']
    assert Path(name).name == name
    content = (source/name).read_bytes()
    assert len(content) == artifact['utf8_bytes'] and sha(content) == artifact['sha256'], name
    content.decode('utf-8')
    checked.append(dict(filename=name,bytes=len(content),sha256=sha(content)))
assert len(checked) == 10
checked.append(dict(filename=manifest_path.name, bytes=manifest_path.stat().st_size, sha256=MANIFEST_HASH))

workbook = json.loads((source/'aligned_evidence_workbook_content_2026-11-27.json').read_text())
sheets = workbook['sheets']
expected = {'文献证据':50,'论点对应':29,'两地策略':12,'访问作用路径':4,
            '写作准备':11,'本地证据入口':None,'机制与反证':10,'方案受体影响':18,'焦点动物用途':6}
assert set(sheets) == set(expected)
for name, sheet in sheets.items():
    assert all(len(row) == len(sheet['headers']) for row in sheet['rows']), name
    if expected[name] is not None: assert len(sheet['rows']) == expected[name], name
    assert sheet['headers'][0] == 'index'
    assert [int(r[0]) for r in sheet['rows']] == list(range(len(sheet['rows']))), name
refs = {row[1] for row in sheets['文献证据']['rows']}
assert refs == {f'R{x:02}' for x in range(1,51)}
csvs = [('mechanism_counterevidence_2026-11-27.csv','机制与反证'),
        ('scenario_receptor_impacts_2026-11-27.csv','方案受体影响'),
        ('focal_animal_roles_2026-11-27.csv','焦点动物用途')]
for file,sheet in csvs:
    values = rows(source/file)
    assert [list(x.values()) for x in values] == [r[1:] for r in sheets[sheet]['rows']], file
impacts = rows(source/'scenario_receptor_impacts_2026-11-27.csv')
scenarios = {x['strategy_id'] for x in rows(ROOT/'results/report_preparation/site_strategy_factbase_2026-11-27.csv')}
assert collections.Counter(x['scenario_id'] for x in impacts) == {x:3 for x in scenarios}
assert all(x['monitoring_indicators'].startswith('成功') and x['adjust_or_withdraw_trigger'] for x in impacts)
assert len(rows(source/'alignment_delta_2026-11-27.csv')) == 234
assert len(rows(source/'D27_evidence_crosswalk_2026-11-27.csv')) == 12

for ref in manifest['source_files']:
    relative = ref['url'].split('/blob/'+BASE+'/',1)[1]
    content = (ROOT/relative).read_bytes()
    actual = hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()
    assert actual == ref['git_blob_sha'], relative
animal_ids = {x['evidence_id'] for x in rows(ROOT/'results/report_preparation/animal_evidence_register_2026-11-27.csv')}
point_ids = {x['point_id'] for x in rows(ROOT/'mapping/vegetation/tables/vegetation_positions_spatial_checked.csv')}
note_ids = {x['note_id'] for x in rows(ROOT/'mapping/phase1_working/tables/target_note_index.csv')}
texts = [json.dumps(workbook,ensure_ascii=False)]
texts += [(source/x['filename']).read_text() for x in checked if x['filename'].endswith('.md')]
whole = '\n'.join(texts)
found_r = set(re.findall(r'(?<![A-Za-z0-9])R\d{2}(?!\d)', whole))
found_a = set(re.findall(r'(?<![A-Za-z0-9])A27-\d{2}(?!\d)', whole))
found_p = set(re.findall(r'(?<![A-Za-z0-9])([NS]\d{2})(?!\d)', whole))
found_t = set(re.findall(r'(?<![A-Za-z0-9])TN\d{2}(?!\d)', whole))
assert not (found_r-refs), sorted(found_r-refs)
assert not (found_a-animal_ids), sorted(found_a-animal_ids)
assert not (found_p-point_ids), sorted(found_p-point_ids)
assert not (found_t-note_ids), sorted(found_t-note_ids)
assert not re.search(r'D27待交|未收到D27|待接D27', whole)
for x in impacts:
    if x['impact_id'].endswith('-W'):
        s=' '.join(x.values())
        assert all(token in s for token in ['Camera1','347.06','89.34','3.55','误差未知','N13']), x['impact_id']
camera = {(x['source_location_key'],x['plot']):x for x in rows(ROOT/'results/report_preparation/source_location_boundary_checks_2026-11-27.csv')}
assert camera['Camera1','North']['distance_m']=='347.06' and camera['Camera1','South']['distance_m']=='89.34'
assert camera['Camera2','North']['distance_m']=='3.55'
assert all(camera['Camera1',site]['inside']=='False' for site in ['North','South'])

assert sha(args.v6_zip.read_bytes())==V6_HASH, 'The historical ZIP must remain the exact v6 input'
with zipfile.ZipFile(args.v6_zip) as z:
    assert z.testzip() is None
    prefix='Arran_Literature_Evidence/'
    hashes=json.loads(z.read(prefix+'SHA256.json'))
    for file, digest in hashes.items(): assert sha(z.read(prefix+file))==digest,file
    v6=dict(version=6,sha256=V6_HASH,zip_members=len(z.namelist()),verified_member_hashes=len(hashes),
            bibliography_sha256={f:sha(z.read(prefix+f)) for f in ['Arran_References.bib','Arran_References.ris']})

protected = [*ROOT.glob('data/raw/*.xlsx'), *ROOT.glob('results/current/**/*')]
protected += [ROOT/x for x in ['mapping/phase1_working/Arran_Phase1_Working.qgz',
    'mapping/report_candidates/Arran_Report_Candidates.qgz','mapping/report_candidates/exports/C1_Habitat_Evidence.pdf',
    'mapping/report_candidates/exports/C2_Management_Access.pdf']]
protected += [*ROOT.glob('report/references/snapshot_2026-11-26/*')]
protected += [p for p in ROOT.glob('results/report_preparation/*') if p.is_file() and p.name != 'README.md']
protected += [ROOT/'mapping/report_candidates/core_numbers_and_sources.csv']
protected += [ROOT/x for x in ['mapping/vegetation/data/arran_vegetation.gpkg',
    'mapping/phase1_working/data/phase1_working.gpkg','mapping/management_and_coverage/data/management_and_coverage.gpkg']]
protected_hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in protected if p.is_file()}
plan={
    'status':'preflight_passed_final_release_waiting_for_L27A_aligned_package',
    'checkpoint_id':CHECKPOINT,'input_main':BASE,'checkpoint_manifest_sha256':MANIFEST_HASH,
    'notion_source':'https://app.notion.com/p/425eb78828a58195978acc55d682829c',
    'attachment_hashes':checked,'sheet_rows':{k:len(v['rows']) for k,v in sheets.items()},
    'csv_and_workbook_values_identical':True,'reference_ids_resolve':True,
    'animal_ids_resolve':sorted(found_a),'point_ids_resolve':sorted(found_p),'target_note_ids_resolve':sorted(found_t),
    'camera_spatial_statements_match_D27':True,'all18_impacts_have_success_and_adjust_stop':True,
    'v6_historical_input':v6,'protected_current_file_hashes':protected_hashes,
    'publication_gate':{
        'satisfied':False,
        'reason':'L27A explicitly delivers a content checkpoint; its manifest says D27A_final_publish_dependency_satisfied=false. No new complete aligned ZIP/version/hash or rendered aligned outline PDF is delivered.',
        'required':'Actual aligned package delivery in L27A receipt, exact Library version and ZIP SHA256, matching updated XLSX/outline/review/bibliography files.',
        'not_performed':['Final snapshot_2026-11-27 activation','Joint review PDF generation','Current GitHub entry switch','Execution package replacement']},
    'ready_file_mapping':{
        'mechanism_counterevidence_2026-11-27.csv':'mechanism_response_matrix_2026-11-27.csv',
        'scenario_receptor_impacts_2026-11-27.csv':'site_receptor_impact_matrix_2026-11-27.csv',
        'focal_animal_roles_2026-11-27.csv':'focal_animal_ecology_status_2026-11-27.csv',
        'working_outline_2026-11-27_ZH.md':'outline_selected_2026-11-27_ZH.md',
        'recommendation_brief_2026-11-27_ZH.md':'recommendation_brief_2026-11-27_ZH.md'},
    'joint_review_plan':[
        {'page':1,'source':'mapping/report_candidates/exports/C1_Habitat_Evidence.pdf','size':'Preserve original page dimensions'},
        {'page':2,'source':'mapping/report_candidates/exports/C2_Management_Access.pdf','size':'Preserve original page dimensions'},
        {'page':3,'source':'results/report_preparation/Arran_Animal_Baseline_Review_2026-11-27.pdf','size':'Preserve original A4'},
        {'page':4,'source':'Aligned L27A recommendation/18-row matrix','size':'Readable six-scenario summary; genuine embedded TNR; no dense18-row table or report prose'}],
    'navigation_plan':'Single report/references/snapshot_2026-11-27/ current entry after gate passes; preserve 26-Nov snapshot and mark old outline historical.',
    'formal_report_body_written':False,'maps_or_biological_results_changed':False}
args.out.mkdir(parents=True,exist_ok=True)
(args.out/'preflight_checks.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:plan[k] for k in ['status','checkpoint_id','sheet_rows','csv_and_workbook_values_identical','reference_ids_resolve','camera_spatial_statements_match_D27']},ensure_ascii=False,indent=2))
