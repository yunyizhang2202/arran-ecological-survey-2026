"""Promote the frozen L27A checkpoint under the PACKAGE-AND-QA instruction.

The historical checkpoint/gate files are never rewritten. Uses v6 solely for
styles, unchanged reference metadata and history. Workbook values are authored
with Artifact Tool; ZIP/XML splicing retains original native workbook features.
"""
from pathlib import Path
import argparse, csv, io, json, hashlib, zipfile, shutil, re, math, os, subprocess, tempfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
import openpyxl  # read-only validation; never used for workbook authoring
import fitz
from fontTools.ttLib import TTCollection
from fontTools import subset
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer
from pypdf import PdfReader,PdfWriter

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'results/report_preparation/L27A_staging_2026-11-27/source'
BASE='2afd1f199191fc9917d6cec2f67debc5ed73043e'
MH='170c2eaf8ca2ce6bec2d15bcf0ffb6999359c64e85237c12ef4fedcc58f1170b'
V6='667f545d7faaf4d44157e817c2a65e1c6ceb595ba0f54b71674a5117b056344c'
def sha(b):return hashlib.sha256(b).hexdigest()
def csvread(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def csvwrite(p,rows):
    with p.open('w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def jsonwrite(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def patch_native_xlsx(original,authored,values,heights,destination):
    """Replace only 234 cell-value elements and affected row heights."""
    old=openpyxl.load_workbook(original,data_only=False)
    new=openpyxl.load_workbook(authored,data_only=False)
    changes={}; count=0
    for i,s in enumerate(old,1):
        wanted=values[s.title]
        assert s.max_row==len(wanted) and s.max_column==len(wanted[0])
        for ri,row in enumerate(wanted,1):
            for ci,v in enumerate(row,1):
                assert new[s.title].cell(ri,ci).value==v,(s.title,ri,ci)
                c=s.cell(ri,ci)
                if c.value!=v:changes.setdefault(i,{})[c.coordinate]=v;count+=1
    assert count==234
    with zipfile.ZipFile(original)as z,zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED)as out:
        for item in z.infolist():
            b=z.read(item.filename)
            m=re.fullmatch(r'xl/worksheets/sheet(\d+)\.xml',item.filename)
            if m and int(m[1])in changes:
                i=int(m[1]);s=old.worksheets[i-1];txt=b.decode()
                for coord,v in changes[i].items():
                    pattern=r'<(?:x:)?c\b[^>]*\br="'+coord+r'"[^>]*(?:/>|>.*?</(?:x:)?c>)'
                    matches=list(re.finditer(pattern,txt));assert len(matches)==1,coord
                    oldc=matches[0].group();op=oldc.split('>')[0].rstrip('/')
                    op=re.sub(r'\s+t="[^"]*"','',op)
                    ns='x:' if oldc.startswith('<x:') else ''
                    cell=op+' t="inlineStr"><'+ns+'is><'+ns+'t xml:space="preserve">'+escape(str(v))+'</'+ns+'t></'+ns+'is></'+ns+'c>'
                    txt=txt[:matches[0].start()]+cell+txt[matches[0].end():]
                for row,height in heights[s.title].items():
                    pattern=r'<(?:x:)?row\b[^>]*\br="'+row+r'"[^>]*>'
                    match=re.search(pattern,txt);assert match
                    tag=re.sub(r'\s+(?:ht|customHeight)="[^"]*"','',match.group())
                    tag=tag[:-1]+f' ht="{height}" customHeight="1">'
                    txt=txt[:match.start()]+tag+txt[match.end():]
                b=txt.encode()
            out.writestr(item,b)
    final=openpyxl.load_workbook(destination,data_only=False)
    assert final.sheetnames==old.sheetnames
    for s in old:
        t=final[s.title]
        for row in s:
            for c in row:
                assert t[c.coordinate].value==values[s.title][c.row-1][c.column-1]
                assert t[c.coordinate]._style==c._style
                assert t[c.coordinate].number_format==c.number_format
        assert t.freeze_panes==s.freeze_panes and t.auto_filter.ref==s.auto_filter.ref
        assert {k:dict(v) for k,v in t.column_dimensions.items()}=={k:dict(v)for k,v in s.column_dimensions.items()}
    with zipfile.ZipFile(original)as a,zipfile.ZipFile(destination)as b:
        untouched=[n for n in a.namelist()if not re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n)]
        assert all(a.read(n)==b.read(n)for n in untouched)
    return dict(changed_values=count,cell_styles_preserved=True,columns_panes_filters_preserved=True,
                unaffected_archive_parts_identical=len(untouched),affected_rows_height_adjusted=sum(len(v)for v in heights.values()))

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--work',required=True,type=Path)
p.add_argument('--font-dir',type=Path,default=Path.home()/'.local/share/fonts/ArranCoreFonts')
args=p.parse_args();work=args.work;out=work/'release/Arran_Literature_Evidence';out.mkdir(parents=True,exist_ok=True)
check=json.loads((SOURCE/'alignment_checkpoint_manifest_2026-11-27.json').read_text())
assert sha((SOURCE/'alignment_checkpoint_manifest_2026-11-27.json').read_bytes())==MH
for x in check['artifacts']:assert sha((SOURCE/x['filename']).read_bytes())==x['sha256']
v6=work/'originals/Arran_Literature_Evidence_Pack_2026-11-25.zip';assert sha(v6.read_bytes())==V6
with zipfile.ZipFile(v6)as z:
    assert z.testzip()is None
    historical=out/'history/2026-11-27_before_package_and_qa'
    for n in z.namelist():
        rel=Path(n).relative_to('Arran_Literature_Evidence');dest=historical/rel
        if n.endswith('/'):continue
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(n))
    basefiles={Path(n).name:z.read(n)for n in z.namelist()if n.count('/')==1}
