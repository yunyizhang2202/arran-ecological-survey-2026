"""Rebuild a method-specific inventory and desk-study context map.
Inputs are validated outputs of the four first-round analyses. No pooled diversity score.
"""
from pathlib import Path
import argparse,csv,json,collections,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch,Patch
from matplotlib.lines import Line2D
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--input-dir',type=Path,default=ROOT/'input');ap.add_argument('--output-dir',type=Path,default=ROOT/'results');args=ap.parse_args();IN=args.input_dir;OUT=args.output_dir;OUT.mkdir(exist_ok=True,parents=True)
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
data=[]
def item(group,method,stratum,north,south,unresolved,obs,unit,effort,result,limit,source):
    data.append(dict(group=group,method=method,stratum=stratum,north_event_keys=north,south_event_keys=south,unresolved_event_keys=unresolved,source_observation_rows=obs,record_unit=unit,reported_effort=effort,available_result=result,main_comparison_limit=limit,source_file=source))
insects=read(IN/'survey/insect/insect_sampling_inventory.csv')
for method,stratum in sorted({(r['samplingProtocol'],r['stratum_code']) for r in insects}):
    rr=[r for r in insects if r['samplingProtocol']==method and r['stratum_code']==stratum]
    get=lambda s:next((r for r in rr if r['site_code']==s),None)
    nn=get('NS');ss=get('SS')
    effort='; '.join(r['site_code']+': '+r['declared_size_sum']+' '+r['size_unit'] for r in rr)
    result='Event inventory and descriptive candidates available'
    if stratum=='B':result='Bracken count N/S 145/85; excluding ticks 40/20'
    item('terrestrial_invertebrates',method,stratum,int(nn['event_rows']) if nn else 0,int(ss['event_rows']) if ss else 0,0,sum(int(r['source_observation_rows']) for r in rr),'source observation row',effort,result,'N/S dates differ; moths separate; remaining H/W/bog event definitions outside this inventory',f'survey/insect/insect_sampling_inventory.csv [{stratum}]')
unassigned=[r for r in read(IN/'survey/insect/insect_occurrences_reviewed.csv') if r['nonspatial_status']=='event_link_review']
assert len(unassigned)==44
item('terrestrial_invertebrates','event_link_pending','H/W/bog and one conflicting key',None,None,None,len(unassigned),'source observation row','','44 retained rows awaiting event definition/key resolution','Do not interpret unknown event definitions as zero effort','survey/insect/insect_occurrences_reviewed.csv [event_link_review]')
birds=read(IN/'survey/bird/event_detection_inventory.csv')
bird_summary=read(IN/'survey/bird/method_detection_summary.csv')
for method in ['point_count','audio_bird','audio_bat']:
    rr=[r for r in birds if r['method']==method];counts=collections.Counter(r['declared_site_code'] for r in rr);s=next(r for r in bird_summary if r['method']==method)
    item('birds_bats',method,'all',counts.get('NS',0),counts.get('SS',0),sum(v for k,v in counts.items() if k not in ['NS','SS']),int(s['source_observation_rows']),'event x reported-name detection cell','12 visits x 10 min = 120 documented minutes' if method=='point_count' else 'Effective recorded duration not available',s['positive_label_cells']+' positive cells; '+s['zero_label_cells']+' reported zero cells','Point-count visits differ in date/time' if method=='point_count' else 'Undefined/flagged keys and effective effort prevent a standardised slope comparison',f'survey/bird/method_detection_summary.csv [{method}]')
bog=read(IN/'survey/bog/event_inventory.csv')
for method in ['pond_dipping','kick_sampling','phase1_placeholder']:
    rr=[r for r in bog if r['method']==method];counts=collections.Counter(r['site_for_comparison'] for r in rr)
    item('bog_freshwater',method,'all',counts.get('NS',0),counts.get('SS',0),sum(v for k,v in counts.items() if k not in ['NS','SS']),sum(int(r['linked_observation_rows']) for r in rr)+(1 if method=='kick_sampling' else 0),'named record / unnamed marker separately','120 pond dips/site: two samplers x10 x6, methods v2/user confirmed; effective effort unverified' if method=='pond_dipping' else '60 kick actions/site reported' if method=='kick_sampling' else '', 'Pond recorded count 26 across 9 SS-coded sites' if method=='pond_dipping' else 'One named positive count 4; one separate unnamed zero marker' if method=='kick_sampling' else 'No plant observations supplied','No North pond counterpart' if method=='pond_dipping' else 'NS/SS conflict for one stream key' if method=='kick_sampling' else 'Placeholder is not a completed habitat survey',f'survey/bog/event_inventory.csv [{method}]')
