"""Targeted acceptance of afternoon field-method integration, without reanalysis."""
from pathlib import Path
import csv,json,hashlib,subprocess,sqlite3,tempfile,collections
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'mapping/vegetation_field_evidence'
BASE='2544c0cc3f9e69fbb258d0d8d3f71258bbc687cc'
def read(path):return list(csv.DictReader(path.open(encoding='utf-8-sig')))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
manifest=json.loads((D/'source_manifest.json').read_text())
assert len(manifest['files'])==10
for file in manifest['files']:assert sha(ROOT/file['path'])==file['sha256']
reg=json.loads((D/'registration_checks.json').read_text());assert reg['maximum_corner_fit_residual_source_3857_m']<.5
assert reg['features_by_kind']=={'transect_segment':5,'stream_reference':6,'field_entrance':2,'inaccessible_sketch':1}
assert reg['fit_is_not_field_accuracy'] and reg['field_geometry_uncertainty_unknown']
assert reg['pin_images']==51 and reg['pins_within_5m_of_existing_position']==51 and reg['unique_candidate_positions_within_5m']==50
review=read(D/'tables/source_pin_label_review.csv');assert len(review)==51
assert all(r['original_featurePoint_values'] and r['original_source_rows'] for r in review)
conflicts=[r for r in review if r['number_check'].startswith('DISAGREES')]
assert {(r['source_pin_image'],r['candidate_point_id']) for r in conflicts}=={('17','S02'),('46','S39')}
feature=json.loads((D/'data/field_method_evidence_WGS84.geojson').read_text())['features']
assert len(feature)==14 and all(r['properties']['not_a_habitat_boundary'] and r['properties']['not_a_sampling_footprint'] for r in feature)
assert all(r['properties']['field_position_uncertainty_m']=='' for r in feature)
# Inputs, earlier analyses, bird map plates and joins are byte-identical to the
# accepted morning commit. Only the three-row target follow-up table is updated.
prefixes=['data/raw','data/raw_snapshots','data/tables','results/current','results/bird_bat_integration',
 'mapping/vegetation/tables','mapping/management_and_coverage/tables/survey_event_location_inventory.csv',
 'mapping/management_and_coverage/tables/bird_bat_survey_address_locations.csv',
 'mapping/management_and_coverage/exports/Survey_Locations_bird_point_count.pdf',
 'mapping/management_and_coverage/exports/Survey_Locations_acoustic.pdf']
files=subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,*prefixes],cwd=ROOT,text=True).splitlines()
protected=[]
for file in files:
    if file.endswith('.md') or file=='results/bird_bat_integration/target_record_review.csv':continue
    original=subprocess.check_output(['git','show',BASE+':'+file],cwd=ROOT)
    assert (ROOT/file).read_bytes()==original,file
    protected.append(file)
logical=[]
for file in ['mapping/phase1_working/data/phase1_working.gpkg','mapping/vegetation/data/arran_vegetation.gpkg','mapping/management_and_coverage/data/management_and_coverage.gpkg']:
    with tempfile.NamedTemporaryFile(suffix='.gpkg') as temporary:
        temporary.write(subprocess.check_output(['git','show',BASE+':'+file],cwd=ROOT));temporary.flush()
        a=sqlite3.connect(temporary.name);b=sqlite3.connect(ROOT/file)
        for (table,) in a.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            query='SELECT * FROM "'+table.replace('"','""')+'"'
            assert set(a.execute(query))==set(b.execute(query)),(file,table)
        a.close();b.close();logical.append(file)
target=read(ROOT/'results/bird_bat_integration/target_record_review.csv')
assert len(target)==3 and all(r['result_filled']=='False' and r['last_external_verification']=='2026-11-26 16:15 Europe/London' for r in target)
sourcecheck=json.loads((ROOT/'metadata/bird_bat_target_followup_2026-11-26_afternoon.json').read_text())
assert not sourcecheck['complete_XLSX_downloaded'] and not sourcecheck['whole_table_diff_performed_this_followup']
relocated=json.loads((D/'relocation_checks.json').read_text());assert relocated['passed'] and len(relocated['relative_picture_paths_resolved'])==2
assert relocated['total_layouts']==17 and relocated['bird_bat_address_locations']==18
inventory=read(ROOT/'results/report_evidence/figure_inventory_2026-11-26.csv');assert len(inventory)==23 and not any('buffer' in r['file'].lower() for r in inventory)
assert 'field entries' in next(r for r in inventory if r['file'].endswith('South_Management_and_Access.pdf'))['supports']
assert 'T1-T3' in next(r for r in inventory if r['file'].endswith('Survey_Locations_vegetation.pdf'))['supports']
maps=ROOT/'mapping/management_and_coverage/exports'
pages={n:len(PdfReader(maps/n).pages) for n in ['Survey_Locations_vegetation.pdf','South_Management_and_Access.pdf','Arran_Survey_Locations.pdf','Arran_Management_and_Access.pdf','Arran_Survey_Methods_and_Gaps.pdf']}
assert list(pages.values())==[1,1,9,2,2]
report={'dispatch_key':'ARRAN-DISPATCH-FINAL-2026-11-26','continuation':'26-Nov afternoon vegetation field evidence',
 'accepted_base_commit':BASE,'source_originals_verified':10,'new_source_geopdf_original_downloaded':True,
 'source_corner_fit_maximum_3857_m':reg['maximum_corner_fit_residual_source_3857_m'],'field_sketch_accuracy_not_inferred':True,
 'source_pin_images_reviewed':51,'unique_existing_coordinate_candidates':50,'pin_number_conflicts_retained':2,
 'editable_field_sketch_features':14,'source_files_and_biological_or_bird_results_unchanged':len(protected),
 'unchanged_logical_GPKGs':logical,'formal_KML_and_seven_habitat_geometries_preserved':True,
 'new_project_and_picture_paths_relocated_and_rendered':True,'layouts_preserved':17,'figure_inventory_entries':23,
 'bird_target_followup_metadata_only':True,'pdf_pages':pages,
 'affected_pdf_sha256':{n:sha(maps/n) for n in pages},'buffer_figure2_archive_only':True,'passed':True,
 'scope':'Source hashes, embedded registration, source-number review, unchanged data/joins/geometries, relocated image/layer paths and affected PDFs. No full-analysis rerun; visual review recorded in handoff.'}
(ROOT/'results/verification/vegetation_afternoon_checks_2026-11-26.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
