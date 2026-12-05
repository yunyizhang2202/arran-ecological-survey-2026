"""Format an accepted Markdown draft without generating or rewriting its prose.

Usage: PRIMARY_PYTHON scripts/format_methods_results_draft.py draft.md [--references refs.md]
Output DOCX is next to draft.md. Use the documents renderer for the delivery PDF.
Figures 1/2 and editable Table 1 are reused as a display section; Table 2 belongs
to the later Discussion and is not inserted. Full font files are not distributed.
"""
from pathlib import Path
import argparse,copy,hashlib,json,re,uuid,zipfile
from lxml import etree as ET
from docx import Document
from docx.shared import Inches,Pt,Mm,RGBColor
from docx.enum.section import WD_SECTION,WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
FONTROOT=Path.home()/'.local/share/fonts/ArranCoreFonts'
LATIN_NAMES=['Anthus pratensis','Saxicola rubicola','Aquila chrysaetos','Numenius arquata','Nyctalus leisleri','Pipistrellus pipistrellus','Plecotus auritus','Athalia rosae','Dytiscus marginalis','Rhododendron','Molinia','Sphagnum']
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
REL='http://schemas.openxmlformats.org/package/2006/relationships'

def set_font(element):
    rf=element.find(qn('w:rFonts'))
    if rf is None:rf=OxmlElement('w:rFonts');element.insert(0,rf)
    for k in list(rf.attrib):
        if 'Theme' in k:del rf.attrib[k]
    for key in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+key),'Times New Roman')

