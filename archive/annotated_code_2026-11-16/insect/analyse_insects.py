"""Read-only source workbook analysis. Run python analyse_insects.py.
Dependencies: openpyxl, pandas, matplotlib. Outputs are descriptive, not slope tests.
"""
from pathlib import Path
import json, re, hashlib, datetime, warnings
import pandas as pd
import openpyxl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
def read(sheet):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        w=openpyxl.load_workbook(ROOT/'input/insect.xlsx',data_only=True)
    rows=list(w[sheet].values)
    headers=[str(x).strip() if x is not None else f'unnamed_{i}' for i,x in enumerate(rows[0])]
    records=[]
    for i,row in enumerate(rows[1:],2):
        if not any(v is not None and str(v).strip() for v in row):continue
        records.append(dict(zip(headers,row))|{'source_row':i,'source_sheet':sheet})
    return pd.DataFrame(records).fillna('')
def save(name,df):df.to_csv(OUT/(name+'.csv'),index=False,encoding='utf-8-sig')
e=read('Sampling Events');e=e[e.eventID.ne('')].copy()
o=read('Associated Occurrences')
changes=[]
for df in [e,o]:
    for col in df.columns:
        if col in ['source_row','source_sheet']:continue
        original=df[col].copy()
        df[col]=df[col].map(lambda x:x.strip() if isinstance(x,str) else x)
        for ix in df.index[original.ne(df[col])]:
            changes.append(dict(source_sheet=df.at[ix,'source_sheet'],source_row=int(df.at[ix,'source_row']),field=col,original=original[ix],derived=df.at[ix,col],basis='strip outer whitespace; original retained in input workbook'))
assert not e.eventID.duplicated().any()
idx=e.set_index('eventID')
o['row_key']=o.source_row.map(lambda n:f'insect-occurrence-row-{n}')
o['eventID_original']=o.eventID
o['eventID_from_occurrenceID']=o.occurrenceID.str.replace(r'-\d+$','',regex=True)
o['eventID_analysis']=o.eventID.where(o.eventID.ne(''),o.eventID_from_occurrenceID)
o['key_conflict']=o.eventID.ne('') & o.eventID.ne(o.eventID_from_occurrenceID)
o['event_link_status']=o.eventID_analysis.isin(idx.index).map({True:'unique_event_match',False:'missing_event_definition'})
o.loc[o.key_conflict,'event_link_status']='conflicting_keys'
for _,r in o[o.eventID_original.eq('')].iterrows():
    changes.append(dict(source_sheet=r.source_sheet,source_row=r.source_row,field='eventID_analysis',original='',derived=r.eventID_analysis,basis='remove final numeric occurrence suffix; analysis eligible only if unique event match'))
o['duplicate_occurrenceID']=o.occurrenceID.duplicated(keep=False)
o['scientificName_analysis']=o.scientificName.map(lambda x:re.sub(r'\s+',' ',str(x)).strip())
o['taxonRank_analysis']=o.taxonRank.str.lower().str.strip()
for source,derived in [('scientificName','scientificName_analysis'),('taxonRank','taxonRank_analysis')]:
    for _,r in o[o[source].ne(o[derived])].iterrows():
        changes.append(dict(source_sheet=r.source_sheet,source_row=r.source_row,field=derived,original=r[source],derived=r[derived],basis='format normalization only; no taxonomic synonym or identification correction'))
o['quantity_analysis']=pd.to_numeric(o.organismQuantity,errors='coerce')
o['site_code']=o.eventID_analysis.str.extract(r'^(NS|SS)-',expand=False)
o['method_code']=o.eventID_analysis.str.extract(r'-INS-(SN|MT)-',expand=False)
o['event_date_analysis']=o.eventID_analysis.map(idx.eventDate)
o['date_conflict']=pd.to_datetime(o.eventDate,errors='coerce').dt.date.ne(pd.to_datetime(o.event_date_analysis,errors='coerce').dt.date) & o.event_date_analysis.notna()
o['nonspatial_status']='eligible_descriptive'
for mask,reason in [(o.quantity_analysis.isna()|o.quantity_analysis.lt(0),'invalid_quantity'),(o.event_link_status.ne('unique_event_match'),'event_link_review'),(o.duplicate_occurrenceID,'duplicate_id_review'),(o.date_conflict,'date_review')]:
    o.loc[mask,'nonspatial_status']=reason
