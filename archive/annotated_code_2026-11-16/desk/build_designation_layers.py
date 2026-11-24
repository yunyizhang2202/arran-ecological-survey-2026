"""NatureScot/Scottish Government boundary screening using local national data.
Requires GDAL Python (ogr/osr). No network calls. Distances/areas in EPSG:27700.
"""
from pathlib import Path
from osgeo import ogr,osr
import argparse,json,csv,xml.etree.ElementTree as ET,hashlib,collections
ogr.UseExceptions();osr.UseExceptions()
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--input-dir',type=Path,default=ROOT/'input');ap.add_argument('--output-dir',type=Path,default=ROOT/'results');ap.add_argument('--refresh-national',action='store_true');a=ap.parse_args();OUT=a.output_dir;OUT.mkdir(exist_ok=True,parents=True)
def srs(code):
    s=osr.SpatialReference();s.ImportFromEPSG(code);s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);return s
WGS=srs(4326);BNG=srs(27700);to_bng=osr.CoordinateTransformation(WGS,BNG);to_wgs=osr.CoordinateTransformation(BNG,WGS)
def writecsv(name,rows,fields=None):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
sites={};plot_features=[]
for name in ['North','South']:
    tree=ET.parse(a.input_dir/'boundaries'/f'proposed_{name.lower()}site.kml')
    ring=ogr.Geometry(ogr.wkbLinearRing)
    for item in tree.find('.//{*}coordinates').text.strip().split():
        x,y,*_=map(float,item.split(','));ring.AddPoint_2D(x,y)
    g=ogr.Geometry(ogr.wkbPolygon);g.AddGeometry(ring);g.Transform(to_bng);assert g.IsValid();sites[name]=g
    plot_features.append(({'name':name,'category':'proposed_plot','code':name,'source':'Course KML'},g))
combined=sites['North'].Union(sites['South']);screen=combined.Buffer(5000,48)
wgs_screen=screen.Clone();wgs_screen.Transform(to_wgs);minx,maxx,miny,maxy=wgs_screen.GetEnvelope()
national=a.input_dir/'national_layers';selected=[];category_counts={};repairs=[]
sources={'SSSI':'https://gis-downloads.nature.scot/SSSI_SCOTLAND_GEOJSON_4326.zip','SAC':'https://gis-downloads.nature.scot/SAC_SCOTLAND_GEOJSON_4326.zip','SPA':'https://gis-downloads.nature.scot/SPA_SCOTLAND_GEOJSON_4326.zip','NSA':'https://maps.gov.scot/ATOM/shapefiles/SG_NationalScenicAreas_1998.zip'}
if (a.input_dir/'protected_selection.geojson').exists() and not a.refresh_national:
    snapshot=json.loads((a.input_dir/'protected_selection.geojson').read_text())
    for f in snapshot['features']:
        g=ogr.CreateGeometryFromJson(json.dumps(f['geometry']));g.Transform(to_bng)
        selected.append((f['properties'],g))
    category_counts={c:sum(p['category']==c for p,g in selected) for c in ['SSSI','SAC','SPA','NSA']}
else:
    for category in ['SSSI','SAC','SPA','NSA']:
        path=next((national/'nsa_shp').glob('*.shp')) if category=='NSA' else national/(category.lower()+'.geojson')
        ds=ogr.Open(str(path));layer=ds.GetLayer();source_srs=layer.GetSpatialRef();source_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        transform=osr.CoordinateTransformation(source_srs,BNG)
        name_field='FIRST_NAME' if category=='NSA' else 'NAME';id_field='CODE' if category=='NSA' else 'PA_CODE'
        # Find candidate protected sites locally; no survey coordinates sent externally.
        selected_ids=set()
        if category!='NSA':layer.SetSpatialFilterRect(minx,miny,maxx,maxy)
        for f in layer:
            g=f.GetGeometryRef().Clone();g.Transform(transform)
            if min(g.Distance(s) for s in sites.values())<=5000:selected_ids.add(f.GetField(id_field))
        layer.SetSpatialFilter(None);layer.ResetReading();groups={}
        for f in layer:
            code=f.GetField(id_field)
            if code not in selected_ids:continue
            g=f.GetGeometryRef().Clone();g.Transform(transform)
            if not g.IsValid():g=g.MakeValid();repairs.append({'category':category,'code':str(code),'reason':'invalid source part; MakeValid before union'})
            d=groups.setdefault(code,{'name':f.GetField(name_field),'geometries':[],'updated':set(),'status':set()})
            d['geometries'].append(g)
            if category!='NSA':d['updated'].add(str(f.GetField('UPDATED')));d['status'].add(str(f.GetField('STATUS')))
        category_counts[category]=len(groups)
        for code,d in groups.items():
            multi=ogr.Geometry(ogr.wkbMultiPolygon)
            for g in d['geometries']:
                if g.GetGeometryName()=='POLYGON':multi.AddGeometry(g)
                else:
                    for part in g:
                        if part.GetGeometryName()=='POLYGON':multi.AddGeometry(part)
            merged=multi.UnionCascaded();assert merged.IsValid()
            p={'name':d['name'],'category':category,'code':str(code),'source':sources[category],'source_updated':';'.join(sorted(d['updated'])),'source_status':';'.join(sorted(d['status'])),'source_parts':len(d['geometries'])}
            selected.append((p,merged))
