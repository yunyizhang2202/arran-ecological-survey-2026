"""Two compact report candidates from the accepted project; no data edits.

QGIS Python. Preserve the canonical project and all its 17 layouts. Candidate
figures have a real 170 mm width and use verified Times New Roman fonts.
"""
from pathlib import Path
import json,math,hashlib,os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import *
from qgis.PyQt.QtCore import QPointF
from qgis.PyQt.QtGui import QFont,QFontInfo,QColor,QPolygonF

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
for name in ['exports','data']: (HERE/name).mkdir(exist_ok=True)
main=HERE.parent/'phase1_working/Arran_Phase1_Working.qgz';original_sha=hashlib.sha256(main.read_bytes()).hexdigest()
app=QgsApplication([],False);app.initQgis();p=QgsProject.instance();assert p.read(str(main))
assert QFontInfo(QFont('Times New Roman')).family()=='Times New Roman','Do not silently substitute fonts'
before={l.name() for l in p.layoutManager().layouts()};assert len(before)==17
group=p.layerTreeRoot().addGroup('07 Report candidates - Times New Roman')
original_geometries={name:{f.id():bytes(f.geometry().asWkb()).hex() for f in p.mapLayersByName(name)[0].getFeatures()} for name in ['Habitat polygons - editable','Supplied plot boundaries']}
crs=QgsCoordinateReferenceSystem('EPSG:27700')
plots={f['site']:f.geometry() for f in p.mapLayersByName('Supplied plot boundaries')[0].getFeatures()}
WIDTH=170;HEIGHT=161;MAP_W=81;MAP_H=102
scale=math.ceil(max(max(g.boundingBox().width()/MAP_W,g.boundingBox().height()/MAP_H) for g in plots.values())*1000*1.10/1000)*1000

def keep(l):
    assert l.isValid();p.addMapLayer(l,False);group.addLayer(l).setItemVisibilityChecked(False);return l
def clone(name,new):
    source=p.mapLayersByName(name);assert len(source)==1,(name,len(source))
    layer=source[0].clone();layer.setName(new)
    if isinstance(layer,QgsVectorLayer):layer.setSubsetString('');layer.setLabelsEnabled(False)
    return keep(layer)
def label(layer,field,size=8,line=False):
    settings=QgsPalLayerSettings();settings.fieldName=field
    if line:settings.placement=Qgis.LabelPlacement.Line
    fmt=QgsTextFormat();fmt.setFont(QFont('Times New Roman'));fmt.setSize(size)
    buffer=QgsTextBufferSettings();buffer.setEnabled(True);buffer.setSize(.7);buffer.setColor(QColor('white'));fmt.setBuffer(buffer)
    settings.setFormat(fmt);layer.setLabeling(QgsVectorLayerSimpleLabeling(settings));layer.setLabelsEnabled(True)
def text(layout,value,x,y,w,h,size=8,bold=False):
    item=QgsLayoutItemLabel(layout);item.setText(value);font=QFont('Times New Roman');font.setPointSizeF(size);font.setBold(bold);item.setFont(font)
    item.setFontColor(QColor('#17272b'));layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h));return item
def box(layout,x,y,w,h,fill,outline='#777777',style='solid'):
    shape=QgsLayoutItemShape(layout);shape.setShapeType(QgsLayoutItemShape.Rectangle)
    shape.setSymbol(QgsFillSymbol.createSimple({'color':fill,'outline_color':outline,'outline_width':'.25','outline_style':style}))
    layout.addLayoutItem(shape);shape.attemptMove(QgsLayoutPoint(x,y));shape.attemptResize(QgsLayoutSize(w,h));return shape
def stroke(layout,x,y,w,color,style='solid'):
    line=QgsLayoutItemPolyline(QPolygonF([QPointF(x,y),QPointF(x+w,y)]),layout)
    line.setSymbol(QgsLineSymbol.createSimple({'line_color':color,'line_width':'.45','line_style':style}));layout.addLayoutItem(line)
def dot(layout,x,y,color='#202020',triangle=False):
    shape=QgsLayoutItemShape(layout);shape.setShapeType(QgsLayoutItemShape.Triangle if triangle else QgsLayoutItemShape.Ellipse)
    shape.setSymbol(QgsFillSymbol.createSimple({'color':color,'outline_color':'white','outline_width':'.1'}));layout.addLayoutItem(shape);shape.attemptMove(QgsLayoutPoint(x,y));shape.attemptResize(QgsLayoutSize(2,2))
