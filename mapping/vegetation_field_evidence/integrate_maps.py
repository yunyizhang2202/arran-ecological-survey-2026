"""Update only the vegetation and South management plates in the existing QGIS project."""
from pathlib import Path
import json,hashlib,csv,os,collections
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import *
from qgis.PyQt.QtGui import QFont,QColor

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];MAPS=HERE.parent/'management_and_coverage'
app=QgsApplication([],False);app.initQgis();p=QgsProject.instance()
project=HERE.parent/'phase1_working/Arran_Phase1_Working.qgz';assert p.read(str(project))
old_layouts={x.name() for x in p.layoutManager().layouts()}
unchanged={name:{f.id():bytes(f.geometry().asWkb()).hex() for f in p.mapLayersByName(name)[0].getFeatures()} for name in ['Supplied plot boundaries','Habitat polygons - editable']}
tree=p.layerTreeRoot()
for old in list(tree.children()):
    if old.name()=='06 Vegetation field method evidence':
        ids=[n.layerId() for n in old.findLayers()];tree.removeChildNode(old)
        for key in ids:p.removeMapLayer(key)
group=tree.addGroup('06 Vegetation field method evidence')
source=QgsVectorLayer(str(HERE/'data/field_method_evidence_WGS84.geojson'),'source method evidence','ogr');assert source.isValid()
crs=QgsCoordinateReferenceSystem('EPSG:27700');trans=QgsCoordinateTransform(source.crs(),crs,p)
gpkg=HERE/'data/vegetation_field_evidence.gpkg';layers={}
names={'transect_segment':('Reported vegetation transect segments','LineString'),
 'stream_reference':('Topographic stream references - schematic','LineString'),
 'field_entrance':('Field entrances - not adopted core paths','Point'),
 'inaccessible_sketch':('Reported inaccessible sketch - visible extent','Polygon')}
for kind,(name,geomtype) in names.items():
    mem=QgsVectorLayer(f'{geomtype}?crs=EPSG:27700',name,'memory');mem.dataProvider().addAttributes(list(source.fields()));mem.updateFields();out=[]
    for f in source.getFeatures():
        if f['kind']!=kind:continue
        g=f.geometry();g.transform(trans);feat=QgsFeature(mem.fields());feat.setAttributes(f.attributes());feat.setGeometry(g);out.append(feat)
    mem.dataProvider().addFeatures(out)
    opts=QgsVectorFileWriter.SaveVectorOptions();opts.driverName='GPKG';opts.layerName=name
    opts.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteLayer if gpkg.exists() else QgsVectorFileWriter.CreateOrOverwriteFile
    result=QgsVectorFileWriter.writeAsVectorFormatV3(mem,str(gpkg),p.transformContext(),opts);assert result[0]==QgsVectorFileWriter.NoError
    layer=QgsVectorLayer(f'{gpkg}|layername={name}',name,'ogr');assert layer.isValid();p.addMapLayer(layer,False);group.addLayer(layer).setItemVisibilityChecked(False);layers[kind]=layer

def label(layer,field,size=7):
    settings=QgsPalLayerSettings();settings.fieldName=field
    if layer.geometryType()==Qgis.GeometryType.Line:settings.placement=Qgis.LabelPlacement.Line
    fmt=QgsTextFormat();fmt.setFont(QFont('DejaVu Sans'));fmt.setSize(size)
    buf=QgsTextBufferSettings();buf.setEnabled(True);buf.setSize(.9);buf.setColor(QColor('white'));fmt.setBuffer(buf);settings.setFormat(fmt)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings));layer.setLabelsEnabled(True)

layers['transect_segment'].renderer().setSymbol(QgsLineSymbol.createSimple({'line_color':'#c04723','line_width':'.8','line_style':'dash'}));label(layers['transect_segment'],'label')
layers['stream_reference'].renderer().setSymbol(QgsLineSymbol.createSimple({'line_color':'#2288b4','line_width':'.65','line_style':'dot'}))
layers['field_entrance'].renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'triangle','color':'#e8871a','outline_color':'white','outline_width':'.4','size':'4'}));label(layers['field_entrance'],'label',8)
fill=QgsFillSymbol.createSimple({'color':'150,155,160,16','outline_color':'#737b80','outline_width':'.35','outline_style':'dash'})
pattern=QgsLinePatternFillSymbolLayer.create({'line_color':'#7b8285','line_width':'.15','distance':'2.5','lineangle':'135'})
fill.appendSymbolLayer(pattern);layers['inaccessible_sketch'].renderer().setSymbol(fill)

