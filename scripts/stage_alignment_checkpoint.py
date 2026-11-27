"""Preserve the exact L27A text delivery as staging, without activating a release.

Run preflight_alignment_checkpoint.py first. The SHA256 checks prevent an old
v6 table or modified attachment being substituted into this checkpoint.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source',required=True,type=Path)
p.add_argument('--staging',type=Path,default=ROOT/'results/report_preparation/L27A_staging_2026-11-27')
args=p.parse_args()
checks=json.loads((args.staging/'preflight_checks.json').read_text())
assert checks['publication_gate']['satisfied'] is False
assert checks['status']=='preflight_passed_final_release_waiting_for_L27A_aligned_package'
target=args.staging/'source';target.mkdir(exist_ok=True)
for item in checks['attachment_hashes']:
    data=(args.source/item['filename']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==item['sha256']
    destination=target/item['filename']
    if destination.exists():assert destination.read_bytes()==data,'Preserve differing staging files'
    else:shutil.copy2(args.source/item['filename'],destination)
assert not (ROOT/'report/references/snapshot_2026-11-27').exists(), 'Do not confuse staging with an activated snapshot'
print(f'Preserved {len(checks["attachment_hashes"])} verified source attachments; no final snapshot, PDF or package written.')