def inline(p,text,size=None):
    # Author-year citations remain normal body text. Parse only basic Markdown.
    tokens=re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\(https?://[^)]+\))',text)
    for tok in tokens:
        if not tok:continue
        if re.fullmatch(r'\[[^\]]+\]\(https?://[^)]+\)',tok):
            label,url=re.match(r'\[([^\]]+)\]\((.+)\)',tok).groups()
            rel=p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
            link=OxmlElement('w:hyperlink');link.set(qn('r:id'),rel);run=OxmlElement('w:r');pr=OxmlElement('w:rPr');set_font(pr)
            run.append(pr);t=OxmlElement('w:t');t.text=label;run.append(t);link.append(run);p._p.append(link)
            continue
        bold=tok.startswith('**');italic=tok.startswith('*')and not bold
        value=tok[2:-2]if bold else tok[1:-1]if italic or tok.startswith('`')else tok
        # The genuine core font lacks U+2010; use its ordinary hyphen glyph in
        # display only. Keep the archived Markdown/BibTeX source bytes unchanged.
        value=value.replace('\u2010','-')
        pieces=re.split('('+'|'.join(re.escape(x)for x in LATIN_NAMES)+')',value)
        for piece in pieces:
            if not piece:continue
            run=p.add_run(piece);run.bold=True if bold else None;run.italic=True if italic or piece in LATIN_NAMES else None;run.font.name='Times New Roman';set_font(run._r.get_or_add_rPr())
            if size:run.font.size=Pt(size)

def add_md(doc,text,references=False):
    blocks=re.split(r'\n\s*\n',text.strip())
    for block in blocks:
        block=block.strip()
        if not block or block=='---':continue
        if block.startswith('#'):
            m=re.match(r'^(#{1,6})\s+(.+)$',block)
            if m:
                label=m.group(2);level=min(len(m.group(1)),3)
                if label.lower().startswith('references'):references=True
                if level==1 and label.lower()not in ['methods','results']and not references:
                    p=doc.add_paragraph(style='Title')
                else:p=doc.add_paragraph(style='Heading '+str(level))
                if label.lower().startswith('references'):p.paragraph_format.page_break_before=True
                inline(p,label);continue
        if block.startswith('|'):
            lines=[x for x in block.splitlines()if x.startswith('|')]
            parsed=[[c.strip()for c in line.strip('|').split('|')]for line in lines if not re.fullmatch(r'[| :\-]+',line)]
            table=doc.add_table(rows=0,cols=len(parsed[0]));table.autofit=True
            for ri,vals in enumerate(parsed):
                row=table.add_row()
                for cell,value in zip(row.cells,vals):inline(cell.paragraphs[0],value,size=10.5)
                if ri==0:
                    tr=OxmlElement('w:tblHeader');row._tr.get_or_add_trPr().append(tr)
                    for cell in row.cells:
                        for run in cell.paragraphs[0].runs:run.bold=True
            continue
        if re.match(r'^[-*] ',block):
            for line in block.splitlines():
                p=doc.add_paragraph(style='List Bullet');inline(p,re.sub(r'^[-*] ','',line))
            continue
        p=doc.add_paragraph(style='Bibliography'if references else'Normal');inline(p,' '.join(block.splitlines()))

def embed_fonts(path):
    with zipfile.ZipFile(path)as z:parts={n:z.read(n)for n in z.namelist()}
    ft=ET.fromstring(parts['word/fontTable.xml'])
    item=next((x for x in ft if x.get('{'+W+'}name')=='Times New Roman'),None)
    if item is None:item=ET.SubElement(ft,'{'+W+'}font',{'{'+W+'}name':'Times New Roman'})
    rels=ET.Element('{'+REL+'}Relationships');proof=[]
    expected=json.loads((ROOT/'mapping/report_candidates/font_identity.json').read_text())['fonts']
    expected={x['file'].lower():x for x in expected}
    for tag,name in [('embedRegular','Times.TTF'),('embedBold','Timesbd.TTF'),('embedItalic','Timesi.TTF'),('embedBoldItalic','Timesbi.TTF')]:
        file=next(p for p in FONTROOT.iterdir()if p.name.lower()==name.lower());raw=file.read_bytes();font=TTFont(file)
        digest=hashlib.sha256(raw).hexdigest();assert digest==expected[name.lower()]['sha256']and font['OS/2'].fsType==0
        key=uuid.uuid5(uuid.NAMESPACE_URL,'arran-manuscript-'+name);mask=key.bytes[::-1];b=bytearray(raw)
        for i in range(32):b[i]^=mask[i%16]
        target='fonts/'+name+'.odttf';parts['word/'+target]=bytes(b);rid='TNR'+tag
        for old in item.findall('{'+W+'}'+tag):item.remove(old)
        ET.SubElement(item,'{'+W+'}'+tag,{'{'+R+'}id':rid,'{'+W+'}fontKey':'{'+str(key).upper()+'}','{'+W+'}subsetted':'false'})
        ET.SubElement(rels,'{'+REL+'}Relationship',{'Id':rid,'Type':R+'/font','Target':target})
        proof.append({'postscript_name':font['name'].getDebugName(6),'sha256':digest})
    parts['word/fontTable.xml']=ET.tostring(ft,encoding='utf-8',xml_declaration=True)
    parts['word/_rels/fontTable.xml.rels']=ET.tostring(rels,encoding='utf-8',xml_declaration=True)
    ct=ET.fromstring(parts['[Content_Types].xml']);ns='http://schemas.openxmlformats.org/package/2006/content-types'
    if not any(x.get('Extension')=='odttf'for x in ct):ET.SubElement(ct,'{'+ns+'}Default',{'Extension':'odttf','ContentType':'application/vnd.openxmlformats-officedocument.obfuscatedFont'})
    parts['[Content_Types].xml']=ET.tostring(ct,encoding='utf-8',xml_declaration=True)
    settings=ET.fromstring(parts['word/settings.xml'])
    if settings.find('{'+W+'}embedTrueTypeFonts')is None:ET.SubElement(settings,'{'+W+'}embedTrueTypeFonts')
    parts['word/settings.xml']=ET.tostring(settings,encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED)as z:
        for n,b in parts.items():z.writestr(n,b)
    return proof

def setup(doc):
    s=doc.sections[0];s.page_width=Inches(8.5);s.page_height=Inches(11)
    s.left_margin=s.right_margin=Inches(.9);s.top_margin=s.bottom_margin=Inches(.8)
    s.header_distance=s.footer_distance=Inches(.35)
    for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Caption','Header','Footer','List Bullet','Bibliography']:
        if name not in doc.styles:doc.styles.add_style(name,1)
        style=doc.styles[name];style.font.name='Times New Roman';style.font.size=Pt(12);style.font.color.rgb=RGBColor(0,0,0);set_font(style.element.get_or_add_rPr())
        f=style.paragraph_format;f.line_spacing=1.1;f.space_before=Pt(0);f.space_after=Pt(6)
    doc.styles['Title'].font.size=Pt(18);doc.styles['Title'].font.bold=True
    for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):border.set(qn('w:val'),'nil')
    for name,size in [('Heading 1',15),('Heading 2',13),('Heading 3',12)]:
        st=doc.styles[name];st.font.size=Pt(size);st.font.bold=True;st.paragraph_format.keep_with_next=True;st.paragraph_format.space_before=Pt(12)
    doc.styles['Caption'].font.size=Pt(10.5);doc.styles['Caption'].font.bold=False;doc.styles['Caption'].font.italic=False;doc.styles['Caption'].paragraph_format.line_spacing=1
    doc.styles['Bibliography'].font.size=Pt(10.5);doc.styles['Bibliography'].paragraph_format.line_spacing=1
    for name in ['Header','Footer']:doc.styles[name].font.size=Pt(9)
    head=s.header.paragraphs[0];head.style=doc.styles['Header'];inline(head,'Arran ecological survey — Methods and Results review draft',size=9)
    foot=s.footer.paragraphs[0];foot.style=doc.styles['Footer'];foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)