def frame(layout,layers,site,x):
    text(layout,site+' plot',x,8,MAP_W,5,10,True)
    m=QgsLayoutItemMap(layout);layout.addLayoutItem(m);m.attemptMove(QgsLayoutPoint(x,14));m.attemptResize(QgsLayoutSize(MAP_W,MAP_H));m.setCrs(crs);m.setLayers(layers);m.setKeepLayerSet(True)
    center=plots[site].boundingBox().center();w=MAP_W*scale/1000;h=MAP_H*scale/1000
    m.zoomToExtent(QgsRectangle(center.x()-w/2,center.y()-h/2,center.x()+w/2,center.y()+h/2));m.setFrameEnabled(True);m.setFrameStrokeWidth(QgsLayoutMeasurement(.2))
    # North marker is geometry, not a substituted dingbat font.
    text(layout,'N',x+MAP_W-7,16,5,4,8,True)
    north=QgsLayoutItemPolygon(QPolygonF([QPointF(x+MAP_W-5,21),QPointF(x+MAP_W-6.2,24),QPointF(x+MAP_W-3.8,24)]),layout)
    north.setSymbol(QgsFillSymbol.createSimple({'color':'#17272b','outline_style':'no'}));layout.addLayoutItem(north)
    bar=QgsLayoutItemScaleBar(layout);bar.setStyle('Single Box');bar.setLinkedMap(m);bar.applyDefaultSize();bar.setUnits(Qgis.DistanceUnit.Meters);bar.setUnitsPerSegment(200);bar.setNumberOfSegments(1);bar.setNumberOfSegmentsLeft(0);bar.setUnitLabel('m');bar.setFont(QFont('Times New Roman',8));bar.setHeight(1.2)
    layout.addLayoutItem(bar);bar.attemptMove(QgsLayoutPoint(x+2,14+MAP_H-9))
    return m
def new(name,title):
    l=QgsPrintLayout(p);l.initializeDefaults();l.pageCollection().pages()[0].setPageSize(QgsLayoutSize(WIDTH,HEIGHT));l.setName(name);p.layoutManager().addLayout(l);text(l,title,1,0,168,7,12,True);return l
def export(layout,name):
    exporter=QgsLayoutExporter(layout);settings=QgsLayoutExporter.PdfExportSettings();settings.dpi=300;settings.textRenderFormat=Qgis.TextRenderFormat.AlwaysText
    assert exporter.exportToPdf(str(HERE/'exports'/f'{name}.pdf'),settings)==QgsLayoutExporter.Success
    image=QgsLayoutExporter.ImageExportSettings();image.dpi=180
    assert exporter.exportToImage(str(HERE/'exports'/f'{name}.png'),image)==QgsLayoutExporter.Success

outlines={}
for site in plots:
    l=clone('Supplied plot boundaries','Candidate '+site+' formal outline');assert l.setSubsetString('"site" = '+"'"+site+"'")
    l.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'0,0,0,0','outline_color':'#24343a','outline_width':'.4'}));outlines[site]=l