mam=read(IN/'survey/mammal/events_reviewed.csv');mc=collections.Counter('NS' if r['site_reported']=='North Hill' else 'SS' for r in mam)
item('mammals','camera_trap','all',mc['NS'],mc['SS'],0,sum(int(r['referenced_image_rows']) for r in mam),'table-referenced photo / camera-date detection','6.5 declared camera-days; active duration unverified','19 referenced photos: deer 15, red squirrel 3, domestic cat 1; archive 185 JPGs','Unequal camera coverage; Camera3 position/view changes', 'survey/mammal/camera_summary.csv')
item('vegetation','phase1_habitat','pending',None,None,None,None,'habitat polygon / DAFOR / target note','','Awaiting actual vegetation and habitat data','Only an external link is present in the synced vegetation folder','Arran project source inventory, checked 2026-11-15')
for row in data:
    if row['group']=='birds_bats':
        row['defined_source_event_keys']=int(next(r for r in bird_summary if r['method']==row['method'])['defined_event_keys'])
        row['event_key_meaning']='observation event keys, including undefined/flagged keys'
    elif row['method'] in ['event_link_pending','phase1_habitat']:
        row['defined_source_event_keys']=None;row['event_key_meaning']='no usable denominator supplied'
    else:
        row['defined_source_event_keys']=sum(row[k] for k in ['north_event_keys','south_event_keys','unresolved_event_keys'])
        row['event_key_meaning']='camera-date definition' if row['method']=='camera_trap' else 'source event definition'
assert sum(r['defined_source_event_keys'] or 0 for r in data)==135
write('cross_method_inventory.csv',data)
notes=json.loads((IN/'research_notes.json').read_text())
for key,name in [('sources','source_registry.csv'),('regional_records','regional_evidence_notes.csv'),('report_sections','report_evidence_index.csv'),('strategy_questions','restoration_questions.csv'),('priority_actions','priority_actions.csv')]:write(name,notes[key])
flagged={
    'Barbastella barbastellus':('JNCC_BARB','Known distribution excludes Scotland in JNCC account'),
    'Myotis bechsteinii':('JNCC_BECH','JNCC describes UK records in southern England and Wales'),
    'Eptesicus serotinus':('BCT_NBMP2024','BCT monitoring report states absent from Scotland'),
    'Plecotus austriacus':('BCT_GREY','Known UK distribution restricted to southern England'),
    'Plectous austriacus':('BCT_GREY','Source spelling also needs checking; apparent grey-long-eared label')}
bat_review=[]
for c in read(IN/'survey/bird/event_taxon_detection_cells.csv'):
    name=c['scientificName_analysis']
    if c['method']=='audio_bat' and c['reported_positive']=='True' and name in flagged:
        source_id,reason=flagged[name]
        bat_review.append(dict(event_key=c['event_key'],source_name=name,source_rows=c['source_rows'],reason=reason,reference_id=source_id,priority='high',required_action='Confirm existing manual review and authoritative 0/1 field with Zoe first; request specific audio only if still needed; source record retained',decision='not_confirmed_for_important_species_list_pending_review'))
