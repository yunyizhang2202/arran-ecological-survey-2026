"""Cross-check interpretation safeguards and the separately reported online checks.

Run after analyse_current.py. Reads workbooks and outputs; does not refresh
SharePoint, edit sources, or promote targeted checks to a complete download.
"""
from pathlib import Path
import csv
import hashlib
import json
import warnings
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/current'


def read(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig')))


manifest = read(ROOT / 'metadata/sources.csv')
assert all(hashlib.sha256((ROOT / r['file']).read_bytes()).hexdigest() == r['sha256'] for r in manifest)
events = read(OUT / 'insect/events.csv')
woodland = [r for r in events if r['site'] == 'SS' and r['habitat_code'] == 'W']
assert len(woodland) == 10
assert all(int(r['source_occurrence_rows']) > 0 for r in woodland)
assert sum(float(r['recorded_quantity_exact']) for r in woodland) == 24
assert next(r for r in woodland if r['eventID'].endswith('-W6'))['recorded_quantity_exact']=='0.0'
strata = read(OUT / 'insect/habitat_sampling_inventory.csv')
assert all(r['quantity_exact_link_rows'] == '' for r in strata if r['exact_eligible_rows'] == '0')

meta = json.loads((ROOT / 'metadata/bird_bat_target_checks_2026-11-25.json').read_text())
online_meta=json.loads((ROOT/'results/verification/bird_bat_source_diff_2026-11-26.json').read_text())
assert online_meta['passed'] and len(online_meta['online_targets_read_this_round'])==3
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    wb = openpyxl.load_workbook(ROOT / meta['local_workbook'], data_only=True)
headers = [str(c.value).strip() for c in wb['Associated Occurrences'][1]]
keys = {row[0] for row in wb['Sampling Events'].iter_rows(min_row=2, values_only=True)}
target_results = []
for check in meta['checks']:
    row = dict(zip(headers, next(wb['Associated Occurrences'].iter_rows(min_row=check['source_row'], max_row=check['source_row'], values_only=True))))
    assert row['eventID'] == check['eventID']
    if check['source_row'] in [516, 517]:
        assert str(row['scientificName']).upper() == 'NA'
    else:
        assert row['eventID'] not in keys and row['scientificName'] == 'Nyctalus leisleri' and row['occurrenceStatus'] == 1
    target_results.append({'source_row': check['source_row'], 'eventID': check['eventID'],
                           'local_24Nov_value_checked': True,
                           '25Nov_online_cell_check_verified': False})

occ = read(OUT / 'birds_bats/occurrences.csv')
cells = read(OUT / 'birds_bats/event_taxon_detection_cells.csv')
zero_conflicts = [r for r in occ if r['zero_status_positive_quantity'] == 'True']
assert len(zero_conflicts) == 137
assert all(r['status_analysis'] == 'recorded_zero' for r in zero_conflicts)
orphans = [r for r in occ if r['event_match'] == 'False']
assert len(orphans) == 1 and orphans[0]['eventID'] == 'SS-BBS-AUBA-E139-1'
methods = read(OUT / 'birds_bats/method_summary.csv')
bat = next(r for r in methods if r['method'] == 'audio_bat')
assert int(bat['positive_event_label_cells']) - int(bat['positive_cells_with_event_definition']) == 1
inventory = read(OUT / 'birds_bats/event_inventory.csv')
assert all(next(r for r in inventory if r['eventID'] == key)['coverage'] == 'NA_or_blank_only'
           for key in ['SS-BBS-AUBI-E159-2', 'SS-BBS-AUBI-M169-1'])
bog = read(OUT / 'bog/events.csv')
assert sum(r['method'] == 'phase1' for r in bog) == 7
assert sum(r['method'] == 'pond_dip' for r in bog) == 9
assert next(r for r in bog if r['eventID_source'] == 'NS-INV-KS-149-1')['site'] == 'SS'
vegetation = read(OUT / 'vegetation/occurrences.csv')
assert len(vegetation) == 368
assert {r['source_sheet'] for r in vegetation} == {'Associated Occurrences - North ', 'Associated Occurances - South ^'}
report = {'review_date': '2026-11-26', 'passed': True,
          'source_workbook_hashes_match': True, 'south_woodland_10_events_19_rows_24_quantity': True,
          'no_empty_stratum_quantity_imputed_to_zero': True,
          'bird_targets': target_results, 'online_checks_origin': meta['evidence_origin'],
          'local_bird_snapshot': meta['local_snapshot'], 'complete_25Nov_bird_workbook_downloaded': False,
          'online_bird_values_read_26Nov':True,'bird_online_snapshot_listed_modified_at':online_meta['listed_modified_at'],
          'zero_status_positive_quantity_rows_retained_as_zero_status': len(zero_conflicts),
          'orphan_detection_excluded_from_event_based_total': True,
          'bog_aquatic_and_phase1_sites_separate': True,
          'vegetation_only_two_confirmed_tabs': True,
          'scope': 'Local interpretation safeguards and separately audited online insect / bird value extracts read 26-Nov. No full replacement XLSX; no retrospective claim of 25-Nov target-cell verification.'}
path = ROOT / 'results/verification/execution_checks.json'
path.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