habitat={};background=clone('Sentinel-2 2026-09-11 - RGB 10 m','Candidate habitat - 2026-09-11 context');background.setOpacity(.30)
for site in plots:
    l=clone('Habitat polygons - editable','Candidate '+site+' provisional habitat units');l.setSubsetString('"site" = '+"'"+site+"'")
    cats=[]
    for key,color in [('A1.1','#8eb28a'),('C1','#d7b87c'),('E1.7','#8fc5cf')]:
        cats.append(QgsRendererCategory(key,QgsFillSymbol.createSimple({'color':color,'outline_color':'#555555','outline_width':'.25','outline_style':'dash'}),key+' candidate'))
    # Empty codes remain explicitly unclassified. A separate role renderer
    # distinguishes the unresolved woodland envelope from mixed units.
    root=QgsRuleBasedRenderer.Rule(None)
    for code,color in [('A1.1','#8eb28a'),('C1','#d7b87c'),('E1.7','#8fc5cf')]:
        symbol=QgsFillSymbol.createSimple({'color':color,'outline_color':'#555555','outline_width':'.25','outline_style':'dash'})
        root.appendChild(QgsRuleBasedRenderer.Rule(symbol,0,0,'"phase1_code" = '+"'"+code+"'",code+' candidate'))
    root.appendChild(QgsRuleBasedRenderer.Rule(QgsFillSymbol.createSimple({'color':'204,193,217,180','outline_color':'#786987','outline_width':'.3','outline_style':'dash'}),0,0,'"unit_role" = \'unclassified_interpretation_unit\'','Mixed - no dominant code'))
    root.appendChild(QgsRuleBasedRenderer.Rule(QgsFillSymbol.createSimple({'color':'0,0,0,0','outline_color':'#985b21','outline_width':'.7','outline_style':'dash'}),0,0,'"unit_role" = \'unresolved_woodland_margin\'','Unresolved woodland envelope'))
    l.setRenderer(QgsRuleBasedRenderer(root));habitat[site]=l

sources=p.mapLayersByName('Source vegetation positions')
support_memory=QgsVectorLayer('Point?crs=EPSG:27700','selected field support','memory')
support_memory.dataProvider().addAttributes(list(sources[0].fields()));support_memory.updateFields()
selected={f['point_id']:f for source in sources for f in source.getFeatures() if f['point_id'] in {'N08','N13','S33'}}
assert len(selected)==3
for original in selected.values():
    feature=QgsFeature(support_memory.fields());feature.setAttributes(original.attributes());feature.setGeometry(original.geometry());support_memory.dataProvider().addFeatures([feature])
opts=QgsVectorFileWriter.SaveVectorOptions();opts.driverName='GPKG';opts.layerName='selected_field_support';opts.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteFile
assert QgsVectorFileWriter.writeAsVectorFormatV3(support_memory,str(HERE/'data/candidate_support_points.gpkg'),p.transformContext(),opts)[0]==QgsVectorFileWriter.NoError
support=keep(QgsVectorLayer(str(HERE/'data/candidate_support_points.gpkg')+'|layername=selected_field_support','Candidate selected field support','ogr'));assert support.featureCount()==3
support.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':'#222222','outline_color':'white','size':'1.2','outline_width':'.18'}));label(support,'point_id',8)
bog=clone('Bog Phase 1 field sites (7)','Candidate bog field support');bog.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':'#222222','outline_color':'white','size':'1','outline_width':'.12'}))
support_site={};bog_site={}
for site,code in [('North','NS'),('South','SS')]:
    selected=support.clone();selected.setName('Candidate selected support - '+site);selected.setSubsetString('"site" = '+"'"+site+"'");keep(selected);support_site[site]=selected
    selected=bog.clone();selected.setName('Candidate bog support - '+site);selected.setSubsetString('"site" IN ('+"'"+site+"','"+code+"')");keep(selected);bog_site[site]=selected
