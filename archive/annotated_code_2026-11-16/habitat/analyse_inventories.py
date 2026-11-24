"""Offline desk-screening only. Areas/distances in EPSG:27700; no field habitat inference."""
from pathlib import Path
from osgeo import ogr,osr
import argparse,json,csv,hashlib,collections,xml.etree.ElementTree as ET
ogr.UseExceptions();osr.UseExceptions()
R=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,default=R/'results');a=ap.parse_args();O=a.output_dir;O.mkdir(exist_ok=True,parents=True);I=R/'input'
def sr(n):
 s=osr.SpatialReference();s.ImportFromEPSG(n);s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);return s
BNG=sr(27700);tx=osr.CoordinateTransformation(sr(4326),BNG)
def load(name,transform=False):
 d=ogr.Open(str(I/name));l=d.GetLayer();out=[]
 for f in l:
  g=f.GetGeometryRef().Clone()
  if transform:g.Transform(tx)
  out.append((dict(f.items()),g))
 return out
plots=load('proposed_plots.geojson',True);peat=load('peat_bbox.geojson');woods=load('nwss_query.json')
# EsriJSON driver reads rings and holes; do not assume each ring is a separate polygon.
assert len(woods)==json.loads((I/'nwss_count.json').read_text())['count']==51
pd=json.loads((I/'peat_bbox.geojson').read_text());assert pd['numberReturned']==pd['numberMatched']==len(peat)==248
assert '27700' in pd['crs']['properties']['name']
# Independently reconstruct each current Drive KML; compare derived polygons in metres.
for i,(p,g) in enumerate(plots):
 t=ET.parse(I/('proposed_'+p['name'].lower()+'site.kml'));ring=ogr.Geometry(ogr.wkbLinearRing)
 for item in t.find('.//{*}coordinates').text.strip().split():
  x,y,*_=map(float,item.split(','));ring.AddPoint_2D(x,y)
 k=ogr.Geometry(ogr.wkbPolygon);k.AddGeometry(ring);k.Transform(tx)
 assert k.SymDifference(g).GetArea()<2, 'Boundary mismatch beyond submillimetre round-trip tolerance'
 plots[i]=(p,k)
repairs=[]
def fix(rows,typ):
 out=[]
 for p,g in rows:
  if not g.IsValid():repairs.append({'layer':typ,'id':str(p.get('SCPTDATA_I',p.get('id'))),'original_area_m2':g.GetArea(),'repaired_area_m2':g.MakeValid().GetArea()});g=g.MakeValid()
  assert g.IsValid();out.append((p,g))
 return out
peat=fix(peat,'peat');woods=fix(woods,'nwss')
combined=plots[0][1].Union(plots[1][1]);screen=combined.Buffer(5000)
peat=[(p,g) for p,g in peat if g.Intersects(screen)];woods=[(p,g) for p,g in woods if g.Intersects(screen)]
def union(gs):
 if not gs:return None
 g=gs[0].Clone()
 for x in gs[1:]:g=g.Union(x)
 return g
rows=[];woodrows=[];clipped=[];validation=[]
for p,plot in plots:
 site=p['name'];area=plot.GetArea();classgeoms=collections.defaultdict(list)
 for pp,g in peat:
  if g.Intersects(plot):
   c=g.Intersection(plot)
   if c.GetArea()>0:classgeoms[pp['importance']].append(c);clipped.append(({'site':site,'class':pp['importance'],'kind':'peat_inventory'},c))
 cov=union([g for gs in classgeoms.values() for g in gs]);cover=cov.GetArea() if cov else 0
 for k,gs in sorted(classgeoms.items()):
  ar=union(gs).GetArea();rows.append({'site':site,'importance':k,'overlap_ha':ar/10000,'plot_percent':100*ar/area,'plot_area_ha':area/10000,'source':'NatureScot Carbon and Peatland 2016','interpretation':'desk prediction; not measured peat extent/depth'})
 rows.append({'site':site,'importance':'unmapped','overlap_ha':max(0,area-cover)/10000,'plot_percent':max(0,100*(area-cover)/area),'plot_area_ha':area/10000,'source':'NatureScot Carbon and Peatland 2016','interpretation':'unmapped is not absence'})
 wg=[]
 for pp,g in woods:
  dist=g.Distance(plot);c=g.Intersection(plot) if g.Intersects(plot) else None;ar=c.GetArea() if c else 0
  woodrows.append({'site':site,'polygon_id':pp['SCPTDATA_I'],'type':pp['TYPE'],'dominant_habitat':pp['DOM_HABITA'],'herbivore_impact_historical':pp['HERBIVORE'],'invasive_percent_historical':pp['INVASV_PCT'],'overlap_ha':ar/10000,'plot_percent':100*ar/area,'distance_m':dist,'survey_date':'not provided per polygon; historical NWSS baseline','source':'Scottish Forestry NWSS'})
  if ar>0:wg.append(c);clipped.append(({'site':site,'class':pp['DOM_HABITA'],'kind':'nwss_inventory'},c))
 wu=union(wg);wa=wu.GetArea() if wu else 0
 validation.append({'site':site,'plot_ha':area/10000,'peat_coverage_percent':100*cover/area,'peat_class_sum_ha':sum(union(x).GetArea()/10000 for x in classgeoms.values()),'nwss_overlap_ha':wa/10000,'nwss_plot_percent':100*wa/area,'nearest_nwss_m':min(g.Distance(plot) for p,g in woods)})
 assert abs(sum(union(x).GetArea() for x in classgeoms.values())-cover)<1
 assert cover<=area+1 and wa<=area+1

def csvout(name,rs):
 with (O/name).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
csvout('peat_plot_classes.csv',rows);csvout('nwss_plot_relationships_5km.csv',woodrows);csvout('plot_inventory_summary.csv',validation)
gpkg=O/'Arran_Habitat_Inventory_Screening.gpkg'
if gpkg.exists():gpkg.unlink()
ds=ogr.GetDriverByName('GPKG').CreateDataSource(str(gpkg))
for name,features in [('proposed_plots',plots),('peat_inventory_5km',peat),('nwss_inventory_5km',woods),('plot_inventory_intersections',clipped)]:
 layer=ds.CreateLayer(name,srs=BNG,geom_type=ogr.wkbUnknown)
 keys=list(dict.fromkeys(k for p,g in features for k in p))
 for k in keys:layer.CreateField(ogr.FieldDefn(k,ogr.OFTString))
 for p,g in features:
  f=ogr.Feature(layer.GetLayerDefn())
  for k,v in p.items():
   if v is not None:f.SetField(k,str(v))
  f.SetGeometry(g);layer.CreateFeature(f)
ds=None
(O/'spatial_validation.json').write_text(json.dumps({'bounding_box_counts':{'nwss':51,'peat':248},'exact_5km_counts':{'nwss':len(woods),'peat':len(peat)},'geometry_repairs':repairs,'plots':validation,'checks':'query counts complete; CRS checked; valid geometries; class unions equal coverage; areas within plots'},indent=2))
(O/'input_sha256.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(I.iterdir())},indent=2))
print(json.dumps(validation,indent=2));print('peat classes',[(r['site'],r['importance'],round(r['plot_percent'],2)) for r in rows]);print('overlap woods',[(r['site'],r['polygon_id'],r['dominant_habitat'],r['herbivore_impact_historical'],r['overlap_ha']) for r in woodrows if r['overlap_ha']>0])
