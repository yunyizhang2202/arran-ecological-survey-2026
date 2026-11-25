"""Screen August-October Sentinel-2 scenes over the supplied survey outlines.

Run with QGIS/GDAL system Python. Queries use the broad public Arran area;
exact study outlines are read and rasterised locally. This does not infer
Phase 1 habitat classes from Sentinel scene-classification categories.
"""
from pathlib import Path
import concurrent.futures
import argparse
import csv
import datetime
import json
import gzip
import urllib.parse
import urllib.request
from osgeo import gdal, ogr
import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
OUT = ROOT / 'imagery'
OUT.mkdir(exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('--year', type=int, choices=[2025, 2026], default=2026)
args = parser.parse_args()
YEAR = args.year
CATALOG = OUT / f'sentinel2_arran_{YEAR}_08_10_catalog.json'
gdal.UseExceptions()
for key, value in {'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR',
                   'CPL_VSIL_CURL_ALLOWED_EXTENSIONS': '.tif',
                   'GDAL_HTTP_TIMEOUT': '25', 'GDAL_HTTP_MAX_RETRY': '0'}.items():
    gdal.SetConfigOption(key, value)


def fetch_catalog():
    params = {'collections': 'sentinel-2-l2a', 'bbox': '-5.4,55.4,-5.05,55.75',
              'datetime': f'{YEAR}-08-01T00:00:00Z/{YEAR}-10-31T23:59:59Z', 'limit': '100'}
    url = 'https://earth-search.aws.element84.com/v1/search?' + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as stream:
        response = json.load(stream)
    matched = response.get('numberMatched', response.get('context', {}).get('matched'))
    if matched is not None and matched > len(response['features']):
        raise RuntimeError('Catalogue response is paginated; retrieve remaining pages before screening')
    CATALOG.write_text(json.dumps(response, indent=2))
    CATALOG.with_suffix('.json.gz').write_bytes(gzip.compress(CATALOG.read_bytes(), mtime=0))
    return response


catalog = (json.loads(CATALOG.read_text()) if CATALOG.exists() else
           json.loads(gzip.decompress(CATALOG.with_suffix('.json.gz').read_bytes()))
           if CATALOG.with_suffix('.json.gz').exists() else fetch_catalog())
outline_source = ogr.Open(str(ROOT.parent / 'vegetation/data/arran_vegetation.gpkg'))
outlines = outline_source.GetLayerByName('plot_boundaries')
xmin, xmax, ymin, ymax = outlines.GetExtent()
bounds = [xmin - 100, ymin - 100, xmax + 100, ymax + 100]
mask = None


def crop(item, asset, resolution):
    path = OUT / f"{item['id']}_{asset}.tif"
    wanted_bounds = ([xmin - 800, ymin - 800, xmax + 800, ymax + 800]
                     if asset == 'visual' else bounds)
    rebuild = not path.exists()
    if path.exists() and asset == 'visual':
        old = gdal.Open(str(path))
        geotransform = old.GetGeoTransform()
        rebuild = abs(geotransform[0] - wanted_bounds[0]) > 2 or abs(geotransform[3] - wanted_bounds[3]) > 2
        old = None
    if rebuild:
        source = gdal.Open('/vsicurl/' + item['assets'][asset]['href'])
        target = gdal.Warp(str(path), source, dstSRS='EPSG:27700',
                           outputBounds=wanted_bounds, xRes=resolution, yRes=resolution,
                           resampleAlg='near', creationOptions=['COMPRESS=DEFLATE'])
        if target is None:
            raise RuntimeError('Crop failed')
        target = None
    return path


def masks(reference):
    result = {}
    for site in ['North', 'South']:
        target = gdal.GetDriverByName('MEM').Create('', reference.RasterXSize,
                                                   reference.RasterYSize, 1, gdal.GDT_Byte)
        target.SetGeoTransform(reference.GetGeoTransform())
        target.SetProjection(reference.GetProjection())
        outlines.SetAttributeFilter(f"site = '{site}'")
        gdal.RasterizeLayer(target, [1], outlines, burn_values=[1])
        result[site] = target.ReadAsArray().astype(bool)
    outlines.SetAttributeFilter(None)
    return result


items = catalog['features']
# Read one grid to create local plot masks, before concurrent read-only crops.
first = crop(items[0], 'scl', 20)
mask = masks(gdal.Open(str(first)))


def screen(item):
    try:
        path = crop(item, 'scl', 20)
        data = gdal.Open(str(path)).ReadAsArray()
        rows = []
        for site, selection in mask.items():
            values = data[selection]
            rows.append({'scene_id': item['id'], 'acquisition_datetime': item['properties']['datetime'],
                         'site': site, 'tile_cloud_percent': item['properties'].get('eo:cloud_cover'),
                         'plot_scl_pixels_20m': len(values),
                         'plot_cloud_percent_scl8_9_10': round(100 * np.isin(values, [8, 9, 10]).mean(), 2),
                         'plot_cloud_shadow_percent_scl3': round(100 * (values == 3).mean(), 2),
                         'plot_vegetation_percent_scl4': round(100 * (values == 4).mean(), 2),
                         'plot_unclassified_percent_scl7': round(100 * (values == 7).mean(), 2),
                         'plot_nodata_percent_scl0': round(100 * (values == 0).mean(), 2),
                         'plot_uncertain_percent': round(100 * (~np.isin(values, [4, 5, 6])).mean(), 2),
                         'plot_scl_histogram': json.dumps(dict(zip(*[a.tolist() for a in np.unique(values, return_counts=True)]))),
                         'read_status': 'success'})
        return rows
    except Exception as exc:
        return [{'scene_id': item['id'], 'site': site, 'read_status': str(exc)} for site in ['North', 'South']]


records = []
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for result in pool.map(screen, items):
        records.extend(result)
        print(result[0]['scene_id'], [(r['site'], r.get('plot_cloud_percent_scl8_9_10'),
                                       r.get('plot_cloud_shadow_percent_scl3'), r.get('plot_uncertain_percent'),
                                       r['read_status']) for r in result], flush=True)
fields = list(dict.fromkeys(key for row in records for key in row))
with (ROOT / f'tables/seasonal_{YEAR}_08_10_cloud_screen.csv').open('w', newline='') as stream:
    writer = csv.DictWriter(stream, fields)
    writer.writeheader()
    writer.writerows(records)
ranked = []
for item in items:
    rows = [r for r in records if r['scene_id'] == item['id']]
    if all(r['read_status'] == 'success' for r in rows):
        uncertain = max(r['plot_uncertain_percent'] for r in rows)
        proximity = abs((datetime.date.fromisoformat(item['properties']['datetime'][:10])
                         - datetime.date(YEAR, 9, 14)).days)
        # Prefer >=95% clear/classified ground on BOTH plots, then closeness
        # to the field season. If none exist, retain the best available scenes.
        bucket = 0 if uncertain <= 5 else 1 if uncertain <= 20 else 2
        score = (bucket, proximity, uncertain) if bucket < 2 else (bucket, uncertain, proximity)
        ranked.append((score, item))
ranked.sort(key=lambda entry: entry[0])
selected = [entry[1] for entry in ranked[:3]]
for item in selected:
    crop(item, 'visual', 10)
(OUT / f'selected_scenes_{YEAR}_08_10.json').write_text(json.dumps(selected, indent=2))
print('Selected:', [item['id'] for item in selected])
