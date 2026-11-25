"""Convert explicitly traced image vertices to provisional, reviewable units.

No habitat interpolation is performed. Confirmed point codes remain source
evidence; mixed interpretation units receive no invented dominant code.
"""
from pathlib import Path
import argparse
import collections
import csv
import json
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from qgis.core import *
from qgis.PyQt.QtCore import QVariant

ROOT = Path(__file__).resolve().parent
spec = json.loads((ROOT / 'delineation/manual_boundary_drafts.json').read_text())
parser = argparse.ArgumentParser()
parser.add_argument('--replace-generated', action='store_true', help='Replace this script\'s previous provisional units only')
args = parser.parse_args()
app = QgsApplication([], False)
app.initQgis()
project = QgsProject.instance()
crs = QgsCoordinateReferenceSystem('EPSG:27700')
project.setCrs(crs)
gpkg = ROOT / 'data/phase1_working.gpkg'
old = QgsVectorLayer(f'{gpkg}|layername=phase1_habitat_polygons', 'existing', 'ogr')
if old.isValid() and old.featureCount():
    if not args.replace_generated:
        raise RuntimeError('Habitat layer already contains features; existing edits are preserved. Review before replacing generated units.')
    if any(f['delineator'] != 'AI-assisted desk interpretation; student review required'
           or f['verification_status'] != 'provisional imagery interpretation' for f in old.getFeatures()):
        raise RuntimeError('Layer contains reviewed/user features; do not replace them with generated drafts')
old = None
plots_layer = QgsVectorLayer(str(ROOT.parent / 'vegetation/data/arran_vegetation.gpkg') + '|layername=plot_boundaries', 'plots', 'ogr')
assert plots_layer.isValid()
plots = {str(f['site']): QgsGeometry(f.geometry()) for f in plots_layer.getFeatures()}


def read(name):
    return list(csv.DictReader((ROOT / 'tables' / name).open(encoding='utf-8-sig')))


points = {r['point_id']: r for r in read('vegetation_position_index.csv')}
bog_occurrences = list(csv.DictReader((ROOT.parents[1] / 'results/current/bog/phase1_vegetation_occurrences.csv').open()))
for row in read('bog_phase1_position_index.csv'):
    points[row['map_id']] = dict(row, point_id=row['map_id'],
                                 source_rows=' | '.join('bog.xlsx:Associated Occurrences:' + r['source_row']
                                                        for r in bog_occurrences if r['eventID_analysis'] == row['eventID']))
notes = {r['point_id']: r['note_id'] for r in read('target_note_index.csv')}
point_transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'), crs, project)
point_geometries = {}
for key, r in points.items():
    q = point_transform.transform(float(r['longitude']), float(r['latitude']))
    point_geometries[key] = QgsGeometry.fromPointXY(q)

fields = ['habitat_id', 'site', 'phase1_code', 'habitat_label', 'boundary_basis', 'verification_status',
          'confidence', 'supporting_point_ids', 'target_note_ids', 'imagery_source', 'imagery_date',
          'survey_date', 'delineator', 'decision_notes', 'unit_role', 'candidate_codes_source',
          'classification_basis', 'source_frame', 'area_m2', 'area_ha']
units = []
links = []
used = {site: QgsGeometry() for site in plots}
for raw in spec['units']:
    frame = spec['frames'][raw['frame']]
    a, b, c, d = frame['extent']
    vertices = [QgsPointXY(a + x / frame['width'] * (c - a), d - y / frame['height'] * (d - b))
                for x, y in raw['vertices']]
    geometry = QgsGeometry.fromPolygonXY([vertices + [vertices[0]]])
    source_crs = QgsCoordinateReferenceSystem(frame['crs'])
    if source_crs != crs:
        geometry.transform(QgsCoordinateTransform(source_crs, crs, project))
    geometry = geometry.makeValid().intersection(plots[raw['site']])
    if not used[raw['site']].isEmpty():
        geometry = geometry.difference(used[raw['site']])
    geometry = geometry.makeValid()
    assert not geometry.isEmpty() and geometry.area() > 1, ('Empty traced unit', raw['habitat_id'])
    geometry.convertToMultiType()
    used[raw['site']] = geometry if used[raw['site']].isEmpty() else used[raw['site']].combine(geometry)
    support = []
    for key in raw['supporting_point_ids']:
        pt = point_geometries[key]
        distance = geometry.distance(pt)
        inside = geometry.intersects(pt)
        # A 30 m association screen is for review only, not a measured GPS or
        # boundary accuracy. Distant supplied links never support classification.
        usable = inside or distance <= 30
        if usable:
            support.append(key)
        links.append({'habitat_id': raw['habitat_id'], 'point_id': key,
                      'source_codes': points[key]['phase1_codes'], 'inside_candidate': inside,
                      'distance_to_candidate_m': round(distance, 2),
                      'association_status': 'inside' if inside else 'near_margin_review' if usable else 'distant_review_only',
                      'used_as_unit_support': usable, 'source_rows': points[key]['source_rows'],
                      'target_note': points[key]['target_notes']})
    row = {'habitat_id': raw['habitat_id'], 'site': raw['site'], 'phase1_code': raw['phase1_code'],
           'habitat_label': raw['habitat_label'], 'boundary_basis': raw['boundary_basis'],
           'verification_status': 'provisional imagery interpretation', 'confidence': 'low',
           'supporting_point_ids': ' | '.join(support),
           'target_note_ids': ' | '.join(notes[key] for key in support if key in notes),
           'imagery_source': frame['source_scene'], 'imagery_date': frame['date'],
           'survey_date': '2026-09-13 to 2026-09-15',
           'delineator': 'AI-assisted desk interpretation; student review required',
           'decision_notes': raw['review_needed'], 'unit_role': raw['unit_role'],
           'candidate_codes_source': ' | '.join(sorted({code.strip() for key in support
                                                       for code in points[key]['phase1_codes'].split('|')})),
           'classification_basis': raw['classification_basis'], 'source_frame': raw['frame'],
           'area_m2': geometry.area(), 'area_ha': geometry.area() / 10000}
    assert support, ('No spatially relevant field support', raw['habitat_id'])
    units.append((row, geometry))


