"""D28: two editable manuscript tables from accepted outputs, no analysis rerun."""
from pathlib import Path
import csv,json,hashlib,zipfile,uuid,copy,math,re
from lxml import etree as ET
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'report/manuscript_setup';OUT.mkdir(exist_ok=True)
BASE='72fdee9ef000c2dbe86bd860ea0163c417da2989'
FONTS=Path.home()/'.local/share/fonts/ArranCoreFonts'
def read(p):
    with (ROOT/p).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
effort={x['method']:x for x in read('mapping/management_and_coverage/tables/method_effort_and_completeness.csv')}
assert {k:int(v['source_records'])for k,v in effort.items()}=={'vegetation':75,'insect_sweep':75,'moth_trap':2,'bird_point_count':12,'acoustic':53,'camera':9,'pond_dip':9,'kick_sample':2,'bog_phase1':7}
bird={x['method']:x for x in read('results/current/birds_bats/method_summary.csv')}
assert bird['audio_bird']['defined_events']=='32'and bird['audio_bat']['defined_events']=='21'
assert bird['audio_bird']['NA_or_blank_only_events']=='5'
assert effort['acoustic']['records_with_recording_data_unavailable']=='3'and effort['acoustic']['records_with_prior_entry_omission']=='2'
assert effort['camera']['records_with_missing_or_unknown_results']=='2'
assert len(read('results/current/vegetation/occurrences.csv'))==368
assert len(read('results/current/bog/phase1_vegetation_occurrences.csv'))==38
moths=read('results/current/insect/moth_event_summary.csv')
assert {x['site']:float(x['recorded_quantity'])for x in moths}=={'NS':104.0,'SS':23.0}
photos=read('results/current/mammal/event_taxon_photo_summary.csv')
assert sum(int(x['table_referenced_photos'])for x in photos)==19
animals={x['evidence_id']:x for x in read('results/report_preparation/animal_evidence_register_2026-11-27.csv')}
assert animals['A27-03']['source_reference_count']=='5'and animals['A27-02']['source_reference_count']=='3'
scenarios=read('report/references/snapshot_2026-11-27/joint_review_scenario_summary_2026-11-27.csv')
impacts=read('report/references/snapshot_2026-11-27/site_receptor_impact_matrix_2026-11-27.csv')
assert len(scenarios)==6 and len(impacts)==18
assert all(x['monitoring_indicators']and x['adjust_or_withdraw_trigger']for x in impacts)

t1=[
 ['Vegetation','75 numeric positions: 21 North, 54 South; 73 mapped.','No independent quadrat or transect effort established.','368 occurrence rows; ordinal DAFOR. Positions are not independent quadrats.'],
 ['Terrestrial invertebrates','75 non-moth events: 36 North, 39 South.','Sweep-netting and woodland branch-beating protocols differ.','All events have result rows. South woodland W1-W10 includes an explicit W6 zero; taxonomic ranks are mixed.'],
 ['Moth trapping','Two trap-nights, one per plot.','13-14 September; approximately 12 h per trap is nominal.','Recorded catch: 104 North, 23 South. One night per plot is not replicated slope-level evidence.'],
 ['Bird point counts','12 visits at six stations: three stations per plot.','Ten minutes per visit is nominal; repeat visits are retained.','Meadow pipit: five positive visits at four stations; stonechat: one North visit. These are visit positives, not independent birds.'],
 ['Bird acoustics','32 processing events across both plots.','Scheduled periods are not verified recording hours.','27 events have taxon rows; five are NA: three recording-data unavailable and two known entry omissions.'],
 ['Bat acoustics','21 defined processing events across both plots.','Processing events do not identify independent devices or nights.','Automatic labels occur in the defined events. One positive occurrence has no event definition and remains separate.'],
 ['Camera traps','Three camera IDs; nine camera-date events with North/South source labels.','6.5 nominal camera-days; effective operation unknown.','19 photograph references: 15 deer, three squirrel, one cat. Two events have no table entries, not verified absences.'],
 ['Pond dipping','Nine South sites; six within-site replicates per site.','120 dips per site is the nominal protocol.','Records at all nine sites; replicates are not additional independent sites or a peatland hydrology diagnosis.'],
 ['Stream kick sampling','Two sites, one per plot; six within-site replicates per site.','60 kicks per site is the nominal protocol.','One site has a reported zero, a sampled non-detection rather than zero stream biodiversity.'],
 ['Bog Phase 1 vegetation','Seven South plant sites, separate from the nine pond-dip sites.','Site lists with ordinal abundance; no comparable area-based effort.','38 plant occurrence rows support wet-habitat context; they do not establish boundary extent or habitat condition.']]
