"""Build a ready-to-open current-data/QGIS delivery, omitting historic archives.

Tracked current files plus the four restored rasters are included. Binary
asset parts are omitted from the delivery ZIP because complete rasters are
already present. Every delivered file has a SHA-256 entry in the package.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--date',default='2026-11-27',help='Execution delivery date, not the field-survey or raw-workbook date')
parser.add_argument('--base-commit',default='2afd1f199191fc9917d6cec2f67debc5ed73043e')
parser.add_argument('--dispatch-key',default='ARRAN-DISPATCH-2026-11-27-EVIDENCE-TO-DECISION')
parser.add_argument('--out', type=Path)
args = parser.parse_args()
if args.out is None:args.out=ROOT.parent/f'Arran_Execution_Pack_{args.date}.zip'
paths = [p for p in subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
         if p and not p.startswith(('archive/', 'mapping/phase1_working/asset_parts/'))]
assets = json.loads((ROOT / 'metadata/map_asset_parts.json').read_text())['assets']
for asset in assets:
    path = ROOT / asset['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == asset['sha256'], asset['path']
    paths.append(asset['path'])
paths = sorted(set(paths))
prefix = f'Arran_Execution_{args.date}/'
manifest = {'base_commit': args.base_commit,
            'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
            'execution_date':args.date,
            'dispatch_key':args.dispatch_key,
            'stage':'PACKAGE-AND-QA',
            'aligned_literature_release':'report/references/snapshot_2026-11-27/promotion_manifest.json; same-identity actual saves recorded there',
            'joint_review':'report/references/snapshot_2026-11-27/Arran_Joint_Review_2026-11-27.pdf; four pages',
            'bird_bat_coordinate_package_version':1,
            'afternoon_vegetation_field_evidence':'Original GeoPDF and nine rasters; 14 schematic features; two existing maps updated; field precision unknown',
            'evening_readiness':'Two compact core figure candidates, one optional descriptive plot and three-page actual-size preview; no report body',
            'decision_facts':'27-Nov: eight focal entries, 34 animal source links, six main scenario fact rows, one-page embedded-TNR PDF; original 20 index entries plus eight focal entries. No new external source refresh.',
            'local_sqlite_byte_differences':'Three unchanged logical GPKGs may retain local SQLite header/cache bytes; per-file hashes describe the actual packaged bytes.',
            'source_branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT).decode().strip(),
            'contents': 'Current source data, analysis outputs, scripts and complete offline QGIS assets',
            'files': []}
with zipfile.ZipFile(args.out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for name in paths:
        data = (ROOT / name).read_bytes()
        manifest['files'].append({'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
        archive.writestr(prefix + name, data)
    archive.writestr(prefix + 'PACKAGE_MANIFEST.json', json.dumps(manifest, indent=2) + '\n')
    archive.writestr(prefix + 'OPEN_FIRST.txt',
                     f'Arran execution package - {args.date}\n\n'
                     'Extract the whole folder. Open mapping/phase1_working/Arran_Phase1_Working.qgz.\n'
                     'All rasters are already restored; no network or Python run is required to view maps.\n'
                     'Keep mapping/vegetation/ next to mapping/phase1_working/.\n'
                     'Maps and their dated structural references: mapping/phase1_working/exports/.\n'
                     'New management/access and nine-method survey maps: mapping/management_and_coverage/exports/.\n'
                     'Descriptive evidence PDF: results/report_evidence/.\n'
                     'Current deliverables navigation: docs/DELIVERABLES.md.\n'
                     'Current aligned evidence and four-page joint review: report/references/README.md.\n'
                     '27-Nov focal animal/scenario facts and Chinese handoff: results/report_preparation/.\n'
                     'Earlier 26-Nov execution handoff: results/verification/execution_handoff_2026-11-26.md.\n'
                     'Insect and bird/bat analyses use online values read 26 November; original 24-Nov XLSX files remain unchanged.\n'
                     'Final dispatch: 18 accepted bird/bat address locations join 65 events; NA states are three recording-data unavailable and two prior entry omissions.\n'
                     'Online extraction is not a full XLSX download. Dates, ranges, row/cell comparisons and hashes are documented.\n'
                     'All habitat boundaries are provisional. Historical imagery and LiDAR do not become 2026 field observations.\n')
with zipfile.ZipFile(args.out) as archive:
    assert archive.testzip() is None
print(json.dumps({'zip': str(args.out), 'bytes': args.out.stat().st_size,
                  'delivered_files': len(paths), 'ready_to_open_full_rasters': True}, indent=2))
