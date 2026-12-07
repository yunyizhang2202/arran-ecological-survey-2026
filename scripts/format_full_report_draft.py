"""Format the accepted full report without rewriting its scientific text.

Uses the earlier draft's genuine font embedding and exhibit helpers, preserving
that formatter and its historical outputs. Copies both editable source tables.
Render the DOCX with documents/render_docx.py to produce the delivery PDF.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re
from docx import Document
from docx.shared import Pt
from docx.shared import Inches, Mm
from docx.table import Table
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import format_methods_results_draft as base


def add_body(doc, text):
    references = False
    for block in re.split(r'\n\s*\n', text.strip()):
        block = block.strip()
        if not block or block == '---':
            continue
        match = re.fullmatch(r'(#{1,6})\s+(.+)', block)
        if match:
            label = match.group(2)
            references = references or label.lower().startswith('references')
            paragraph = doc.add_heading('', level=min(len(match.group(1)), 3))
            if label.lower().startswith('references'):
                paragraph.paragraph_format.page_break_before = True
            base.inline(paragraph, label)
        else:
            base.add_md(doc, block, references=references)


def add_source_table(doc, number, material):
    heading = re.search(r'^## Table '+str(number)+r'\. (.+)$', material, re.M).group(1)
    text = material.split('## Table '+str(number)+'. ', 1)[1]
    text = re.split(r'\n## Table \d', text, maxsplit=1)[0]
    lines = [line for line in text.splitlines() if line.startswith('|')]
    rows = [[c.strip() for c in line.strip('|').split('|')] for line in lines
            if not re.fullmatch(r'[| :\-]+', line)]
    note = next(block for block in re.split(r'\n\s*\n', text) if block.startswith('Notes.'))
    doc.add_heading('Table '+str(number)+' '+heading, level=1)
    filename = 'T1_survey_methods.docx' if number == 1 else 'T2_scenario_tradeoffs.docx'
    source = Document(base.ROOT/'report/manuscript_setup'/filename)
    xml = copy.deepcopy(source.tables[0]._tbl)
    doc._body._body.insert(-1, xml)
    table = Table(xml, doc._body)
    if len(rows) != len(table.rows) or any(len(v) != len(row.cells) for v, row in zip(rows, table.rows)):
        raise ValueError('Accepted table must have the same shape as its editable layout source')
    for index, row in enumerate(table.rows):
        properties = row._tr.get_or_add_trPr()
        if properties.find(qn('w:cantSplit')) is None:
            properties.append(OxmlElement('w:cantSplit'))
        if index == 0 and properties.find(qn('w:tblHeader')) is None:
            properties.append(OxmlElement('w:tblHeader'))
        for cell_index, cell in enumerate(row.cells):
            accepted = rows[index][cell_index]
            # Preserve helpful line breaks in the original editable layout when
            # its words are identical to the accepted Markdown cell.
            if ' '.join(cell.text.split()) != ' '.join(accepted.split()):
                cell.text = accepted
            for paragraph in cell.paragraphs:
                text = paragraph.text
                paragraph.clear()
                base.inline(paragraph, text, size=10.5)
                paragraph.paragraph_format.line_spacing = 1
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    if index == 0:
                        run.bold = True
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(10.5)
                    base.set_font(run._r.get_or_add_rPr())
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(7)
    paragraph.paragraph_format.line_spacing = 1
    base.inline(paragraph, note, size=10)


def add_exhibits(doc, material):
    material = material.strip()
    for number, filename in [(1,'C1_Habitat_Evidence'), (2,'C2_Management_Access')]:
        caption = next(block for block in re.split(r'\n\s*\n', material)
                       if block.startswith('Figure '+str(number)+'.'))
        doc.add_page_break()
        doc.add_heading('Figure '+str(number), level=1)
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(4)
        paragraph.add_run().add_picture(str(base.ROOT/'mapping/report_candidates/exports'/(filename+'.png')), width=Mm(170))
        base.inline(doc.add_paragraph(style='Caption'), caption, size=10.5)
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = Inches(11), Inches(8.5)
    section.left_margin = section.right_margin = Inches(.65)
    section.top_margin = section.bottom_margin = Inches(.5)
    add_source_table(doc, 1, material)
    doc.add_page_break()
    add_source_table(doc, 2, material)


def add_inline_body(doc, text):
    """Render current manuscripts with exhibits at their reading positions."""
    blocks = [b.strip() for b in re.split(r'\n\s*\n', text.strip()) if b.strip()]
    references = False
    index = 0
    while index < len(blocks):
        block = blocks[index]
        table_match = re.fullmatch(r'## Table ([12])\. .+', block)
        figure_match = re.fullmatch(r'!\[Figure ([12])\]\(.+\)', block)
        if table_match:
            section = doc.add_section(WD_SECTION.NEW_PAGE)
            section.orientation = WD_ORIENT.LANDSCAPE
            section.page_width, section.page_height = Inches(11), Inches(8.5)
            section.left_margin = section.right_margin = Inches(.65)
            section.top_margin = section.bottom_margin = Inches(.5)
            add_source_table(doc, int(table_match.group(1)), text)
            section = doc.add_section(WD_SECTION.NEW_PAGE)
            section.orientation = WD_ORIENT.PORTRAIT
            section.page_width, section.page_height = Inches(8.5), Inches(11)
            section.left_margin = section.right_margin = Inches(.9)
            section.top_margin = section.bottom_margin = Inches(.8)
            if not blocks[index + 1].startswith('|') or not blocks[index + 2].startswith('Notes.'):
                raise ValueError('Inline table must be followed by its rows and note')
            index += 3
            continue
        if figure_match:
            number = int(figure_match.group(1))
            filename = 'C1_Habitat_Evidence.png' if number == 1 else 'C2_Management_Access.png'
            doc.add_heading('Figure '+str(number), level=1)
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.space_after = Pt(4)
            paragraph.add_run().add_picture(str(base.ROOT/'mapping/report_candidates/exports'/filename), width=Mm(170))
            caption = blocks[index + 1]
            if not caption.startswith('Figure '+str(number)+'.'):
                raise ValueError('Inline figure must be followed by its caption')
            paragraph = doc.add_paragraph(style='Caption')
            paragraph.paragraph_format.keep_together = True
            base.inline(paragraph, caption, size=10.5)
            index += 2
            continue
        match = re.fullmatch(r'(#{1,6})\s+(.+)', block)
        if match:
            label = match.group(2)
            references = references or label.lower().startswith('references')
            paragraph = doc.add_heading('', level=min(len(match.group(1)), 3))
            if label.lower().startswith('references'):
                paragraph.paragraph_format.page_break_before = True
            base.inline(paragraph, label)
        elif block != '---':
            base.add_md(doc, block, references=references)
        index += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('markdown', type=Path)
    parser.add_argument('--title', default='Restoration choices for two ecological mosaics near Lochranza, Arran')
    parser.add_argument('--body-start', required=True,
                        help='Exact first manuscript heading, excluding handoff metadata')
    parser.add_argument('--latin-name', action='append', default=[])
    parser.add_argument('--submission-final', action='store_true',
                        help='Use A4 sections and remove author-review labels')
    parser.add_argument('--output', required=True, type=Path,
                        help='Explicit new DOCX path; an existing file is never overwritten')
    args = parser.parse_args()
    source = args.markdown.read_text()
    if source.count(args.body_start) != 1:
        raise ValueError('The manuscript start must match exactly once')
    body = args.body_start + source.split(args.body_start, 1)[1]
    inline_exhibits = '\n# Figure and table material\n' not in body
    if not inline_exhibits:
        body, material = body.split('\n# Figure and table material\n', 1)
    base.LATIN_NAMES = sorted(set(base.LATIN_NAMES + args.latin_name), key=len, reverse=True)
    doc = Document()
    base.setup(doc)
    doc.styles['Bibliography'].paragraph_format.keep_together = True
    if args.submission_final:
        doc.styles['Bibliography'].paragraph_format.space_after = Pt(1.5)
        doc.styles['Normal'].paragraph_format.space_after = Pt(5)
        for name in ['Heading 1', 'Heading 2']:
            doc.styles[name].paragraph_format.space_before = Pt(10)
    header = doc.sections[0].header.paragraphs[0]
    header.clear()
    base.inline(header, 'Rewilding choices at Lochranza' if args.submission_final
                else 'Arran ecological survey — full report review draft', size=9)
    doc.add_paragraph(args.title, 'Title')
    paragraph = doc.add_paragraph()
    statement = ('7 December 2026' if args.submission_final else
                 next(block for block in re.split(r'\n\s*\n', source)
                      if block.startswith('AI-assisted')))
    base.inline(paragraph, statement, size=10.5)
    if inline_exhibits:
        add_inline_body(doc, body)
    else:
        add_body(doc, body)
        add_exhibits(doc, material)
    if args.submission_final:
        for section in doc.sections:
            landscape = section.page_width > section.page_height
            section.page_width, section.page_height = ((Mm(297), Mm(210)) if landscape
                                                       else (Mm(210), Mm(297)))
            if not landscape:
                section.left_margin = section.right_margin = Mm(20)
        for table in doc.tables:
            available = Mm(297) - Mm(16.51) * 2
            scale = available / sum(column.width for column in table.columns)
            widths = [int(column.width * scale) for column in table.columns]
            for column, width in zip(table.columns, widths):
                column.width = width
            for row in table.rows:
                for cell, width in zip(row.cells, widths):
                    cell.width = width
        widths = [Mm(x) for x in [28, 35, 75, 79, 46.98]]
        for column, width in zip(doc.tables[1].columns, widths):
            column.width = width
        for row in doc.tables[1].rows:
            for cell, width in zip(row.cells, widths):
                cell.width = width
                for edge in ['top', 'bottom']:
                    cell._tc.tcPr.find(qn('w:tcMar')).find(qn('w:' + edge)).set(qn('w:w'), '20')
        doc.sections[3].top_margin = doc.sections[3].bottom_margin = Mm(10)
        for paragraph in doc.paragraphs:
            if paragraph.text.startswith('Notes. Predicted effects'):
                paragraph.paragraph_format.space_before = Pt(0)
            elif paragraph.text == 'Supporting information':
                paragraph.paragraph_format.space_before = Pt(3)
            elif paragraph.text.startswith(('Survey data, metadata', 'Use of AI tools.')):
                paragraph.paragraph_format.space_after = Pt(2)
    doc.core_properties.author = '' if args.submission_final else 'Arran report author'
    doc.core_properties.title = args.title
    doc.core_properties.comments = ('' if args.submission_final else
                                  'AI-assisted review draft; author review required; not submitted.')
    output = args.output
    if output.exists():
        raise FileExistsError('Choose a new output path; existing documents are preserved')
    doc.save(output)
    proof = base.embed_fonts(output)
    print(json.dumps({'docx':str(output), 'source_sha256':hashlib.sha256(source.encode()).hexdigest(),
                      'font_proof':proof, 'figures':2, 'editable_tables':2}, indent=2))


if __name__ == '__main__':
    main()
