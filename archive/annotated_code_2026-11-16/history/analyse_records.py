from common import *
import json,csv,collections,hashlib,argparse,datetime,calendar
ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,default=R/'results');a=ap.parse_args();O=a.output_dir;O.mkdir(exist_ok=True,parents=True)
P=plots();screen=P['North'].Union(P['South']).Buffer(5000,48);m=json.loads((I/'snapshot_manifest.json').read_text());pages=sorted((I/'gbif_snapshot').glob('gbif_*.json'));raw=[r for p in pages for r in json.loads(p.read_text())['results']];partition_returned_records=len(raw);raw=list({r['key']:r for r in raw}.values());assert len(raw)==m['retrieved_bbox_count']
def enddate(s):
 s=s.split('/')[-1].split('T')[0]
 if len(s)==4:return datetime.date(int(s),12,31)
 if len(s)==7:
  y,mo=map(int,s.split('-'));return datetime.date(y,mo,calendar.monthrange(y,mo)[1])
 return datetime.date.fromisoformat(s)
rows=[];ds=collections.Counter();names=collections.defaultdict(list);issues=collections.Counter();excluded=collections.Counter();relations=[]
for r in raw:
 pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D(r['decimalLongitude'],r['decimalLatitude']);pt.Transform(to_bng)
 if not screen.Intersects(pt):excluded['outside_exact_5km']+=1;continue
 try:
  if enddate(r['eventDate'])>datetime.date(2026,9,11):excluded['date_range_extends_beyond_cutoff']+=1;continue
 except Exception:excluded['unresolved_date']+=1;continue
 u=r.get('coordinateUncertaintyInMeters');uq='missing_or_invalid' if u is None or u<=0 else 'over_1000m' if u>1000 else '101_to_1000m' if u>100 else 'up_to_100m'
 flags=r.get('issues',[]);withheld=bool(r.get('informationWithheld') or r.get('dataGeneralizations'))
 row=dict(gbif_id=r['key'],taxon_key=r.get('taxonKey',''),scientific_name=r.get('scientificName',''),species_label=r.get('species',''),accepted_name=r.get('acceptedScientificName',''),rank=r.get('taxonRank',''),class_name=r.get('class',''),event_date=r.get('eventDate',''),year=r.get('year',''),longitude=r['decimalLongitude'],latitude=r['decimalLatitude'],uncertainty_m=u if u is not None else '',uncertainty_band=uq,generalized_or_withheld=withheld,dataset_key=r['datasetKey'],occurrence_id=r.get('occurrenceID',''),basis_of_record=r.get('basisOfRecord',''),license=r.get('license',''),issues=';'.join(flags),gbif_url=f"https://www.gbif.org/occurrence/{r['key']}",source_url=r.get('references',r.get('occurrenceID','')))
 rows.append(row);ds[r['datasetKey']]+=1;names[(r.get('taxonKey'),r.get('scientificName'),r.get('taxonRank'))].append(row);issues.update(flags)
 for n,plot in P.items():
  inside=plot.Intersects(pt);distance=plot.Distance(pt)
  if u is None or u<=0:spatial='centre_inside_uncertainty_unknown' if inside else 'centre_outside_uncertainty_unknown'
  elif withheld:spatial='generalized_record_regional_only'
  elif inside and plot.Boundary().Distance(pt)>=u:spatial='reported_uncertainty_circle_within_plot'
  elif distance<=u:spatial='reported_uncertainty_circle_intersects_plot_boundary'
  else:spatial='reported_circle_outside_plot'
  relations.append(dict(gbif_id=r['key'],site=n,distance_to_plot_m=distance,centre_inside=inside,reported_uncertainty_m=u if u is not None else '',spatial_interpretation=spatial,identity_expert_verified=False))

def write(name,rs):
 with (O/name).open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
