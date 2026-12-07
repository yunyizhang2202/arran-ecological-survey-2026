"""Expose the 7-Dec SharePoint point-count IDs alongside snapshot event IDs.

Run after the dated bird/bat analysis and location integration. Historical
eventID values remain joinable to their preserved source rows; current_eventID
provides the updated shared-workbook name. Counts and locations do not change.
"""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
ALIASES = ROOT / 'metadata/bird_point_count_id_updates_2026-12-07.csv'


def run():
    with ALIASES.open(encoding='utf-8', newline='') as stream:
        mapping = list(csv.DictReader(stream))
    assert len(mapping) == 12
    aliases = {row['snapshot_eventID']: row['current_eventID'] for row in mapping}
    assert len(aliases) == 12 and len(set(aliases.values())) == 12
    with (ROOT / 'results/bird_bat_integration/event_location_and_recording_status.csv').open() as stream:
        points = {r['eventID']: r for r in csv.DictReader(stream) if r['method'] == 'point_count'}
    assert points.keys() == aliases.keys()
    assert all(aliases[key].split('-', 1)[0] == row['site'] for key, row in points.items())
    paths = sorted((ROOT / 'results/current/birds_bats').glob('*.csv'))
    paths += [ROOT / 'results/bird_bat_integration/event_location_and_recording_status.csv']
    changed = []
    for path in paths:
        with path.open(encoding='utf-8', newline='') as stream:
            reader = csv.DictReader(stream)
            fields = list(reader.fieldnames)
            rows = list(reader)
        if 'eventID' not in fields:
            continue
        if 'current_eventID' not in fields:
            fields.insert(fields.index('eventID') + 1, 'current_eventID')
        for row in rows:
            row['current_eventID'] = aliases.get(row['eventID'], row['eventID'])
        with path.open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fields, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        changed.append({'file': str(path.relative_to(ROOT)), 'rows': len(rows)})
    report = {
        'date': '2026-12-07',
        'source': 'SharePoint Bird and Bat Group, Sampling Events A2:A13, direct browser cell read',
        'scope': 'Twelve point-count event IDs only; not a complete new workbook download or a new acoustic-result check',
        'all_twelve_slope_prefixes_match_existing_assignment': True,
        'snapshot_eventID_retained': True,
        'current_eventID_field_added': True,
        'observation_values_locations_and_summary_counts_unchanged': True,
        'files': changed,
    }
    (ROOT / 'metadata/bird_point_count_id_sync_2026-12-07.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
