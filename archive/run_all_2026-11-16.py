"""Offline rebuild into a new directory; no network refresh and no source edits."""
from pathlib import Path
import argparse, csv, hashlib, json, os, shutil, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True, help='New, nonexistent output directory')
ap.add_argument('--data-python', default=sys.executable)
ap.add_argument('--gis-python', default='/usr/bin/python3')
a = ap.parse_args()
out = a.out.resolve()
if out.exists():
    raise SystemExit('Output directory already exists; choose a fresh directory')
out.mkdir(parents=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def inputs():
    return {str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'modules').rglob('*')) if p.is_file() and 'input' in p.parts}
before = inputs()
steps = []
with tempfile.TemporaryDirectory(prefix='arran_rebuild_') as td:
    work = Path(td)
    shutil.copytree(ROOT/'modules', work/'modules')
    def run(module, script, gis=False):
        d = work/'modules'/module
        result = subprocess.run([a.gis_python if gis else a.data_python, str(d/script)]+(['--metadata-only'] if module=='mammal' else []), cwd=d, text=True, capture_output=True, env={**os.environ, 'MPLCONFIGDIR':str(work/'mpl')})
        (out/f'{module}_{script}.log').write_text(result.stdout+result.stderr)
        if result.returncode:
            raise RuntimeError(f'{module}/{script} failed; see log in {out}')
        steps.append({'module':module,'script':script,'returncode':0})
    for module,script in [('insect','analyse_insects.py'),('bird','analyse_birds.py'),('bog','analyse_bog.py'),('mammal','analyse_mammals.py')]:
        run(module,script)
    survey = work/'modules/desk/input/survey'
    for module in ['insect','bird','bog','mammal']:
        (survey/module).mkdir(parents=True)
        for f in (work/'modules'/module/'results').iterdir():
            if f.suffix in ['.csv','.json']:
                shutil.copy2(f,survey/module/f.name)
    run('desk','build_designation_layers.py',True)
    run('desk','integrate_results.py')
    run('habitat','analyse_inventories.py',True)
    run('habitat','plot_inventory.py',True)
    for script in ['analyse_awi.py','analyse_records.py','plot_awi.py']:
        run('history',script,True)
    for module in ['insect','bird','bog','mammal','desk','habitat','history']:
        shutil.copytree(work/'modules'/module/'results',out/module)
assert inputs()==before, 'Source inputs changed'
(out/'source_input_sha256.json').write_text(json.dumps(before,indent=2)+'\n')
# Preserve the old action list as dated evidence; never present it as current work.
(out/'desk/priority_actions.csv').rename(out/'desk/priority_actions_historical_2026-11-15.csv')
shutil.copy2(ROOT/'current_decisions.csv', out/'current_decisions.csv')
schema=[]
for p in sorted(out.rglob('*.csv')):
    with p.open(encoding='utf-8-sig') as f:
        reader=csv.DictReader(f); rows=list(reader)
        for field in reader.fieldnames or []:
            sample=next((r.get(field,'') for r in rows if r.get(field,'')), '')
            schema.append({'table':str(p.relative_to(out)),'field':field,'example':sample[:180], 'definition_reference':'Module README and generating script; source columns retain source meaning', 'missing_value':'Blank means missing/not applicable; never automatically absence or zero'})
with (out/'field_schema.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['table','field','example','definition_reference','missing_value']);w.writeheader();w.writerows(schema)
index=[]
for p in sorted(out.rglob('*')):
    if p.is_file() and p.suffix in ['.csv','.json','.geojson','.png','.pdf','.gpkg']:
        rows=''
        if p.suffix=='.csv':
            with p.open(encoding='utf-8-sig') as f: rows=sum(1 for _ in csv.DictReader(f))
        index.append(dict(path=str(p.relative_to(out)),bytes=p.stat().st_size,sha256=sha(p),data_rows=rows))
with (out/'output_index.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['path','bytes','sha256','data_rows']);w.writeheader();w.writerows(index)
(out/'run_validation.json').write_text(json.dumps({'completed_steps':steps,'source_files_hashed':len(before),'source_bytes_unchanged':True,'network_refresh_run':False,'gbif_search_complete':False,'visual_reviews':'Inherited 2026-11-15 evidence; running code does not repeat human image review'},indent=2)+'\n')
print(f'Completed {len(steps)} steps; {len(before)} source files unchanged; {len(index)} indexed outputs')