def write_layer(name, fields, rows):
    memory = QgsVectorLayer('MultiPolygon?crs=EPSG:27700', name, 'memory')
    memory.dataProvider().addAttributes([QgsField(key, QVariant.Double if key in ['area_m2', 'area_ha'] else QVariant.String) for key in fields])
    memory.updateFields()
    features = []
    for row, geometry in rows:
        f = QgsFeature(memory.fields())
        f.setAttributes([row.get(key, '') for key in fields])
        f.setGeometry(geometry)
        features.append(f)
    memory.dataProvider().addFeatures(features)
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = 'GPKG'
    options.layerName = name
    options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
    result = QgsVectorFileWriter.writeAsVectorFormatV3(memory, str(gpkg), project.transformContext(), options)
    assert result[0] == QgsVectorFileWriter.NoError, result
    return memory


habitats = write_layer('phase1_habitat_polygons', fields, units)
remainder = []
coverage = []
for site, plot in plots.items():
    remaining = plot.difference(used[site]).makeValid()
    remaining.convertToMultiType()
    remainder.append(({'site': site, 'status': 'Habitat boundaries not yet delineated',
                       'interpretation': 'May contain known habitat points; no polygon class assigned',
                       'area_m2': remaining.area(), 'area_ha': remaining.area() / 10000}, remaining))
    coverage.append({'site': site, 'plot_area_ha': plot.area() / 10000,
                     'candidate_geometry_ha': used[site].area() / 10000,
                     'not_delineated_ha': remaining.area() / 10000,
                     'candidate_geometry_percent': 100 * used[site].area() / plot.area(),
                     'interpretation': 'Geometric draft coverage only; not a habitat-area estimate'})
    assert abs(plot.area() - used[site].area() - remaining.area()) < .01
write_layer('undelineated_areas', list(remainder[0][0]), remainder)


def csv_save(name, rows):
    keys = list(dict.fromkeys(key for row in rows for key in row))
    with (ROOT / 'tables' / name).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, keys, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


csv_save('candidate_boundary_units.csv', [row for row, _ in units])
csv_save('candidate_boundary_source_links.csv', links)
csv_save('candidate_boundary_coverage.csv', coverage)
for i, (row, geometry) in enumerate(units):
    assert geometry.isGeosValid(), row['habitat_id']
    assert geometry.difference(plots[row['site']]).area() < .001
    for other, geom in units[i + 1:]:
        if row['site'] == other['site']:
            assert geometry.intersection(geom).area() < .001, (row['habitat_id'], other['habitat_id'])
options = QgsVectorFileWriter.SaveVectorOptions()
options.driverName = 'GeoJSON'
options.layerOptions = ['RFC7946=YES']
options.ct = QgsCoordinateTransform(crs, QgsCoordinateReferenceSystem('EPSG:4326'), project)
assert QgsVectorFileWriter.writeAsVectorFormatV3(habitats, str(ROOT / 'delineation/candidate_boundary_units.geojson'), project.transformContext(), options)[0] == QgsVectorFileWriter.NoError
checks = {'candidate_units': len(units), 'units_with_provisional_source_code': sum(bool(r['phase1_code']) for r, _ in units),
          'units_without_assigned_dominant_code': sum(not r['phase1_code'] for r, _ in units),
          'mixed_units_without_assigned_dominant_code': sum(r['unit_role'] == 'unclassified_interpretation_unit' for r, _ in units),
          'unresolved_woodland_envelopes': sum(r['unit_role'] == 'unresolved_woodland_margin' for r, _ in units),
          'all_boundaries_provisional': True, 'all_geometries_valid': True, 'overlap_area_within_tolerance': True,
          'clipped_to_supplied_plots': True, 'unallocated_area_retained': True, 'field_verified_boundaries': 0,
          'coverage': coverage, 'method': spec['method']}
(ROOT / 'delineation/draft_boundary_checks.json').write_text(json.dumps(checks, indent=2) + '\n')
print(json.dumps(checks, indent=2))
