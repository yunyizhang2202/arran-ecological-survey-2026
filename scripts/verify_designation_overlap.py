"""Reproduce course-plot/designation intersections using cached official data.

QT_QPA_PLATFORM=offscreen /usr/bin/python3 scripts/verify_designation_overlap.py
Requires QGIS Python/GDAL/pyproj. Does not save any QGIS project or change maps.
The explicit datum operation makes results independent of optional grid files.
"""
from pathlib import Path
import csv, hashlib, json, math, xml.etree.ElementTree as ET
from qgis.core import (QgsApplication, QgsVectorLayer, QgsCoordinateReferenceSystem,
                      QgsCoordinateTransform, QgsProject, QgsGeometry, Qgis)
from osgeo import ogr, gdal
from pyproj import Transformer, __version__ as pyproj_version

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/spatial_verification'
SOURCE = OUT/'source'
KML = ROOT/'mapping/vegetation/source/proposed_sites.kml'
# EPSG OSGB36 to WGS84 (6), reversed, followed by British National Grid.
# This 2 m-accuracy datum operation is available without OSTN15 grid files.
PIPELINE = ('+proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad '
            '+step +proj=push +v_3 +step +proj=cart +ellps=WGS84 '
            '+step +inv +proj=helmert +x=446.448 +y=-125.157 +z=542.06 '
            '+rx=0.15 +ry=0.247 +rz=0.842 +s=-20.489 +convention=position_vector '
            '+step +inv +proj=cart +ellps=airy +step +proj=pop +v_3 '
            '+step +proj=tmerc +lat_0=49 +lon_0=-2 +k=0.9996012717 '
            '+x_0=400000 +y_0=-100000 +ellps=airy')
SPECS = [('SSSI','Arran Northern Mountains',90,'sssi_arran_northern_mountains'),
         ('SPA','Arran Moors',8614,'spa_arran_moors')]


