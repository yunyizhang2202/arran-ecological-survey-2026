"""Finish local package/snapshot files from actual successful save receipts.

No external writes. Use --phase pack after saving XLSX/review/handoff/outline;
use --phase snapshot after the same-identity literature ZIP save succeeds.
Save results must be retained as first_four_receipts.json and the helper's
upload_zip_result.log. Never manufacture versions or remove write guards.
"""
from pathlib import Path
import argparse,json,hashlib,zipfile,shutil
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--phase',choices=['pack','snapshot'],required=True);a=p.parse_args()
work=a.work;out=work/'release/Arran_Literature_Evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
four=json.loads((work/'first_four_receipts.json').read_text())['results']
assert len(four)==4 and all(x['status']=='succeeded' for x in four)
if a.phase=='pack':
    write(out/'library_save_receipts.json',{'stage':'PACKAGE-AND-QA','results':four,'zip_own_receipt':'Repository release manifest and Notion D27B; outside ZIP to avoid self-referential hashes.'})
    m=json.loads((out/'promotion_manifest.json').read_text());m['library_save_receipts']=four
    m['artifact_hashes']={p.name:sha(p) for p in out.iterdir()if p.is_file()and p.name not in ['promotion_manifest.json','SHA256.json']};write(out/'promotion_manifest.json',m)
    hashes={str(p.relative_to(out)):sha(p)for p in out.rglob('*')if p.is_file()and p!=out/'SHA256.json'};write(out/'SHA256.json',hashes)
    target=work/'Arran_Literature_Evidence_Pack_2026-11-25.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for p in sorted(out.rglob('*')):
            if p.is_file():z.write(p,'Arran_Literature_Evidence/'+str(p.relative_to(out)))
    with zipfile.ZipFile(target)as z:
        assert z.testzip()is None
        for n,h in hashes.items():assert hashlib.sha256(z.read('Arran_Literature_Evidence/'+n)).hexdigest()==h
    write(work/'literature_zip_checks.json',{'sha256':sha(target),'bytes':target.stat().st_size,'members':len(hashes)+1,'member_hashes_checked':len(hashes),'package_promotion_manifest_sha256':sha(out/'promotion_manifest.json')})
else:
    receipt=json.loads(next(x for x in(work/'upload_zip_result.log').read_text().splitlines()if x.startswith('{"results"')))
    assert len(receipt['results'])==1 and receipt['results'][0]['status']=='succeeded'
    check=json.loads((work/'literature_zip_checks.json').read_text());assert sha(work/'Arran_Literature_Evidence_Pack_2026-11-25.zip')==check['sha256']
    snap=ROOT/'report/references/snapshot_2026-11-27';snap.mkdir(exist_ok=True,parents=True)
    for p in out.iterdir():
        if p.is_file()and p.name not in ['SHA256.json','library_save_receipts.json']:shutil.copy2(p,snap/p.name)
    shutil.copytree(out/'source_checkpoint',snap/'source_checkpoint',dirs_exist_ok=True)
    saves=four+receipt['results'];write(snap/'library_save_receipts.json',{'stage':'PACKAGE-AND-QA','results':saves})
    m=json.loads((snap/'promotion_manifest.json').read_text());m['manifest_role']='Repository current release; literature ZIP has its own immutable pre-save manifest'
    r=receipt['results'][0];m['literature_package']=check|{'library_file_id':r['library_file_id'],'actual_version':r['current_version_number'],'file_id':r['file_id']}
    m['library_save_receipts']=saves;m['execution_package_receipt']='Actual source commit/version in Notion D27B after save, avoiding self-reference.'
    m['repository_artifact_hashes']={str(p.relative_to(snap)):sha(p)for p in snap.rglob('*')if p.is_file()and p.name!='promotion_manifest.json'};write(snap/'promotion_manifest.json',m)
print('Local '+a.phase+' complete; no external save/publish performed by this script.')
