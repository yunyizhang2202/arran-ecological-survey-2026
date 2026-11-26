"""Bundle current map plates, a method table, and the dated figure inventory."""
from pathlib import Path
import csv
from html import escape
from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'exports'
methods=['vegetation','insect_sweep','moth_trap','bird_point_count','acoustic','camera','pond_dip','kick_sample','bog_phase1']


def read(path):return list(csv.DictReader(path.open(encoding='utf-8-sig')))


def merge(name,files):
    writer=PdfWriter()
    for file in files:writer.append(file)
    writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
    writer.write(OUT/name)


merge('Arran_Management_and_Access.pdf',[OUT/(s+'_Management_and_Access.pdf') for s in ['North','South']])
merge('Arran_Survey_Locations.pdf',[OUT/('Survey_Locations_'+m+'.pdf') for m in methods])
fonts=Path('/usr/share/fonts/truetype/dejavu')
pdfmetrics.registerFont(TTFont('MapText',str(fonts/'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('MapBold',str(fonts/'DejaVuSans-Bold.ttf')))
title=ParagraphStyle('title',fontName='MapBold',fontSize=17,leading=22,spaceAfter=12)
body=ParagraphStyle('body',fontName='MapText',fontSize=9,leading=13,spaceAfter=9)
small=ParagraphStyle('small',fontName='MapText',fontSize=8,leading=11)
heading=ParagraphStyle('heading',fontName='MapBold',fontSize=11,leading=15,spaceAfter=7)
def para(value,style=body):return Paragraph(escape(str(value)),style)
inventory=read(HERE/'tables/method_effort_and_completeness.csv')
headers=['Recording unit','Records','Mapped distinct coordinates','Unlocated records','Unavailable / missing result records','Nominal effort / unit distinction']
nominal={
 'vegetation':'75 source positions; 368 rows, 13 lack coordinates. New group method sketch shows access constraints; no sampled-area estimate.',
 'insect_sweep':'75 source events, four declared sweeps each. Seven bog alias rows and duplicate IDs remain flagged.',
 'moth_trap':'One nominal trap-night per slope, about 12 h. Effective trap-hours unknown.',
 'bird_point_count':'12 visits at 6 protocol-confirmed stations; nominal 10 min per visit. All six converted address locations mapped; field GPS accuracy unknown.',
 'acoustic':'32 bird / 21 bat processing events; 12 mapped address locations. NA: 3 recording-data unavailable, 2 prior entry omissions. Not 53 devices or device-nights.',
 'camera':'9 camera-date rows, 3 camera IDs; 6.5 nominal camera-days. One device failure not assigned to rows.',
 'pond_dip':'9 sites x 6 within-site replicates. Protocol 120 nominal dips per site; not 54 independent sites.',
 'kick_sample':'2 sites x 6 within-site replicates. Protocol 60 nominal kicks per site.',
 'bog_phase1':'7 plant sites, separate from 9 aquatic sites. DAFOR remains ordinal.'}
rows=[[para(h,small) for h in headers]]
for row in inventory:
    rows.append([para(row['recording_unit'],small),para(row['source_records'],small),para(row['distinct_mapped_coordinate_locations'],small),
                 para(row['records_with_unresolved_locations'],small),para(row['records_with_missing_or_unknown_results'],small),para(nominal[row['method']],small)])
table=Table(rows,colWidths=[122,45,75,67,92,345],repeatRows=1)
table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5eee9')),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#a5b7ad')),
                          ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story=[para('Survey recording units, locations and monitoring gaps',title),
       para('26 November 2026. Insect and bird/bat online values read 26 Nov (listed modified 25 Nov 15:23 and 20:04). Other groups: preserved 24 Nov snapshots. Effective operating effort is not verified for between-slope rate estimates.'),table,
       Spacer(1,10),para('Bird/bat coordinates join all 65 events to 18 supplied address locations; three locations lie 5.13–23.66 m outside their declared plots. Field GPS accuracy remains unknown. Mapped coordinates are source locations, not sampling footprints. Repeated visits can share a coordinate. Unlocated records are retained without geometry. Vegetation has two distant coordinate positions withheld, plus 13 separate occurrence rows without coordinates; these are different units. No distance circle or surveyed-area percentage is reported.',small),
       PageBreak(),para('Additional monitoring that can change a management decision',title)]
for row in read(HERE/'tables/monitoring_priorities.csv'):
    story.extend([para(row['priority'],heading),para('Existing limitation: '+row['trigger']),para('Next observation: '+row['next_observation']),para('Decision affected: '+row['decision_affected'])])
path=OUT/'Arran_Survey_Methods_and_Gaps.pdf'
SimpleDocTemplate(str(path),pagesize=landscape(A4),leftMargin=38,rightMargin=38,topMargin=30,bottomMargin=30).build(story)
assert len(PdfReader(path).pages)==2

figures=[]
def record(path,unit,snapshot,claim,limit,use):
    assert (ROOT/path).exists(),path
    figures.append({'file':path,'recording_unit':unit,'source_snapshot':snapshot,
                    'supports':claim,'limits':limit,'suggested_use':use})
current='Preserved 24-Nov source workbook; values unchanged in 26-Nov rebuild'
new='Insect online tables read 26-Nov; listed modified 25-Nov 15:23; values only, not complete XLSX'
bird='Bird/bat online tables read 26-Nov; listed modified 25-Nov 20:04; 522 occurrence values unchanged, two event-locality corrections'
for filename,unit,claim,limit in [
 ('insect_bracken.svg','Four-sweep event recorded quantities','15 North / 14 South events; quantities 145 / 85, excluding ticks 40 / 20.','Slope and date confounded; accessible edge sampling; no richness or population inference.'),
 ('insect_south_woodland.svg','South woodland source-event quantities','Ten events; 19 rows; quantity 24; W6 explicitly absent / zero.','Mixed taxonomic ranks; source protocol label retained; no species-richness or rate comparison.'),
 ('bird_point_count_records.svg','Visit x exact reported taxon-label detection cells','12 visits at six protocol-confirmed stations; status-based detections.','Reported labels unverified; six converted station positions available separately; no standardised richness.'),
 ('bog_aquatic_records.svg','Aquatic source-event quantities by method','Nine pond-dip sites and two kick-sample sites kept distinct.','Mixed ranks and methods; zero marker does not prove stream biodiversity absent.'),
 ('mammal_photo_records.svg','Camera-table photograph references','15 deer, 3 squirrel, 1 cat photo references.','Possible repeat animals; no effective operating time or density estimate.'),
 ('vegetation_dafor_records.svg','Source occurrence rows by ordinal DAFOR category','368 rows from confirmed North / final South tabs.','Unequal recording; DAFOR is not a numeric abundance sum; no standardised richness.')]:
    record('results/current/'+filename,unit,new if filename.startswith('insect') else bird if filename.startswith('bird') else current,claim,limit,'Results candidate; select only figures supporting the report question')
for site in ['North','South']:
    record(f'mapping/phase1_working/exports/{site}_Phase1_Habitat_Map.pdf','Provisional habitat interpretation units',
           '2026 field records; dated imagery / structural references retained in map source manifest',
           'Field-supported habitat types, mixed / unresolved units and undelineated ground.',
           'Seven provisional low-confidence units; no field-verified habitat boundary or complete habitat-area estimate.','Baseline spatial evidence; provisional map status must accompany figure')
    record(f'mapping/management_and_coverage/exports/{site}_Management_and_Access.pdf','Source evidence locations and adopted route geometry',
           '2026 field notes; 2023-06-16 GE01 background; official routes retrieved 25-Nov',
           'Overlapping management leads with source IDs; AR12 / AR13 intersect North; AR13 is a road.',
           'Candidate actions need stated field checks; no measured visitor pressure or intervention boundaries.','Discussion / strategy evidence map')
# Afternoon field evidence changes the existing South and vegetation candidates,
# without adding redundant source-detail figures to the 23-entry inventory.
for figure in figures:
    if figure['file'].endswith('South_Management_and_Access.pdf'):
        figure['source_snapshot']+='; Vegetation Group GeoPDF 26-Nov, original acquired this afternoon'
        figure['supports']+=' Group-reported A1/A2 field entries and access constraints shown separately from adopted routes.'
        figure['limits']+=' GeoPDF registration does not validate field sketch precision or access rights.'
for method in methods:
    row=next(r for r in inventory if r['method']==method)
    record(f'mapping/management_and_coverage/exports/Survey_Locations_{method}.pdf',row['recording_unit'],new if method.startswith('insect') or method=='moth_trap' else bird if method in ['bird_point_count','acoustic'] else current,
           'Source positions, repeated-record distinctions and retained location / result gaps.',row['interpretation'],
           'Methods / appendix; source positions and result gaps do not establish surveyed area')
for figure in figures:
    if figure['file'].endswith('Survey_Locations_vegetation.pdf'):
        figure['source_snapshot']+='; 26-Nov original vegetation method GeoPDF plus group field explanation'
        figure['supports']+=' T1-T3 team segments, field entrances, clipped inaccessible sketch and topographic stream references.'
        figure['limits']+=' No strip-wide coverage, channel width or colour-to-habitat assignment. Two source pin-number conflicts remain flagged.'
record('mapping/management_and_coverage/exports/Arran_Management_and_Access.pdf','Two management evidence map plates','See individual plates','Combined North / South management maps.','Candidate priorities can overlap; no engineering prescription.','Review bundle')
record('mapping/management_and_coverage/exports/Arran_Survey_Locations.pdf','Nine method map plates','See individual method plates','Method-specific location and recording-gap atlas.','No surveyed-area completeness or comparable detection rate.','Appendix / review bundle')
record('mapping/management_and_coverage/exports/Arran_Survey_Methods_and_Gaps.pdf','Method-specific source records, locations and nominal effort','26-Nov execution audit; source dates kept distinct','Nine-method completeness table and four decision-relevant monitoring priorities.','Counts use different units and cannot be added into a biological sample size.','Methods table / discussion monitoring priorities')
record('results/report_evidence/Arran_Descriptive_Evidence_2026-11-26.pdf','Five-page descriptive evidence pack','26-Nov rebuild; insect and bird online value tables, preserved 24-Nov other groups','Checked quantities, detection semantics and map interpretation limits.','Report evidence only; no assessment conclusion or new inferential model.','Review bundle')
with (ROOT/'results/report_evidence/figure_inventory_2026-11-26.csv').open('w',newline='',encoding='utf-8') as stream:
    w=csv.DictWriter(stream,list(figures[0]),lineterminator='\n');w.writeheader();w.writerows(figures)
print({'map_atlas_pages':len(PdfReader(OUT/'Arran_Survey_Locations.pdf').pages),'method_table_pages':len(PdfReader(path).pages),'figure_inventory_rows':len(figures)})
