"""Read dated insect and bird/bat online values without replacing original XLSX files."""
from pathlib import Path
import csv
import hashlib
import json
import collections

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'metadata/insect_online_snapshot_2026-11-26.json'


def load_table(sheet_name, group='insect'):
    manifest = json.loads((MANIFEST if group=='insect' else ROOT/'metadata/bird_bat_online_snapshot_2026-11-26.json').read_text())
    source = manifest['tables'][sheet_name]
    path = ROOT / source['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'], path
    with path.open(encoding='utf-8', newline='') as stream:
        reader=csv.reader(stream,delimiter='\t');headers=[];seen=collections.Counter()
        for i,value in enumerate(next(reader)):
            key=value.strip() or f'unnamed_{i+1}';seen[key]+=1
            headers.append(key if seen[key]==1 else f'{key}_{seen[key]}')
        rows = [dict(row) | {'source_sheet': sheet_name, 'source_row': i,
                            'source_file': source['file']}
                for i, row in enumerate((dict(zip(headers, values)) for values in reader), 2)
                if any(row.values())]
    assert len(rows) == source['nonempty_data_rows'], (sheet_name, len(rows))
    return rows


def input_hashes(group='insect'):
    manifest = json.loads((MANIFEST if group=='insect' else ROOT/'metadata/bird_bat_online_snapshot_2026-11-26.json').read_text())
    return {s['file']: hashlib.sha256((ROOT / s['file']).read_bytes()).hexdigest()
            for s in manifest['tables'].values()}