plots={f['site']:f.geometry() for f in p.mapLayersByName('Supplied plot boundaries')[0].getFeatures()}
def existing(name):
    found=p.mapLayersByName(name);assert len(found)==1,(name,len(found));return found[0]
outlines={s:existing(s+' outline - survey facets') for s in plots}
def text(layout,value,x,y,w,h,size=9,bold=False):
    item=QgsLayoutItemLabel(layout);item.setText(value);font=QFont('DejaVu Sans');font.setPointSizeF(size);font.setBold(bold);item.setFont(font);item.setFontColor(QColor('#193343'))
    layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h));return item
def picture(layout,x,y,w,h):
    item=QgsLayoutItemPicture(layout);layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h));item.setPicturePath(str(HERE/'data/method_map_panel.png'));item.setResizeMode(QgsLayoutItemPicture.Zoom)
    item.setFrameEnabled(True);item.setFrameStrokeWidth(QgsLayoutMeasurement(.2));return item
def mapitem(layout,ls,site,x,y,w,h):
    item=QgsLayoutItemMap(layout);layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h));item.setCrs(crs);item.setLayers(ls);item.setKeepLayerSet(True)
    rect=QgsRectangle(plots[site].boundingBox());rect.scale(1.12);item.zoomToExtent(rect);item.setFrameEnabled(True);item.setFrameStrokeWidth(QgsLayoutMeasurement(.2))
    text(layout,'N\n↑',x+w-12,y+2,10,17,11,True)
    bar=QgsLayoutItemScaleBar(layout);bar.setStyle('Single Box');bar.setLinkedMap(item);bar.applyDefaultSize();bar.setUnits(Qgis.DistanceUnit.Meters);bar.setUnitsPerSegment(100);bar.setNumberOfSegments(2);bar.setNumberOfSegmentsLeft(0);bar.setUnitLabel('m');bar.setFont(QFont('DejaVu Sans',7));layout.addLayoutItem(bar);bar.attemptMove(QgsLayoutPoint(x+3,y+h-12))
    return item
def layout(name,title,subtitle):
    previous=p.layoutManager().layoutByName(name)
    if previous:p.layoutManager().removeLayout(previous)
    out=QgsPrintLayout(p);out.initializeDefaults();out.pageCollection().pages()[0].setPageSize('A3',QgsLayoutItemPage.Landscape);out.setName(name);p.layoutManager().addLayout(out)
    text(out,title,10,7,400,13,18,True);text(out,subtitle,10,23,400,12,8.5);return out
def export(layout,name):
    e=QgsLayoutExporter(layout);pdf=QgsLayoutExporter.PdfExportSettings();pdf.dpi=180
    assert e.exportToPdf(str(MAPS/'exports'/f'{name}.pdf'),pdf)==QgsLayoutExporter.Success
    image=QgsLayoutExporter.ImageExportSettings();image.dpi=125
    assert e.exportToImage(str(MAPS/'exports'/f'{name}.png'),image)==QgsLayoutExporter.Success

vegetation=existing('Locations - vegetation');sentinel=existing('Sentinel-2 2026-09-11 - RGB 10 m')
L=layout('Survey locations / vegetation','Vegetation locations and reported field access constraints',
 'Field evidence: September 2026; method GeoPDF provided 26 November. Background: Sentinel-2, 11 September 2026, 10 m. Updated 26 November 2026.')
for site,x in [('North',10),('South',153)]:
    text(L,site+' supplied plot',x,38,136,10,11,True)
    stack=[vegetation,outlines[site],sentinel]
    if site=='South':stack=[layers['field_entrance'],layers['transect_segment'],layers['stream_reference'],vegetation,outlines[site],layers['inaccessible_sketch'],sentinel]
    mapitem(L,stack,site,x,50,136,175)
