"""Optional full national-input download for repeating the original 5 km search."""
from pathlib import Path
import json,hashlib,zipfile,urllib.request
root=Path(__file__).resolve().parent/'input'
out=root/'national_layers';out.mkdir(exist_ok=True)
manifest=json.loads((root/'national_download_manifest.json').read_text())
for r in manifest:
    category=r['category'].lower();target=out/(category+'.zip')
    if not target.exists():
        with urllib.request.urlopen(r['url'],timeout=60) as response, target.open('wb') as f:
            while block:=response.read(1024*1024):f.write(block)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    with zipfile.ZipFile(target) as z:
        if z.testzip() is not None:raise RuntimeError('ZIP CRC failed: '+category)
        if category=='nsa':
            folder=out/'nsa_shp';folder.mkdir(exist_ok=True)
            for name in z.namelist():
                if not name.endswith('/'): (folder/Path(name).name).write_bytes(z.read(name))
        else:
            name=next(n for n in z.namelist() if n.lower().endswith('.geojson'))
            (out/(category+'.geojson')).write_bytes(z.read(name))
    print(json.dumps({'category':category,'sha256':digest,'matches_2026_11_15_input':digest==r['sha256']}),flush=True)
