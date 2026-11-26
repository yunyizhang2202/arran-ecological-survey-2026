"""Register explicit method sketches using the source GeoPDF control points.

QGIS Python: numerical registration residual is not survey/GPS accuracy.
No new habitat classes, sampling footprints or coverage percentages.
"""
from pathlib import Path
import csv,json,hashlib,math,collections
import numpy as np
from pyproj import Transformer
from qgis.core import QgsGeometry,QgsPointXY
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
source=json.loads((HERE/'data/geopdf_vectors_page.json').read_text())
box=source['viewport_bbox_pdf_bottom_left'];height=source['page_size_points'][1]
local=np.array(source['normalized_controls']).reshape(-1,2)
gps=np.array(source['geographic_controls_lat_lon']).reshape(-1,2)
page=np.array([[box[0]+a*(box[2]-box[0]),height-(box[1]+b*(box[3]-box[1]))] for a,b in local])
mercator=Transformer.from_crs(4326,3857,always_xy=True)
to_bng=Transformer.from_crs(3857,27700,always_xy=True)
to_wgs=Transformer.from_crs(27700,4326,always_xy=True)
target=np.array([mercator.transform(lon,lat) for lat,lon in gps])
design=np.c_[page,np.ones(4)];aff=np.linalg.lstsq(design,target,rcond=None)[0]
residual=np.linalg.norm(design@aff-target,axis=1)
assert max(residual)<2, 'Unexpected GeoPDF corner fit; do not publish geometry'
def projected(point):return tuple(to_bng.transform(*(np.array([*point,1])@aff)))
def line_points(item):
    result=[]
    for a,b in item['segments']:
        if result and result[-1]!=a:raise ValueError('Disconnected source subpath')
        if not result:result.append(a)
        result.append(b)
    return result
features=[]
common={'source_file':'mapping/vegetation_field_evidence/source/Method_map_original.pdf','source_date':'2026-11-26',
 'source_evidence':'Vegetation Group method map and reported field explanation',
 'registration_basis':'Embedded GeoPDF geographic viewport; affine fit in source Web Mercator, transformed to EPSG:27700',
 'field_position_uncertainty_m':'','verification_status':'group-reported schematic; field geometry not independently surveyed',
 'not_a_sampling_footprint':True,'not_a_habitat_boundary':True,'confidence':'source registration checked; field sketch precision unknown'}
def feature(kind,label,coords,geomtype,index,**extra):
    props={**common,'feature_id':f'{kind}_{index}','kind':kind,'label':label,'source_drawing_index':index,**extra}
    if geomtype=='Point':geo={'type':geomtype,'coordinates':list(to_wgs.transform(*projected(coords)))}
    elif geomtype=='LineString':geo={'type':geomtype,'coordinates':[list(to_wgs.transform(*projected(p))) for p in coords]}
    else:geo={'type':'Polygon','coordinates':[[list(to_wgs.transform(*projected(p))) for p in coords]]}
    features.append({'type':'Feature','properties':props,'geometry':geo})
for item in source['paths']:
    feature(item['kind'],item['label'],line_points(item),'LineString',item['source_drawing_index'],
      team=item.get('team',''),interpretation='Sketch segment only; no continuous route or complete sampled strip inferred' if item['kind']=='transect_segment' else 'Drawn from topographic basemap; not a field-surveyed channel and line width is symbolic')
for item in source['access']:
    feature('field_entrance',item['label'],item['pdf_point'],'Point',item['source_drawing_index'],
      anchor=item['anchor'],interpretation='Group-reported field entry; no inference of public right of access, adopted route or visitor intensity')
# The contour consists of three connected subpaths split only where it meets
# the visible viewport edge. Join only those adjacent endpoints on that edge.
contour=source['inaccessible_visible_contour'];segments=contour['segments'];ring=[];closures=[]
for a,b in segments:
    if not ring:ring.append(a)
    elif math.dist(ring[-1],a)>.02:
        previous=ring[-1]
        assert abs(previous[1]-a[1])<.02 and min(abs(a[1]-54),abs(a[1]-504))<1
        closures.append([previous,a]);ring.append(a)
    ring.append(b)
