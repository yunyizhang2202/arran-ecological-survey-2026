"""Compare online copied cell values with the preserved 24-Nov XLSX snapshot.

This is a values-only extraction, not a downloaded replacement workbook.
The original common rows must reconcile. New rows retain their source indices.
"""
from pathlib import Path
import collections
import csv
import datetime
import json
import warnings
import openpyxl
from insect_source import load_table

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/verification'
OUT.mkdir(exist_ok=True)


def normal(value):
    if value is None:
        return ''
    if isinstance(value, datetime.datetime):
        return value.date().isoformat()
    try:
        return str(float(value))
    except (TypeError, ValueError):
        return str(value)


with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    old = openpyxl.load_workbook(ROOT / 'data/raw/insects.xlsx', data_only=True)
changes = []
summary = {}
for name, key in [('Sampling Events', 'eventID'), ('Associated Occurrences', 'occurrenceID')]:
    values = list(old[name].values)
    previous = [dict(zip(values[0], row)) | {'source_row': i}
                for i, row in enumerate(values[1:], 2) if any(v is not None for v in row)]
    current = load_table(name)
    old_groups, new_groups = collections.defaultdict(list), collections.defaultdict(list)
    for row in previous:
        old_groups[row[key]].append(row)
    for row in current:
        new_groups[row[key]].append(row)
    common_changed = 0
    for ident in sorted(old_groups.keys() | new_groups.keys()):
        earlier, later = old_groups.get(ident, []), new_groups.get(ident, [])
        if not earlier or not later:
            for row in later or earlier:
                changes.append({'sheet': name, 'identifier': ident,
                                'change': 'added_row' if later else 'removed_row',
                                'source_row_old': '' if later else row['source_row'],
                                'source_row_new': row['source_row'] if later else '',
                                'field': '', 'old': '', 'new': json.dumps(row, ensure_ascii=False)})
            continue
        assert len(earlier) == len(later), ('duplicate-key multiplicity changed', ident)
        for before, after in zip(earlier, later):
            for field in values[0]:
                if normal(before[field]) != normal(after.get(field)):
                    common_changed += 1
                    changes.append({'sheet': name, 'identifier': ident, 'change': 'cell_changed',
                                    'source_row_old': before['source_row'], 'source_row_new': after['source_row'],
                                    'field': field, 'old': str(before[field]), 'new': str(after.get(field))})
    summary[name] = {'old_rows': len(previous), 'new_rows': len(current),
                     'added_rows': sum(len(new_groups[k]) for k in new_groups.keys() - old_groups.keys()),
                     'removed_rows': sum(len(old_groups[k]) for k in old_groups.keys() - new_groups.keys()),
                     'changed_common_cells': common_changed}
    assert not (old_groups.keys() - new_groups.keys())
    assert common_changed == 0, 'Common cells changed: inspect the recorded differences before promotion'
with (OUT / 'insect_source_diff_2026-11-26.csv').open('w', newline='', encoding='utf-8') as stream:
    writer = csv.DictWriter(stream, ['sheet', 'identifier', 'change', 'source_row_old', 'source_row_new', 'field', 'old', 'new'])
    writer.writeheader()
    writer.writerows(changes)
assert summary['Associated Occurrences']['added_rows'] == 19
assert summary['Sampling Events']['added_rows'] == 13
(OUT / 'insect_source_diff_2026-11-26.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