t1note='Effective effort is unknown or unverified for these methods; nominal protocols are not validated completed effort. Recording units differ and must not be pooled or used to infer comparable detection rates, density, occupancy or species richness. Automatic labels have not been independently re-identified. Camera1 source coordinates lie outside both plots; Camera2 is nominally near the North boundary with unknown field error; Camera3 remains unresolved. Bird stations locate observers, not birds.'
t2=[
 ['North\nLow intervention','Support retention and a reference.','Retains existing open/wet and woody resources; continuing pressure or succession may still change them.','Track composition, height structure, woody condition and ground damage. Adjust specific persistent loss; retain a reference.','TN07, TN10\nN-0-O/W/H'],
 ['North\nLocal woody support','Conditional small trial.','May improve establishment if browsing is limiting; conversion or protection structures can harm open/wet resources or access.','Confirm a compatible in-plot regeneration opportunity and a concurrent reference. Stop expansion if establishment does not improve or existing resources/access suffer.','TN07, TN10\nN-1-W/O/H'],
 ['North\nOpen and wet protection','Support mosaic retention.','Maintains existing resources; blanket suppression of compatible woody regeneration forgoes opportunities, and broad clearance may harm understorey.','Track target structure and ground condition. Act on diagnosed damage; adjust if target resources deteriorate. No blanket clearance or undiagnosed water engineering.','TN02, TN08, TN10\nN-2-O/H/W'],
 ['South\nLow intervention','Support retention and a reference.','Protects wet/open and existing woody features; persistent browsing or other constraints may leave local regeneration opportunities unrealised.','Track wet/open and woody condition and new detours. Adjust specific continuing damage, keeping a reference.','TN16, TN19, TN20, TN31\nS-0-O/W/H'],
 ['South\nLocal woody support','Provisional first local trial candidate near S12/S13.','May improve native establishment if browsing limits it. Browsing alone does not prove limitation; open/wet conflict, garden influence or poor access may invalidate the choice.','Confirm native regeneration/seed supply, in-plot compatibility and maintainable access. Compare marked survival, shoot damage and height with a reference. Stop expansion if lower damage yields no establishment gain or other resources suffer.','TN19, TN20, TN47\nS-1-W/O/H'],
 ['South\nOpen and wet protection','Support mosaic retention.','Maintains wet/open resources and compatible existing woody features; indiscriminate control can remove useful structure or cause disturbance.','Track target communities and ground condition. Rhododendron action requires identity/threat confirmation. Adjust or stop if clearance harms resources or fails to restore the target community.','TN16, TN29, TN31, TN37\nS-2-O/H/W']]
t2note='Benefits and costs are conditional projections, not measured treatment effects or an assigned significance grade. South S12/S13 is a local trial entry point, not a whole-plot winner; whole-plot preference remains unresolved. One comparable, compatible in-plot regeneration opportunity at each site could reverse trial priority. Surrounding camera records do not establish in-plot use, but being outside a boundary does not rule out an effect pathway. Source codes link the rows to target notes and the full receptor matrix; O, W and H denote open, woody and wet/ground receptors.'

