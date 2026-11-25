"""Descriptive vegetation summaries from the confirmed occurrence tabs.

Retain exact reported taxon labels and DAFOR categories. Coordinate positions
are mapping units, not replicate quadrats or habitat areas.
"""
from pathlib import Path
import collections
import csv
import datetime
import hashlib
import json
import re
import warnings

import openpyxl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TABS = [('North', 'Associated Occurrences - North '),
        ('South', 'Associated Occurances - South ^')]
DAFOR = {'d': 'Dominant', 'dominant': 'Dominant', 'a': 'Abundant',
         'abundant': 'Abundant', 'f': 'Frequent', 'frequent': 'Frequent',
         'o': 'Occasional', 'occasional': 'Occasional', 'r': 'Rare', 'rare': 'Rare'}


def text(value):
    return '' if value is None else re.sub(r'\s+', ' ', str(value)).strip()


def read_sheet(wb, name):
    rows = list(wb[name].values)
    fields = [text(v) or f'unnamed_{i}' for i, v in enumerate(rows[0])]
    return [dict(zip(fields, row)) | {'source_sheet': name, 'source_row': i}
            for i, row in enumerate(rows[1:], 2) if any(v is not None for v in row)]


def analyse(out, issue, change):
    source = ROOT / 'data/raw/vegetation.xlsx'
    initial_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        wb = openpyxl.load_workbook(source, data_only=True)
    folder = Path(out) / 'vegetation'
    folder.mkdir(parents=True, exist_ok=True)

    def save(name, rows):
        fields = list(dict.fromkeys(k for r in rows for k in r)) or ['no_rows']
        with (folder / f'{name}.csv').open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fields, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)

    events = read_sheet(wb, 'Sampling Events')
    definitions = {text(r['eventID']): r for r in events}
    observations = []
    for site, tab in TABS:
        for raw in read_sheet(wb, tab):
            key = text(raw['eventID'])
            candidate = key[:-1] if key.endswith('R') else key
            linkage = ('exact' if key in definitions else
                       'candidate_R_suffix' if candidate in definitions else 'unmatched')
            source_date = text(raw.get('eventDate'))
            normalized_date = re.sub(r'/20\d{2}$', '/2026', source_date)
            dafor_source = text(raw.get('Abundance..DAFOR.', raw.get('Abundance (DAFOR)')))
            dafor = DAFOR.get(dafor_source.lower(),
                              'Missing' if not dafor_source else 'Mixed / other')
            try:
                lat, lon = float(raw['decimalLatitude']), float(raw['decimalLongitude'])
                coordinate_state = 'numeric'
            except (ValueError, TypeError):
                lat = lon = ''
                coordinate_state = 'missing_or_question_mark'
            row = {'site': site, 'eventID_source': key,
                   'event_link': linkage,
                   'candidate_eventID': candidate if linkage == 'candidate_R_suffix' else '',
                   'occurrenceID': text(raw.get('occurrenceID')),
                   'taxon_label_source': text(raw.get('scientificName')),
                   'habitat_label_source': text(raw.get('Habitat.type', raw.get('Habitat type'))),
                   'phase1_code_source': text(raw.get('Phase.1.Habitat.Code..JNCC.', raw.get('Phase 1 Habitat Code (JNCC)'))),
                   'date_source': source_date, 'date_2026': normalized_date,
                   'dafor_source': dafor_source, 'dafor_category': dafor,
                   'latitude_source': text(raw.get('decimalLatitude')),
                   'longitude_source': text(raw.get('decimalLongitude')),
                   'latitude': lat, 'longitude': lon, 'coordinate_state': coordinate_state,
                   'what3words': text(raw.get('What3Words', raw.get('what3words'))),
                   'target_note': text(raw.get('TargetNotes')),
                   'source_sheet': tab, 'source_row': raw['source_row']}
            row['phase1_code_display'] = row['phase1_code_source'].upper()
            observations.append(row)
            if source_date != normalized_date:
                change('vegetation', key, 'date_2026', source_date, normalized_date,
                       'Team confirmed all survey dates are in 2026', raw['source_row'])
            if dafor_source and dafor != 'Mixed / other' and dafor_source != dafor:
                change('vegetation', key, 'dafor_category', dafor_source, dafor,
                       'Expand DAFOR abbreviation or standardise case; ordinal category only', raw['source_row'])

    save('occurrences', observations)
    links = []
    for key in sorted({r['eventID_source'] for r in observations}):
        rows = [r for r in observations if r['eventID_source'] == key]
        first = rows[0]
        links.append({'eventID_source': key, 'event_link': first['event_link'],
                      'candidate_eventID': first['candidate_eventID'], 'occurrence_rows': len(rows),
                      'source_rows': ' | '.join(f"{r['source_sheet']}:{r['source_row']}" for r in rows)})
        if first['event_link'] != 'exact':
            issue('vegetation', key, first['event_link'],
                  'Retain source identifier. R-suffix candidate is not silently joined to event effort.'
                  if first['event_link'] == 'candidate_R_suffix' else
                  'Occurrence identifier has no event definition; retain observations without inferred effort.',
                  links[-1]['source_rows'])
    save('event_link_inventory', links)
    save('sampling_events', events)

    def positions(rows):
        return {(r['site'], r['latitude'], r['longitude']) for r in rows
                if r['coordinate_state'] == 'numeric'}

    site_summary = []
    dafor_summary = []
    taxon_summary = []
    habitat_summary = []
    for site in ['North', 'South']:
        rows = [r for r in observations if r['site'] == site]
        site_summary.append({'site': site, 'source_occurrence_rows': len(rows),
                             'exact_reported_taxon_labels': len({r['taxon_label_source'] for r in rows if r['taxon_label_source']}),
                             'distinct_source_positions': len(positions(rows)),
                             'rows_without_coordinates': sum(r['coordinate_state'] != 'numeric' for r in rows),
                             'source_event_identifiers': len({r['eventID_source'] for r in rows}),
                             'interpretation': 'Descriptive recording coverage; not standardised richness or independent quadrat count'})
        for category in ['Dominant', 'Abundant', 'Frequent', 'Occasional', 'Rare', 'Mixed / other', 'Missing']:
            dafor_summary.append({'site': site, 'dafor_category': category,
                                  'source_occurrence_rows': sum(r['dafor_category'] == category for r in rows)})
        for taxon in sorted({r['taxon_label_source'] for r in rows if r['taxon_label_source']}):
            selected = [r for r in rows if r['taxon_label_source'] == taxon]
            taxon_summary.append({'site': site, 'reported_taxon_label': taxon,
                                  'source_occurrence_rows': len(selected),
                                  'distinct_source_positions': len(positions(selected)),
                                  'dafor_categories': ' | '.join(sorted({r['dafor_category'] for r in selected})),
                                  'source_rows': ' | '.join(f"{r['source_sheet']}:{r['source_row']}" for r in selected)})
        for code in sorted({r['phase1_code_display'] for r in rows}):
            selected = [r for r in rows if r['phase1_code_display'] == code]
            habitat_summary.append({'site': site, 'phase1_code_display': code,
                                    'habitat_labels_source': ' | '.join(sorted({r['habitat_label_source'] for r in selected})),
                                    'source_occurrence_rows': len(selected),
                                    'distinct_source_positions': len(positions(selected)),
                                    'interpretation': 'Recorded position count, not habitat area; boundary positions can contribute to several codes'})
    save('site_recording_summary', site_summary)
    save('dafor_category_counts', dafor_summary)
    save('reported_taxon_summary', taxon_summary)
    save('habitat_recording_summary', habitat_summary)
    save('rows_without_coordinates', [r for r in observations if r['coordinate_state'] != 'numeric'])

    categories = ['Dominant', 'Abundant', 'Frequent', 'Occasional', 'Rare', 'Mixed / other', 'Missing']
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    for ax, site in zip(axes, ['North', 'South']):
        values = [next(r['source_occurrence_rows'] for r in dafor_summary
                       if r['site'] == site and r['dafor_category'] == cat) for cat in categories]
        ax.bar(range(len(categories)), values, color='#5a8663')
        ax.set_xticks(range(len(categories)), categories, rotation=55, ha='right')
        ax.set_title(f'{site}: {sum(values)} source rows')
        ax.set_ylabel('Vegetation occurrence rows')
    fig.suptitle('DAFOR categories in the submitted vegetation records')
    fig.text(.5, .01, 'Counts describe recording coverage; DAFOR is ordinal and survey effort differs.',
             ha='center', fontsize=9)
    fig.tight_layout(rect=[0, .06, 1, .95])
    fig.savefig(Path(out) / 'vegetation_dafor_records.svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig)
    checks = {'source_occurrence_rows': len(observations), 'sampling_event_definitions': len(events),
              'source_event_identifiers': len(links), 'link_rows_by_state': dict(collections.Counter(r['event_link'] for r in observations)),
              'site_summary': site_summary, 'DAFOR_rows_reconciled': sum(r['source_occurrence_rows'] for r in dafor_summary) == len(observations),
              'date_year_adjustments': sum(r['date_source'] != r['date_2026'] for r in observations),
              'source_workbook_unchanged': hashlib.sha256(source.read_bytes()).hexdigest() == initial_hash}
    assert checks['DAFOR_rows_reconciled'] and checks['source_workbook_unchanged']
    assert sum(r['source_occurrence_rows'] for r in taxon_summary) == sum(bool(r['taxon_label_source']) for r in observations)
    return checks


if __name__ == '__main__':
    out = ROOT / 'results/current'
    out.mkdir(parents=True, exist_ok=True)
    print(json.dumps(analyse(out, lambda *args: None, lambda *args: None), indent=2))