text(L,'Vegetation Group method-map excerpt',298,40,112,12,10,True);picture(L,298,54,112,70)
text(L,'Source image; north is not necessarily up.\nOriginal imagery capture date unspecified.',298,126,112,14,7.5)
text(L,'T1: Ross\nT2: Xiuh and Chloe\nT3: all three team members\n\nGreen circles: source vegetation positions\nRed dashed: reported segments only\nGrey hatch: reported inaccessible sketch\nBlue dotted: topographic stream reference\nOrange triangles: field entries A1 / A2\n\nStreams and tall vegetation limited access.\nNeither a strip-wide survey nor a complete\nhabitat map is established by these marks.',298,143,112,89,8.5)
text(L,'75 source positions: 73 mapped; two distant positions withheld. Thirteen further occurrence rows lack coordinates.\n51 source pin images match 50 existing positions within 2.82 m; this is a registration check, not GPS accuracy.\nTwo source-number conflicts are retained in the review table; original coordinates and event links are unchanged.',10,232,284,30,8.5)
text(L,'Sources: Vegetation Group Method map.pdf (26 Nov 2026) and field-team explanation; imagery ESA / Copernicus via Earth Search. GeoPDF controls support registration, not field precision.\nFormal outlines remain proposed sites.kml. Grey region is a clipped group sketch, not a measured unsurveyed area. No coverage percentage, channel width or habitat reassignment.\nInset background credits: OS, Esri, HERE, Garmin, iPC, Microsoft, Vantor. Coloured source pins are not interpreted as habitat classes.',10,270,400,21,7.8)
export(L,'Survey_Locations_vegetation')

L=layout('Management / South','South plot: management evidence and reported field entries',
 'Field evidence: September 2026. Historical background: GE01, 16 June 2023. Field method sketch supplied 26 November 2026; precision remains qualitative.')
management=existing('Management evidence - combined location labels');routes=existing('Adopted core routes')
units=existing('Seven provisional units - management context');summer=existing('Summer structural reference 2023-06-16 - GE01 source 0.46 m')
mapitem(L,[layers['field_entrance'],layers['stream_reference'],management,routes,outlines['South'],units,layers['inaccessible_sketch'],summer],'South',10,40,268,215)
text(L,'Management and access evidence',286,40,124,12,11,True)
text(L,'H  Browsing / regeneration check\nW  Wet / open habitat safeguard\nR  Rhododendron identity / extent\nT  Woody natural regeneration\n\nOrange triangles: reported field A1 / A2\nGrey hatch: group inaccessible sketch\nBlue dotted: topographic stream reference\nBrown dashed: adopted core routes\nPurple dashed: provisional habitat units\nDark solid: formal supplied plot\n\nField entry does not establish a public\nright of access, a formal route or visitor\nintensity. No adopted route intersects\nSouth in the retrieved official geometry;\nfield-team access evidence is separate.',286,55,124,133,8.8)
picture(L,286,190,124,77.5)
text(L,'Vegetation Group source excerpt; imagery date unspecified.',286,268,124,8,7)
text(L,'Management leads retain source IDs and conditions; no intervention boundary or measured tourism impact is inferred. Formal KML and all seven provisional habitat units are unchanged; source positions / slope labels retain disagreements.\nGE01: 2023-06-16, Esri / Maxar; source 0.46 m, crop 0.7 m. Adopted routes: North Ayrshire Council, retrieved 25 Nov 2026; contains OS data © Crown copyright.\nField entries, streams and inaccessible sketch: Vegetation Group Method map.pdf, 26 Nov; source backdrop OS / Esri and contributors. Field positional uncertainty unknown; no area or channel-width estimate.',10,277,400,18,7.1)
export(L,'South_Management_and_Access')

for name,values in unchanged.items():assert values=={f.id():bytes(f.geometry().asWkb()).hex() for f in existing(name).getFeatures()}
assert old_layouts=={x.name() for x in p.layoutManager().layouts()}
p.setFilePathStorage(Qgis.FilePathType.Relative);p.setFileName(str(project));assert p.write()
checks={'dispatch_key':'ARRAN-DISPATCH-FINAL-2026-11-26','afternoon_continuation':True,'layouts':len(old_layouts),
 'changed_layouts':['Survey locations / vegetation','Management / South'],'all_previous_layout_names_retained':True,
 'formal_KML_geometries_unchanged':True,'seven_provisional_habitat_geometries_unchanged':True,
 'editable_features_by_kind':{k:v.featureCount() for k,v in layers.items()},'all_new_layers_valid':all(v.isValid() for v in layers.values()),
 'source_inset_in_both_updated_plates':True,'source_geopdf_sha256':hashlib.sha256((HERE/'source/Method_map_original.pdf').read_bytes()).hexdigest(),
 'field_geometry_precision_unknown':True,'no_area_coverage_or_channel_width_estimates':True,'no_biological_result_or_habitat_assignment_changes':True}
(HERE/'map_checks.json').write_text(json.dumps(checks,indent=2)+'\n');print(json.dumps(checks,indent=2))
