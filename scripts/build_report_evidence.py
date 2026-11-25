"""Create a compact report-evidence PDF and method-separated headline table.

Reads current descriptive outputs. It does not calculate new inferential
statistics, standardise unequal effort, or write assessment conclusions.
"""
from pathlib import Path
import csv
import json
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from svglib.svglib import svg2rlg
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / 'results/current'
OUT = ROOT / 'results/report_evidence'
OUT.mkdir(exist_ok=True)


def read(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig')))


fonts = Path('/usr/share/fonts/truetype/dejavu')
for suffix, filename in [('', 'DejaVuSans.ttf'), ('-Bold', 'DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont('Evidence' + suffix, str(fonts / filename)))
title = ParagraphStyle('title', fontName='Evidence-Bold', fontSize=17, leading=22, spaceAfter=12)
heading = ParagraphStyle('heading', fontName='Evidence-Bold', fontSize=11, leading=15, spaceAfter=8)
body = ParagraphStyle('body', fontName='Evidence', fontSize=9, leading=13, spaceAfter=9)
cell = ParagraphStyle('cell', fontName='Evidence', fontSize=8, leading=11)
caption = ParagraphStyle('caption', fontName='Evidence', fontSize=8, leading=11, spaceAfter=12, textColor=colors.HexColor('#42534b'))


def text(value, style=body):
    return Paragraph(escape(str(value)), style)


def table(headers, rows, widths):
    result = Table([[text(v, cell) for v in headers]] + [[text(v, cell) for v in row] for row in rows], colWidths=widths, repeatRows=1)
    result.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e5eee9')),
                               ('GRID', (0, 0), (-1, -1), .3, colors.HexColor('#b5c7bd')),
                               ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                               ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6)]))
    return result


def figure(filename, max_height=240):
    drawing = svg2rlg(str(CURRENT / filename))
    ratio = min(511 / drawing.width, max_height / drawing.height)
    drawing.scale(ratio, ratio)
    drawing.width *= ratio
    drawing.height *= ratio
    return drawing


bracken = read(CURRENT / 'insect/bracken_summary.csv')
moths = read(CURRENT / 'insect/moth_event_summary.csv')
methods = read(CURRENT / 'birds_bats/method_summary.csv')
aquatic = read(CURRENT / 'bog/aquatic_event_summary.csv')
vegetation = read(CURRENT / 'vegetation/site_recording_summary.csv')
validation = json.loads((CURRENT / 'validation.json').read_text())
sources = read(ROOT / 'metadata/sources.csv')

headlines = []
for row in bracken:
    for field in ['recorded_quantity', 'tick_quantity', 'quantity_excluding_ticks']:
        headlines.append({'survey': 'bracken_sweep', 'site_or_method': row['site'], 'measure': field,
                          'value': row[field], 'unit': 'recorded quantity',
                          'basis': row['events_with_records'] + ' four-sweep events',
                          'interpretation_limit': 'Date and slope confounded; accessible edge sampling',
                          'source_output': 'results/current/insect/bracken_summary.csv'})
for row in moths:
    headlines.append({'survey': 'moth_trap', 'site_or_method': row['site'], 'measure': 'recorded_quantity',
                      'value': row['recorded_quantity'], 'unit': 'recorded moth quantity',
                      'basis': 'One trap-night, 13-14 September', 'interpretation_limit': 'No replication or effective capture-rate estimate; South dates resolved in derived fields',
                      'source_output': 'results/current/insect/moth_event_summary.csv'})
for row in methods:
    headlines.append({'survey': 'birds_bats', 'site_or_method': row['method'], 'measure': 'positive_cells_with_event_definition',
                      'value': row['positive_cells_with_event_definition'], 'unit': 'event + exact taxon label + class detection cell',
                      'basis': row['defined_events'] + ' defined events',
                      'interpretation_limit': 'Reported labels; no independent individuals, species richness or comparable slope-level rate',
                      'source_output': 'results/current/birds_bats/method_summary.csv'})