def embed_fonts(path):
    W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';REL='http://schemas.openxmlformats.org/package/2006/relationships'
    with zipfile.ZipFile(path)as z:parts={n:z.read(n)for n in z.namelist()}
    table=ET.fromstring(parts['word/fontTable.xml'])
    item=next((x for x in table if x.get('{'+W+'}name')=='Times New Roman'),None)
    if item is None:item=ET.SubElement(table,'{'+W+'}font',{'{'+W+'}name':'Times New Roman'})
    rel=ET.Element('{'+REL+'}Relationships')
    proof=[]
    for tag,file,rid in [('embedRegular','Times.TTF','TNRRegular'),('embedBold','Timesbd.TTF','TNRBold')]:
        raw=(FONTS/file).read_bytes();font=TTFont(FONTS/file)
        assert font['OS/2'].fsType==0 and 'TimesNewRoman' in font['name'].getDebugName(6)
        key=uuid.uuid5(uuid.NAMESPACE_URL,'arran-manuscript-'+file);mask=key.bytes[::-1];data=bytearray(raw)
        for i in range(32):data[i]^=mask[i%16]
        target='fonts/'+file+'.odttf';parts['word/'+target]=bytes(data)
        ET.SubElement(item,'{'+W+'}'+tag,{'{'+R+'}id':rid,'{'+W+'}fontKey':'{'+str(key).upper()+'}','{'+W+'}subsetted':'false'})
        ET.SubElement(rel,'{'+REL+'}Relationship',{'Id':rid,'Type':R+'/font','Target':target})
        proof.append({'font':font['name'].getDebugName(6),'sha256':hashlib.sha256(raw).hexdigest()})
    parts['word/fontTable.xml']=ET.tostring(table,encoding='utf-8',xml_declaration=True)
    parts['word/_rels/fontTable.xml.rels']=ET.tostring(rel,encoding='utf-8',xml_declaration=True)
    ct=ET.fromstring(parts['[Content_Types].xml']);ns='http://schemas.openxmlformats.org/package/2006/content-types'
    ET.SubElement(ct,'{'+ns+'}Default',{'Extension':'odttf','ContentType':'application/vnd.openxmlformats-officedocument.obfuscatedFont'})
    parts['[Content_Types].xml']=ET.tostring(ct,encoding='utf-8',xml_declaration=True)
    settings=ET.fromstring(parts['word/settings.xml']);ET.SubElement(settings,'{'+W+'}embedTrueTypeFonts');parts['word/settings.xml']=ET.tostring(settings,encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED)as z:
        for n,b in parts.items():z.writestr(n,b)
    return proof

