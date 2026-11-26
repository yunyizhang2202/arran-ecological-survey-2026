"""Rebuild in isolation and compare with checked-in current outputs.

No source refresh, QGIS build, original-photo access or baseline overwrite.
Exit 1 for input/table/JSON mismatches; SVG byte differences are reported
separately because plotting-library/font versions can change rendering.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import importlib.metadata
import json
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, help='Optional JSON report outside source inputs')
    args = parser.parse_args()
    if args.report and args.report.resolve().is_relative_to(ROOT / 'data'):
        parser.error('Report must not overwrite a data input')
    manifest = list(csv.DictReader((ROOT / 'metadata/sources.csv').open(encoding='utf-8-sig')))
    inputs = {row['file']: sha(ROOT / row['file']) for row in manifest}
    problems = [row['file'] for row in manifest if inputs[row['file']] != row['sha256']]
    for name in ['insect','bird_bat']:
        online_manifest = json.loads((ROOT / f'metadata/{name}_online_snapshot_2026-11-26.json').read_text())
        for source in online_manifest['tables'].values():
            inputs[source['file']] = sha(ROOT / source['file'])
            if inputs[source['file']] != source['sha256']:
                problems.append(source['file'])
    expected_raw = {ROOT / row['file'] for row in manifest}
    if expected_raw != set((ROOT / 'data/raw').glob('*.xlsx')):
        problems.append('workbook set differs from metadata/sources.csv')
    report = {
        'source_hash_mismatches': problems,
        'environment': {'python': platform.python_version(), **{
            name: importlib.metadata.version(name) for name in ('openpyxl', 'matplotlib', 'numpy')}},
        'scope': 'Selected repository snapshot only; no remote freshness, ecological identification or GIS verification',
    }
    if not problems:
        with tempfile.TemporaryDirectory(prefix='arran_current_verify_') as temporary:
            isolated = Path(temporary)
            (isolated / 'scripts').mkdir()
            shutil.copytree(ROOT / 'data/raw', isolated / 'data/raw')
            shutil.copytree(ROOT / 'data/raw_snapshots', isolated / 'data/raw_snapshots')
            (isolated / 'metadata').mkdir()
            shutil.copy2(ROOT / 'metadata/insect_online_snapshot_2026-11-26.json', isolated / 'metadata/insect_online_snapshot_2026-11-26.json')
            shutil.copy2(ROOT / 'metadata/bird_bat_online_snapshot_2026-11-26.json', isolated / 'metadata/bird_bat_online_snapshot_2026-11-26.json')
            for name in ('analyse_current.py', 'current_vegetation.py', 'insect_source.py'):
                shutil.copy2(ROOT / 'scripts' / name, isolated / 'scripts' / name)
            run = subprocess.run([sys.executable, str(isolated / 'scripts/analyse_current.py')],
                                 capture_output=True, text=True)
            report['analysis_exit_code'] = run.returncode
            if run.returncode:
                report['analysis_error'] = run.stderr[-6000:]
            else:
                baseline = ROOT / 'results/current'
                rebuilt = isolated / 'results/current'
                def outputs(root, suffixes):
                    return {p.relative_to(root).as_posix(): p for p in root.rglob('*')
                            if p.is_file() and p.suffix in suffixes}
                for label, suffixes in [('tables_and_validation', {'.csv', '.json'}), ('figures', {'.svg'})]:
                    old, new = outputs(baseline, suffixes), outputs(rebuilt, suffixes)
                    report[label] = {
                        'missing_from_rebuild': sorted(old.keys() - new.keys()),
                        'not_in_baseline': sorted(new.keys() - old.keys()),
                        'byte_differences': sorted(p for p in old.keys() & new.keys() if sha(old[p]) != sha(new[p])),
                        'byte_identical_count': sum(sha(old[p]) == sha(new[p]) for p in old.keys() & new.keys()),
                        'rebuilt_sha256': {p: sha(new[p]) for p in sorted(new)},
                    }
    report['source_hashes_unchanged'] = all(sha(ROOT / p) == value for p, value in inputs.items())
    table = report.get('tables_and_validation', {})
    report['passed'] = (not problems and report.get('analysis_exit_code') == 0
                        and report['source_hashes_unchanged'] and bool(table)
                        and not any(table[k] for k in ('missing_from_rebuild', 'not_in_baseline', 'byte_differences')))
    text = json.dumps(report, indent=2) + '\n'
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding='utf-8')
    print(text)
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    sys.exit(verify())
