"""Rebuild descriptive tables from dated XLSX and online insect value snapshots.

Run: python scripts/analyse_current.py --out results/current
Source values remain in raw workbooks and explicit *_source fields. Missing
observations are never converted to zeros. Taxon labels retain their reported
rank; no species-richness, independent-animal, or slope-effect inference is made.
"""
from pathlib import Path
import argparse,csv,json,re,hashlib,datetime,collections,warnings,statistics
from fractions import Fraction
import openpyxl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from insect_source import load_table as insect_table, input_hashes as insect_input_hashes

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'results/current')
args=ap.parse_args();OUT=args.out.resolve();OUT.mkdir(exist_ok=True,parents=True)
RAW=ROOT/'data/raw'
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'arran-current','font.family':'DejaVu Sans'})
ISSUES=[];CHANGES=[];CHECKS={}
NULL={'','NA','N/A','NONE','NAN'}

def txt(v):return '' if v is None else re.sub(r'\s+',' ',str(v)).strip()
def number(v):
    try:return float(v)
    except (ValueError,TypeError):return None
def status(v):
    v=txt(v).lower()
    return 'present' if v in {'1','1.0','present'} else 'recorded_zero' if v in {'0','0.0','absent'} else 'unknown'
def date(v):
    if isinstance(v,(datetime.datetime,datetime.date)):return v.date().isoformat() if isinstance(v,datetime.datetime) else v.isoformat()
    for form in ['%d/%m/%Y','%d/%m/%y','%Y-%m-%d']:
        try:return datetime.datetime.strptime(txt(v),form).date().isoformat()
        except ValueError:pass
    return ''
def coord(v):
    if number(v) is not None:return number(v)
    m=re.search(r'([-+]?\d+(?:\.\d+)?)',txt(v))
    if not m:return None
    n=float(m.group(1))
    return -abs(n) if re.search(r'[WS]\b',txt(v),re.I) else abs(n) if re.search(r'[NE]\b',txt(v),re.I) else n
def in_region(lat,lon):return lat is not None and lon is not None and 55.68<=lat<=55.73 and -5.31<=lon<=-5.23
def issue(group,key,kind,detail,rows=''):
    ISSUES.append({'group':group,'eventID':key,'kind':kind,'detail':detail,'source_rows':rows})
def change(group,key,field,source,derived,basis,row=''):
    CHANGES.append({'group':group,'eventID':key,'field':field,'source':source,'derived':derived,'basis':basis,'source_row':row})
def book(name):
    with warnings.catch_warnings():warnings.simplefilter('ignore');return openpyxl.load_workbook(RAW/(name+'.xlsx'),data_only=True)
def sheet(w,name):
    rows=list(w[name].values)
    if not rows:return []
    hs=[];seen=collections.Counter()
    for i,v in enumerate(rows[0]):
        k=txt(v) or f'unnamed_{i+1}';seen[k]+=1;hs.append(k if seen[k]==1 else f'{k}_{seen[k]}')
    return [dict(zip(hs,r))|{'source_sheet':name,'source_row':i} for i,r in enumerate(rows[1:],2) if any(txt(v) for v in r)]