def make_doc(name,title,headers,rows,widths,note):
    doc=Document();sec=doc.sections[0];sec.orientation=WD_ORIENT.LANDSCAPE;sec.page_width=Inches(11);sec.page_height=Inches(8.5)
    sec.left_margin=sec.right_margin=Inches(.65);sec.top_margin=sec.bottom_margin=Inches(.5)
    for style in ['Normal','Title','Caption']:
        s=doc.styles[style];s.font.name='Times New Roman';s.font.size=Pt(10.5);s.font.color.rgb=RGBColor(0,0,0)
        s.paragraph_format.space_after=Pt(0);s.paragraph_format.line_spacing=1.0
    doc.styles['Title'].font.size=Pt(13);doc.styles['Title'].font.bold=True;doc.styles['Title'].paragraph_format.space_after=Pt(7)
    p=doc.add_paragraph();p.paragraph_format.space_after=Pt(7)
    run=p.add_run(title);run.font.name='Times New Roman';run.font.size=Pt(13);run.bold=True
    table=doc.add_table(rows=1,cols=len(headers));table.alignment=WD_TABLE_ALIGNMENT.CENTER;table.autofit=False
    for i,w in enumerate(widths):table.columns[i].width=Inches(w)
    borders=OxmlElement('w:tblBorders')
    for side in ['top','left','bottom','right','insideH','insideV']:
        node=OxmlElement('w:'+side);node.set(qn('w:val'),'single');node.set(qn('w:sz'),'4');node.set(qn('w:color'),'D9D9D9');borders.append(node)
    table._tbl.tblPr.append(borders)
    for ri,values in enumerate([headers]+rows):
        row=table.rows[0]if ri==0 else table.add_row()
        if ri==0:
            repeat=OxmlElement('w:tblHeader');row._tr.get_or_add_trPr().append(repeat)
        keep=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(keep)
        for i,text in enumerate(values):
            cell=row.cells[i];cell.width=Inches(widths[i]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr=cell._tc.get_or_add_tcPr();m=OxmlElement('w:tcMar')
            for side,val in [('top','55'),('bottom','55'),('left','75'),('right','75')]:
                x=OxmlElement('w:'+side);x.set(qn('w:w'),val);x.set(qn('w:type'),'dxa');m.append(x)
            pr.append(m)
            if ri==0:
                sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E6EBED');pr.append(sh)
            p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER if i==0 else WD_ALIGN_PARAGRAPH.LEFT
            run=p.add_run(text);run.font.name='Times New Roman';run.font.size=Pt(10.5);run.bold=ri==0
    p=doc.add_paragraph();p.paragraph_format.space_before=Pt(7);run=p.add_run('Notes. '+note);run.font.size=Pt(10)
    doc.core_properties.title=title;doc.core_properties.author='Arran project';doc.core_properties.comments=''
    path=OUT/name;doc.save(path);proof=embed_fonts(path)
    test=Document(path);assert len(test.tables[0].rows)==len(rows)+1
    assert [[c.text for c in r.cells]for r in test.tables[0].rows]==[headers]+rows
    return proof

fonts=make_doc('T1_survey_methods.docx','Table 1 Survey methods and recording units',
    ['Method','Units and locations','Nominal effort','Principal records and limits'],t1,[1.35,2.1,2.25,4.0],t1note)
make_doc('T2_scenario_tradeoffs.docx','Table 2 Alternatives and receptor tradeoffs',
    ['Plot and alternative','Current advice','Potential benefit and cost','Start adjust or stop','Sources'],t2,[1.15,1.35,2.4,3.5,1.3],t2note)
f1='Figure 1. Habitat evidence for the two study plots near Lochranza, Arran. Solid outlines are the supplied KML plot boundaries. Seven internal units are provisional interpretations with low boundary confidence; mixed and unresolved units have no inferred dominant habitat code. Selected vegetation positions and Bog Phase 1 sites support local habitat interpretation, not the full polygon extent or survey completeness. Unfilled ground is undelineated. Both panels use 1:20,000. The background is Sentinel-2 imagery from 11 September 2026; interpretation also uses dated 2023 and 2025 references. Contains modified Copernicus Sentinel data.'
f2='Figure 2. Management evidence and field access in the two study plots. Solid outlines are the supplied plot boundaries. Evidence points mark source record positions, not intervention areas or a ranking of pressure severity. Adopted core routes are from North Ayrshire Council; AR13 is a road. Triangles A1/A2 mark group-reported field entry, not public access rights or visitor intensity. Stream and access-constraint sketches are schematic, with unquantified field precision. Source coordinates and reported slope labels are retained, including disagreements. Both panels use 1:20,000 with a Sentinel-2 background from 11 September 2026. Route data: North Ayrshire Council/Ordnance Survey; field sketches: Vegetation Group; background contains modified Copernicus Sentinel data.'
(OUT/'captions_EN.md').write_text('# Figure and table captions\n\n'+f1+'\n\n'+f2+'\n\nTable 1. Survey methods and recording units.\n\n'+t1note+'\n\nTable 2. Alternatives and receptor tradeoffs.\n\n'+t2note+'\n')
manifest='''# 正文候选图表清单

输入提交：72fdee9ef000c2dbe86bd860ea0163c417da2989。MANUSCRIPT-SETUP；只生成图表材料，不写连续正文。27日冻结快照保持原样。两份Word表均为可编辑单表，嵌入真实Times New Roman常规/粗体；图注统一见captions_EN.md。渲染PDF/PNG仅作内部检查，不另交一套表格副本。

| 正文编号 | 实际文件 | 正文用途 | 附录或回源材料 |
| --- | --- | --- | --- |
| F1 | [复用C1 PDF](../../mapping/report_candidates/exports/C1_Habitat_Evidence.pdf) | 既有生境格局、局部证据及暂定边界；不是完整验证生境面积图 | 详细生境/影像对照、全部植物点/TN及边界源链接 |
| F2 | [复用C2 PDF](../../mapping/report_candidates/exports/C2_Management_Access.pdf) | 管理线索、路径与现场通行条件；点不是措施面、入口不是权利/人流证据 | 详细管理图集、41位置/56线索、路线/示意源表 |
| T1 | [可编辑方法简表](T1_survey_methods.docx) | 所有调查方法的单位、名义/有效努力和必要baseline；不同单位不汇总 | 全事件/标签/照片表、无坐标/NA/零值审计；动物事实表仅作回源底稿 |
| T2 | [可编辑六情景简表](T2_scenario_tradeoffs.docx) | 两地三包的建议级别、潜在收益/代价、启动和停调条件 | 原18受体行、10机制链、6焦点用途；保留已知限制不重述全库 |

F1/F2是稿件编号与现成C1/C2的对应，不创建新地图或更改图上旧候选标题。原图170毫米宽和既有字体/尺寸验收复用，不重复检查。T1/T2以横向Letter页设计，按100%宽度查看；插入稿件时保持字号或采用同等宽度页面，勿缩为不可读的小图。正文默认两图两表，C3仅附录候选，Buffer图2归档；原动物事实表不自动成为第三张正文表。

## T1源单位定位

- [九类方法/努力原表](../../mapping/management_and_coverage/tables/method_effort_and_completeness.csv)：75植物位置、75非蛾虫事件、2蛾夜、12定点访问、53鸟蝠处理事件、9相机日期事件、9pond、2kick和7Bog植物点。T1将鸟/蝠处理分成两行，共10行；不新增独立采样分母。
- [鸟蝠方法表](../../results/current/birds_bats/method_summary.csv)：32鸟处理、21蝠处理；5鸟NA。NA的3无录音数据/2既有漏录沿方法/努力原表；孤立阳性蝙蝠不配事件或努力。
- [虫类事件/方法解释](../../results/current/README.md)：75非蛾虫事件分36North/39South，林地敲击与扫网不统称四扫；W1-W10有源结果，W6源零。源SN代码/旧方法表名不覆盖实际协议区别。
- [蛾夜结果](../../results/current/insect/moth_event_summary.csv)：North104/South23记录量，每坡一夜；不由严格raw-date筛选错误丢弃South。
- [相机表](../../results/current/mammal/event_taxon_photo_summary.csv)：19照片引用=15鹿、3松鼠、1猫；相机有效运行未知，未用照片数估个体或密度。
- [动物源登记](../../results/report_preparation/animal_evidence_register_2026-11-27.csv)：草鹨5阳性访问/4站与石䳭North一次访问；不是5只鸟或South石䳭人工记录。
- [Bog事件](../../results/current/bog/events.csv)：9pond、2kick、7植物点分开；6子样、120dips/60kicks仅名义协议，不推算新独立样本量。植物368行、Bog植物38行来自既有描述结果，DAFOR不求和。

## T2的18行映射与来源

六行依次对应N-0-O/W/H、N-1-W/O/H、N-2-O/H/W、S-0-O/W/H、S-1-W/O/H、S-2-O/H/W；每行概括三个受体，不删除原行。O/W/H=开放、木本、湿地/地表。

来源：[六情景已验简表](../references/snapshot_2026-11-27/joint_review_scenario_summary_2026-11-27.csv)、[18受体行](../references/snapshot_2026-11-27/site_receptor_impact_matrix_2026-11-27.csv)、[当前建议页](../references/snapshot_2026-11-27/recommendation_brief_2026-11-27_ZH.md)。机制短ID：低干预ME01；局部更新及既有木本联系ME02/ME06；结构、动物与开放/湿地取舍ME03-ME05；杜鹃/蕨地/湿地ME07-ME09；通行ME10。关键文献R05/R06、R07/R11/R12、R08/R29/R30、R09/R10、R13-R15、R33/R34；R43仅摘要。所有引用继续沿用50来源，不新查保护状态或引入新证据。

South S12/S13仅是局部小试暂定优先，未授予整坡首选；Camera1界外、Camera2误差未知、N13功能联系未证和鸟站非鸟位置维持。表中不写派单、版本或hash；本清单承担来源/取舍的工作索引。
'''
manifest_path=OUT/'figure_table_manifest.md'
marker='\n## L28骨架单次接入与本端对齐\n'
existing=manifest_path.read_text()if manifest_path.exists()else''
if marker in existing:manifest+=marker+existing.split(marker,1)[1]
manifest_path.write_text(manifest)
print(json.dumps({'T1_rows':len(t1),'T2_rows':len(t2),'fonts':fonts,'files':[p.name for p in OUT.iterdir()]},indent=2))
