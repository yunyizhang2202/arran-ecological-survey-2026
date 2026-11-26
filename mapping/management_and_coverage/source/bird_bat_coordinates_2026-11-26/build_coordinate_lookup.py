"""Build derived location tables from browser-visible conversions and source corrections.

Run with QT_QPA_PLATFORM=offscreen /usr/bin/python3 build_coordinate_lookup.py.
Does not change any source workbook or execution repository.
"""
from pathlib import Path
import csv, json, re, hashlib, zipfile
from qgis.core import (QgsApplication, QgsVectorLayer, QgsGeometry, QgsPointXY,
                       QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsProject)

ROOT = Path(__file__).resolve().parent
REPO = Path('/workspace/scratch/a1c3340a2aaa/arran_repo')
SOURCE = REPO / 'data/tables/birds_bats/Sampling_Events.csv'
DIFF = REPO / 'results/verification/bird_bat_source_diff_2026-11-26.csv'
KML = REPO / 'mapping/vegetation/source/proposed_sites.kml'
VEG = REPO / 'mapping/vegetation/tables/vegetation_positions_spatial_checked.csv'

# Exact decimal coordinates read from the visible Google maps link on each
# GeocachingToolbox conversion result. Links were not followed.
RESULTS = '''templates.digesting.galloping,55.706002,-5.282314
expensive.showering.tangible,55.706325,-5.281071
hubcaps.timed.letter,55.696488,-5.271360
eagles.mixes.loaning,55.698941,-5.284419
coach.fewer.minivans,55.698725,-5.285041
pupils.hurry.notice,55.701528,-5.269781
stocked.accusing.unclaimed,55.705867,-5.282314
quantity.snoozing.modifies,55.706379,-5.281071
sigh.swimmer.sedative,55.703334,-5.279014
penny.prone.topics,55.706002,-5.282936
gosh.sweetly.toads,55.701663,-5.268298
relegate.listening.greyhound,55.697405,-5.287720
replace.teardrop.imparting,55.697917,-5.285424
cone.tearfully.smelter,55.699615,-5.284467
sharpened.shapes.ruling,55.700127,-5.283271
derailed.paler.sweetener,55.699911,-5.283893
requiring.spread.cyber,42.070599,121.497875
clays.managed.rocks,55.697701,-5.282314
requiring.speared.cyber,55.697135,-5.273464'''
DATA = {a: (float(lat), float(lon)) for a, lat, lon in csv.reader(RESULTS.splitlines())}
NORMALIZE = lambda s: s.strip().removeprefix('///')

def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def save(name, rows):
    with (ROOT / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

app = QgsApplication([], False)
app.initQgis()
transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'),
                                   QgsCoordinateReferenceSystem('EPSG:27700'), QgsProject.instance())
layer = QgsVectorLayer(str(KML), 'declared plots', 'ogr')
assert layer.isValid()
plots = {}
for f in layer.getFeatures():
    side = 'North' if 'north' in f['Name'].lower() else 'South'
    g = QgsGeometry(f.geometry()); g.transform(transform)
    plots[side] = g.makeValid()
assert set(plots) == {'North', 'South'}

events = [r for r in read(SOURCE) if re.match(r'^(BBS-PC-|[NS]S-BBS-AU)', r['eventID'])]
diffs = read(DIFF)
corrections = {r['eventID']: r for r in diffs if r['field'] == 'locality'}
assert len(events) == 65 and len(corrections) == 2
north_pc = {'templates.digesting.galloping', 'expensive.showering.tangible', 'pupils.hurry.notice'}
linked = []
for e in events:
    old = NORMALIZE(e['locality'])
    d = corrections.get(e['eventID'])
    if d:
        assert NORMALIZE(d['old']) == old
    address = NORMALIZE(d['new']) if d else old
    lat, lon = DATA[address]
    assert 55.65 < lat < 55.75 and -5.35 < lon < -5.2
    side = ('North' if address in north_pc else 'South') if '-PC-' in e['eventID'] else ('North' if e['eventID'].startswith('NS-') else 'South')
    geom = QgsGeometry.fromPointXY(QgsPointXY(lon, lat)); geom.transform(transform)
    distance = plots[side].distance(geom)
    linked.append(dict(source_row=e['source_row'], eventID=e['eventID'], method='point_count' if '-PC-' in e['eventID'] else 'audio_bird' if '-AUBI-' in e['eventID'] else 'audio_bat', site=side,
                       source_snapshot_address=old, current_source_address=address,
                       source_correction_applied=bool(d), decimalLatitude=lat, decimalLongitude=lon,
                       geodeticDatum='WGS84', coordinateUncertaintyInMeters='',
                       inside_declared_plot=plots[side].intersects(geom), distance_to_declared_plot_m=round(distance, 2),
                       spatial_review='review_outside_over_100m' if distance > 100 else 'outside_within_100m' if distance > 0 else 'inside',
                       conversion_source='GeocachingToolbox visible result Google maps link', conversion_date='2026-11-26'))