source_dir=out/'source_checkpoint';source_dir.mkdir(exist_ok=True)
for f in SOURCE.iterdir():shutil.copy2(f,source_dir/f.name)
book=json.loads((SOURCE/'aligned_evidence_workbook_content_2026-11-27.json').read_text())
sheets=book['sheets']
# Retain the additional bibliography fields not displayed in the 16-column workbook.
mapping={
 '文献证据':('evidence.csv',['id','theme','priority','year','verification','region_design','findings','limits_applicability','report_section','supported_claim','read_sections','doi','url','citation','metadata_verification','recheck_2026_11_27']),
 '论点对应':('claim_matrix.csv',None),'两地策略':('strategy_matrix.csv',None),
 '访问作用路径':('access_pathways.csv',None),'写作准备':('writing_preparation.csv',None),
 '本地证据入口':('local_evidence_register.csv',None),
 '机制与反证':('mechanism_response_matrix_2026-11-27.csv','mechanism_counterevidence_2026-11-27.csv'),
 '方案受体影响':('site_receptor_impact_matrix_2026-11-27.csv','scenario_receptor_impacts_2026-11-27.csv'),
 '焦点动物用途':('focal_animal_ecology_status_2026-11-27.csv','focal_animal_roles_2026-11-27.csv')}
aliases={'evidence.csv':'Arran_Evidence_Table_2026-11-25.csv','claim_matrix.csv':'Arran_Claim_Citation_Matrix.csv',
 'strategy_matrix.csv':'Arran_Site_Strategy_Matrix.csv','access_pathways.csv':'Arran_Access_Ecological_Pathways.csv',
 'writing_preparation.csv':'Arran_Writing_Preparation.csv','local_evidence_register.csv':'Arran_Local_Evidence_Register.csv'}