write('historical_records_5km.csv',rows);write('historical_record_plot_relationships.csv',relations)
summary=[]
for (key,name,rank),rr in sorted(names.items(),key=lambda x:str(x[0])):
 summary.append(dict(taxon_key=key,scientific_name=name,rank=rank,record_count=len(rr),first_record_date=min(r['event_date'] for r in rr),last_record_date=max(r['event_date'] for r in rr),records_uncertainty_up_to_100m=sum(r['uncertainty_band']=='up_to_100m' for r in rr),dataset_keys=';'.join(sorted({r['dataset_key'] for r in rr})),interpretation='published occurrence records; not abundance or complete species inventory'))
write('historical_taxon_label_index.csv',summary)
write('historical_dataset_index.csv',[dict(dataset_key=k,retained_records=v,url='https://www.gbif.org/dataset/'+k) for k,v in sorted(ds.items())])
write('gbif_issue_counts.csv',[dict(issue=k,records=v) for k,v in sorted(issues.items())])
# Repeated source identifiers are flagged, never silently dropped; records may be republished.
keys=collections.defaultdict(list)
for r in rows:
 if r['occurrence_id']:keys[r['occurrence_id']].append(r['gbif_id'])
dups=[dict(occurrence_id=k,gbif_ids=';'.join(map(str,vs)),records=len(vs)) for k,vs in keys.items() if len(vs)>1]
if dups:write('repeated_occurrence_identifiers.csv',dups)
check=dict(search_complete=m['complete'],reported_bbox_total=m['gbif_bbox_count'],unretrieved_bbox_records=m['missing_reported_records'],raw_bbox_records=len(raw),retained_exact_5km_records=len(rows),excluded=dict(excluded),uncertainty_counts=dict(collections.Counter(r['uncertainty_band'] for r in rows)),dataset_count=len(ds),repeated_occurrence_identifier_groups=len(dups),spatial_relationship_counts=dict(collections.Counter(r['site']+':'+r['spatial_interpretation'] for r in relations)),limitations='Search is based on published coordinate centres; records centred outside bbox but with overlapping uncertainty radii are not retrieved. No expert identity confirmation or complete local data search. Mixed-rank labels are not species richness; record counts are not independent organisms.')
assert len(rows)+sum(excluded.values())==len(raw);assert len(relations)==2*len(rows)
(O/'records_validation.json').write_text(json.dumps(check,indent=2));(O/'input_sha256.json').write_text(json.dumps({str(p.relative_to(I)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(I.rglob('*')) if p.is_file() and (p.parent.name=='gbif_snapshot' or (not p.name.startswith(('gbif_','records_')) and p.name!='partition_manifest.json'))},indent=2));print(json.dumps(check,indent=2))

byid={str(r['gbif_id']):r for r in rows}
candidates=[]
for r in relations:
 if r['spatial_interpretation']=='reported_uncertainty_circle_within_plot':
  v=byid[str(r['gbif_id'])];candidates.append(dict(site=r['site'],gbif_id=r['gbif_id'],scientific_name=v['scientific_name'],event_date=v['event_date'],reported_uncertainty_m=v['uncertainty_m'],dataset_key=v['dataset_key'],issues=v['issues'],gbif_url=v['gbif_url'],interpretation='geometric candidate only; independent identity/source review required; partial search'))
if candidates:write('plot_record_review_candidates.csv',candidates)
# Different GBIF IDs can republish the same source observation. Flag candidates only.
proxies=collections.defaultdict(list)
for r in rows:
 if r['species_label']:proxies[(r['species_label'],r['event_date'][:10],round(r['longitude'],4),round(r['latitude'],4))].append(r)
possible=[dict(species_label=k[0],date=k[1],gbif_ids=';'.join(str(r['gbif_id']) for r in rr),dataset_keys=';'.join(sorted({r['dataset_key'] for r in rr})),records=len(rr),action='candidate shared observation; not automatically merged') for k,rr in sorted(proxies.items()) if len({r['dataset_key'] for r in rr})>1]
if possible:write('cross_publisher_duplicate_candidates.csv',possible)