def main():
    app = QgsApplication([],False)
    app.initQgis()
    plots = QgsVectorLayer(str(KML),'original course plots','ogr')
    assert plots.isValid() and plots.crs().authid() == 'EPSG:4326'
    assert plots.featureCount() == 2
    trans = QgsCoordinateTransform(plots.crs(),QgsCoordinateReferenceSystem('EPSG:27700'),
                                   QgsProject.instance())
    trans.setCoordinateOperation(PIPELINE)
    trans.setAllowFallbackTransforms(False)
    # Independent input parsing and PROJ call for numerical cross-checks.
    kmlns = {'k':'http://www.opengis.net/kml/2.2'}
    parsed = {}
    independent_transform = Transformer.from_pipeline(PIPELINE)
    for pm in ET.parse(KML).findall('.//k:Placemark',kmlns):
        name = pm.findtext('k:name',namespaces=kmlns)
        rings = []
        for ring in pm.findall('.//k:LinearRing',kmlns):
            raw = ring.findtext('k:coordinates',namespaces=kmlns)
            coords = [tuple(map(float,p.split(',')[:2])) for p in raw.split()]
            projected = [independent_transform.transform(x,y) for x,y in coords]
            ogrring = ogr.Geometry(ogr.wkbLinearRing)
            for x,y in projected: ogrring.AddPoint_2D(x,y)
            rings.append(ogrring)
        poly = ogr.Geometry(ogr.wkbPolygon)
        for ring in rings: poly.AddGeometry(ring)
        assert poly.IsValid()
        parsed[name] = poly
    rows,checks = [],[]
    for designation,name,code,prefix in SPECS:
        path = SOURCE/(prefix+'_27700.geojson')
        raw = json.loads(path.read_text())
        assert raw['crs']['properties']['name'] == 'EPSG:27700'
        assert len(raw['features']) == json.loads((SOURCE/(prefix+'_count.json')).read_text())['count']
        features = raw['features']
        assert all(f['properties']['PA_CODE']==code and f['properties']['NAME']==name
                   and f['properties']['STATUS']=='Current' for f in features)
        layer = QgsVectorLayer(str(path),name,'ogr')
        assert layer.isValid() and layer.crs().authid()=='EPSG:27700'
        geoms = [f.geometry() for f in layer.getFeatures()]
        assert all(g.isGeosValid() and not g.isEmpty() for g in geoms)
        union = QgsGeometry.unaryUnion(geoms)
        assert union.isGeosValid()
        independent_union = None
        for f in features:
            g = ogr.CreateGeometryFromJson(json.dumps(f['geometry']))
            assert g.IsValid()
            independent_union = g if independent_union is None else independent_union.Union(g)
        for f in plots.getFeatures():
            source_name = f['Name']
            site = {'northern plot':'North','southern plot':'South'}[source_name]
            g = QgsGeometry(f.geometry())
            assert g.isGeosValid()
            g.transform(trans)
            assert g.isGeosValid() and not trans.fallbackOperationOccurred()
            overlap = g.intersection(union)
            assert not overlap.isNull() or not g.intersects(union)
            area,intersection = g.area(),overlap.area()
            other = parsed[source_name]
            other_intersection = other.Intersection(independent_union).GetArea()
            assert math.isclose(area,other.GetArea(),abs_tol=0.01)
            assert math.isclose(intersection,other_intersection,abs_tol=0.01)
            rows.append(dict(plot=site,plot_kml_name=source_name,plot_area_ha=area/10000,
                             designation=designation,designation_name=name,pa_code=code,
                             source_parts=len(features),intersection_area_ha=intersection/10000,
                             plot_overlap_percent=100*intersection/area,
                             minimum_boundary_distance_m=g.distance(union),
                             calculation_crs='EPSG:27700',area_method='planar; m2 / 10000',
                             all_input_geometries_valid=True,geometry_repair=False))
            checks.append(dict(plot=site,designation=designation,
                               plot_area_difference_m2=area-other.GetArea(),
                               intersection_area_difference_m2=intersection-other_intersection))
    rows.sort(key=lambda r:(r['designation'],r['plot']))
    with (OUT/'plot_designation_overlap_2026-12-05.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    files=[KML]+sorted(SOURCE.glob('*'))
    manifest=dict(check_date='2026-12-05',input_commit='b65ab6146228137d6683332008365d4749fa0d57',
                  course_kml=str(KML.relative_to(ROOT)),plot_source_crs='EPSG:4326',
                  calculation_crs='EPSG:27700',area_algorithm='Cartesian polygon intersection and planar area; square metres divided by 10000',
                  datum_operation='Inverse OSGB36 to WGS84 (6); stated 2 m operation accuracy, not survey accuracy',
                  proj_pipeline=PIPELINE,geometry_processing='All input geometries valid; no repair, simplification, buffering or snapping; dissolve matching site parts before intersection',
                  query_filters={'SSSI':'PA_CODE = 90; verify NAME and STATUS=Current',
                                 'SPA':'PA_CODE = 8614; verify NAME and STATUS=Current'},
                  qgis_version=Qgis.QGIS_VERSION,gdal_version=gdal.VersionInfo(),pyproj_version=pyproj_version,
                  independent_crosscheck='Original KML parsed with ElementTree; explicit pyproj pipeline; OGR/GEOS unions/intersections; agreement within 0.01 m2',
                  crosscheck_results=checks,
                  files={str(p.relative_to(ROOT)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in files},
                  attribution='(Copyright Scottish Natural Heritage) Contains Ordnance Survey data © Crown copyright and database right (2023)',
                  interpretation='Boundary intersection only, not habitat/qualifying-feature coverage, condition, restoration benefit or impact significance. Source operation accuracy is not field-boundary accuracy.')
    manifest['sssi_metadata_revision_date']='2025-10-16 (published metadata); live service edit dates are recorded separately'
    manifest['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    csv_path=OUT/'plot_designation_overlap_2026-12-05.csv'
    manifest['output_csv_sha256']=hashlib.sha256(csv_path.read_bytes()).hexdigest()
    for label,file in [('SSSI','sssi_layer_metadata.json'),('SPA','spa_layer_metadata.json')]:
        metadata=json.loads((SOURCE/file).read_text())
        manifest[label+'_service_editing_info']=metadata.get('editingInfo')
    (OUT/'calculation_manifest_2026-12-05.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(rows,indent=2))


if __name__ == '__main__':
    main()
