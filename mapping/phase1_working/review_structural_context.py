"""Summarise historical LiDAR structure within draft units and supplied plots.

Height thresholds describe DSM-minus-DTM raster pixels, not habitat classes,
verified canopy cover or validated tree measurements. Geometry is never changed.
"""
from pathlib import Path
import csv
import hashlib
import json
import numpy as np
from osgeo import gdal, ogr

gdal.UseExceptions()
HERE = Path(__file__).resolve().parent
source = HERE / 'imagery/lidar_2025/NLP_2025_surface_minus_terrain_1m.tif'
ds = gdal.Open(str(source))
array = ds.ReadAsArray()
nodata = ds.GetRasterBand(1).GetNoDataValue()
records = []
for entity, filename, layername, key in [
        ('unit', HERE / 'data/phase1_working.gpkg', 'phase1_habitat_polygons', 'habitat_id'),
        ('plot', HERE.parent / 'vegetation/data/arran_vegetation.gpkg', 'plot_boundaries', 'site')]:
    vector = ogr.Open(str(filename))
    layer = vector.GetLayerByName(layername)
    for feature in layer:
        memory = ogr.GetDriverByName('Memory').CreateDataSource('')
        shapes = memory.CreateLayer('shape', srs=ds.GetSpatialRef(), geom_type=ogr.wkbMultiPolygon)
        shape = ogr.Feature(shapes.GetLayerDefn())
        shape.SetGeometry(feature.GetGeometryRef())
        shapes.CreateFeature(shape)
        mask = gdal.GetDriverByName('MEM').Create('', ds.RasterXSize, ds.RasterYSize, 1, gdal.GDT_Byte)
        mask.SetGeoTransform(ds.GetGeoTransform())
        mask.SetProjection(ds.GetProjection())
        gdal.RasterizeLayer(mask, [1], shapes, burn_values=[1])
        selected = array[mask.ReadAsArray() == 1]
        valid = selected[(selected != nodata) & np.isfinite(selected)]
        assert len(selected) and len(valid)
        records.append({'entity': entity, 'id': feature.GetField(key), 'site': feature.GetField('site'),
                        'pixel_centres_in_geometry': len(selected), 'valid_paired_pixels': len(valid),
                        'valid_percent': round(100 * len(valid) / len(selected), 4),
                        'median_surface_minus_terrain_m': round(float(np.median(valid)), 3),
                        'p95_surface_minus_terrain_m': round(float(np.percentile(valid, 95)), 3),
                        'pixels_over_2m_percent': round(100 * float(np.mean(valid > 2)), 4),
                        'pixels_over_5m_percent': round(100 * float(np.mean(valid > 5)), 4),
                        'negative_difference_pixel_percent': round(100 * float(np.mean(valid < 0)), 4),
                        'source_capture_window': '2025-05-19 to 2025-12-31; exact local date unconfirmed',
                        'interpretation': 'Historical structural proxy; thresholds are not habitat area, canopy-cover accuracy or habitat validation'})
path = HERE / 'tables/lidar_structural_review.csv'
with path.open('w', newline='') as stream:
    writer = csv.DictWriter(stream, list(records[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
checks = {'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
          'source_capture_year': 2025, 'exact_local_capture_date_confirmed': False,
          'plot_valid_percent': {r['site']: r['valid_percent'] for r in records if r['entity'] == 'plot'},
          'units_reviewed': sum(r['entity'] == 'unit' for r in records),
          'automatic_habitat_classification': False, 'existing_boundaries_modified': False}
(HERE / 'delineation/lidar_review_checks.json').write_text(json.dumps(checks, indent=2) + '\n')
print(json.dumps(checks, indent=2))
