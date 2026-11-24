from common import *
import json,csv,argparse
ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,default=R/'results');a=ap.parse_args();O=a.output_dir;O.mkdir(exist_ok=True,parents=True)
P=plots();screen=P['North'].Union(P['South']).Buffer(5000,48)
d=json.loads((I/'awi_bbox.geojson').read_text());assert d['numberMatched']==d['numberReturned']==23;assert '27700' in d['crs']['properties']['name']
selected=[];repairs=[]
for f in d['features']:
 p=f['properties'];g=ogr.CreateGeometryFromJson(json.dumps(f['geometry']))
 if not g.IsValid():repairs.append(f['id']);g=g.MakeValid()
 assert g.IsValid()
 if g.Intersects(screen):selected.append((p,g))
rows=[];summary=[];overlays=[]
for n,plot in P.items():
 union=None
 for p,g in selected:
  c=g.Intersection(plot) if g.Intersects(plot) else None;ar=c.GetArea() if c else 0
  rows.append(dict(site=n,wood_id=p['WOOD_ID'],site_name=p['SITE_NAME'],antiquity_code=p['ANTIQ_CODE'],antiquity=p['ANTIQUITY'],map_origin=p['MAP_ORIGIN'],overlap_ha=ar/10000,plot_percent=100*ar/plot.GetArea(),distance_m=g.Distance(plot),source='NatureScot AWI; provisional historical map inventory'))
  if ar>0:
   union=c.Clone() if union is None else union.Union(c);overlays.append((dict(site=n,wood_id=p['WOOD_ID'],code=p['ANTIQ_CODE'],name=p['SITE_NAME']),c))
 ar=union.GetArea() if union else 0
 summary.append(dict(site=n,plot_area_ha=plot.GetArea()/10000,awi_union_ha=ar/10000,awi_plot_percent=100*ar/plot.GetArea(),intersecting_polygons=sum(r['overlap_ha']>0 for r in rows if r['site']==n),nearest_awi_m=min(g.Distance(plot) for p,g in selected)))
 assert ar<=plot.GetArea()+1

def write(name,rs):
 with (O/name).open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
write('awi_plot_relationships_5km.csv',rows);write('awi_plot_summary.csv',summary)
p=O/'Arran_Ancient_Woodland.gpkg'
if p.exists():p.unlink()
ds=ogr.GetDriverByName('GPKG').CreateDataSource(str(p))
for name,features in [('formal_plots',[(dict(site=n),g) for n,g in P.items()]),('awi_5km',selected),('awi_plot_intersections',overlays)]:
 l=ds.CreateLayer(name,BNG,ogr.wkbUnknown)
 keys=list(dict.fromkeys(k for p,g in features for k in p))
 for k in keys:l.CreateField(ogr.FieldDefn(k,ogr.OFTString))
 for p,g in features:
  f=ogr.Feature(l.GetLayerDefn())
  for k,v in p.items():
   if v is not None:f.SetField(k,str(v))
  f.SetGeometry(g);l.CreateFeature(f)
ds=None
(O/'awi_validation.json').write_text(json.dumps(dict(bbox_count=23,selected_5km=len(selected),repairs=repairs,summary=summary),indent=2))
print(json.dumps(summary,indent=2));print('overlapping',[(r['site'],r['wood_id'],r['site_name'],r['antiquity_code'],r['overlap_ha']) for r in rows if r['overlap_ha']>0])
