"""Combine the two QGIS map exports with the source target-note index."""
from pathlib import Path
import csv
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent
FONT_ROOT = Path('/usr/share/fonts/truetype/dejavu')
pdfmetrics.registerFont(TTFont('DejaVu', str(FONT_ROOT / 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', str(FONT_ROOT / 'DejaVuSans-Bold.ttf')))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle('NoteBody', fontName='DejaVu', fontSize=8, leading=10.5, spaceAfter=2))
styles.add(ParagraphStyle('NoteHeading', fontName='DejaVu-Bold', fontSize=14, leading=19, spaceAfter=10, keepWithNext=True))
rows = list(csv.DictReader((ROOT / 'tables/target_note_index.csv').open()))
story = [Paragraph('Field-note index for the Phase 1 working maps', styles['NoteHeading']),
         Paragraph('Map IDs refer to the labelled vegetation positions. Notes reproduce source wording; '
                   'they are not new field observations. The CSV index retains exact workbook sheet and row references. '
                   'Generated TN identifiers are retained from the earlier position map.', styles['NoteBody']), Spacer(1, 12)]
for site in ['North', 'South']:
    if site == 'South':
        story.append(PageBreak())
    story.append(Paragraph(site + ' hillside', styles['NoteHeading']))
    for row in sorted((r for r in rows if r['site'] == site), key=lambda r: r['point_id']):
        title = f"{row['point_id']} / {row['note_id']} | {row['phase1_codes']}"
        story.append(KeepTogether([
            Paragraph(escape(title), styles['NoteHeading'].clone('Sub', fontSize=10, leading=13, spaceAfter=3, spaceBefore=5)),
            Paragraph(escape(row['target_notes']), styles['NoteBody']),
            Paragraph('Recorded habitat: ' + escape(row['habitat_names']), styles['NoteBody']),
            Spacer(1, 2)]))


def footer(canvas, doc):
    canvas.setFont('DejaVu', 8)
    canvas.drawString(38, 24, 'Arran 2026 | Source notes for the Phase 1 working maps')
    canvas.drawRightString(A4[0] - 38, 24, str(doc.page))


index = ROOT / 'exports/Phase1_Field_Note_Index.pdf'
SimpleDocTemplate(str(index), pagesize=A4, leftMargin=38, rightMargin=38,
                  topMargin=38, bottomMargin=40).build(story, onFirstPage=footer, onLaterPages=footer)
writer = PdfWriter()
components = ['North_Phase1_Working_Map.pdf', 'South_Phase1_Working_Map.pdf']
comparison = ROOT / 'exports/Arran_Seasonal_Imagery_Comparison.pdf'
if comparison.exists():
    components.append(comparison.name)
components.append('Phase1_Field_Note_Index.pdf')
for name in components:
    writer.append(str(ROOT / 'exports' / name))
writer.add_metadata({'/Title': 'Arran Phase 1 working maps and field-note index',
                     '/Subject': 'Field evidence for habitat delineation; not a completed habitat polygon map'})
writer.compress_identical_objects(remove_identicals=True, remove_orphans=True)
final = ROOT / 'exports/Arran_Phase1_Working_Maps_and_Notes.pdf'
with final.open('wb') as f:
    writer.write(f)
reader = PdfReader(final)
assert len(reader.pages) >= 3
# QGIS exports labels as vector paths; validate map page dimensions and render
# visually rather than requiring PDF text extraction for these two pages.
assert all(float(page.mediabox.width) > float(page.mediabox.height) for page in reader.pages[:2])
index_start = 3 if comparison.exists() else 2
assert 'Field-note index' in reader.pages[index_start].extract_text()
index_text = '\n'.join(page.extract_text() for page in reader.pages[index_start:])
assert all(row['note_id'] in index_text for row in rows)
print({'pages': len(reader.pages), 'indexed_notes': len(rows), 'pdf': str(final)})