def save(group,name,rows,fields=None):
    d=OUT/group;d.mkdir(exist_ok=True)
    fields=fields or list(dict.fromkeys(k for r in rows for k in r)) or ['no_rows']
    with (d/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def svg(fig,name):
    fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',metadata={'Date':None});plt.close(fig)
def counts(rows,field):return dict(collections.Counter(r[field] for r in rows))
def canonical_bog(k):
    return re.sub(r'-(?:BG|Bog)1$','-BO1',k)

def insects():
    main=insect_table('Sampling Events');extra=sheet(book('insect_habitats'),'Sampling Events')
    events=[];idx={}
    for origin,rows in [('insects.xlsx',main),('insect_habitats.xlsx',extra)]:
        for r in rows:
            key=txt(r.get('eventID'))
            if not re.match(r'^[NS]S-INS-',key):continue
            if key in idx:
                # The new combined table supplies 13 definitions already in the
                # habitat-only source. Keep one event and both source references.
                e=idx[key]
                for field, raw_field in [('eventDate','eventDate'), ('latitude','decimalLatitude'),
                                          ('longitude','decimalLongitude'), ('declared_size','sampleSizeValue')]:
                    value=date(r.get(raw_field)) if field=='eventDate' else coord(r.get(raw_field))
                    if field in {'latitude','longitude'} and value!=e[field]:
                        assert in_region(e['latitude'],e['longitude']) and abs(abs(value)-abs(e[field]))<0.00002, ('unexplained coordinate conflict',key,field)
                        change('insect',key,field,value,e[field],
                               'Updated combined online event table explicitly supplies west longitude / extra coordinate precision; retain older habitat-only source unchanged',r['source_row'])
                    else:
                        assert value==e[field], ('overlapping event definition conflict',key,field,value,e[field])
                e['secondary_source_file']=origin;e['secondary_source_row']=r['source_row']
                continue
            m=re.search(r'-SN-\d+-([A-Za-z]+)\d+$',key)
            habitat=m.group(1).upper() if m else 'MT'
            e={'eventID':key,'site':key[:2],'method':'moth_trap' if '-MT-' in key else 'sweep_net',
               'habitat_code':habitat,'eventDate':date(r.get('eventDate')),'declared_size':number(r.get('sampleSizeValue')),
               'size_unit':txt(r.get('sampleSizeUnit')),'latitude':coord(r.get('decimalLatitude')),
               'longitude':coord(r.get('decimalLongitude')),'source_file':r.get('source_file',origin),'source_row':r['source_row'],
               'sampling_protocol_source':txt(r.get('samplingProtocol')),'effort_source':txt(r.get('samplingEffort')),
               'secondary_source_file':'','secondary_source_row':''}
            e['coordinate_status']='in_study_region' if in_region(e['latitude'],e['longitude']) else 'review_source_coordinate'
            idx[key]=e;events.append(e)
    obs=insect_table('Associated Occurrences');review=[]
    for r in obs:
        key0=txt(r.get('eventID'));from_oid=re.sub(r'-\d+$','',txt(r.get('occurrenceID')));k=key0 or from_oid
        proposed=canonical_bog(k);conflict=bool(key0 and canonical_bog(key0)!=canonical_bog(from_oid))
        match='exact' if k in idx else 'provisional_bog_alias' if proposed in idx else 'unmatched'
        key=k if match=='exact' else proposed
        q=number(r.get('organismQuantity'));rank=txt(r.get('taxonRank')).lower();name=txt(r.get('scientificName'))
        d=dict(r)|{'eventID_source':key0,'eventID_from_occurrenceID':from_oid,'eventID_analysis':key,
            'event_join':match,'key_conflict':conflict,'taxon_label':name,'rank':rank,
            'quantity_numeric':q,'status_analysis':status(r.get('occurrenceStatus')),
            'site':key[:2],'habitat_code':idx.get(key,{}).get('habitat_code',''),
            'source_date':date(r.get('eventDate')),'event_date':idx.get(key,{}).get('eventDate','')}
        d['date_conflict']=bool(d['event_date'] and d['source_date']!=d['event_date'])
        d['eligible_exact']=match=='exact' and not conflict and not d['date_conflict'] and q is not None and q>=0 and (d['status_analysis']=='present' or (d['status_analysis']=='recorded_zero' and q==0))
        if not key0:change('insect',key,'eventID_analysis','',key,'Recover from occurrenceID suffix; unique event definition required',r['source_row'])
        if match=='provisional_bog_alias':change('insect',key,'eventID_analysis',k,key,'Provisional BG/Bog/BO alias for the sole North bog event on this date; retain exact-match sensitivity',r['source_row'])
        review.append(d)
    oid_counts=collections.Counter(txt(r.get('occurrenceID')) for r in review)
    for r in review:
        r['duplicate_occurrenceID']=oid_counts[txt(r.get('occurrenceID'))]>1
        if r['duplicate_occurrenceID']:r['eligible_exact']=False
    for e in events:
        rr=[r for r in review if r['eventID_analysis']==e['eventID']]
        e['latitude_source']=e['latitude'];e['longitude_source']=e['longitude']
        e['coordinate_basis']='Event definition at cited source row'
        candidates={(coord(r.get('decimalLatitude')),coord(r.get('decimalLongitude'))) for r in rr
                    if in_region(coord(r.get('decimalLatitude')),coord(r.get('decimalLongitude')))}
        if e['coordinate_status']!='in_study_region' and len(candidates)==1:
            lat,lon=next(iter(candidates))
            change('insect',e['eventID'],'map_coordinates',f"{e['latitude']}, {e['longitude']}",f'{lat}, {lon}',
                   'All available in-region occurrence coordinates for this exact event agree; use explicit occurrence coordinates, not an arithmetic or sign guess',
                   ' | '.join(str(r['source_row']) for r in rr))
            e['latitude']=lat;e['longitude']=lon;e['coordinate_status']='occurrence_coordinates_corroborated'
            e['coordinate_basis']='Unique agreeing in-region occurrence coordinates; original event coordinates retained'
        valid=[r for r in rr if r['eligible_exact']]
        e.update({'source_occurrence_rows':len(rr),'exact_eligible_rows':len(valid),
            'recorded_quantity_exact':sum(r['quantity_numeric'] for r in valid) if valid else '',
            'observation_state':'records_present' if rr else 'no_occurrence_rows_not_zero'})
    moths(events, review)
    save('insect','events',events);save('insect','occurrences',review)
    missing=[r for r in events if not r['source_occurrence_rows']];save('insect','events_without_observation_rows',missing)
    for e in missing:issue('insect',e['eventID'],'event_without_occurrence_rows','Do not infer a zero catch from missing rows.',e['source_row'])
    aliases=[r for r in review if r['event_join']=='provisional_bog_alias'];save('insect','provisional_bog_alias_rows',aliases)
    strata=[]
    for side,hab in sorted({(e['site'],e['habitat_code']) for e in events}):
        ee=[e for e in events if (e['site'],e['habitat_code'])==(side,hab)]
        eligible=[e for e in ee if e['exact_eligible_rows']>0]
        strata.append({'site':side,'habitat_code':hab,'defined_events':len(ee),'events_with_occurrence_rows':sum(e['source_occurrence_rows']>0 for e in ee),
            'source_occurrence_rows':sum(e['source_occurrence_rows'] for e in ee),
            'events_with_exact_eligible_rows':len(eligible),
            'exact_eligible_rows':sum(e['exact_eligible_rows'] for e in ee),
            'quantity_exact_link_rows':sum(e['recorded_quantity_exact'] for e in eligible) if eligible else '',
            'quantity_coverage':'exact_eligible_records' if eligible else 'source_rows_excluded_by_strict_screen' if any(e['source_occurrence_rows'] for e in ee) else 'missing_occurrence_rows_not_zero',
            'quantity_scope':'Strict raw-date/exact-link screen; moth totals use moth_event_summary.csv'})
    save('insect','habitat_sampling_inventory',strata)
    br=[]
    for e in events:
        if e['habitat_code']!='B':continue
        rr=[r for r in review if r['eventID_analysis']==e['eventID'] and r['eligible_exact']]
        total=sum(r['quantity_numeric'] for r in rr);ticks=sum(r['quantity_numeric'] for r in rr if r['taxon_label']=='Ixodida')
        br.append({'eventID':e['eventID'],'site':e['site'],'date':e['eventDate'],'source_rows':len(rr),
                   'recorded_quantity':total if rr else '', 'tick_quantity':ticks if rr else '', 'quantity_excluding_ticks':total-ticks if rr else '',
                   'declared_sweeps':e['declared_size']})
    save('insect','bracken_event_counts',br)
    summ=[]
    for side in ['NS','SS']:
        rs=[r for r in br if r['site']==side and r['recorded_quantity']!='']
        summ.append({'site':side,'events_with_records':len(rs),'recorded_quantity':sum(r['recorded_quantity'] for r in rs),
            'tick_quantity':sum(r['tick_quantity'] for r in rs),'quantity_excluding_ticks':sum(r['quantity_excluding_ticks'] for r in rs),
            'median_recorded_quantity':statistics.median(r['recorded_quantity'] for r in rs)})
    save('insect','bracken_summary',summ)
    fig,axs=plt.subplots(1,2,figsize=(10,4.6))
    for ax,column,title in zip(axs,['recorded_quantity','quantity_excluding_ticks'],['All recorded quantities','Excluding ticks (Ixodida)']):
        vals=[[r[column] for r in br if r['site']==s and r[column]!=''] for s in ['NS','SS']]
        ax.boxplot(vals,positions=[0,1],widths=.4,showfliers=False)
        for j,vs in enumerate(vals):ax.scatter([j+(i%5-2)*.035 for i in range(len(vs))],vs,color=['#286786','#a75937'][j],s=22)
        ax.set_xticks([0,1],['North, n=15\n14 September','South, n=14\n15 September']);ax.set_title(title);ax.set_ylabel('Recorded quantity per 4-sweep event')
    fig.suptitle('Bracken sweep-net records');fig.text(.5,.01,'Descriptive only: site and sampling date are confounded.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.06,1,.94]);svg(fig,'insect_bracken')
    totals=collections.Counter(e['site'] for e in events if e['method']=='sweep_net')
    CHECKS['insect']={'event_definitions':len(events),'sweep_events_by_site':dict(totals),'moth_events':sum(e['method']=='moth_trap' for e in events),
        'occurrence_rows':len(review),'exact_link_rows':sum(r['event_join']=='exact' for r in review),'provisional_alias_rows':len(aliases),
        'unmatched_rows':sum(r['event_join']=='unmatched' for r in review),'events_without_observation_rows':len(missing),'bracken':summ}
    assert len(review)==258 and len(events)==77 and totals=={'NS':36,'SS':39}
    assert {s['site']:s['recorded_quantity'] for s in summ}=={'NS':145,'SS':85}
    assert len({r['source_row'] for r in review})==len(review)
    assert all(r['quantity_exact_link_rows']=='' for r in strata if r['exact_eligible_rows']==0)
    south_woodland=next(r for r in strata if r['site']=='SS' and r['habitat_code']=='W')
    assert south_woodland['events_with_exact_eligible_rows']==10 and south_woodland['source_occurrence_rows']==19
    assert south_woodland['quantity_exact_link_rows']==24
    woodland=[]
    for e in events:
        if e['site']!='SS' or e['habitat_code']!='W':continue
        rr=[r for r in review if r['eventID_analysis']==e['eventID'] and r['eligible_exact']]
        woodland.append(dict(e)|{'result_state':'explicit_nondetection' if rr and all(r['status_analysis']=='recorded_zero' for r in rr) else 'reported_detection' if any(r['status_analysis']=='present' for r in rr) else 'unknown'})
    save('insect','south_woodland_event_results',woodland)
    ordered=sorted(woodland,key=lambda r:int(r['eventID'].rsplit('W',1)[1]))
    fig,ax=plt.subplots(figsize=(8,3.8))
    ax.bar([r['eventID'].rsplit('-',1)[1] for r in ordered], [r['recorded_quantity_exact'] for r in ordered],color='#467b61')
    ax.set_ylabel('Reported quantity per source event');ax.set_title('South woodland: ten recorded sampling events')
    fig.text(.5,.01,'15 September 2026. W6 is an explicit absent / zero record. Mixed taxonomic ranks.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.06,1,1]);svg(fig,'insect_south_woodland')

def moths(events, observations):
    """Separate trap-night description using the confirmed collection date.

    Keep the generic exact-date screen unchanged. Resolve only the documented
    South trap's date error in additional fields, never in source values.
    """
    basis = 'Methods v4 section 2.4: one trap per hill, 13 Sep evening to 14 Sep morning; https://drive.google.com/file/d/1epprRjT4FKt9xJfz9LseydFEWj5cMe-W/view'
    trap_events = [e for e in events if e['method'] == 'moth_trap']
    idx = {e['eventID']: e for e in trap_events}
    rows = []
    for r in observations:
        if r['eventID_analysis'] not in idx:
            continue
        event = idx[r['eventID_analysis']]
        confirmed_south = (event['eventID'] == 'SS-INS-MT-149'
                           and event['eventDate'] == '2026-09-14'
                           and r['event_join'] == 'exact' and not r['key_conflict'])
        resolved = not r['date_conflict'] or confirmed_south
        eligible = (resolved and r['event_join'] == 'exact' and not r['key_conflict']
                    and not r['duplicate_occurrenceID'] and r['status_analysis'] == 'present'
                    and r['quantity_numeric'] is not None and r['quantity_numeric'] >= 0)
        row = dict(r) | {
            'moth_collection_date': event['eventDate'] if resolved else '',
            'moth_date_resolution': 'confirmed_collection_date_from_event_and_protocol' if confirmed_south and r['date_conflict'] else 'source_matches_event' if resolved else 'unresolved',
            'moth_date_basis': basis if confirmed_south and r['date_conflict'] else 'Source occurrence date agrees with its exact event definition' if resolved else '',
            'eligible_moth_description': eligible,
            'quantity_for_moth_description': r['quantity_numeric'] if eligible else '',
        }
        if confirmed_south and r['date_conflict']:
            change('insect', event['eventID'], 'moth_collection_date', r['source_date'],
                   row['moth_collection_date'], basis, r['source_row'])
        rows.append(row)
    save('insect', 'moth_occurrences', rows)
    summary = []
    taxa = []
    for event in trap_events:
        rr = [r for r in rows if r['eventID_analysis'] == event['eventID']]
        eligible = [r for r in rr if r['eligible_moth_description']]
        summary.append({
            'eventID': event['eventID'], 'site': event['site'],
            'collection_date': event['eventDate'], 'source_rows': len(rr),
            'eligible_rows': len(eligible),
            'recorded_quantity': sum(r['quantity_numeric'] for r in eligible) if eligible else '',
            'source_date_conflict_rows': sum(r['date_conflict'] for r in rr),
            'resolved_date_rows': sum(r['moth_date_resolution'] == 'confirmed_collection_date_from_event_and_protocol' for r in rr),
            'source_rows_excel': ' | '.join(str(r['source_row']) for r in rr),
            'protocol_night_start': '2026-09-13', 'protocol_night_end': '2026-09-14',
            'nominal_hours_from_protocol': 12,
            'effective_trap_hours': '',
            'interpretation': 'One trap-night per hill; descriptive catch only, no hourly rate, population estimate or replicated slope comparison',
        })
        for label, rank in sorted({(r['taxon_label'], r['rank']) for r in eligible}):
            selected = [r for r in eligible if (r['taxon_label'], r['rank']) == (label, rank)]
            taxa.append({'eventID': event['eventID'], 'site': event['site'],
                         'taxon_label_source': label, 'taxon_rank_source': rank,
                         'recorded_quantity': sum(r['quantity_numeric'] for r in selected),
                         'source_rows_excel': ' | '.join(str(r['source_row']) for r in selected),
                         'interpretation': 'Reported label retained; not validated species richness'})
    save('insect', 'moth_event_summary', summary)
    save('insect', 'moth_reported_taxon_summary', taxa)
    CHECKS['moths'] = {'source_rows': len(rows), 'resolved_date_rows': sum(s['resolved_date_rows'] for s in summary),
                       'event_summary': summary, 'source_dates_retained': True,
                       'generic_exact_date_screen_unchanged': True}
    assert len(rows) == 38 and sum(s['resolved_date_rows'] for s in summary) == 11
    assert {s['site']: s['recorded_quantity'] for s in summary} == {'NS': 104, 'SS': 23}
    assert sum(r['recorded_quantity'] for r in taxa) == 127

def bog():
    w=book('bog');events=[]
    for r in sheet(w,'Sampling Events'):
        k=txt(r.get('eventID'))
        if not re.match(r'^[NS]S-(?:INV|BOG)-',k):continue
        corrected='SS-INV-KS-149-1' if k=='NS-INV-KS-149-1' else k
        if corrected!=k:change('bog',corrected,'eventID_analysis',k,corrected,'Hope confirmed South at equipment.synthetic.chill; 24 November',r['source_row'])
        method='pond_dip' if '-PD-' in k else 'kick_sample' if '-KS-' in k else 'phase1'
        events.append(dict(r)|{'eventID_source':k,'eventID_analysis':corrected,'site':corrected[:2],'method':method,
            'date_analysis':date(r.get('eventDate')),'latitude':coord(r.get('decimalLatitude')),'longitude':coord(r.get('decimalLongitude')),
            'nominal_dips_from_confirmed_protocol':120 if method=='pond_dip' else '',
            'effort_interpretation':'Protocol nominal effort only; effective execution not independently measured'})
    idx={r['eventID_analysis']:r for r in events};assert len(idx)==len(events)
    rr=list(w['Associated Occurrences'].values)
    cut=next(i for i,r in enumerate(rr) if i>0 and txt(r[0])=='eventID' and 'Habitat Code' in txt(r[5]))
    ah=[txt(x) or f'unnamed_{i}' for i,x in enumerate(rr[0])]
    aquatic=[]
    for i,row in enumerate(rr[1:cut],2):
        if not any(txt(x) for x in row):continue
        d=dict(zip(ah,row));source=txt(d.get('eventID'));k=source or re.sub(r'-\d+$','',txt(d.get('occurrenceID')))
        d.update({'source_row':i,'eventID_source':source,'eventID_analysis':k,'method':idx.get(k,{}).get('method','unmatched'),
            'taxon_label':txt(d.get('scientificName')),'status_analysis':status(d.get('occurrenceStatus')),
            'quantity_numeric':number(d.get('organismQuantity')),'event_match':k in idx})
        aquatic.append(d)
        if not source:change('bog',k,'eventID_analysis','',k,'Recover from occurrenceID suffix; exact event match',i)
    # The second table uses a different header in the same worksheet. Its second
    # column is an occurrence identifier despite a duplicated eventID header.
    vh=[txt(x) or f'unnamed_{i}' for i,x in enumerate(rr[cut])];vh[1]='occurrenceID'
    veg=[]
    for i,row in enumerate(rr[cut+1:],cut+2):
        if not any(txt(x) for x in row):continue
        d=dict(zip(vh,row));k=txt(d.get('eventID')) or re.sub(r'-\d+$','',txt(d.get('occurrenceID')))
        d.update({'source_row':i,'eventID_analysis':k,'event_match':k in idx,'phase1_code':txt(d.get('Phase 1 Habitat Code (JNCC)')),
            'taxon_label':txt(d.get('scientificName')),'dafor':txt(d.get('Abundance (DAFOR)'))})
        veg.append(d)
    save('bog','events',events);save('bog','aquatic_occurrences',aquatic);save('bog','phase1_vegetation_occurrences',veg)
    summaries=[]
    for e in events:
        if e['method']=='phase1':continue
        oo=[r for r in aquatic if r['eventID_analysis']==e['eventID_analysis']]
        positive=[r for r in oo if r['status_analysis']=='present' and r['taxon_label'].upper() not in NULL]
        explicit_zero=bool(oo) and all(r['status_analysis']=='recorded_zero' and r['quantity_numeric']==0 for r in oo)
        summaries.append({'eventID':e['eventID_analysis'],'site':e['site'],'method':e['method'],'source_occurrence_rows':len(oo),
            'reported_taxon_labels':len({r['taxon_label'] for r in positive}),'recorded_quantity':sum(r['quantity_numeric'] for r in positive if r['quantity_numeric'] is not None) if positive else 0 if explicit_zero else '',
            'observation_state':'positive_records' if positive else 'source_zero_marker_not_absence_proof' if explicit_zero else 'unknown'})
    save('bog','aquatic_event_summary',summaries)
    vsummary=[]
    for e in events:
        if e['method']!='phase1':continue
        oo=[r for r in veg if r['eventID_analysis']==e['eventID_analysis']]
        vsummary.append({'eventID':e['eventID_analysis'],'phase1_codes':' | '.join(sorted({r['phase1_code'] for r in oo})),
            'plant_label_rows':len(oo),'reported_plant_labels':len({r['taxon_label'] for r in oo}),
            'target_notes':' | '.join(sorted({txt(r.get('Target Notes')) for r in oo if txt(r.get('Target Notes'))}))})
    save('bog','phase1_site_summary',vsummary)
    fig,ax=plt.subplots(figsize=(10,4.2));vals=[r['recorded_quantity'] if r['recorded_quantity']!='' else 0 for r in summaries]
    ax.bar(range(len(vals)),vals,color=['#2a7896' if r['method']=='pond_dip' else '#976b40' for r in summaries]);ax.set_xticks(range(len(vals)),[r['eventID'].replace('SS-INV-','S-').replace('NS-INV-','N-') for r in summaries],rotation=55,ha='right');ax.set_ylabel('Recorded aquatic-invertebrate quantity');ax.set_title('Bog and stream survey records');fig.text(.5,.01,'Mixed taxonomic ranks; source zero marker retained. No habitat-wide absence inference.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.05,1,1]);svg(fig,'bog_aquatic_records')
    CHECKS['bog']={'event_definitions':len(events),'events_by_method':counts(events,'method'),'aquatic_rows':len(aquatic),'phase1_plant_rows':len(veg),
                   'phase1_sites_with_records':len(vsummary),'aquatic_unmatched_rows':sum(not r['event_match'] for r in aquatic),
                   'phase1_unmatched_rows':sum(not r['event_match'] for r in veg),'aquatic_recorded_quantity':sum(r['quantity_numeric'] or 0 for r in aquatic)}
    assert len(aquatic)==15 and len(veg)==38 and len(events)==18
    assert counts(events,'method')=={'pond_dip':9,'kick_sample':2,'phase1':7}
    assert not any(not r['event_match'] for r in aquatic+veg)
    assert next(e for e in events if e['eventID_source']=='NS-INV-KS-149-1')['site']=='SS'

def birds_bats():
    valid=lambda k:bool(re.match(r'^(?:BBS-PC-|[NS]S-BBS-AU)',k))
    events=[dict(r)|{'eventID':txt(r.get('eventID'))} for r in insect_table('Sampling Events','bird_bat') if valid(txt(r.get('eventID')))]
    occ=[dict(r)|{'eventID':txt(r.get('eventID'))} for r in insect_table('Associated Occurrences','bird_bat') if valid(txt(r.get('eventID')))]
    kind=lambda k:'point_count' if '-PC-' in k else 'audio_bird' if '-AUBI-' in k else 'audio_bat'
    idx={e['eventID']:e for e in events};assert len(idx)==len(events)
    pcmap={'BBS-PC-149-1':('NS','N1','morning'),'BBS-PC-149-2':('NS','N2','morning'),
        'BBS-PC-159-1':('SS','S1','morning'),'BBS-PC-159-2':('SS','S2','morning'),'BBS-PC-159-3':('SS','S3','morning'),
        'BBS-PC-159-4':('NS','N3','morning'),'BBS-PC-159-5':('NS','N1','afternoon'),'BBS-PC-159-6':('NS','N2','afternoon'),
        'BBS-PC-159-7':('NS','N3','afternoon'),'BBS-PC-159-8':('SS','S1','afternoon'),'BBS-PC-159-9':('SS','S2','afternoon'),'BBS-PC-159-10':('SS','S3','afternoon')}
    cells=collections.defaultdict(list)
    for r in occ:
        r.update({'method':kind(r['eventID']),'taxon_label':txt(r.get('scientificName')),'status_analysis':status(r.get('occurrenceStatus')),
                  'event_match':r['eventID'] in idx,'quantity_numeric':number(r.get('organismQuantity'))})
        r['zero_status_positive_quantity']=r['status_analysis']=='recorded_zero' and r['quantity_numeric'] is not None and r['quantity_numeric']>0
        if r['taxon_label'].upper() not in NULL:cells[(r['eventID'],r['taxon_label'],txt(r.get('class')))].append(r)
        if not r['event_match']:issue('birds_bats',r['eventID'],'occurrence_without_event','Source occurrence retained separately; no effort or placement inferred.',r['source_row'])
    cellrows=[]
    for (k,name,cls),rs in sorted(cells.items()):
        states={r['status_analysis'] for r in rs};state='conflicting_flags' if {'present','recorded_zero'}<=states else 'present' if 'present' in states else 'recorded_zero' if 'recorded_zero' in states else 'unknown'
        cellrows.append({'eventID':k,'method':kind(k),'taxon_label':name,'class':cls,'state':state,'source_rows':' | '.join(str(r['source_row']) for r in rs),
            'source_row_count':len(rs),'repeated_label_cell':len(rs)>1,'event_match':k in idx})
    inventory=[]
    for e in events:
        key=e['eventID'];oo=[r for r in occ if r['eventID']==key];cc=[r for r in cellrows if r['eventID']==key]
        valid_rows=[r for r in oo if r['taxon_label'].upper() not in NULL]
        d={'eventID':key,'method':kind(key),'event_date':date(e.get('eventDate')),'source_occurrence_rows':len(oo),
            'positive_taxon_label_cells':sum(r['state']=='present' for r in cc),'zero_taxon_label_cells':sum(r['state']=='recorded_zero' for r in cc),
            'unknown_taxon_rows':sum(r['taxon_label'].upper() in NULL for r in oo),
            'coverage':'taxon_rows_present' if valid_rows else 'NA_or_blank_only','source_event_row':e['source_row']}
        if key in pcmap:d.update(dict(zip(['site','station','period'],pcmap[key])))
        else:d.update({'site':key[:2],'station':'','period':'','site_basis':'Source prefix only; acoustic placements not independently reconciled'})
        if key in {'SS-BBS-AUBI-E159-2','SS-BBS-AUBI-M169-1'} and d['coverage']=='NA_or_blank_only':
            issue('birds_bats',key,'confirmed_entry_omission_still_NA','Group confirmed omission; latest downloaded table still NA. Do not infer non-detection.',e['source_row'])
        inventory.append(d)
    save('birds_bats','occurrences',occ);save('birds_bats','event_inventory',inventory);save('birds_bats','event_taxon_detection_cells',cellrows)
    save('birds_bats','repeated_label_cells',[r for r in cellrows if r['repeated_label_cell']]);save('birds_bats','zero_status_positive_quantities',[r for r in occ if r['zero_status_positive_quantity']])
    summary=[]
    for method in ['point_count','audio_bird','audio_bat']:
        ee=[r for r in inventory if r['method']==method];cc=[r for r in cellrows if r['method']==method]
        summary.append({'method':method,'defined_events':len(ee),'events_with_taxon_rows':sum(r['coverage']=='taxon_rows_present' for r in ee),
            'NA_or_blank_only_events':sum(r['coverage']=='NA_or_blank_only' for r in ee),'source_occurrence_rows':sum(r['method']==method for r in occ),
            'positive_event_label_cells':sum(r['state']=='present' for r in cc),'positive_cells_with_event_definition':sum(r['state']=='present' and r['event_match'] for r in cc)})
    save('birds_bats','method_summary',summary)
    pc=sorted([r for r in inventory if r['method']=='point_count'],key=lambda r:(r['station'],r['period']=='afternoon'))
    save('birds_bats','point_count_visits',pc)
    fig,ax=plt.subplots(figsize=(10,4.5));ax.bar(range(len(pc)),[r['positive_taxon_label_cells'] for r in pc],color=['#286786' if r['site']=='NS' else '#a75937' for r in pc]);ax.set_xticks(range(len(pc)),[r['station']+'\n'+('AM' if r['period']=='morning' else 'PM') for r in pc]);ax.set_ylabel('Reported positive taxon-label cells');ax.set_title('Bird point counts: 12 visits at 6 stations');fig.text(.5,.01,'Exact reported labels; repeated rows collapsed for detection only. Not validated species richness.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.05,1,1]);svg(fig,'bird_point_count_records')
    CHECKS['birds_bats']={'defined_events':len(events),'occurrence_rows':len(occ),'method_summary':summary,
        'orphan_occurrence_rows':sum(not r['event_match'] for r in occ),'repeated_event_label_cells':sum(r['repeated_label_cell'] for r in cellrows),
        'zero_status_positive_quantity_rows':sum(r['zero_status_positive_quantity'] for r in occ),
        'point_count_stations':len({r['station'] for r in pc})}
    assert len(events)==65 and len(occ)==522 and len(pc)==12
    assert len({r['source_row'] for r in occ})==len(occ)
    assert len(pcmap)==12 and all(k in idx for k in pcmap)

def mammals():
    w=book('mammals');events=sheet(w,'Sampling Events');occ=sheet(w,'Associated Occurences')
    events=[r for r in events if txt(r.get('eventID'))];idx={r['eventID']:r for r in events}
    for e in events:
        e.update({'eventID_source':e['eventID'],'date_analysis':date(e.get('eventDate')),'site':txt(e.get('locationID (which hill)')),
            'latitude_analysis':coord(e.get('decimalLongitude')),'longitude_analysis':coord(e.get('decimalLatitude')),
            'nominal_camera_days':float(Fraction(txt(e.get('Sampling Effort')).split()[0]))})
        e['coordinate_status']='column_order_repaired_in_study_region' if in_region(e['latitude_analysis'],e['longitude_analysis']) else 'column_order_repaired_location_still_unresolved'
        change('mammal',e['eventID'],'coordinate_column_order',f"{e.get('decimalLatitude')}, {e.get('decimalLongitude')}",f"{e['latitude_analysis']}, {e['longitude_analysis']}",'Event columns reversed; corroborated by occurrence coordinate columns. No longitude-sign correction.',e['source_row'])
    keys=[]
    for r in occ:
        e=idx.get(r['eventID']);assert e is not None
        r.update({'taxon_label':txt(r.get('ScientificName')),'quantity_numeric':number(r.get('QuantityIndividuals')),
            'camera_id':e['CameraID'],'photo_key':e['CameraID']+'/'+txt(r.get('ImageID')),'event_match':True})
        keys.append(r['photo_key'])
    assert len(set(keys))==len(keys),'Repeated camera + image key requires review'
    cells=[]
    for k,name in sorted({(r['eventID'],r['taxon_label']) for r in occ}):
        oo=[r for r in occ if r['eventID']==k and r['taxon_label']==name]
        cells.append({'eventID':k,'camera_id':idx[k]['CameraID'],'taxon_label':name,'table_referenced_photos':len(oo),
            'maximum_reported_animals_in_one_photo':max(r['quantity_numeric'] for r in oo if r['quantity_numeric'] is not None),
            'interpretation':'Photograph records; not independent animals or a capture-rate estimate'})
    for e in events:
        e['referenced_photo_rows']=sum(r['eventID']==e['eventID'] for r in occ)
        e['observation_state']='table_has_records' if e['referenced_photo_rows'] else 'no_table_records_not_verified_absence'
    save('mammal','events',events);save('mammal','photo_occurrence_records',occ);save('mammal','event_taxon_photo_summary',cells)
    ct=collections.Counter(r['taxon_label'] for r in occ)
    fig,ax=plt.subplots(figsize=(8,4.2));ax.barh(list(ct),list(ct.values()),color='#467b61');ax.set_xlabel('Table-referenced photographs');ax.set_title('Camera-table records by reported taxon');fig.text(.5,.01,'Photograph counts are not counts of independent animals.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.05,1,1]);svg(fig,'mammal_photo_records')
    CHECKS['mammal']={'camera_date_events':len(events),'camera_ids':len({r['CameraID'] for r in events}),'photo_rows':len(occ),'unique_camera_image_keys':len(set(keys)),
        'reported_taxon_photo_rows':dict(ct),'nominal_camera_days_only':sum(e['nominal_camera_days'] for e in events),
        'events_without_table_records':sum(e['referenced_photo_rows']==0 for e in events),'original_photos_read':False}
    assert len(events)==9 and len(occ)==19 and len(cells)==9

before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(RAW.glob('*.xlsx'))}
insects();bog();birds_bats();mammals()
from current_vegetation import analyse as analyse_vegetation
CHECKS['vegetation'] = analyse_vegetation(OUT, issue, change)
save('audit','issues',ISSUES);save('audit','derived_changes',CHANGES)
after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(RAW.glob('*.xlsx'))}
assert before==after,'Raw source workbook bytes changed'
CHECKS['source_workbooks_unchanged']=True;CHECKS['input_sha256']=before
CHECKS['online_insect_table_sha256']=insect_input_hashes()
CHECKS['online_bird_bat_table_sha256']=insect_input_hashes('bird_bat')
CHECKS['source_snapshot']='Preserved 24-Nov XLSX snapshots. Insect and bird/bat analyses use online value tables read 26-Nov; workbooks listed modified 25-Nov 15:23 and 20:04 respectively. No complete replacement XLSX downloaded.'
(OUT/'validation.json').write_text(json.dumps(CHECKS,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(CHECKS,ensure_ascii=False,indent=2))