csv_checks={}
for name,(filename,fields)in mapping.items():
    if isinstance(fields,str):records=csvread(SOURCE/fields);headers=list(records[0]);assert [list(x.values())for x in records]==[r[1:]for r in sheets[name]['rows']]
    else:
        records=list(csv.DictReader(io.StringIO(basefiles[filename].decode('utf-8-sig'))));headers=fields or list(records[0])[:len(sheets[name]['headers'])-1]
        assert len(headers)==len(sheets[name]['headers'])-1 and len(records)==len(sheets[name]['rows'])
        for record,row in zip(records,sheets[name]['rows']):record.update(dict(zip(headers,row[1:])))
    csvwrite(out/filename,records);jsonwrite(out/filename.replace('.csv','.json'),records)
    assert [[str(x[h]) for h in headers]for x in records]==[r[1:]for r in sheets[name]['rows']],name
    if filename in aliases:shutil.copy2(out/filename,out/aliases[filename])
    csv_checks[name]=len(records)
for n in ['Arran_References.bib','Arran_References.ris','Arran_References.md','Notion_Reference_Links_R43_R50.json','Notion_Reference_Links_R38_R42.json']:
    (out/n).write_bytes(basefiles[n])
for n in ['alignment_delta_2026-11-27.csv','D27_evidence_crosswalk_2026-11-27.csv','recommendation_brief_2026-11-27_ZH.md']:
    shutil.copy2(SOURCE/n,out/n)
release_metadata=dict(stage='PACKAGE-AND-QA',input_main=BASE,source_checkpoint=check['checkpoint_id'],
    source_checkpoint_manifest_sha256=MH,historical_v6_sha256=V6,
    authorization='Current Notion dispatch explicitly assigns all packaging to D27B and supersedes the earlier gate.',
    authorization_page='https://app.notion.com/p/3f7eb78828a5817fb69ccc2c48f08ace',
    historical_false_values_retained=True,formal_report_body_written=False)
jsonwrite(out/'aligned_evidence_workbook_content_2026-11-27.json',dict(metadata=release_metadata,source_checkpoint_metadata=book['metadata'],sheets=sheets))
if not (work/'artifact_authored_values.xlsx').exists():
    original=openpyxl.load_workbook(work/'originals/Arran_Evidence_Table_2026-11-25.xlsx');values={};heights={}
    for s in original:
        matrix=[sheets[s.title]['headers'][1:]]+[r[1:]for r in sheets[s.title]['rows']];affected=set()
        for ri,row in enumerate(matrix,1):
            for ci,v in enumerate(row,1):
                old=s.cell(ri,ci).value
                if (''if old is None else str(old))==v:matrix[ri-1][ci-1]=old
                else:affected.add(ri)
        values[s.title]=matrix;heights[s.title]={}
        for ri in affected:
            lines=1
            for ci,v in enumerate(matrix[ri-1],1):
                width=s.column_dimensions[s.cell(ri,ci).column_letter].width or 13
                lines=max(lines,sum(max(1,math.ceil(sum(2 if ord(k)>255 else 1 for k in seg)/(width*.88)))for seg in str(v or '').split('\n')))
            heights[s.title][ri]=min(409.5,max(s.row_dimensions[ri].height or 15,lines*13+6))
    jsonwrite(work/'workbook_values.json',values);jsonwrite(work/'row_heights.json',heights)
    with tempfile.TemporaryDirectory(prefix='arran_artifact_')as tmp:
        tmp=Path(tmp);(tmp/'node_modules').symlink_to(os.environ['CODEX_PRIMARY_RUNTIME_NODE_MODULES'])
        shutil.copy2(ROOT/'scripts/author_package_workbook.mjs',tmp/'build.mjs')
        subprocess.run([os.environ['CODEX_PRIMARY_RUNTIME_NODE'],str(tmp/'build.mjs'),str(work)],cwd=tmp,check=True)
values=json.loads((work/'workbook_values.json').read_text());heights=json.loads((work/'row_heights.json').read_text())
xlsxcheck=patch_native_xlsx(work/'originals/Arran_Evidence_Table_2026-11-25.xlsx',work/'artifact_authored_values.xlsx',values,heights,out/'Arran_Evidence_Table_2026-11-25.xlsx')