# Separate reasons preserve overlapping faults.
o['issue_codes']=o.apply(lambda r:';'.join(k for k,v in {'key_conflict':r.key_conflict,'unmatched_event':r.event_link_status=='missing_event_definition','duplicate_id':r.duplicate_occurrenceID,'date_conflict':r.date_conflict}.items() if v),axis=1)
o['coordinate_rule']='coordinates not used as a nonspatial exclusion'
save('insect_occurrences_reviewed',o)
save('changes',pd.DataFrame(changes))
save('insect_review_queue',o[o.nonspatial_status.ne('eligible_descriptive')])
e['site_code']=e.eventID.str.extract(r'^(NS|SS)-',expand=False)
e['stratum_code']=e.eventID.str.extract(r'-SN-\d+-([A-Za-z]+)\d+$',expand=False).fillna('MT')
e['source_observation_rows']=e.eventID.map(o.groupby('eventID_analysis').size()).fillna(0).astype(int)
e['eligible_observation_rows']=e.eventID.map(o[o.nonspatial_status.eq('eligible_descriptive')].groupby('eventID_analysis').size()).fillna(0).astype(int)
save('insect_event_inventory',e)
strata=e.groupby(['site_code','samplingProtocol','stratum_code'],dropna=False).agg(event_rows=('eventID','size'),declared_size_sum=('sampleSizeValue','sum'),size_unit=('sampleSizeUnit','first'),source_observation_rows=('source_observation_rows','sum'),eligible_observation_rows=('eligible_observation_rows','sum')).reset_index()
strata['effort_interpretation']='declared workbook effort; not independently verified effective effort'
save('insect_sampling_inventory',strata)
b=o[o.eventID_analysis.str.match(r'^(NS-INS-SN-149|SS-INS-SN-159)-B\d+$')].copy()
assert b.nonspatial_status.eq('eligible_descriptive').all()
assert len(b)==79
be=e[e.eventID.str.match(r'^(NS-INS-SN-149|SS-INS-SN-159)-B\d+$')].copy()
be['total_count']=be.eventID.map(b.groupby('eventID_analysis').quantity_analysis.sum()).fillna(0)
be['tick_count']=be.eventID.map(b[b.scientificName_analysis.eq('Ixodida')].groupby('eventID_analysis').quantity_analysis.sum()).fillna(0)
be['other_count']=be.total_count-be.tick_count
be['count_per_declared_sweep']=be.total_count/pd.to_numeric(be.sampleSizeValue)
be['other_per_declared_sweep']=be.other_count/pd.to_numeric(be.sampleSizeValue)
save('bracken_events',be)
summary=be.groupby('site_code').agg(events=('eventID','size'),declared_sweeps=('sampleSizeValue','sum'),total_count=('total_count','sum'),tick_count=('tick_count','sum'),other_count=('other_count','sum'),mean_per_event=('total_count','mean'),median_per_event=('total_count','median'),mean_other_per_event=('other_count','mean')).reset_index()
summary['count_per_declared_sweep']=summary.total_count/summary.declared_sweeps
summary['other_per_declared_sweep']=summary.other_count/summary.declared_sweeps
summary['tick_fraction']=summary.tick_count/summary.total_count
save('bracken_summary',summary)
names=b.groupby(['site_code','scientificName_analysis','taxonRank_analysis']).agg(recorded_count=('quantity_analysis','sum'),events_with_record=('eventID_analysis','nunique'),source_rows=('source_row',lambda x:';'.join(str(v) for v in x))).reset_index()
names['interpretation']='recorded taxon label at source rank; not species richness or validated identification'
save('bracken_recorded_taxa',names)
assert summary.set_index('site_code').total_count.to_dict()=={'NS':145,'SS':85}
assert summary.set_index('site_code').events.to_dict()=={'NS':15,'SS':14}
fig,axs=plt.subplots(1,2,figsize=(9,4.5))
colors={'NS':'#286786','SS':'#a75937'}
for ax,col,title in zip(axs,['total_count','other_count'],['All recorded invertebrates','Excluding Ixodida (ticks)']):
    vals=[be.loc[be.site_code.eq(s),col].to_numpy() for s in ['NS','SS']]
    ax.boxplot(vals,positions=[0,1],widths=.4,showfliers=False,medianprops={'color':'black'})
    for j,(s,v) in enumerate(zip(['NS','SS'],vals)):
        # Fixed deterministic offsets: no simulated or inferred observations.
        offsets=[((i%5)-2)*.035 for i in range(len(v))]
        ax.scatter([j+x for x in offsets],v,s=27,c=colors[s],alpha=.8)
    ax.set_xticks([0,1],['North (n=15)\n14 Sep 2026','South (n=14)\n15 Sep 2026'])
    ax.set_title(title,fontsize=11);ax.set_ylabel('Recorded count per event (4 declared sweeps)')
    ax.spines[['top','right']].set_visible(False)
fig.suptitle('Bracken sweep-net samples',fontsize=14)
fig.text(.5,.015,'Descriptive comparison. Site and sampling date are confounded; effective effort remains unverified.',ha='center',fontsize=9)
fig.tight_layout(rect=[0,.07,1,.94])
fig.savefig(OUT/'bracken_counts.png',dpi=220);fig.savefig(OUT/'bracken_counts.pdf');plt.close(fig)
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'input').glob('*.xlsx'))}
(OUT/'input_sha256.json').write_text(json.dumps(manifest,indent=2))
validation={'insect_rows_retained':len(o),'unique_row_keys':o.row_key.nunique(),'event_rows':len(e),'blank_eventIDs_recovered':int(o.eventID_original.eq('').sum()),'event_link_counts':o.event_link_status.value_counts().to_dict(),'nonspatial_status_counts':o.nonspatial_status.value_counts().to_dict(),'bracken_source_rows':len(b),'bracken_events':len(be),'raw_workbooks_unchanged':True}
(OUT/'validation.json').write_text(json.dumps(validation,indent=2))
print(json.dumps(validation,indent=2));print(summary.to_string(index=False))