def add_exhibits(doc):
    caps=(ROOT/'report/manuscript_setup/captions_EN.md').read_text()
    for number,name in [(1,'C1_Habitat_Evidence'),(2,'C2_Management_Access')]:
        doc.add_page_break();doc.add_heading('Figure '+str(number),level=1)
        p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(4)
        p.add_run().add_picture(str(ROOT/'mapping/report_candidates/exports'/(name+'.png')),width=Mm(170))
        cap=next(x for x in caps.split('\n\n')if x.startswith('Figure '+str(number)+'.'))
        p=doc.add_paragraph(style='Caption');inline(p,cap,size=10.5)
    section=doc.add_section(WD_SECTION.NEW_PAGE);section.orientation=WD_ORIENT.LANDSCAPE;section.page_width=Inches(11);section.page_height=Inches(8.5)
    section.left_margin=section.right_margin=Inches(.65);section.top_margin=section.bottom_margin=Inches(.5)
    doc.add_heading('Table 1 Survey methods and recording units',level=1)
    original=Document(ROOT/'report/manuscript_setup/T1_survey_methods.docx');tbl=copy.deepcopy(original.tables[0]._tbl)
    doc._body._body.insert(-1,tbl)
    # Current wording in this draft copy only. Retain the earlier source DOCX.
    from docx.table import Table
    table=Table(tbl,doc._body)
    for row in table.rows:
        if row.cells[0].text=='Bird acoustics':
            cell=row.cells[3];cell.text='27 events have taxon rows; five are NA. Three periods are classified as recording-data unavailable; two have unresolved missing results, with individual causes unconfirmed.'
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(0)
                for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(10.5)
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=1
    note=original.paragraphs[-1].text;p=doc.add_paragraph();p.paragraph_format.space_before=Pt(7);p.paragraph_format.line_spacing=1;inline(p,note,size=10)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('markdown',type=Path);parser.add_argument('--references',type=Path);parser.add_argument('--no-exhibits',action='store_true');args=parser.parse_args()
    source=args.markdown.read_text();doc=Document();setup(doc)
    if '\n# Methods\n' in source:
        # The archived source keeps its technical handoff preamble. The readable
        # manuscript carries only the AI/scope statement, without dispatch/hash.
        doc.add_paragraph('Arran ecological survey: Methods and Results','Title')
        p=doc.add_paragraph();inline(p,'AI-assisted review draft, 5 December 2026. Methods and Results only; author review required.',size=10.5)
        content='# Methods\n'+source.split('\n# Methods\n',1)[1]
    else:content=source
    add_md(doc,content)
    if args.references:
        doc.add_heading('References cited',level=1);add_md(doc,args.references.read_text(),references=True)
    if not args.no_exhibits:add_exhibits(doc)
    doc.core_properties.author='Arran report author';doc.core_properties.title='Arran ecological survey: Methods and Results';doc.core_properties.comments='AI-assisted review draft; author review required.'
    path=args.markdown.with_suffix('.docx');doc.save(path);proof=embed_fonts(path)
    print(json.dumps({'docx':str(path),'font_proof':proof,'source_sha256':hashlib.sha256(source.encode()).hexdigest()},indent=2))

if __name__=='__main__':main()
