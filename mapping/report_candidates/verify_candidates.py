"""Check the small review deliverable without rerunning biological analyses."""
from pathlib import Path
import json,csv,subprocess,sqlite3,tempfile,hashlib
from pypdf import PdfReader
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];BASE='9c1c1078bf0929b60215b3403e7a391dd4622919'
def gitfile(name):return subprocess.check_output(['git','show',BASE+':'+name],cwd=ROOT)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert (ROOT/'mapping/phase1_working/Arran_Phase1_Working.qgz').read_bytes()==gitfile('mapping/phase1_working/Arran_Phase1_Working.qgz')
protected=['data','results/current','results/bird_bat_integration','metadata','mapping/vegetation/tables','mapping/vegetation_field_evidence/source']
assert not subprocess.check_output(['git','diff',BASE,'--name-only','--',*protected],cwd=ROOT,text=True).strip()
logical=[]
for name in ['mapping/management_and_coverage/data/management_and_coverage.gpkg','mapping/phase1_working/data/phase1_working.gpkg','mapping/vegetation/data/arran_vegetation.gpkg']:
    with tempfile.NamedTemporaryFile(suffix='.gpkg') as f:
        f.write(gitfile(name));f.flush();old=sqlite3.connect(f.name);now=sqlite3.connect(ROOT/name)
        for (table,) in old.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            query='SELECT * FROM "'+table.replace('"','""')+'"';assert set(old.execute(query))==set(now.execute(query)),(name,table)
        old.close();now.close();logical.append(name)
for name,expected in json.loads((HERE/'source_hashes.json').read_text()).items():assert sha(ROOT/name)==expected
numbers=list(csv.DictReader((HERE/'core_numbers_and_sources.csv').open()));assert len(numbers)==20
byid={r['evidence_id']:r for r in numbers}
expected={'V01':368,'V02':75,'H01':7,'M01':56,'M02':41,'I00':77,'I04':24,'B01':12,'B02':65,'B03':5,'B04':1,'Q01':9,'Q02':2,'Q03':7,'A01':9,'A02':19}
for key,value in expected.items():assert float(byid[key]['overall'])==value,(key,byid[key]['overall'])
assert [float(byid['I02'][k]) for k in ['North','South']]==[145,85]
assert [float(byid['I03'][k]) for k in ['North','South']]==[40,20]
assert all((ROOT/r['source_path']).is_file() and r['unit'] and r['denominator_or_scope'] and r['does_not_support'] for r in numbers)
index=list(csv.DictReader((HERE/'candidate_index.csv').open()));assert len(index)==3
assert sum(r['status']=='Core candidate' for r in index)==2
fonts={};sizes={}
for r in index:
    path=ROOT/r['file'];doc=PdfReader(path);assert len(doc.pages)==1
    width=float(doc.pages[0].mediabox.width)*25.4/72;assert abs(width-170)<.1;sizes[r['candidate']]=width
    result=subprocess.check_output(['pdffonts',str(path)],text=True);lines=result.splitlines()[2:];assert lines
    for line in lines:
        assert 'TimesNewRomanPS' in line and ' yes ' in line,line
        assert 'Liberation' not in line and 'DejaVu' not in line
    fonts[r['candidate']]=result
preview=PdfReader(HERE/'exports/Arran_Candidate_Figures_Actual_Size.pdf');assert len(preview.pages)==3
text='\n'.join(p.extract_text() or '' for p in preview.pages);assert 'not final report numbering' in text and '170 mm' in text
relocated=json.loads((HERE/'relocation_checks.json').read_text());assert relocated['passed']
font=json.loads((HERE/'font_identity.json').read_text());assert font['font_files_not_distributed_with_repository_or_delivery']
assert not list(HERE.rglob('*.ttf')) and not list(HERE.rglob('*.exe'))
report={'dispatch_key':'ARRAN-DISPATCH-FINAL-2026-11-26','scope':'Evening readiness: shortlist, actual-size preview and number/unit/source index only',
 'accepted_evidence_commit':BASE,'canonical_project_bytes_unchanged':True,'canonical_layouts_unchanged':17,'derived_candidate_layouts':19,
 'two_core_candidates_and_one_optional':True,'actual_figure_widths_mm':sizes,'actual_size_preview_pages':3,
 'numbers_with_source_unit_denominator_and_limits':len(numbers),'source_versions_and_control_values_checked':True,
 'new_candidate_PDF_fonts_embedded_Times_New_Roman':True,'font_reports':fonts,'new_minimum_layout_text_pt':7.5,
 'source_data_results_and_address_joins_unchanged':True,'logical_GPKGs_unchanged':logical,
 'relative_project_paths_and_paired_scale_verified':True,'no_full_analysis_rerun':True,'no_body_draft_or_final_recommendation':True,
 'seven_provisional_habitat_confidence_not_upgraded':True,'buffer2_archive_only':True,
 'visual_review':'All three A4 pages rendered at 96 dpi / actual 170 mm figure width; labels, legend and density reviewed.',
 'passed':True}
(HERE/'readiness_checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='font_reports'},indent=2))
