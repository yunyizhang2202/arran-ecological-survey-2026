"""Screen independent Wayback imagery metadata over the whole survey context.

Reads Esri's public release catalogue and scale-specific metadata, following
the documented layer selection in Esri/wayback-core. Archive release date is
kept distinct from acquisition date. No credentials or bulk global tiles.
"""
from pathlib import Path
import concurrent.futures
import csv
import datetime
import gzip
import json
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
OUT = HERE / 'imagery/high_resolution_search'
OUT.mkdir(parents=True, exist_ok=True)
CONFIG = 'https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json'
BBOX = [-5.300, 55.690, -5.250, 55.715]
ZOOM = 18


def get(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


config = get(CONFIG)
with gzip.open(OUT / 'wayback_catalogue.json.gz', 'wt', encoding='utf-8') as stream:
    json.dump(config, stream)
selected = []
older_years = set()
for release, item in config.items():
    date = item['itemTitle'].split()[-1].strip(')')
    year = int(date[:4])
    if year >= 2022 or year not in older_years:
        selected.append((release, date, item))
        older_years.add(year)


def query(selection):
    release, date, item = selection
    params = {'f': 'json', 'where': '1=1', 'outFields': '*',
              'geometry': json.dumps(dict(zip(['xmin', 'ymin', 'xmax', 'ymax'], BBOX))),
              'geometryType': 'esriGeometryEnvelope', 'inSR': '4326',
              'spatialRel': 'esriSpatialRelIntersects', 'returnGeometry': 'true', 'outSR': '4326'}
    url = item['metadataLayerUrl'] + '/' + str(23 - ZOOM) + '/query?' + urllib.parse.urlencode(params)
    try:
        cache = OUT / f'wayback_{date}_{release}.json'
        compressed = Path(str(cache) + '.gz')
        if compressed.exists():
            with gzip.open(compressed, 'rt') as stream:
                result = json.load(stream)['response']
        else:
            result = json.loads(cache.read_text())['response'] if cache.exists() else get(url)
        if 'error' in result:
            raise RuntimeError(str(result['error']))
        with gzip.open(compressed, 'wt', encoding='utf-8') as stream:
            json.dump({'url': url, 'release': item, 'response': result}, stream)
        if cache.exists():
            cache.unlink()
        rows = []
        for f in result.get('features', []):
            a = f['attributes']
            stamp = a.get('SRC_DATE2')
            acquired = datetime.datetime.fromtimestamp(stamp / 1000, datetime.timezone.utc).date().isoformat() if stamp else str(a.get('SRC_DATE') or '')
            rows.append({'archive_release_date': date, 'release_number': release,
                         'acquisition_date': acquired,
                         'source_description': a.get('SRC_DESC', ''), 'provider': a.get('NICE_DESC', ''),
                         'source_resolution_m': a.get('SRC_RES', ''),
                         'service_sample_resolution_m': a.get('SAMP_RES', ''),
                         'reported_accuracy_m': a.get('SRC_ACC', ''),
                         'metadata_url': item['metadataLayerUrl'], 'status': 'metadata_found',
                         'interpretation': 'Intersecting source footprint; verify selected release at both plots before use'})
        return rows or [{'archive_release_date': date, 'release_number': release, 'status': 'no_intersecting_metadata'}]
    except Exception as e:
        return [{'archive_release_date': date, 'release_number': release, 'status': 'query_error', 'error': str(e)}]


with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    rows = [r for block in pool.map(query, selected) for r in block]
fields = list(dict.fromkeys(k for r in rows for k in r))
with (HERE / 'tables/high_resolution_archive_screen.csv').open('w', newline='', encoding='utf-8') as stream:
    writer = csv.DictWriter(stream, fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
summary = {'query_date': '2026-11-25', 'query_bbox_wgs84': BBOX, 'zoom': ZOOM,
           'catalogue_releases': len(config), 'queried_releases': len(selected),
           'distinct_sources': sorted({(r.get('acquisition_date', ''), r.get('provider', ''), str(r.get('source_resolution_m', '')))
                                       for r in rows if r['status'] == 'metadata_found'}),
           'errors': [r for r in rows if r['status'] == 'query_error'],
           'api_reference': 'https://github.com/Esri/wayback-core/blob/main/src/metadata/index.ts',
           'api_reference_blob_sha': '403d15c71dba987c45544109c207b6885d12aaf6',
           'terms': 'Esri imagery provider terms apply; source metadata is not an open-data licence'}
(OUT / 'screen_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
