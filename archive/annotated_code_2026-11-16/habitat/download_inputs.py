from pathlib import Path
import urllib.request,urllib.parse,json,hashlib,shutil
from osgeo import ogr,osr
ogr.UseExceptions()
R=Path(__file__).resolve().parent;I=R/'input';I.mkdir(exist_ok=True)
P=I/'proposed_plots.geojson'
assert P.exists(), 'Use the frozen, KML-validated boundary input supplied with this package'
d=ogr.Open(str(P));sr=osr.SpatialReference();sr.ImportFromEPSG(27700);sr.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);src=d.GetLayer().GetSpatialRef();src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);t=osr.CoordinateTransformation(src,sr);gs=[f.GetGeometryRef().Clone() for f in d.GetLayer()];[x.Transform(t) for x in gs];g=gs[0].Union(gs[1]);b=g.Buffer(5000);e=b.GetEnvelope();bbox=[e[0],e[2],e[1],e[3]]
print('bbox',bbox, d.GetLayer().GetSpatialRef())
manifest=[]
def get(name,url,params=None):
 full=url+('?' + urllib.parse.urlencode(params) if params else '')
 data=urllib.request.urlopen(full,timeout=60).read();(I/name).write_bytes(data)
 manifest.append({'file':name,'url':full,'sha256':hashlib.sha256(data).hexdigest(),'retrieved_date':'2026-11-15','bytes':len(data)})
 return json.loads(data)
u='https://services9.arcgis.com/RCPJF8Z8BrfjscvL/arcgis/rest/services/Native_Woodland_Survey_of_Scotland/FeatureServer/0'
get('nwss_metadata.json',u,{'f':'json'})
p={'f':'json','geometry':','.join(map(str,bbox)),'geometryType':'esriGeometryEnvelope','inSR':27700,'spatialRel':'esriSpatialRelIntersects','where':'1=1'}
c=get('nwss_count.json',u+'/query',dict(p,returnCountOnly='true'))
a=get('nwss_query.json',u+'/query',dict(p,outFields='*',outSR=27700,returnGeometry='true',resultRecordCount=2000))
assert 'error' not in a,a
assert len(a['features'])==c['count'] and not a.get('exceededTransferLimit',False)
get('peat_bbox.geojson','https://ogc.nature.scot/geoserver/renewables/wfs',{'service':'WFS','version':'2.0.0','request':'GetFeature','typeNames':'renewables:carbonpeatlandmap2016','bbox':','.join(map(str,bbox))+',EPSG:27700','srsName':'EPSG:27700','outputFormat':'application/json','count':10000})
(I/'download_manifest.json').write_text(json.dumps(manifest,indent=2))
print('NWSS',c, 'peat', len(json.loads((I/'peat_bbox.geojson').read_text())['features']))