outline=(SOURCE/'working_outline_2026-11-27_ZH.md').read_text()
outline=outline.replace('阶段ALIGN-AND-RECOMMEND。非正式正文；保留两页提纲的内容结构，当前未排版/替换PDF，不声称实测两页。','阶段PACKAGE-AND-QA。非正式正文；L27A内容现由D27B排为两页并验收；原内容检查点保留。')
outline=outline.replace('本轮实际内容交付为Notion附件，原ZIPv6/Excelv4/综述v5/交接v5/提纲PDFv0尚未替换。','当前交付由D27B统一生成；输入为文献v6＋L27A检查点，实际同一文件版本见保存回执。')
(out/'outline_selected_2026-11-27_ZH.md').write_text(outline)
review='# Arran 当前证据综述｜PACKAGE-AND-QA\n\n输入：2afd1f1接续、历史文献v6及L27A checkpoint-1；研究判断以本版为准。原始数据、地图和checkpoint原字节保留。\n\n'+(SOURCE/'evidence_review_alignment_2026-11-27_ZH.md').read_text()+'\n\n'+(SOURCE/'recommendation_brief_2026-11-27_ZH.md').read_text()+'\n\n## 文件状态与历史\n\n本轮D27B已从冻结内容生成当前九表Excel、核心CSV/JSON、两页提纲与联合审阅件；实际保存版本见library_save_receipts.json。L27A原文关于环境/封装待完成的段落仅为source_checkpoint内的历史交付状态。完整v6内容保存在history/2026-11-27_before_package_and_qa/，不作为另一套当前结论。R43仍仅摘要；无新文献或正式正文。\n'
(out/'Arran_Evidence_Review_ZH_2026-11-25.md').write_text(review)
(out/'Arran_Handoff_2026-11-25.md').write_text('# Arran 当前交接｜D27B PACKAGE-AND-QA\n\n本轮接续main '+BASE+'，按新指挥由数据端从历史v6及L27A checkpoint-1统一封装；此前等文献先交ZIP的依赖已撤销，原历史manifest/preflight不改。\n\n当前内容：50来源、29论点、12旧情景、4访问路径、11写作准备、26本地入口、10链、18影响、6焦点。九表值/CSV/JSON逐值校验；原234单元格变化为对齐修订，不是新增调查结果。Excel保留九表/表头/单元样式/列宽/筛选/冻结；仅受影响行高度增加以显示更新文本。\n\n建议：两地保留开放/湿地、既有木本和通行；South S12/S13仅为可撤回局部小试的暂定优先入口，整地首选不足以区分。Camera1在两地外、源North保留；Camera2名义North界外3.55m且误差未知，不能排除使用；Camera3未知。\n\n两页中文提纲、四页联合预览和当前CSV/JSON/Excel均为工作材料。共同工作目标为分析假设，非业主承诺；没有正式正文、原音频/图像重鉴或新生物分析。R43摘要范围、三条鸟蝠问题及最后学校源核查26日16:15保留。\n\n实际五项文件保存结果及ZIP版本见library_save_receipts.json、promotion_manifest.json和Notion D27B回执；无版本保存成功前不预报。原v6历史及11源附件保留，旧L27A/D27A受阻记录不改。下一步由L27B核联合预览内容一致性，再交协调验收；是否起草由用户决定。\n')

# Chinese font subset retains original glyph IDs to avoid CFF text/glyph mismatch.
fontdir=work/'fonts';fontdir.mkdir(exist_ok=True)
font=TTCollection('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').fonts[2]
opts=subset.Options(retain_gids=True);sub=subset.Subsetter(options=opts);sub.populate(text=outline+'第页Arran工作提纲');sub.subset(font);font.save(fontdir/'NotoSC.otf')
css="""@font-face{font-family:SC;src:url('NotoSC.otf')}body{font-family:SC;font-size:10.5pt;line-height:1.34;color:#1d3036}h1{font-size:17pt;margin:0 0 8pt}h2{font-size:12pt;margin:8pt 0 4pt}p{margin:0 0 4pt}b{font-weight:normal} .meta{font-size:9pt;color:#53615f}"""
def html(lines):
    elements=[]
    for line in lines:
        if not line.strip():continue
        tag='h1'if line.startswith('# ')else'h2'if line.startswith('## ')else'p'
        s=line.removeprefix('## ').removeprefix('# ')
        elements.append(f'<{tag}>'+escape(s)+'</'+tag+'>')
    return '<html><body>'+''.join(elements)+'</body></html>'