lookup = []
for address in dict.fromkeys(r['current_source_address'] for r in linked):
    rows = [r for r in linked if r['current_source_address'] == address]
    e = rows[0]
    lookup.append(dict(what3words=address, decimalLatitude=e['decimalLatitude'], decimalLongitude=e['decimalLongitude'], geodeticDatum='WGS84',
                       coordinateUncertaintyInMeters='', site=e['site'], event_count=len(rows),
                       eventIDs=' | '.join(r['eventID'] for r in rows), source_rows=' | '.join(r['source_row'] for r in rows),
                       inside_declared_plot=e['inside_declared_plot'], distance_to_declared_plot_m=e['distance_to_declared_plot_m'], spatial_review=e['spatial_review'],
                       conversion_source=e['conversion_source'], conversion_date=e['conversion_date']))
assert len(lookup) == 18
save('Arran_Bird_Bat_Location_Lookup_2026-11-26.csv', lookup)
save('Arran_Bird_Bat_Event_Location_Links_2026-11-26.csv', linked)
audit = [dict(what3words=a, latitude=p[0], longitude=p[1], status='superseded_source_typo_exclude' if a == 'requiring.spread.cyber' else 'current_source_address',
              result_link=f'https://www.google.com/maps/search/?api=1&query={p[0]},{p[1]}') for a,p in DATA.items()]
save('conversion_audit_including_rejected_old_address.csv', audit)
save('source_address_corrections.csv', diffs)
features = []
for row in lookup:
    features.append(dict(type='Feature', geometry=dict(type='Point', coordinates=[row['decimalLongitude'], row['decimalLatitude']]), properties=row))
(ROOT / 'Arran_Bird_Bat_Locations_WGS84.geojson').write_text(json.dumps(dict(type='FeatureCollection', features=features), ensure_ascii=False, indent=2))
veg = next(v for v in read(VEG) if NORMALIZE(v['what3words']) == 'clays.managed.rocks')
v = DATA['clays.managed.rocks']
g1 = QgsGeometry.fromPointXY(QgsPointXY(v[1],v[0])); g1.transform(transform)
g2 = QgsGeometry.fromPointXY(QgsPointXY(float(veg['longitude']),float(veg['latitude']))); g2.transform(transform)
summary = dict(date='2026-11-26', current_addresses=18, events=65, converted_current_addresses=18, linked_events=65,
               point_count_events=sum(r['method']=='point_count' for r in linked), acoustic_events=sum(r['method']!='point_count' for r in linked),
               current_address_boundary_counts={s: sum(r['spatial_review']==s for r in lookup) for s in {r['spatial_review'] for r in lookup}},
               review_addresses=[r for r in lookup if r['spatial_review']=='review_outside_over_100m'],
               clays_existing_source_difference_m=round(g1.distance(g2),3),
               sources=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in [SOURCE, DIFF, KML, VEG]],
               conversion_service='https://www.geocachingtoolbox.com/index.php?page=w3w&status=result',
               limitations=['Grid resolution is not field GPS accuracy; uncertainty unknown.', '100m is a review trigger, not a measured error bound.', 'Converted points are survey positions, not animal locations.', 'No original workbook or execution repository modified.'])
(ROOT / 'provenance.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
print(json.dumps(summary, ensure_ascii=False))
