"""Join the two provisional boundary maps with a concise review sheet."""
from pathlib import Path
import csv
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent
fonts = Path('/usr/share/fonts/truetype/dejavu')
pdfmetrics.registerFont(TTFont('DejaVu', str(fonts / 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', str(fonts / 'DejaVuSans-Bold.ttf')))
heading = ParagraphStyle('Heading', fontName='DejaVu-Bold', fontSize=15, leading=19, spaceAfter=10)
body = ParagraphStyle('Body', fontName='DejaVu', fontSize=8.5, leading=11, spaceAfter=6)
cell = ParagraphStyle('Cell', fontName='DejaVu', fontSize=7.5, leading=10)
rows = list(csv.DictReader((ROOT / 'tables/candidate_boundary_units.csv').open()))
story = [Paragraph('Boundary draft: evidence and review', heading),
         Paragraph('Seven manually traced desk units are supplied for review. Three carry provisional labels '
                   'from 2026 field points; three are mixed units and one is a woodland-location review '
                   'envelope with no whole-unit code assigned. All boundaries remain unverified. Field classifications '
                   'are retained: uncertainty concerns their spatial extent and the composition of whole units.', body)]
table = [[Paragraph(value, cell) for value in ['Unit', 'Source code', 'Evidence points', 'Review before accepting the boundary']]]
for row in rows:
    evidence = row['supporting_point_ids']
    if len(evidence) > 70:
        evidence = evidence.split(' | ')[0] + ' ... ' + evidence.split(' | ')[-1] + ' (full list in CSV)'
    table.append([Paragraph(escape(row['habitat_id']), cell),
                  Paragraph(escape(row['phase1_code'] or 'Not assigned'), cell),
                  Paragraph(escape(evidence), cell),
                  Paragraph(escape(row['decision_notes']), cell)])
item = Table(table, colWidths=[48, 58, 115, 300], repeatRows=1, hAlign='LEFT')
item.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e4ebe4')),
                         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                         ('GRID', (0, 0), (-1, -1), .35, colors.HexColor('#bcc5bc')),
                         ('TOPPADDING', (0, 0), (-1, -1), 6),
                         ('BOTTOMPADDING', (0, 0), (-1, -1), 6)]))
story += [item, Spacer(1, 13),
          Paragraph('How to read the maps', heading),
          Paragraph('Dashed edges are desk hypotheses. Purple hatching marks mixed units; the grey '
                    'remainder has not been delineated and may still contain known habitat observations. '
                    'N-M01 and similar labels are unit identifiers, not additional JNCC habitat codes.', body),
          Paragraph('The main maps show 11 September 2026 Sentinel-2, with a separately dated '
                    '17 August 2025 reference inset. White cross-hatching marks primary-image SCL '
                    'cloud/shadow or other excluded quality classes, clipped to the study areas. '
                    'The automated 20 m flags do not quantify residual haze. September/October '
                    '2026 comparisons and all six retained SCL chips are indexed by unit in '
                    'boundary_imagery_quality.csv. Only the two narrow woody '
                    'margins also use 7 April 2025 imagery because the seasonal images cannot resolve '
                    'their canopy edges. The older canopy source is explicitly recorded and needs review.', body),
          Paragraph('White points locate source vegetation positions; IDs are available in the QGIS '
                    'attributes and the observation layouts. The two woodland records lie '
                    'approximately 4-5 m from the drafted margins and are linked as near-margin evidence. '
                    'The 30 m association screen used in the source-link table is a review convention, '
                    'not a claim of measured GPS accuracy or boundary accuracy.', body),
          Paragraph('No nearest-point interpolation, artificial bog survey polygons or assumed habitat '
                    'percentages are used. Geometric areas in the CSVs describe the drawings and must '
                    'not be reported as verified habitat areas. Bog points remain visible in the evidence '
                    'maps and South habitat layout; they support the imagery-traced S-BG01 candidate '
                    'without inventing extra surveys or a verified peatland boundary.', body),
          Paragraph('The 25 November independent-source revision retains the original six geometries, '
                    'withholds the whole-unit A1 code from N-W01, and adds S-BG01 (E1.7 candidate). '
                    'N13 retains its original field A1 code. S-BG01 follows the recognisable wet-vegetation '
                    'texture around the sampled pool complex in 16 June 2023 GE01 imagery; it is not '
                    'a hydrological or peat-depth boundary. Six bog points lie inside; BP2 is about 17 m '
                    'from the clipped unit. The older six-unit definition is retained under delineation/history/. '
                    'all_boundary_field_evidence.csv indexes every same-slope vegetation, bog Phase 1 '
                    'or bog-context point inside or within 30 m of a unit, including points not selected '
                    'in the original tracing. The existing selected-support links remain separate. '
                    'No Xiuh map, boundary, imagery or personal cartographic product is required.', body),
          Paragraph('Editable files: Arran_Phase1_Working.qgz and data/phase1_working.gpkg. '
                    'Source links, original workbook rows and review decisions are in tables/. '
                    'Explicit tracing vertices and coordinate frames are in delineation/.', body)]


def footer(canvas, doc):
    canvas.setFont('DejaVu', 8)
    canvas.drawString(36, 21, 'Arran 2026 | Provisional desk interpretation | Student review required')
    canvas.drawRightString(A4[0] - 36, 21, str(doc.page))


review = ROOT / 'exports/Phase1_Boundary_Review_Sheet.pdf'
SimpleDocTemplate(str(review), pagesize=A4, topMargin=34, bottomMargin=36,
                  leftMargin=36, rightMargin=36).build(story, onFirstPage=footer, onLaterPages=footer)
writer = PdfWriter()
for name in ['North_Phase1_Boundary_Draft.pdf', 'South_Phase1_Boundary_Draft.pdf', review.name]:
    writer.append(str(ROOT / 'exports' / name))
writer.add_metadata({'/Title': 'Arran provisional habitat boundary draft and review sheet',
                     '/Subject': 'Seven provisional units; independent summer imagery and LiDAR review; no field-verified boundaries'})
final = ROOT / 'exports/Arran_Phase1_Boundary_Draft.pdf'
with final.open('wb') as stream:
    writer.write(stream)
reader = PdfReader(final)
assert len(reader.pages) >= 3
text = '\n'.join(page.extract_text() for page in reader.pages[2:])
assert all(row['habitat_id'] in text for row in rows)
print({'pages': len(reader.pages), 'reviewed_unit_records': len(rows), 'pdf': str(final)})