lines=outline.splitlines();split=next(i for i,l in enumerate(lines)if l.startswith('## Discussion(i)'))
doc=fitz.open(); scales=[]
for idx,part in enumerate([lines[:split],lines[split:]],1):
    page=doc.new_page(width=A4[0],height=A4[1]);spare,scale=page.insert_htmlbox(fitz.Rect(36,30,A4[0]-36,A4[1]-42),html(part),css=css,archive=fitz.Archive(str(fontdir)),scale_low=1)
    assert spare>=0 and scale==1,(idx,spare,scale)
    page.insert_font(fontname='TNR',fontfile=str(args.font_dir/'Times.TTF'))
    page.insert_text((36,A4[1]-20),f'Arran | Working outline | {idx}/2',fontsize=8,fontname='TNR')
    scales.append(scale)
doc.save(out/'Arran_Working_Outline_2026-11-27_ZH.pdf',garbage=4,deflate=True)
assert len(PdfReader(out/'Arran_Working_Outline_2026-11-27_ZH.pdf').pages)==2

# English compact table translates the already frozen recommendation, no new ranking.
for name,file in [('TNR','Times.TTF'),('TNRB','Timesbd.TTF')]:pdfmetrics.registerFont(TTFont(name,str(args.font_dir/file)))
body=ParagraphStyle('body',fontName='TNR',fontSize=10,leading=12.2)
bold=ParagraphStyle('bold',parent=body,fontName='TNRB');head=ParagraphStyle('title',parent=bold,fontSize=17,leading=20)
P=lambda s,st=body:Paragraph(escape(s).replace('\n','<br/>'),st)
table_rows=[
 ('N-0','Retain existing open/wet and N13 woody features; keep a low-intervention reference.','N17/TN10; N13/TN07; A27-03/04','Track composition, height structure, woody condition and access. Adjust if erosion or target-resource loss persists.','R01/04/13-15'),
 ('N-1','Conditional small woody-regeneration trial only where open/wet resources and access remain compatible.','N13; N17; A27-01/02 are surrounding/unlocated context.','Compare marked seedling survival, height and shoot damage with a concurrent reference. Relocate/stop expansion if establishment fails or existing resources/access suffer.','R05-07/11/12/46/47'),
 ('N-2','Support open/wet mosaics and compatible existing woody features; targeted management responds to actual damage.','N03/TN02; N14/TN08; N17/TN10; A27-03/04','Track open structure, wet vegetation and bare ground. No blanket bracken removal or undiagnosed water engineering.','R08-10/13-15/29/30'),
 ('S-0','Retain existing open/wet and woody features; maintain entry/access and a reference.','S05/S29/S43; S33/TN31','Track habitat/ground condition, woody features and new detours. Adjust specific persistent damage.','R01/04/13-15'),
 ('S-1','S12/S13 are provisional first candidates for a reversible local regeneration trial, subject to site compatibility.','S12/TN19; S13/TN20; S53/TN47 garden confound','Confirm an in-plot native seedling/seed-source opportunity, compatible open/wet resources and maintainable access. Stop expansion if less damage yields no establishment gain or other resources suffer.','R05-07/11/12/41/42'),
 ('S-2','Support wet/open mosaics while retaining compatible woody opportunities. Rhododendron action requires identity/threat confirmation.','S05/S29/S43; S33; A27-03/07','Track target communities and ground condition. Review/stop if clearance harms resources or fails to restore the target community.','R09/10/13-15/43')]