assert len(bat_review)==16
write('bat_geography_review.csv',bat_review)
totals={g:json.loads((IN/'survey'/g/'validation.json').read_text()) for g in ['insect','bird','bog','mammal']}
assert sum([totals['insect']['insect_rows_retained'],totals['bird']['observation_rows'],totals['bog']['occurrence_rows'],totals['mammal']['occurrence_rows']])==893
assert sum(int(r['source_observation_rows']) for r in data if r['source_observation_rows'] is not None)==893
# The 44 event-link rows stay visible, without invented event denominators.
assert sum(int(r['event_rows']) for r in insects)==56
assert sum(int(r['source_observation_rows']) for r in bird_summary)==620
assert sum(r['north_event_keys']+r['south_event_keys']+r['unresolved_event_keys'] for r in data if r['group']=='birds_bats')==65
checks={'source_rows_control_total_only':893,'rows_assigned_to_inventory_methods':849,'event_link_pending_insect_rows_shown_separately':44,'inventory_row_totals_reconcile':True,'source_event_rows_control_total_only':135,'event_or_record_counts_not_pooled_as_biological_sample_size':True,'source_group_validations_loaded':4,'high_priority_bat_event_label_cells':16,'bat_flag_is_review_not_automatic_rejection':True,'vegetation_pending':True}
(OUT/'integration_validation.json').write_text(json.dumps(checks,indent=2)+'\n')
hashes={str(p.relative_to(IN)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(IN.rglob('*')) if p.is_file() and 'national_layers' not in p.parts}
(OUT/'integration_input_sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
geoms=json.loads((OUT/'map_geometries_27700.geojson').read_text())['features'];coast=json.loads((OUT/'coastline_context_27700.geojson').read_text())['features']
plots=[f for f in geoms if f['properties']['category']=='proposed_plot'];buf=next(f for f in geoms if f['properties']['category']=='screening_buffer')
def polygons(g):
    if g['type']=='Polygon':return [g['coordinates']]
    if g['type']=='MultiPolygon':return g['coordinates']
    if g['type']=='GeometryCollection':return [p for gg in g['geometries'] for p in polygons(gg)]
    return []
def patch(ax,g,face,edge,lw=1,alpha=1,ls='solid',z=1):
    for poly in polygons(g):
        vertices=[];codes=[]
        for ring in poly:
            vertices.extend(ring);codes.extend([MplPath.MOVETO]+[MplPath.LINETO]*(len(ring)-2)+[MplPath.CLOSEPOLY])
        ax.add_patch(PathPatch(MplPath(np.asarray(vertices),codes),facecolor=face,edgecolor=edge,lw=lw,alpha=alpha,linestyle=ls,zorder=z))
points=np.asarray([p for f in plots for poly in polygons(f['geometry']) for p in poly[0]])
centres={f['properties']['name']:np.asarray(polygons(f['geometry'])[0][0]).mean(axis=0) for f in plots}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(13,7.5));fig.subplots_adjust(left=.055,right=.98,bottom=.22,top=.82,wspace=.13)
colors={'North':'#1463b4','South':'#c74335'}
for ax,margin,title,scale in zip(axes,[700,5200],['Local plot boundaries','5 km designation screening'],[500,2000]):
    ax.set_facecolor('#edf4f8')
    for f in coast:patch(ax,f['geometry'],'#f4f2e9','#9aa6a5',.5)
    for f in geoms:
        c=f['properties']['category']
        if c=='SSSI':patch(ax,f['geometry'],'#ead28d','#b18a36',.65,.68,z=2)
        elif c=='SPA':patch(ax,f['geometry'],'#a6d6b6','#318251',.7,.55,z=3)
    if margin>1000:patch(ax,buf['geometry'],'none','#6a6d73',1,1,'dashed',4)
    for f in plots:
        name=f['properties']['name'];patch(ax,f['geometry'],'none',colors[name],2,1,z=5)
        if margin<1000:ax.text(*centres[name],name,color=colors[name],ha='center',va='center',fontweight='bold',zorder=6,bbox={'facecolor':'white','alpha':.9,'edgecolor':'none','pad':2})
    ax.set_xlim(points[:,0].min()-margin,points[:,0].max()+margin);ax.set_ylim(points[:,1].min()-margin,points[:,1].max()+margin);ax.set_aspect('equal')
    ax.set_title(title,loc='left',fontsize=12,pad=10);ax.tick_params(labelsize=8);ax.ticklabel_format(style='plain',useOffset=False)
    ax.set_xlabel('Easting (m)');ax.set_ylabel('Northing (m)')
    x0,x1=ax.get_xlim();y0,y1=ax.get_ylim();sx=x0+.07*(x1-x0);sy=y0+.08*(y1-y0)
    ax.plot([sx,sx+scale],[sy,sy],color='#263b46',lw=3,zorder=10);ax.text(sx+scale/2,sy+.025*(y1-y0),f'{scale} m' if scale<1000 else f'{scale//1000} km',ha='center',fontsize=9,zorder=10)
    ax.annotate('N',xy=(.94,.92),xytext=(.94,.80),xycoords='axes fraction',ha='center',arrowprops={'arrowstyle':'-|>','color':'#263b46'},color='#263b46',fontsize=11)
fig.suptitle('Protected-area context for the proposed Arran plots',x=.055,y=.965,ha='left',fontsize=16,fontweight='bold')
fig.text(.055,.905,'South: about 92% within Arran Northern Mountains SSSI. North: about 210 m from its boundary.',fontsize=11)
fig.legend(handles=[Line2D([0],[0],color=colors['North'],lw=2,label='North plot'),Line2D([0],[0],color=colors['South'],lw=2,label='South plot'),Patch(facecolor='#ead28d',edgecolor='#b18a36',label='SSSI'),Patch(facecolor='#a6d6b6',edgecolor='#318251',label='SPA'),Line2D([0],[0],color='#6a6d73',ls='dashed',label='5 km screening')],loc='lower left',bbox_to_anchor=(.05,.115),ncol=5,frameon=False)
fig.text(.055,.095,'Both plots fall within North Arran National Scenic Area. No SAC polygon was found within the 5 km search.',fontsize=9)
fig.text(.055,.065,'Screening distance is a search extent, not an ecological effect boundary. Designations do not map the surveyed habitats.',fontsize=9)
fig.text(.055,.035,'Sources: course KML; NatureScot SSSI/SAC/SPA; Scottish Government NSA. Downloaded 15 Nov 2026. CRS: British National Grid.',fontsize=8)
fig.text(.055,.012,'NatureScot/SNH: contains OS data, Crown copyright and database right (2022/2023). NSA: Scottish Government, OS Crown copyright/database right (2026).',fontsize=7)
fig.savefig(OUT/'Arran_Protected_Area_Context.png',dpi=180);fig.savefig(OUT/'Arran_Protected_Area_Context.pdf',metadata={'CreationDate':None});plt.close(fig)
print(json.dumps(checks))
