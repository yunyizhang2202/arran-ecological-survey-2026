"""Clip public 2025 Scottish NLP DSM/DTM for structural interpretation.

Queries the JNCC catalogue using its documented WKT footprint. Keeps source
capture window and actual tile URLs. Surface minus terrain is a structural
proxy, not a habitat class, true canopy-height validation or a 2026 survey.
"""
from pathlib import Path
import concurrent.futures
import gzip
import hashlib
import json
import os
import urllib.request
import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
gdal.SetConfigOption('GDAL_HTTP_TIMEOUT', '30')
gdal.SetConfigOption('GDAL_HTTP_MAX_RETRY', '2')
gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'imagery/lidar_2025'
OUT.mkdir(exist_ok=True)
api = 'https://api.remotesensing.data.gov.scot'
query = {'collections': [f'scotland-gov/lidar/national-lidar-programme/{m}' for m in ['dtm', 'dsm']],
         'footprint': 'POLYGON((-5.30 55.69,-5.25 55.69,-5.25 55.715,-5.30 55.715,-5.30 55.69))',
         'spatialop': 'intersects', 'limit': 50, 'offset': 0}
request = urllib.request.Request(api + '/search/product', data=json.dumps(query).encode(), headers={'Content-Type': 'application/json'})
with urllib.request.urlopen(request, timeout=30) as response:
    catalogue = json.load(response)
assert len(catalogue['result']) < 50, 'Paginate product search'
with gzip.open(OUT / 'product_search.json.gz', 'wt') as stream:
    json.dump(catalogue, stream)
with urllib.request.urlopen(api + '/search/collection/scotland-gov/lidar/national-lidar-programme/*', timeout=30) as response:
    collections = json.load(response)
with gzip.open(OUT / 'collection_metadata.json.gz', 'wt') as stream:
    json.dump(collections, stream)
plots = gdal.OpenEx(str(HERE.parent / 'vegetation/data/arran_vegetation.gpkg'))
layer = plots.GetLayerByName('plot_boundaries')
b = layer.GetExtent()
extent = [int(np.floor(b[0] - 150)), int(np.floor(b[2] - 150)), int(np.ceil(b[1] + 150)), int(np.ceil(b[3] + 150))]
bng = osr.SpatialReference()
bng.ImportFromEPSG(27700)
wgs = osr.SpatialReference()
wgs.ImportFromEPSG(4326)
for crs in [bng, wgs]:
    crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
transform = osr.CoordinateTransformation(wgs, bng)
selected = []
for item in catalogue['result']:
    geometry = ogr.CreateGeometryFromJson(json.dumps(item['footprint']))
    geometry.Transform(transform)
    a, c, d, e = geometry.GetEnvelope()
    if a < extent[2] and c > extent[0] and d < extent[3] and e > extent[1]:
        selected.append(item)


def clip(method):
    inputs = [r['data']['product']['http']['url'] for r in selected if r['collectionName'].endswith('/' + method)]
    assert inputs
    target = OUT / f'NLP_2025_{method}_1m_context.tif'
    gdal.Warp(str(target), ['/vsicurl/' + url for url in inputs], format='GTiff',
              outputBounds=extent, xRes=1, yRes=1, dstSRS='EPSG:27700',
              resampleAlg='average', dstNodata=-9999,
              creationOptions=['COMPRESS=DEFLATE', 'TILED=YES', 'PREDICTOR=3'])
    return target


with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    dtm_path, dsm_path = list(pool.map(clip, ['dtm', 'dsm']))
dtm, dsm = gdal.Open(str(dtm_path)), gdal.Open(str(dsm_path))
terrain, surface = dtm.ReadAsArray(), dsm.ReadAsArray()
valid = (terrain != -9999) & (surface != -9999) & np.isfinite(terrain) & np.isfinite(surface)
height = np.where(valid, surface - terrain, -9999).astype(np.float32)
target = OUT / 'NLP_2025_surface_minus_terrain_1m.tif'
result = gdal.GetDriverByName('GTiff').Create(str(target), dtm.RasterXSize, dtm.RasterYSize, 1, gdal.GDT_Float32,
                                           options=['COMPRESS=DEFLATE', 'TILED=YES', 'PREDICTOR=3'])
result.SetProjection(dtm.GetProjection())
result.SetGeoTransform(dtm.GetGeoTransform())
result.GetRasterBand(1).SetNoDataValue(-9999)
result.GetRasterBand(1).WriteArray(height)
result = None
files = [dtm_path, dsm_path, target]
metadata = {'retrieval_date': '2026-11-25', 'capture_window': ['2025-05-19', '2025-12-31'],
            'exact_local_capture_date_confirmed': False, 'native_resolution_m': .5, 'output_pixel_m': 1,
            'derivation': 'Difference between paired 1 m average-resampled DSM and DTM; negative values retained',
            'interpretation': 'Historical structural surface-height proxy only; buildings and processing effects are not separated. No automatic habitat classification.',
            'licence': 'Open Government Licence v3',
            'attribution': 'Crown copyright Scottish Government; Crown copyright and database right (2025)',
            'source_api': api, 'query': query, 'output_bounds_bng': extent,
            'selected_sources': [{'name': r['name'], 'url': r['data']['product']['http']['url'],
                                  'native_file_bytes': r['data']['product']['http']['size'],
                                  'tile': r['properties']['osgbGridRef']} for r in selected],
            'paired_valid_pixel_percent_context': 100 * float(valid.mean()),
            'files': [{'file': p.name, 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],
            'api_reference': 'https://github.com/jncc/scottish-lidar'}
(OUT / 'lidar_source_manifest.json').write_text(json.dumps(metadata, indent=2) + '\n')
print(json.dumps({'selected_tiles': len(selected), 'paired_valid_pixel_percent': metadata['paired_valid_pixel_percent_context'], 'files': metadata['files']}, indent=2))
