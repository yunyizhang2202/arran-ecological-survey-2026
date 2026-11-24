from common import *
import urllib.request,urllib.parse,json,hashlib,time
from concurrent.futures import ThreadPoolExecutor
P=plots();buff=P['North'].Union(P['South']).Buffer(5000,48);e=buff.GetEnvelope();bbox=[e[0],e[2],e[1],e[3]];w=buff.Clone();w.Transform(to_wgs);x0,x1,y0,y1=w.GetEnvelope();geometry=f'POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))'
manifest=[]
def get(name,u,p):
 url=u+'?'+urllib.parse.urlencode(p)
 if (I/name).exists():data=(I/name).read_bytes()
 else:
  for attempt in range(4):
   try:data=urllib.request.urlopen(url,timeout=60).read();break
   except Exception:
    if attempt==3:raise
    time.sleep(2*(attempt+1))
  (I/name).write_bytes(data)
 manifest.append(dict(file=name,url=url,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),retrieved='2026-11-15'));return json.loads(data)
d=get('awi_bbox.geojson','https://ogc.nature.scot/geoserver/habitatsandspecies/wfs',dict(service='WFS',version='2.0.0',request='GetFeature',typeNames='habitatsandspecies:awi',bbox=','.join(map(str,bbox))+',EPSG:27700',srsName='EPSG:27700',outputFormat='application/json',count=10000))
assert d['numberReturned']==d['numberMatched']<10000
print('AWI',d['numberReturned'],flush=True)
# Geographic-centre search: published, georeferenced occurrences preceding fieldwork.
# All taxonomic groups, all publishers. No inference about completeness of local records.
p=dict(geometry=geometry,eventDate='2010-01-01,2026-09-11',hasCoordinate='true',hasGeospatialIssue='false',occurrenceStatus='PRESENT',limit=300)
d=get('gbif_00000.json','https://api.gbif.org/v1/occurrence/search',dict(p,offset=0));total=d['count'];print('GBIF bbox count',total,flush=True)
assert total<=20000, 'Stop and narrow explicitly if too large; do not silently truncate'
def page(off):
 d=get(f'gbif_{off:05d}.json','https://api.gbif.org/v1/occurrence/search',dict(p,offset=off))
 assert d['count']==total, 'Changing source during pagination'
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(page,range(300,total,300)))
print('GBIF complete',total,flush=True)
(I/'download_manifest.json').write_text(json.dumps({'requests':sorted(manifest,key=lambda x:x['file']),'bbox_bng':bbox,'gbif_wkt_wgs84':geometry,'gbif_bbox_count':total,'scope':'2010-01-01 to 2026-09-11; centres in bounding rectangle around formal plots + 5km; exact 5km filter offline'},indent=2))
