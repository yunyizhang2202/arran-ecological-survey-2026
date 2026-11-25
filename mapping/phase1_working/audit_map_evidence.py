"""Review persisted units against all field points and dated SCL quality chips.

Adds evidence fields and a clipped primary-image quality overlay, preserving
every existing habitat geometry and classification. QGIS/GDAL Python; offline.
Percentages count native 20 m SCL pixel centres, never habitat cover or accuracy.
"""
from pathlib import Path
import collections
import csv
import hashlib
import json
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import numpy as np
from osgeo import gdal, ogr
from qgis.core import (QgsApplication, QgsProject, QgsVectorLayer, QgsGeometry,
                       QgsCoordinateReferenceSystem, QgsCoordinateTransform,
                       QgsField, QgsFeature, QgsVectorFileWriter)
from qgis.PyQt.QtCore import QVariant

HERE = Path(__file__).resolve().parent
app = QgsApplication([], False)
app.initQgis()
project = QgsProject.instance()
crs = QgsCoordinateReferenceSystem('EPSG:27700')
project.setCrs(crs)
gpkg = HERE / 'data/phase1_working.gpkg'
units = QgsVectorLayer(f'{gpkg}|layername=phase1_habitat_polygons', 'units', 'ogr')
plots = QgsVectorLayer(str(HERE.parent / 'vegetation/data/arran_vegetation.gpkg') + '|layername=plot_boundaries', 'plots', 'ogr')
assert units.isValid() and plots.isValid()
before = {f['habitat_id']: (bytes(f.geometry().asWkb()).hex(), str(f['phase1_code']))
          for f in units.getFeatures()}
plot_geometries = {f['site']: f.geometry() for f in plots.getFeatures()}


def read(name):
    return list(csv.DictReader((HERE / 'tables' / name).open(encoding='utf-8-sig')))


def save(name, rows):
    fields = list(dict.fromkeys(k for r in rows for k in r)) or ['no_rows']
    with (HERE / 'tables' / name).open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'), crs, project)
points = []
for filename, kind, key in [('vegetation_position_index.csv', 'vegetation', 'point_id'),
                            ('bog_phase1_position_index.csv', 'bog_phase1', 'map_id'),
                            ('bog_context_position_index.csv', 'bog_context', 'map_id')]:
    for r in read(filename):
        if r.get('map_status', 'shown_at_source_coordinate') != 'shown_at_source_coordinate':
            continue
        pt = transform.transform(float(r['longitude']), float(r['latitude']))
        points.append((dict(r, evidence_type=kind, evidence_id=r[key]), QgsGeometry.fromPointXY(pt)))

links = []
for unit in units.getFeatures():
    for r, pt in points:
        if r['site'] != unit['site']:
            continue
        distance = unit.geometry().distance(pt)
        if distance > 30:
            continue
        links.append({'habitat_id': unit['habitat_id'], 'evidence_id': r['evidence_id'],
                      'evidence_type': r['evidence_type'], 'source_codes': r.get('phase1_codes', ''),
                      'relation': 'inside' if unit.geometry().intersects(pt) else 'within_30m_review',
                      'distance_m': round(distance, 2),
                      'originally_selected_support': r['evidence_id'] in str(unit['supporting_point_ids']).split(' | '),
                      'source_rows_or_event': r.get('source_rows', r.get('eventID', '')),
                      'target_note': r.get('target_notes', r.get('habitat_description', '')),
                      'interpretation': 'Spatial evidence index only; a nearby point does not validate a boundary or unit dominance'})
save('all_boundary_field_evidence.csv', links)

manifest = json.loads((HERE / 'imagery/imagery_source_manifest.json').read_text())
assert all(hashlib.sha256((HERE / 'imagery' / s['file']).read_bytes()).hexdigest() == s['sha256']
           for s in manifest['sources'])
quality = []
primary = None
for source in manifest['sources']:
    if source['asset'] != 'scl':
        continue
    ds = gdal.Open(str(HERE / 'imagery' / source['file']))
    array = ds.ReadAsArray()
    if source['acquisition_datetime'].startswith('2026-09-11'):
        primary = (source, ds)
    for entity, features in [('unit', list(units.getFeatures())), ('plot', list(plots.getFeatures()))]:
        for f in features:
            memory = ogr.GetDriverByName('Memory').CreateDataSource('')
            vector = memory.CreateLayer('clip', srs=ds.GetSpatialRef(), geom_type=ogr.wkbMultiPolygon)
            shape = ogr.Feature(vector.GetLayerDefn())
            shape.SetGeometry(ogr.CreateGeometryFromWkb(bytes(f.geometry().asWkb())))
            vector.CreateFeature(shape)
            raster = gdal.GetDriverByName('MEM').Create('', ds.RasterXSize, ds.RasterYSize, 1, gdal.GDT_Byte)
            raster.SetGeoTransform(ds.GetGeoTransform())
            raster.SetProjection(ds.GetProjection())
            gdal.RasterizeLayer(raster, [1], vector, burn_values=[1])
            values = array[raster.ReadAsArray() == 1]
            histogram = collections.Counter(map(int, values))
            n = len(values)
            pct = lambda codes: round(100 * sum(histogram[c] for c in codes) / n, 4) if n else ''
            quality.append({'entity': entity, 'id': f['habitat_id'] if entity == 'unit' else f['site'],
                            'site': f['site'], 'scene_id': source['scene_id'],
                            'acquisition_date': source['acquisition_datetime'][:10],
                            'native_scl_resolution_m': 20, 'pixel_centres_in_geometry': n,
                            'cloud_percent_scl8_9_10': pct([8, 9, 10]),
                            'shadow_percent_scl3': pct([3]),
                            'other_excluded_percent_scl0_1_2_7_11': pct([0, 1, 2, 7, 11]),
                            'clear_classified_percent_scl4_5_6': pct([4, 5, 6]),
                            'scl_histogram': json.dumps(dict(sorted(histogram.items()))),
                            'interpretation': 'Native SCL pixel-centre screen; no accuracy, haze, habitat-cover or phenological-equivalence claim'})