compact=[dict(zip(['scenario_id','current_action','local_sources','success_adjust_stop','references'],x))for x in table_rows]
csvwrite(out/'joint_review_scenario_summary_2026-11-27.csv',compact)
story=[P('Arran | Current scenario comparison',head),Spacer(1,6),P('Working objective: retain existing semi-natural open/wet and woody receptors, support suitable self-sustaining native recovery, and keep maintenance/public access feasible. This is a report analysis assumption.',body),Spacer(1,10)]
grid=[[P('Scenario',bold),P('Current action / evidence',bold),P('Success and adjustment / stop',bold)]]
for sid,action,local,trigger,refs in table_rows:grid.append([P(sid,bold),P(action+'\nSources: '+local+'\n'+refs),P(trigger)])
t=Table(grid,colWidths=[55,231,237]);t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e4ece8')),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#bdcac4')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story +=[t,Spacer(1,10),P('Site conclusion: South S12/S13 is a provisional local trial entry point, not a whole-plot winner. Whole-plot priority remains unresolved. The minimum choice-changing check is one comparable, compatible in-plot regeneration opportunity at each site; a better North opportunity or no compatible South position reverses trial priority.',body),Spacer(1,6),P('Camera1 is outside both supplied plots (North 347.06 m; South 89.34 m), retaining its North source label. Camera2 is nominally 3.55 m outside North with unknown field error; this does not exclude plot use. N13 functional links are unproven. Bird stations are observer positions. No whole-slope tree expansion, fixed deer target, uniform grazing cessation or blanket clearance is supported. R43 remains abstract-only.',body)]
summary=out/'scenario_summary_page_2026-11-27.pdf';SimpleDocTemplate(str(summary),pagesize=A4,leftMargin=36,rightMargin=36,topMargin=30,bottomMargin=30,invariant=1).build(story)
assert len(PdfReader(summary).pages)==1
joint=PdfWriter();map_paths=['mapping/report_candidates/exports/C1_Habitat_Evidence.pdf','mapping/report_candidates/exports/C2_Management_Access.pdf','results/report_preparation/Arran_Animal_Baseline_Review_2026-11-27.pdf']
for path in map_paths:joint.append(ROOT/path)
joint.append(summary);joint.add_metadata({'/Title':'Arran joint evidence and recommendation review','/Author':'Arran project'})
with(out/'Arran_Joint_Review_2026-11-27.pdf').open('wb')as f:joint.write(f)
assert len(PdfReader(out/'Arran_Joint_Review_2026-11-27.pdf').pages)==4
for n,path in enumerate(map_paths):assert PdfReader(out/'Arran_Joint_Review_2026-11-27.pdf').pages[n].mediabox==PdfReader(ROOT/path).pages[0].mediabox
jsonwrite(out/'promotion_manifest.json',dict(**release_metadata,workbook_checks=xlsxcheck,sheet_rows=csv_checks,outline_pages=2,joint_pages=4,source_page_dimensions_preserved=True,library_save_receipts='Saved after artifact verification; see library_save_receipts.json',source_files={x.name:sha(x.read_bytes())for x in source_dir.iterdir()}))
(out/'README.md').write_text('# Arran current evidence and recommendations\n\nCurrent release: PACKAGE-AND-QA; D27B promotes the frozen L27A checkpoint with explicit new authorization. Start with Arran_Joint_Review_2026-11-27.pdf, the two-page Chinese outline, recommendation_brief_2026-11-27_ZH.md and the current 18-row receptor matrix. These are working materials; no report body has been started.\n\n50 references, nine aligned sheet tables, 10 mechanism chains, 18 receptor rows and six focal entries. BibTeX/RIS are retained unchanged from v6; R43 remains abstract-only. Workbook headers/styles/column layout/panes/filters retained; only234 changed cell values and affected row heights differ.\n\nsource_checkpoint/ holds the eleven original attachment bytes. Its old false dependency/state values describe the original handoff and are superseded for this release by promotion_manifest.json and the PACKAGE-AND-QA dispatch. Original v6 files and earlier history remain under history/2026-11-27_before_package_and_qa/. They are historical, not a second current version.\n\nExact same-identity save results are in library_save_receipts.json; ZIP own receipt/hash is recorded in the repository snapshot and Notion D27B to avoid self-referential hashes.\n')
print(json.dumps(dict(out=str(out),workbook=xlsxcheck,outline_pages=2,joint_pages=4),indent=2))
