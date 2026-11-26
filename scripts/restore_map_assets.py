"""Restore exact offline map rasters from checked, lossless repository parts.

Run once after cloning, before opening QGIS. The ready-to-open delivery ZIP
already contains the restored rasters. Never overwrites a differing local file.
"""
from pathlib import Path
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'metadata/map_asset_parts.json').read_text())
for asset in manifest['assets']:
    target = ROOT / asset['path']
    if target.exists():
        if hashlib.sha256(target.read_bytes()).hexdigest() != asset['sha256']:
            raise RuntimeError(f'Preserving differing local asset: {target}')
        print('Already restored:', asset['path'])
        continue
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + '.restoring')
    try:
        with temporary.open('wb') as output:
            for part in asset['parts']:
                data = (ROOT / part['path']).read_bytes()
                assert hashlib.sha256(data).hexdigest() == part['sha256'], part['path']
                output.write(data)
        assert temporary.stat().st_size == asset['bytes']
        assert hashlib.sha256(temporary.read_bytes()).hexdigest() == asset['sha256'], asset['path']
        os.replace(temporary, target)
        print('Restored:', asset['path'])
    finally:
        if temporary.exists():
            temporary.unlink()