assert math.dist(ring[0],ring[-1])<.02
ring[-1]=ring[0]
geom=QgsGeometry.fromPolygonXY([[QgsPointXY(*projected(p)) for p in ring]])
assert geom.isGeosValid()
feature('inaccessible_sketch','Reported inaccessible - visible sketch',ring,'Polygon',215,
 interpretation='Visible clipped grey-hatched sketch of access constraints; not a verified complete boundary or habitat class. No area or coverage calculation.',
 frame_edge_closures=json.dumps(closures))
(HERE/'data/field_method_evidence_WGS84.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},indent=2)+'\n')
# Independent source pin vs accepted original vegetation coordinate check.
def read(path):return list(csv.DictReader(path.open(encoding='utf-8-sig')))
positions=read(ROOT/'mapping/vegetation/tables/vegetation_positions_spatial_checked.csv')
plant_rows=read(ROOT/'data/tables/vegetation/Associated_Occurances_-_South.csv')
wgs_bng=Transformer.from_crs(4326,27700,always_xy=True)
points=[(r,projected_point) for r in positions if r['site']=='South'
        for projected_point in [wgs_bng.transform(float(r['longitude']),float(r['latitude']))]]
checks=[]
for pin in source['numbered_pins']:
    xy=projected(pin['pdf_point']);nearest=sorted([(math.dist(xy,coord),r) for r,coord in points],key=lambda pair:pair[0])
    distance,match=nearest[0]
    raw=[r for r in plant_rows if str(r['decimalLatitude'])==match['latitude'] and str(r['decimalLongitude'])==match['longitude']]
    checks.append({'source_pin_image':pin['image_number'],'pdf_x':pin['pdf_point'][0],'pdf_y':pin['pdf_point'][1],
      'candidate_point_id':match['point_id'],'nearest_distance_m':round(distance,3),'second_nearest_distance_m':round(nearest[1][0],3),
      'candidate_eventIDs':match['eventIDs'],'original_featurePoint_values':' | '.join(sorted({r['featurePoint'] for r in raw})),
      'original_source_rows':' | '.join(r['source_row'] for r in raw),
      'match_status':'coordinate-consistent candidate; require visible number agreement' if distance<5 else 'unresolved; do not assign or move',
      'not_used_for_habitat_assignment':True})
with (HERE/'tables/numbered_pin_coordinate_check.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,list(checks[0]),lineterminator='\n');w.writeheader();w.writerows(checks)
controls=[{'pdf_xy':list(xy),'latitude':float(g[0]),'longitude':float(g[1]),'residual_source_3857_m':float(r)} for xy,g,r in zip(page,gps,residual)]
result={'source_pdf_sha256':source['source_sha256'],'embedded_geographic_controls':controls,
 'page_to_source3857_affine':aff.tolist(),'maximum_corner_fit_residual_source_3857_m':float(max(residual)),
 'fit_is_not_field_accuracy':True,'field_geometry_uncertainty_unknown':True,
 'source_schematic_precision':'Do not derive channel width, transect strip area, exact inaccessible area or coverage percentage.',
 'features_by_kind':dict(collections.Counter(f['properties']['kind'] for f in features)),
 'contour_frame_edge_closures':closures,'pin_images':len(checks),'pins_within_5m_of_existing_position':sum(r['nearest_distance_m']<5 for r in checks),
 'unique_candidate_positions_within_5m':len({r['candidate_point_id'] for r in checks if r['nearest_distance_m']<5}),
 'largest_pin_discrepancies':sorted(checks,key=lambda r:-r['nearest_distance_m'])[:5],
 'formal_KML_not_replaced':True,'habitat_boundaries_not_changed':True}
(HERE/'registration_checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['embedded_geographic_controls','page_to_source3857_affine','largest_pin_discrepancies']},indent=2))
print(json.dumps(result['largest_pin_discrepancies'],indent=2))