L=new('Report candidate / C1','C1  Habitat evidence: provisional interpretation')
for site,x in [('North',1),('South',88)]:frame(L,[support_site[site],bog_site[site],outlines[site],habitat[site],background],site,x)
legend=[('#8eb28a','Woodland candidate A1.1'),('#d7b87c','Bracken candidate C1'),('#8fc5cf','Bog candidate E1.7'),('204,193,217,180','Mixed; no dominant code'),('0,0,0,0','Woodland extent unresolved'),('0,0,0,0','Selected field support points')]
for i,(color,description) in enumerate(legend):
    x=1+(i%2)*87;y=119+(i//2)*5.8
    if i==5:dot(L,x,y+.7)
    else:box(L,x,y+.8,3,2,color,'#985b21' if i==4 else '#777777','dash')
    text(L,description,x+4,y,79,5,8)
text(L,'All seven units have low boundary confidence. Unfilled ground is undelineated.\nField points do not validate polygon extent; no habitat area or dominance inferred.',1,138,168,9,8)
text(L,'Same scale in both panels (1:'+str(scale)+'). Field records: Sep 2026.\nBackground: ESA / Copernicus Sentinel-2, 11 Sep 2026. Interpretation also uses dated 2023/2025 evidence.',1,149,168,11,7.5)
export(L,'C1_Habitat_Evidence')

summer=clone('Sentinel-2 2026-09-11 - RGB 10 m','Candidate management - 2026-09-11 context');summer.setOpacity(.35)
routes=clone('Adopted core routes','Candidate adopted core routes');routes.renderer().setSymbol(QgsLineSymbol.createSimple({'line_color':'#99552c','line_width':'.5','line_style':'dash'}));label(routes,'route_id',8,True)
entries=clone('Field entrances - not adopted core paths','Candidate field entrances');entries.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'triangle','color':'#ce7b18','outline_color':'white','size':'2','outline_width':'.18'}));label(entries,'label',8)
streams=clone('Topographic stream references - schematic','Candidate stream references');streams.renderer().setSymbol(QgsLineSymbol.createSimple({'line_color':'#247b9e','line_width':'.4','line_style':'dot'}))
access=clone('Reported inaccessible sketch - visible extent','Candidate access-constraint sketch');access.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'140,140,140,30','outline_color':'#777777','outline_style':'dash','outline_width':'.25'}))
management={}
for site in plots:
    l=clone('Management evidence - combined location labels','Candidate '+site+' management source positions');l.setSubsetString('"reported_site" = '+"'"+site+"'")
    l.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':'#262626','outline_color':'white','size':'1.05','outline_width':'.15'}));management[site]=l
L=new('Report candidate / C2','C2  Management evidence and field access')
for site,x in [('North',1),('South',88)]:
    stack=[management[site],routes,outlines[site],summer]
    if site=='South':stack=[entries,streams,management[site],routes,outlines[site],access,summer]
    frame(L,stack,site,x)
dot(L,1,120);text(L,'Management evidence position',5,119,78,5,8)
dot(L,88,120,'#ce7b18',True);text(L,'Field entry A1/A2 (schematic)',92,119,77,5,8)
stroke(L,1,126,3,'#99552c','dash');text(L,'Adopted core route (AR13: road)',5,123.5,78,5,8)
stroke(L,88,126,3,'#247b9e','dot');text(L,'Stream reference (sketch)',92,123.5,77,5,8)
box(L,1,131,3,2,'140,140,140,30');text(L,'Reported access constraint',5,129.5,78,5,8)
stroke(L,88,132,3,'#24343a');text(L,'Formal supplied plot',92,129.5,77,5,8)
text(L,'56 priority records / 41 source positions; types and conditions are in the source table.\nPoints are not action areas. Field entry does not imply access rights or visitor intensity.',1,138,168,9,8)
text(L,'Same scale (1:'+str(scale)+'). Source slope labels and positions retained, including disagreements.\nBackground: Sentinel-2, 11 Sep 2026 (ESA / Copernicus). Routes: North Ayrshire Council / OS data. Sketch: Vegetation Group.',1,149,168,11,7.5)
export(L,'C2_Management_Access')

for name,values in original_geometries.items():assert values=={f.id():bytes(f.geometry().asWkb()).hex() for f in p.mapLayersByName(name)[0].getFeatures()}
assert {l.name() for l in p.layoutManager().layouts()}==before|{'Report candidate / C1','Report candidate / C2'}
p.setFilePathStorage(Qgis.FilePathType.Relative);p.setFileName(str(HERE/'Arran_Report_Candidates.qgz'));assert p.write()
assert hashlib.sha256(main.read_bytes()).hexdigest()==original_sha
report={'accepted_base_commit':'9c1c1078bf0929b60215b3403e7a391dd4622919','canonical_project_unmodified':True,
 'canonical_layouts':17,'candidate_project_layouts':19,'new_layouts':2,'figure_width_mm':WIDTH,'figure_height_mm':HEIGHT,
 'both_sites_scale':scale,'font_family_resolved':QFontInfo(QFont('Times New Roman')).family(),
 'new_figure_text_family':'Times New Roman','minimum_figure_text_pt':7.5,'source_geometry_unchanged':True,
 'candidate_only_not_final_numbering':True,'no_new_survey_or_habitat_assignment':True,
 'C1_support_scope':'Selected classification-support points, not all vegetation survey positions',
 'C2_scope':'Source evidence positions by reported slope; full priorities and IDs remain in appendix/source tables'}
(HERE/'build_checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
