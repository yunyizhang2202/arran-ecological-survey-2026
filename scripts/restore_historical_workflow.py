"""Join and verify the archived ZIP parts, then extract to a new directory."""
from pathlib import Path
import json,hashlib,zipfile,io,argparse
R=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
if a.out.exists():raise SystemExit('Choose a new output directory')
meta=json.loads((R/'archive/archive_parts.json').read_text());chunks=[]
for part in meta['parts']:
    b=(R/'archive'/part['name']).read_bytes();assert hashlib.sha256(b).hexdigest()==part['sha256'];chunks.append(b)
b=b''.join(chunks);assert hashlib.sha256(b).hexdigest()==meta['archive_sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
    assert z.testzip() is None
    for n in z.namelist():assert not Path(n).is_absolute() and '..' not in Path(n).parts
    z.extractall(a.out)
print('Verified historical workflow extracted to',a.out)
