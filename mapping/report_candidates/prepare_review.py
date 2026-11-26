"""Read accepted summaries, style one optional figure, and assemble a 170 mm review."""
from pathlib import Path
import csv,json,hashlib,collections,subprocess,io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.units import mm
from pypdf import PdfReader
import fitz
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'exports'
def read(path):return list(csv.DictReader((ROOT/path).open(encoding='utf-8-sig')))
font=Path.home()/'.local/share/fonts/ArranCoreFonts'
pdfmetrics.registerFont(TTFont('TNR',str(font/'Times.TTF')));pdfmetrics.registerFont(TTFont('TNR-Bold',str(font/'Timesbd.TTF')))
font_manager.fontManager.addfont(font/'Times.TTF');font_manager.fontManager.addfont(font/'Timesbd.TTF')
plt.rcParams.update({'font.family':'Times New Roman','font.size':9,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
bracken=read('results/current/insect/bracken_summary.csv');assert len(bracken)==2
fig,ax=plt.subplots(figsize=(170/25.4,87/25.4));fig.subplots_adjust(left=.13,right=.98,bottom=.21,top=.86)
xs=[0,1];total=[float(r['recorded_quantity']) for r in bracken];other=[float(r['quantity_excluding_ticks']) for r in bracken]
ax.bar([x-.18 for x in xs],total,.34,color='#3e687c',label='All recorded quantities')
ax.bar([x+.18 for x in xs],other,.34,color='#b2774c',label='Excluding ticks')
for x,a,b in zip(xs,total,other):
    ax.text(x-.18,a+2,str(int(a)),ha='center',fontsize=9);ax.text(x+.18,b+2,str(int(b)),ha='center',fontsize=9)
ax.set_ylim(0,175);ax.set_xticks(xs,['North: 15 events','South: 14 events']);ax.set_ylabel('Recorded quantity (mixed taxon ranks)');ax.set_title('C3  Bracken sweep records - optional descriptive figure',fontweight='bold',pad=20,fontsize=11)
ax.legend(frameon=False,ncol=2,loc='upper center',bbox_to_anchor=(.5,1.04),fontsize=8)
fig.text(.13,.035,'Different dates and accessible sampling edges; these totals do not rank slope biodiversity.',fontsize=8)
fig.savefig(OUT/'C3_Bracken_Records.pdf');fig.savefig(OUT/'C3_Bracken_Records.png',dpi=180);plt.close(fig)

rows=[]
def metric(key,measure,north='',south='',overall='',unit='',denominator='',source='',selector='',version='',supports='',limit='',candidate=''):
    rows.append({'evidence_id':key,'measure':measure,'North':north,'South':south,'overall':overall,'unit':unit,'denominator_or_scope':denominator,'source_path':source,'source_selector':selector,'input_version':version,'supports':supports,'does_not_support':limit,'candidate_use':candidate})
v24='Complete 24-Nov XLSX snapshot; selected confirmed final South and original North vegetation tabs'
v26='Online values read 26-Nov; insect listed modified 25-Nov 15:23, not a complete replacement XLSX'
b26='Online values read 26-Nov; bird/bat listed modified 25-Nov 20:04; accepted address package version 1'
veg=read('mapping/vegetation/tables/vegetation_occurrences_prepared.csv');positions=read('mapping/vegetation/tables/vegetation_positions_spatial_checked.csv')
metric('V01','Vegetation occurrence rows',sum(r['site']=='North' for r in veg),sum(r['site']=='South' for r in veg),len(veg),'source occurrence row','Confirmed selected tabs only','mapping/vegetation/tables/vegetation_occurrences_prepared.csv','site and source_sheet/source_row',v24,'Reported plants, habitat labels and ordinal DAFOR','Independent quadrat count, numeric DAFOR abundance or validated species richness','C1 / Methods / Results')
metric('V02','Vegetation coordinate positions',sum(r['site']=='North' for r in positions),sum(r['site']=='South' for r in positions),len(positions),'distinct exact source coordinate + reported slope','73 mapped, two distant positions withheld; 13 further occurrence rows lack coordinates','mapping/vegetation/tables/vegetation_positions_spatial_checked.csv','point_id / map_status / source_rows',v24,'Recording location and retained spatial gaps','75 independent samples, habitat area or full survey coverage','C1 and appendix')
metric('H01','Provisional habitat units',4,3,7,'interpretation unit','Three coded candidates, three mixed units and one unresolved woodland envelope','mapping/phase1_working/data/phase1_working.gpkg','phase1_habitat_polygons: habitat_id / verification_status / confidence','Accepted 9c1c1078; 2026 field records plus dated 2023/2025/2026 reference imagery','Spatial hypotheses and explicit undelineated ground','Field-verified boundary, habitat percentage or dominant code for mixed units','C1')
management=read('mapping/management_and_coverage/tables/management_evidence.csv')
metric('M01','Management-priority records',sum(r['reported_site']=='North' for r in management),sum(r['reported_site']=='South' for r in management),len(management),'priority record','56 priorities refer to 41 unique source positions; priorities can overlap','mapping/management_and_coverage/tables/management_evidence.csv','management_id / point_id / source_rows / conditions_before_action','2026 field notes, accepted 9c1c1078','Traceable local management leads and conditions','Frequency as prevalence, damage intensity or intervention benefit','C2 / source table')
metric('M02','Management source positions',7,34,41,'source position','Reported slope retained, including coordinate/slope disagreement','mapping/management_and_coverage/data/management_and_coverage.gpkg','Management evidence - combined location labels: point_id / reported_site','Accepted 9c1c1078','Where recorded management evidence occurs','Representative sampling, sampled area or slope ranking','C2')
for key,col,measure in [('I01','events_with_records','Bracken sweep events'),('I02','recorded_quantity','Bracken recorded quantity'),('I03','quantity_excluding_ticks','Bracken quantity excluding ticks')]:
    vals={r['site']:float(r[col]) for r in bracken}
    metric(key,measure,vals['NS'],vals['SS'],sum(vals.values()),'source event' if key=='I01' else 'recorded quantity; mixed ranks','15 North / 14 South events, four nominal sweeps each; dates differ','results/current/insect/bracken_summary.csv','site='+str(list(vals))+'; column='+col,v26,'Descriptive source records and tick sensitivity','Independent animals across time, species richness or causal slope comparison','C3 optional')
wood=read('results/current/insect/south_woodland_event_results.csv')
metric('I04','South woodland recorded quantity',south=sum(float(r['recorded_quantity_exact']) for r in wood),overall=sum(float(r['recorded_quantity_exact']) for r in wood),unit='recorded quantity; mixed ranks',denominator='Ten W1-W10 events; 19 occurrence rows; W6 explicitly absent/0',source='results/current/insect/south_woodland_event_results.csv',selector='eventID W1-W10 / source_occurrence_rows / observation_state',version=v26,supports='Former woodland entry gap is closed',limit='Unlocated non-woodland positions resolved or comparable woodland richness',candidate='Source index; no extra body figure')
events=read('results/current/insect/events.csv')
metric('I00','Defined insect events',overall=len(events),unit='source event definition',denominator='75 sweep-net events + two moth trap-night events; all have occurrence rows',source='results/current/insect/events.csv',selector='eventID / method',version=v26,supports='Current event inventory and closed woodland entry gap',limit='77 independent sites, equal operating effort or validated species count',candidate='Methods index')
moth=read('results/current/insect/moth_event_summary.csv')
metric('I05','Moth recorded catch',104,23,127,'recorded quantity','One trap-night per slope; 12 h is protocol duration, not verified runtime','results/current/insect/moth_event_summary.csv','eventID / recorded_quantity / source_rows_excel / resolved_date_rows',v26,'One-night descriptive catches','Replicated slope inference, actual hourly rate or population size','Appendix or short Results table')
metric('B01','Bird point-count visits',6,6,12,'visit','Six protocol stations, two visits each; source method point_count','results/current/birds_bats/point_count_visits.csv','eventID / station / source row',b26,'Visit-level reported taxon-label detections','Twelve independent stations, validated richness or complete slope comparison','Source index / optional result table')
metric('B02','Bird/bat defined events',overall=65,unit='event definition',denominator='12 count visits + 32 bird-audio + 21 bat-audio events; 18 address locations',source='results/bird_bat_integration/event_location_and_recording_status.csv',selector='eventID / method / current_source_address',version=b26,supports='Defined recording units and source positions',limit='65 devices, independent animals or equal successful effort',candidate='Methods index / appendix')
metric('B03','Bird NA-only events',south=5,overall=5,unit='bird-audio event',denominator='Three recording-data unavailable + two prior entry omissions; retain NA',source='results/bird_bat_integration/NA_event_status.csv',selector='eventID / recording_data_state; README B31 + prior omission history',version='26-Nov data integration; coordinator targeted follow-up 26-Nov 16:15',supports='Missingness category and affected South scope',limit='Successful non-detection, zero fill, or known operating hours',candidate='Limitations / source index')
metric('B04','Orphan bat occurrence',overall=1,unit='occurrence row',denominator='SS-BBS-AUBA-E139-1, row360, status1; no event definition',source='results/bird_bat_integration/target_record_review.csv',selector='eventID SS-BBS-AUBA-E139-1 / row360',version='Coordinator source check 26-Nov 16:15; no later repair evidence',supports='Occurrence-only reported detection',limit='Event position, device, effort or slope-rate contribution',candidate='Limitations / appendix')
metric('Q01','Pond-dip sites',overall=9,unit='site',denominator='Six within-site replicates; nominal 120 dips per site, not 54 independent sites',source='results/current/bog/events.csv',selector='method pond_dip / source event',version='Complete 24-Nov bog snapshot',supports='Aquatic site-level records with subsampling',limit='Pooling with Phase 1 plants or replicated landscape comparison',candidate='Methods / source index')
metric('Q02','Stream kick-sample sites',1,1,2,'site','Six within-site replicates; corrected South identifier only in derived field','results/current/bog/events.csv','method kick_sample / eventID_source vs eventID_analysis','Complete 24-Nov bog snapshot plus confirmed identifier rule','Separate stream source records','Stream biodiversity absent where source quantity is zero','Methods / source index')
metric('Q03','Bog Phase 1 plant sites',overall=7,unit='plant survey site',denominator='Distinct from nine aquatic pond sites',source='results/current/bog/phase1_site_summary.csv',selector='eventID / site',version='Complete 24-Nov bog snapshot',supports='Local plant support for candidate wet habitat',limit='Seven independent polygons or a complete bog area estimate',candidate='C1 / Methods')
metric('A01','Camera source units',overall=9,unit='camera-date event',denominator='Three camera IDs; two unique mapped camera positions; effective operation unknown',source='results/current/mammal/events.csv',selector='eventID / camera_id / nominal effort',version='Complete 24-Nov mammal snapshot',supports='Reported camera-date records and missing deployment detail',limit='Nine independent cameras, known successful trap-days or occupancy',candidate='Methods / appendix')
metric('A02','Camera photograph references',overall=19,unit='photograph-table reference',denominator='15 deer + 3 squirrel + 1 cat references; repeat individuals possible',source='results/current/mammal/photo_occurrence_records.csv',selector='source row / event link / reported taxon',version='Complete 24-Nov mammal snapshot',supports='Reported appearances/activity evidence',limit='Independent individuals, deer density or measured browsing pressure',candidate='Short Results table / appendix')
with (HERE/'core_numbers_and_sources.csv').open('w',newline='') as f:w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

candidates=[
 {'candidate':'C1','file':'mapping/report_candidates/exports/C1_Habitat_Evidence.pdf','status':'Core candidate','purpose':'Compare the spatial evidence and its explicit classification/boundary uncertainty.','limit':'Seven provisional units; no field-verified complete habitat map or habitat-area comparison.','appendix':'Keep detailed individual habitat maps, target notes and all source coordinates in the appendix.'},
 {'candidate':'C2','file':'mapping/report_candidates/exports/C2_Management_Access.pdf','status':'Core candidate','purpose':'Locate management leads and distinguish official routes from reported field entry/access sketches.','limit':'No measured intervention benefit, visitor pressure or access right; priorities are in a separate table.','appendix':'Retain the detailed management-source IDs and priority-letter plates in the appendix.'},
 {'candidate':'C3','file':'mapping/report_candidates/exports/C3_Bracken_Records.pdf','status':'Optional; use only for a specific Results point','purpose':'Show the effect of tick-dominated records on a transparent descriptive comparison.','limit':'Different dates, event denominators and accessible edges; not a biodiversity ranking or species-richness comparison.','appendix':'Use original event/taxon tables if the report does not discuss this distinction.'}]
with (HERE/'candidate_index.csv').open('w',newline='') as f:w=csv.DictWriter(f,list(candidates[0]),lineterminator='\n');w.writeheader();w.writerows(candidates)

canvas=Canvas(str(OUT/'Arran_Candidate_Figures_Actual_Size.pdf'),pagesize=(210*mm,297*mm))
for i,candidate in enumerate(candidates,1):
    canvas.setFont('TNR-Bold',14);canvas.drawString(20*mm,280*mm,'Arran | figure candidates - review copy')
    canvas.setFont('TNR',9);canvas.drawString(20*mm,272*mm,'Accepted evidence: 9c1c1078. Candidate identifiers are not final report numbering.')
    file=ROOT/candidate['file'];page=fitz.open(file)[0];width=170*mm;height=width*page.rect.height/page.rect.width
    image=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).tobytes('png')
    top=260*mm;canvas.drawImage(ImageReader(io.BytesIO(image)),20*mm,top-height,width=width,height=height)
    y=top-height-8*mm
    import textwrap
    for title,value in [('Use',candidate['purpose']),('Limit',candidate['limit']),('Appendix',candidate['appendix'])]:
        canvas.setFont('TNR-Bold',9);canvas.drawString(20*mm,y,title+':');y-=4*mm;canvas.setFont('TNR',9)
        for line in textwrap.wrap(value,112):canvas.drawString(20*mm,y,line);y-=4*mm
        y-=2*mm
    canvas.setFont('TNR',8);canvas.drawString(20*mm,13*mm,'Displayed at 170 mm width. Inspect at 100% / actual size, not fit-to-screen.');canvas.drawRightString(190*mm,13*mm,str(i))
    canvas.showPage()
canvas.save()
assert len(PdfReader(OUT/'Arran_Candidate_Figures_Actual_Size.pdf').pages)==3
(HERE/'source_hashes.json').write_text(json.dumps({r['source_path']:hashlib.sha256((ROOT/r['source_path']).read_bytes()).hexdigest() for r in rows},indent=2)+'\n')
print({'candidate_groups':2,'optional_result_figure':1,'preview_pages':3,'numbers_source_rows':len(rows),'body_draft_written':False})