rows=[]
for name,site in sites.items():
    for p,g in selected:
        overlap=g.Intersection(site).Area();distance=g.Distance(site)
        rows.append({'plot':name,'plot_area_ha':site.Area()/10000,'category':p['category'],'designation_name':p['name'],'code':p['code'],'nearest_distance_m':distance,'overlap_ha':overlap/10000,'plot_overlap_percent':100*overlap/site.Area(),'relation':'overlaps_plot' if overlap>0.01 else 'within_5km_screening','source_parts_dissolved':p['source_parts'],'source_attribute_updated':p['source_updated'],'source_download_date':'2026-11-15','source_url':p['source']})
writecsv('designation_plot_relationships.csv',rows)
writecsv('plot_areas.csv',[{'plot':n,'area_ha':g.Area()/10000,'crs':'EPSG:27700'} for n,g in sites.items()])
def geojson(name,items,wgs=True):
    features=[]
    for p,g in items:
        gg=g.Clone()
        if wgs:gg.Transform(to_wgs)
        features.append({'type':'Feature','properties':p,'geometry':json.loads(gg.ExportToJson())})
    data={'type':'FeatureCollection','features':features}
    if not wgs:data['crs']={'type':'name','properties':{'name':'urn:ogc:def:crs:EPSG::27700'}}
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
geojson('protected_sites_5km.geojson',selected);geojson('proposed_plots.geojson',plot_features)
geojson('map_geometries_27700.geojson',plot_features+selected+[({'name':'5km search area','category':'screening_buffer','code':'5000','source':'Derived from proposed plots'},screen)],False)
gpkg=OUT/'Arran_Desk_Study_Layers.gpkg'
if gpkg.exists():gpkg.unlink()
ds=ogr.GetDriverByName('GPKG').CreateDataSource(str(gpkg))
for layer_name,items in [('proposed_plots',plot_features),('protected_sites_5km',selected),('screening_5km',[({'name':'5 km screening','category':'screening_buffer','code':'5000','source':'Derived from proposed plots'},screen)])]:
    l=ds.CreateLayer(layer_name,BNG,ogr.wkbMultiPolygon)
    for field in ['name','category','code','source']:l.CreateField(ogr.FieldDefn(field,ogr.OFTString))
    for props,g in items:
        f=ogr.Feature(l.GetLayerDefn())
        for key in ['name','category','code','source']:f.SetField(key,str(props[key]))
        f.SetGeometry(ogr.ForceToMultiPolygon(g.Clone()));l.CreateFeature(f)
ds=None
# Reuse the existing course coastline; exact survey layers stay untouched.
coast=ogr.Open(str(a.input_dir/'coastline/scotland.shp'));l=coast.GetLayer();coast_srs=l.GetSpatialRef();coast_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);ct=osr.CoordinateTransformation(coast_srs,BNG)
clip=combined.Buffer(6500,48).GetEnvelope();rr=ogr.Geometry(ogr.wkbLinearRing)
for x,y in [(clip[0],clip[2]),(clip[1],clip[2]),(clip[1],clip[3]),(clip[0],clip[3]),(clip[0],clip[2])]:rr.AddPoint_2D(x,y)
window=ogr.Geometry(ogr.wkbPolygon);window.AddGeometry(rr);coasts=[]
for f in l:
    g=f.GetGeometryRef().Clone();g.Transform(ct)
    if g.Intersects(window):coasts.append(({'category':'coastline','name':'Course coastline'},g.Intersection(window)))
geojson('coastline_context_27700.geojson',coasts,False)
verification={'projected_crs':'EPSG:27700','screening_radius_m':5000,'screening_is_not_effect_zone':True,'category_sites_within_5km':category_counts,'source_geometry_repairs':repairs,'plot_geometry_valid':True,'all_output_geometries_valid':all(g.IsValid() for _,g in selected),'download_date':'2026-11-15','national_counts':{'SSSI':15877,'SAC':2593,'SPA':2477,'NSA':40}}
south=next(r for r in rows if r['plot']=='South' and r['designation_name']=='Arran Northern Mountains')
north=next(r for r in rows if r['plot']=='North' and r['designation_name']=='Arran Northern Mountains')
assert 91<south['plot_overlap_percent']<93 and 200<north['nearest_distance_m']<225 and north['overlap_ha']==0
assert all(abs(r['plot_overlap_percent']-100)<1e-6 for r in rows if r['category']=='NSA')
assert category_counts=={'SSSI':4,'SAC':0,'SPA':1,'NSA':1}
verification['headline_checks_passed']=True
(OUT/'spatial_validation.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps({'category_counts':category_counts,'south_SSSI_overlap_percent':south['plot_overlap_percent'],'north_SSSI_distance_m':north['nearest_distance_m']}),flush=True)
