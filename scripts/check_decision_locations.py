"""Read-only source-location checks; run with QGIS Python, no project save."""
from pathlib import Path
import csv
import sqlite3
from qgis.core import (QgsApplication, QgsGeometry, QgsCoordinateTransform,
                       QgsCoordinateReferenceSystem, QgsProject, QgsPointXY)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/report_preparation'
app = QgsApplication([], False)
app.initQgis()
db = sqlite3.connect(f'file:{ROOT}/mapping/vegetation/data/arran_vegetation.gpkg?mode=ro', uri=True)
plots = {}
for site, blob in db.execute('SELECT site, geom FROM plot_boundaries'):
    envelope = (blob[3] >> 1) & 7
    geom = QgsGeometry()
    geom.fromWkb(blob[8 + [0, 32, 48, 48, 64][envelope]:])
    assert not geom.isNull() and geom.isGeosValid()
    plots[site] = geom
db.close()
transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'),
                                  QgsCoordinateReferenceSystem('EPSG:27700'), QgsProject.instance())
with (ROOT / 'mapping/vegetation/tables/vegetation_positions_spatial_checked.csv').open(encoding='utf-8-sig') as f:
    positions = list(csv.DictReader(f))
locations = [(x['point_id'], x['latitude'], x['longitude']) for x in positions]
locations += [('Camera1', '55.701111', '-5.283056'), ('Camera2', '55.70352', '-5.27959')]
rows = []
for key, lat, lon in locations:
    point = QgsGeometry.fromPointXY(transform.transform(QgsPointXY(float(lon), float(lat))))
    for site, polygon in plots.items():
        rows.append(dict(source_location_key=key, plot=site,
                         inside=polygon.intersects(point), distance_m=round(point.distance(polygon), 2),
                         interpretation='Point-to-supplied-boundary geometry only; unknown field-position accuracy; no snapping'))
OUT.mkdir(exist_ok=True, parents=True)
with (OUT / 'source_location_boundary_checks_2026-11-27.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader(); w.writerows(rows)
print(f'Checked {len(locations)} source locations against two supplied plots, without changing coordinates.')
