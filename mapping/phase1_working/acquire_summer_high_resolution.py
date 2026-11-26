"""Acquire a small georeferenced summer Wayback context for the two plots.

Archived publication: 2025-09-04, release 52304. Acquisition must be verified
from the matching scale-specific source footprints before downloading. Tiles
are retained as a local crop for attributed project interpretation, not relicensed.
Run with GDAL Python. No sharpening, segmentation or habitat interpolation.
"""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import math
import tempfile
import urllib.parse
import urllib.request
from osgeo import gdal, osr

gdal.UseExceptions()
HERE = Path(__file__).resolve().parent
OUT = HERE / 'imagery/high_resolution_search'
OUT.mkdir(exist_ok=True)
release = '52304'
zoom = 17
config = json.load(urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json', timeout=30))
item = config[release]
assert '2025-09-04' in item['itemTitle']
data = gdal.OpenEx(str(HERE.parent / 'vegetation/data/arran_vegetation.gpkg'))
bounds = data.GetLayerByName('plot_boundaries').GetExtent()
bng = osr.SpatialReference()
bng.ImportFromEPSG(27700)
merc = osr.SpatialReference()
merc.ImportFromEPSG(3857)
for crs in [bng, merc]:
    crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
conversion = osr.CoordinateTransformation(bng, merc)
xmin, ymin, xmax, ymax = conversion.TransformBounds(bounds[0] - 250, bounds[2] - 250, bounds[1] + 250, bounds[3] + 250, 21)
params = {'f': 'json', 'where': '1=1', 'outFields': '*', 'returnGeometry': 'true',
          'geometryType': 'esriGeometryEnvelope', 'inSR': 3857, 'outSR': 27700,
          'geometry': json.dumps({'xmin': xmin, 'ymin': ymin, 'xmax': xmax, 'ymax': ymax})}
metadata_url = item['metadataLayerUrl'] + '/6/query?' + urllib.parse.urlencode(params)
metadata = json.load(urllib.request.urlopen(metadata_url, timeout=30))
assert metadata.get('features'), metadata
assert {f['attributes']['SRC_DATE'] for f in metadata['features']} == {20230616}, 'Mixed or unexpected source dates; review before labelling'
assert {f['attributes']['SRC_RES'] for f in metadata['features']} == {.46}
world = 20037508.342789244
span = 2 * world / 2 ** zoom
col0, col1 = math.floor((xmin + world) / span), math.floor((xmax + world) / span)
row0, row1 = math.floor((world - ymax) / span), math.floor((world - ymin) / span)
pixels = (col1 - col0 + 1) * 256, (row1 - row0 + 1) * 256
target = HERE / 'imagery/Wayback_GE01_20230616_context.tif'
tile_records = []
with tempfile.TemporaryDirectory(prefix='arran_wayback_') as temporary:
    tmp = Path(temporary)
    mosaic = gdal.GetDriverByName('GTiff').Create(str(tmp / 'mosaic.tif'), pixels[0], pixels[1], 3, gdal.GDT_Byte,
                                                options=['COMPRESS=DEFLATE', 'TILED=YES'])
    mosaic.SetGeoTransform((-world + col0 * span, span / 256, 0, world - row0 * span, 0, -span / 256))
    mosaic.SetProjection(merc.ExportToWkt())

    def fetch(tile):
        col, row = tile
        url = item['itemURL'].replace('{level}', str(zoom)).replace('{row}', str(row)).replace('{col}', str(col))
        with urllib.request.urlopen(url, timeout=30) as response:
            content = response.read()
        path = tmp / f'{col}_{row}.jpg'
        path.write_bytes(content)
        return col, row, path, {'column': col, 'row': row, 'zoom': zoom, 'url': url, 'sha256': hashlib.sha256(content).hexdigest(), 'bytes': len(content)}

    tiles = [(col, row) for row in range(row0, row1 + 1) for col in range(col0, col1 + 1)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for col, row, path, record in pool.map(fetch, tiles):
            image = gdal.Open(str(path))
            assert image.RasterXSize == 256 and image.RasterYSize == 256 and image.RasterCount == 3
            for band in range(1, 4):
                mosaic.GetRasterBand(band).WriteArray(image.GetRasterBand(band).ReadAsArray(), (col - col0) * 256, (row - row0) * 256)
            tile_records.append(record)
    mosaic.FlushCache()
    mosaic = None
    # 0.7 m output is coarser than the native 0.46 m source and approximately
    # matches the ground sample of z17 at Lochranza; no invented detail.
    warped = gdal.Warp(str(target), str(tmp / 'mosaic.tif'), dstSRS='EPSG:27700',
                       xRes=.7, yRes=.7, resampleAlg='bilinear',
                       outputBounds=[bounds[0] - 250, bounds[2] - 250, bounds[1] + 250, bounds[3] + 250],
                       creationOptions=['COMPRESS=DEFLATE', 'TILED=YES'])
    warped = None
    gdal.Translate(str(HERE / 'delineation/Summer_2023_context_preview.png'), str(target), width=1400, height=0, format='PNG')
record = {'retrieval_date': '2026-11-25', 'file': target.name,
          'acquisition_date': '2023-06-16', 'archive_release_date': '2025-09-04',
          'release_number': release, 'source_provider': 'Maxar', 'sensor': 'GE01',
          'native_source_resolution_m': .46, 'service_sample_resolution_m': metadata['features'][0]['attributes']['SAMP_RES'],
          'output_pixel_m': .7, 'reported_source_accuracy_m': 5, 'tile_zoom': zoom,
          'crs': 'EPSG:27700', 'output_bounds': [bounds[0] - 250, bounds[2] - 250, bounds[1] + 250, bounds[3] + 250],
          'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'bytes': target.stat().st_size,
          'attribution': 'Source: Esri, Maxar, Earthstar Geographics, and the GIS User Community',
          'terms': 'Provider imagery terms apply; no new open licence assigned. Independent public-service context for this project.',
          'role': 'Summer structural reference; not a 2026 habitat observation',
          'metadata_query_url': metadata_url, 'source_footprints': metadata,
          'tile_count': len(tile_records), 'tiles': tile_records,
          'api_reference': 'https://github.com/Esri/wayback-core'}
(OUT / 'selected_summer_high_resolution.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({k: record[k] for k in ['file', 'acquisition_date', 'archive_release_date', 'native_source_resolution_m', 'output_pixel_m', 'tile_count', 'sha256', 'bytes']}, indent=2))