with (OUT / 'headline_results.csv').open('w', encoding='utf-8', newline='') as stream:
    writer = csv.DictWriter(stream, list(headlines[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(headlines)

story = [text('Arran 2026: descriptive evidence', title),
         text('Execution review: 25 November 2026. Selected 24 November workbooks, plus separately recorded 25 November online target checks. No complete replacement bird workbook was received.'),
         text('Input and recording units', heading),
         table(['Survey', 'Definitions', 'Records and interpretation'], [
             ['Terrestrial invertebrates', '75 sweep points + 2 moth events', '239 rows; no South woodland occurrence rows'],
             ['Bog / freshwater', '9 pond-dip + 2 kick + 7 Phase 1', '15 aquatic rows; 38 Phase 1 plant rows'],
             ['Birds / bats', '12 point-count + 32 bird-audio + 21 bat-audio', '522 rows; detection follows occurrenceStatus'],
             ['Mammal cameras', '9 camera-date events', '19 photograph references, not independent animals'],
             ['Vegetation', '9 definitions; 12 occurrence event keys', '368 rows in the two confirmed tabs; unequal effort']], [100, 152, 259]),
         Spacer(1, 12), text('Input versions', heading),
         table(['Workbook', 'Snapshot', 'SHA-256 prefix'], [[r['file'].split('/')[-1], r['snapshot'], r['sha256'][:16]] for r in sources], [155, 155, 201]),
         Spacer(1, 12),
         text('All source workbooks remain unchanged. Full hashes are in metadata/sources.csv; reconciliation, missingness and reproduction checks are in results/verification/. Quantities, detection cells, photographs, DAFOR rows and mapped positions retain their different units.'),
         text('The maps distinguish coded candidates, mixed or unresolved interpretation units and undelineated ground. Six original geometries are retained and one wet-bog candidate is added. N-W01 no longer has a whole-unit A1 code; the source field code is retained. No field-verified habitat areas or proportions are reported.'),
         PageBreak(), text('Terrestrial invertebrates', title),
         figure('insect_bracken.svg', 258),
         text('Bracken: 15 North events on 14 September and 14 South events on 15 September; four sweeps per event. Reported quantities are 145 and 85, including 105 and 65 ticks. Excluding ticks gives 40 and 20. Slope, date and access are confounded.', caption),
         text('Moth trap-nights', heading),
         table(['Slope', 'Recorded quantity', 'Collection date', 'Replication'], [[r['site'], r['recorded_quantity'], r['collection_date'], 'One trap-night'] for r in moths], [85, 135, 140, 151]),
         Spacer(1, 10),
         text('South moth source dates are retained, with 11 date discrepancies resolved only in explicit moth fields using the unique event and confirmed protocol. The generic strict-date totals remain separate.'),
         text('Missing catches are not zeros', heading),
         text('All ten South woodland W1-W10 events remain defined with unknown catches. This review fixes a summary bug that displayed zero when a stratum had no eligible quantity rows. North bog provisional aliases and South moth rows excluded by the strict-date screen also now remain blank in that strict summary. Other recorded quantities are unchanged.'),
         PageBreak(), text('Birds and bats', title),
         figure('bird_point_count_records.svg', 245),
         table(['Method', 'Events', 'NA-only events', 'Positive cells with event'],
               [[r['method'], r['defined_events'], r['NA_or_blank_only_events'], r['positive_cells_with_event_definition']] for r in methods], [155, 80, 110, 166]),
         Spacer(1, 10),
         text('A detection cell is event + exact reported taxon label + class. Repeated rows are collapsed for detection only. Mixed ranks and unmerged spellings preclude treating these counts as validated species richness.'),
         text('The 137 rows with status 0 and a positive quantity remain status 0. Acoustic quantities are not independent animals. The orphan Nyctalus leisleri record remains an occurrence-only detection: 111 bat detection cells in all source records, 110 with defined events.'),
         text('The coordinating conversation checked rows 516 and 517 online on 25 November: both previously confirmed omissions remain NA. Row 360 still has no matching event ID. This does not establish the contents of other cells in the newer workbook. Five bird-audio events are NA-only; the other three have no assumed cause.'),
         PageBreak(), text('Freshwater and camera records', title),
         figure('bog_aquatic_records.svg', 210),
         text('Aquatic records: nine South pond-dip events total ' + str(int(sum(float(r['recorded_quantity']) for r in aquatic if r['method'] == 'pond_dip'))) + ' reported quantities. North kick sample records 4; the corrected South kick event retains a source zero marker. Different methods and mixed taxonomic ranks remain separate. Nine aquatic bog locations and seven Phase 1 plant-survey locations are different sets.', caption),
         figure('mammal_photo_records.svg', 210),
         text('Camera tables contain 15 red-deer, 3 red-squirrel and 1 domestic-cat photograph references. Repeated animals are possible. Unknown effective operating time prevents a comparable capture-rate estimate; Camera3 placement remains unresolved. Original photographs were not reread by this workflow.', caption),
         PageBreak(), text('Vegetation and spatial evidence', title),
         figure('vegetation_dafor_records.svg', 240),
         table(['Slope', 'Rows', 'Reported taxon labels', 'Numeric source positions', 'Rows lacking coordinates'],
               [[r['site'], r['source_occurrence_rows'], r['exact_reported_taxon_labels'], r['distinct_source_positions'], r['rows_without_coordinates']] for r in vegetation], [70, 60, 125, 130, 126]),
         Spacer(1, 10),
         text('DAFOR remains ordinal. Label and position counts describe recording coverage, not standardised richness, independent quadrats or habitat areas. Only the confirmed final South tab and original North tab are used.'),
         text('The maps show 73 positions, with 48 target-note locations; two distant coordinates remain outside the main map and 13 occurrence rows lack coordinates. The event links remain 252 exact rows, 76 R-suffix candidate rows and 40 unmatched rows; no inferred effort is assigned to candidate or unmatched keys.'),
         text('The map audit indexes 78 spatial field-evidence links and 54 unit/plot-by-scene SCL checks. The 2026 layouts use 11 September imagery with dated 2025 insets; separate summer plates show 16 June 2023 GE01 imagery (0.46 m source, 0.7 m output). Independent 2025 LiDAR supplies paired DSM/DTM coverage over 100% of both plots; structural heights remain a historical proxy, not habitat classes. N-W01 is withheld as continuous woodland; the seven bog sites support the new provisional S-BG01 unit.'),
         text('Important external gaps and practical effects are listed in results/verification/execution_handoff_2026-11-25.md. No Xiuh cartographic files are requested or required. This pack supplies checked descriptive evidence; ecological interpretation and assessment writing remain separate.', caption)]


def footer(canvas, doc):
    canvas.setFont('Evidence', 8)
    canvas.drawString(42, 24, 'Arran 2026 | Descriptive evidence | 25 November 2026')
    canvas.drawRightString(A4[0] - 42, 24, str(doc.page))


path = OUT / 'Arran_Descriptive_Evidence_2026-11-25.pdf'
SimpleDocTemplate(str(path), pagesize=A4, leftMargin=42, rightMargin=42,
                  topMargin=35, bottomMargin=42).build(story, onFirstPage=footer, onLaterPages=footer)
reader = PdfReader(path)
assert len(reader.pages) == 5, ('Unexpected pagination', len(reader.pages))
assert 'unknown catches' in reader.pages[1].extract_text()
print({'pdf': str(path), 'pages': len(reader.pages), 'headline_rows': len(headlines)})
