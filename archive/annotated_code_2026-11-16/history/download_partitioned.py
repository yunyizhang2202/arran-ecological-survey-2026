from common import *
import json,urllib.request,urllib.parse,hashlib,time
from concurrent.futures import ThreadPoolExecutor
P=plots();g=P['North'].Union(P['South']).Buffer(5000,48);w=g.Clone();w.Transform(to_wgs);x0,x1,y0,y1=w.GetEnvelope();wkt=f'POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))'
manifest=[]
def get(name,p):
 url='https://api.gbif.org/v1/occurrence/search?'+urllib.parse.urlencode(p)
 if (I/name).exists():data=(I/name).read_bytes()
 else:
  for attempt in range(3):
   try:data=urllib.request.urlopen(url,timeout=25).read();break
   except Exception:
    if attempt==2:raise
    time.sleep(2)
  (I/name).write_bytes(data)
 manifest.append(dict(file=name,url=url,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),retrieved='2026-11-15'));return json.loads(data)
base=dict(geometry=wkt,hasCoordinate='true',hasGeospatialIssue='false',occurrenceStatus='PRESENT',limit=300)
count=0;jobs=[]
for part,dates in [('a','2010-01-01,2017-12-31'),('b','2018-01-01,2026-09-11')]:
 p=dict(base,eventDate=dates);d=get('records_'+part+'_00000.json',dict(p,offset=0));total=d['count'];count+=total;print(part,total,flush=True)
 for off in range(300,total,300):jobs.append((part,p,off,total))
def job(j):
 part,p,off,total=j;d=get(f'records_{part}_{off:05d}.json',dict(p,offset=off));assert d['count']==total
with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(job,jobs))
keys={r['key'] for f in I.glob('records_*.json') for r in json.loads(f.read_text())['results']}
assert len(keys)==12089, 'Unique key total must match original query'
(I/'partition_manifest.json').write_text(json.dumps(dict(requests=sorted(manifest,key=lambda x:x['file']),gbif_bbox_count=len(keys),partition_returned_records=count,scope='Same geometry as initial query; date partitions 2010-2017 and 2018 to 2026-09-11; count matches original 12089; all pages retrieved'),indent=2));print('DONE',count,flush=True)
