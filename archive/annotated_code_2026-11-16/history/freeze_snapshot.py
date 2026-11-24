from common import *
import json,hashlib,urllib.parse,shutil
# Freeze only the successful original-query pages available at this cutoff.
S=I/'gbif_snapshot';S.mkdir(exist_ok=True);files=sorted(I.glob('gbif_*.json'))
P=plots();buff=P['North'].Union(P['South']).Buffer(5000,48);e=buff.GetEnvelope();bbox=[e[0],e[2],e[1],e[3]];w=buff.Clone();w.Transform(to_wgs);x0,x1,y0,y1=w.GetEnvelope();geometry=f'POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))'
manifest=[]
for f in files:
 shutil.copy2(f,S/f.name);d=json.loads(f.read_text());off=d['offset'];p=dict(geometry=geometry,eventDate='2010-01-01,2026-09-11',hasCoordinate='true',hasGeospatialIssue='false',occurrenceStatus='PRESENT',limit=300,offset=off)
 manifest.append(dict(file=f.name,url='https://api.gbif.org/v1/occurrence/search?'+urllib.parse.urlencode(p),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),offset=off,returned=len(d['results']),reported_total=d['count']))
assert [m['offset'] for m in manifest]==list(range(0,len(files)*300,300))
total=manifest[0]['reported_total'];downloaded=sum(m['returned'] for m in manifest)
awiurl='https://ogc.nature.scot/geoserver/habitatsandspecies/wfs?'+urllib.parse.urlencode(dict(service='WFS',version='2.0.0',request='GetFeature',typeNames='habitatsandspecies:awi',bbox=','.join(map(str,bbox))+',EPSG:27700',srsName='EPSG:27700',outputFormat='application/json',count=10000))
m=dict(requests=manifest,awi_request=awiurl,retrieved='2026-11-15',gbif_bbox_count=total,retrieved_bbox_count=downloaded,complete=downloaded==total,missing_reported_records=total-downloaded,bbox_bng=bbox,scope='PARTIAL GBIF historical record search; initial contiguous successful pages frozen; later offsets returned HTTP 503 and time-partition attempt timed out; not a complete species inventory')
(I/'snapshot_manifest.json').write_text(json.dumps(m,indent=2));print(total,downloaded,total-downloaded)