save('boundary_imagery_quality.csv', quality)

# Draw actual quality-cell footprints, clipped to survey limits. These masks
# mark obstructed source imagery, not habitat boundaries or uncertain buffers.
source, ds = primary
mask = QgsVectorLayer('MultiPolygon?crs=EPSG:27700', 'primary_imagery_quality_flags', 'memory')
fields = ['site', 'scl_class', 'quality_label', 'scene_id', 'acquisition_date', 'native_resolution_m']
mask.dataProvider().addAttributes([QgsField(k, QVariant.String) for k in fields])
mask.updateFields()
vector_ds = ogr.GetDriverByName('Memory').CreateDataSource('')
vectors = vector_ds.CreateLayer('scl', geom_type=ogr.wkbPolygon)
vectors.CreateField(ogr.FieldDefn('value', ogr.OFTInteger))
gdal.Polygonize(ds.GetRasterBand(1), None, vectors, 0)
labels = {0: 'No data', 1: 'Defective pixel', 2: 'Dark area', 3: 'Cloud shadow',
          7: 'Unclassified', 8: 'Cloud', 9: 'Cloud', 10: 'Cirrus', 11: 'Snow / ice'}
features = []
for f in vectors:
    value = f.GetField('value')
    if value not in labels:
        continue
    geom = QgsGeometry()
    geom.fromWkb(bytes(f.GetGeometryRef().ExportToWkb()))
    for site, plot in plot_geometries.items():
        clipped = geom.intersection(plot)
        if clipped.isEmpty() or clipped.area() < .001:
            continue
        clipped.convertToMultiType()
        feature = QgsFeature(mask.fields())
        feature.setGeometry(clipped)
        feature.setAttributes([site, str(value), labels[value], source['scene_id'],
                               source['acquisition_datetime'][:10], '20'])
        features.append(feature)
mask.dataProvider().addFeatures(features)
options = QgsVectorFileWriter.SaveVectorOptions()
options.driverName = 'GPKG'
options.layerName = 'primary_imagery_quality_flags'
options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
result = QgsVectorFileWriter.writeAsVectorFormatV3(mask, str(gpkg), project.transformContext(), options)
assert result[0] == QgsVectorFileWriter.NoError, result

new_fields = ['evidence_review_date', 'classification_support', 'boundary_confidence',
              'comparison_dates', 'primary_2026_cloud_percent', 'primary_2026_shadow_percent',
              'all_nearby_evidence_ids', 'quality_interpretation']
assert units.startEditing()
for key in new_fields:
    if units.fields().indexOf(key) < 0:
        units.addAttribute(QgsField(key, QVariant.String))
units.updateFields()
for f in units.getFeatures():
    q = next(r for r in quality if r['entity'] == 'unit' and r['id'] == f['habitat_id'] and r['acquisition_date'] == '2026-09-11')
    values = {'evidence_review_date': '2026-11-25',
              'classification_support': 'Field woodland point retained; envelope extent unresolved' if f['unit_role'] == 'unresolved_woodland_margin' else 'Field source code supports type; unit extent unverified' if f['phase1_code'] else 'Multiple field codes; whole-unit dominance unassigned',
              'boundary_confidence': 'low',
              'comparison_dates': '2026-09-11 | 2026-09-28 | 2026-10-01 | 2025-08-17 | 2025-08-22 | 2025-09-26 | 2023-06-16 | LiDAR 2025 capture window',
              'primary_2026_cloud_percent': str(q['cloud_percent_scl8_9_10']),
              'primary_2026_shadow_percent': str(q['shadow_percent_scl3']),
              'all_nearby_evidence_ids': ' | '.join(r['evidence_id'] for r in links if r['habitat_id'] == f['habitat_id']),
              'quality_interpretation': '20 m SCL pixel-centre percentages; residual haze unquantified. See boundary_imagery_quality.csv.'}
    for key, value in values.items():
        assert units.changeAttributeValue(f.id(), units.fields().indexOf(key), value)
assert units.commitChanges(), units.commitErrors()
after = {f['habitat_id']: (bytes(f.geometry().asWkb()).hex(), str(f['phase1_code']))
         for f in units.getFeatures()}
assert before == after, 'An existing geometry or habitat code changed'
save('candidate_boundary_units.csv', [{field.name(): f[field.name()] for field in units.fields() if field.name() != 'fid'}
                                      for f in units.getFeatures()])
checks = {'review_date': '2026-11-25', 'habitat_units': len(before),
          'scope': 'This evidence-index update preserves its current input geometries/codes; separate delineation decisions may revise earlier generated drafts',
          'all_existing_geometry_and_codes_unchanged': before == after,
          'field_evidence_links': len(links), 'imagery_quality_rows': len(quality),
          'imagery_manifest_hashes_match': True, 'primary_quality_overlay_features': len(features),
          'field_verified_boundaries': 0, 'independent_mapping_no_Xiuh_files_required': True,
          'geometry_sha256': {k: hashlib.sha256(bytes.fromhex(v[0])).hexdigest() for k, v in before.items()}}
(HERE / 'delineation/evidence_review_checks.json').write_text(json.dumps(checks, indent=2) + '\n')
print(json.dumps(checks, indent=2))
