"""Build the editable vegetation position map with system QGIS Python."""
from pathlib import Path
import os,csv,json,shutil,collections
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import *
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QColor,QFont

R=Path(__file__).resolve().parent
(R/'data').mkdir(exist_ok=True);(R/'exports').mkdir(exist_ok=True)
old=R.parent/'map_work/Arran_Map_v2'
if not (R/'data/topographic_context.tif').exists():
    raise FileNotFoundError('Restore data/topographic_context.tif from this repository')
if not (R/'source/proposed_sites.kml').exists():
    raise FileNotFoundError('Restore source/proposed_sites.kml from this repository')
app=QgsApplication([],False);app.initQgis()
p=QgsProject.instance();p.clear();crs=QgsCoordinateReferenceSystem('EPSG:27700');p.setCrs(crs)
p.setFilePathStorage(Qgis.FilePathType.Relative)
gp=R/'data/arran_vegetation.gpkg'
if gp.exists():gp.unlink()
tr=QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'),crs,p)

def write(name,geom,fields,records):
    m=QgsVectorLayer(geom+'?crs=EPSG:27700',name,'memory');m.dataProvider().addAttributes([QgsField(f,QVariant.String) for f in fields]);m.updateFields()
    fs=[]
    for a,g in records:
        f=QgsFeature(m.fields());f.setAttributes([str(a.get(k,'')) for k in fields]);
        if g:f.setGeometry(g)
        fs.append(f)
    m.dataProvider().addFeatures(fs);m.updateExtents()
    o=QgsVectorFileWriter.SaveVectorOptions();o.driverName='GPKG';o.layerName=name;o.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteLayer if gp.exists() else QgsVectorFileWriter.CreateOrOverwriteFile
    result=QgsVectorFileWriter.writeAsVectorFormatV3(m,str(gp),p.transformContext(),o);assert result[0]==QgsVectorFileWriter.NoError,result
    l=QgsVectorLayer(str(gp)+'|layername='+name,name,'ogr');assert l.isValid();p.addMapLayer(l,False);return l

src=QgsVectorLayer(str(R/'source/proposed_sites.kml'),'supplied plots','ogr');assert src.isValid()
br=[]
for f in src.getFeatures():
    g=f.geometry();g.transform(tr);g.convertToMultiType()
    br.append(({'site':'North' if 'north' in str(f['Name']).lower() else 'South','source':'Supplied proposed sites.kml'},g))
boundary=write('plot_boundaries','MultiPolygon',['site','source'],br)
boundary.setName('Supplied plot boundaries')
boundary.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'0,0,0,0','outline_color':'#303d48','outline_width':'0.65'}))
union=QgsGeometry.unaryUnion([g for a,g in br]);plots={a['site']:g for a,g in br}
points=list(csv.DictReader((R/'tables/vegetation_positions.csv').open(encoding='utf-8-sig')))
main=[];review=[];notes=[]
for r in points:
    q=tr.transform(float(r['longitude']),float(r['latitude']));g=QgsGeometry.fromPointXY(q)
    distance=union.distance(g);r['distance_to_plot_m']=round(distance,1)
    r['inside_declared_plot']=plots[r['site']].intersects(g)
    # Keep doubtful source positions unmodified, including the off-island record.
    r['map_status']='review_over_1km_from_plots' if distance>1000 else 'shown_at_source_coordinate'
    (review if distance>1000 else main).append((r,g))
    if r['target_notes'] and distance<=1000:
        notes.append((r|{'note_id':'TN'+f'{len(notes)+1:02d}'},g))
fields=list(points[0])
position=write('vegetation_positions','Point',fields,main);position.setName('Vegetation positions by habitat group')
palette={'Woodland / scrub':'#3b8546','Grassland':'#d8b446','Bracken':'#d48342','Heath / mosaic':'#9f63aa','Bog / mire':'#508eb6','Mixed habitat groups':'#69727c','Other':'#777777'}
cats=[]
for name,color in palette.items():
    if any(r['category']==name for r,g in main):
        sym=QgsMarkerSymbol.createSimple({'name':'circle','color':color,'outline_color':'white','outline_width':'0.22','size':'2.5'})
        cats.append(QgsRendererCategory(name,sym,name))
position.setRenderer(QgsCategorizedSymbolRenderer('category',cats))
meta=position.metadata();meta.setAbstract('One position per exact source coordinate pair and declared slope. Attribute fields retain all source habitat labels, codes and row references. Points are not independent samples and do not define habitat polygons.');position.setMetadata(meta)
tn=write('target_notes','Point',fields+['note_id'],notes);tn.setName('Target notes')
tn.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'diamond','color':'0,0,0,0','outline_color':'#222222','outline_width':'0.4','size':'4.0'}))
def labels(l,field,size,color='#24383e'):
    s=QgsPalLayerSettings();s.fieldName=field;fmt=QgsTextFormat();fmt.setFont(QFont('DejaVu Sans',size));fmt.setSize(size);fmt.setColor(QColor(color));b=QgsTextBufferSettings();b.setEnabled(True);b.setSize(.8);b.setColor(QColor('white'));fmt.setBuffer(b);s.setFormat(fmt);l.setLabeling(QgsVectorLayerSimpleLabeling(s));l.setLabelsEnabled(True)
labels(tn,'note_id',7)
labels(boundary,'site',11)
bad=write('positions_for_review','Point',fields,review);bad.setName('Distant source positions - review')
bad.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'cross2','color':'#cf4c38','size':'4'}))
missing=list(csv.DictReader((R/'tables/vegetation_missing_coordinates.csv').open(encoding='utf-8-sig')))
missinglayer=write('occurrences_without_coordinates','None',list(missing[0]),[(r,None) for r in missing]);missinglayer.setName('Occurrence rows without usable coordinates')
# Preserve the full source occurrence table alongside deduplicated map positions.
allrows=list(csv.DictReader((R/'tables/vegetation_occurrences_prepared.csv').open(encoding='utf-8-sig')))
full=write('vegetation_occurrences','None',list(allrows[0]),[(r,None) for r in allrows]);full.setName('Prepared vegetation occurrence rows')
birdissues=list(csv.DictReader((R/'tables/bird_bat_current_issues.csv').open(encoding='utf-8-sig')))
bi=write('bird_bat_checks','None',list(birdissues[0]),[(r,None) for r in birdissues]);bi.setName('Latest bird and bat data checks')
topo=QgsRasterLayer(str(R/'data/topographic_context.tif'),'Topographic context (Esri and contributors)','gdal');assert topo.isValid();p.addMapLayer(topo,False)
tree=p.layerTreeRoot();mg=tree.addGroup('01 Vegetation observations');mg.addLayer(tn);mg.addLayer(position)
bg=tree.addGroup('02 Study area');bg.addLayer(boundary);bg.addLayer(topo)
rg=tree.addGroup('03 Source tables and review');rg.addLayer(bad).setItemVisibilityChecked(False);rg.addLayer(missinglayer);rg.addLayer(full);rg.addLayer(bi)
extent=QgsRectangle(boundary.extent());extent.combineExtentWith(position.extent());extent.scale(1.12)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent,crs))
p.setTitle('Arran vegetation survey positions - 24 November 2026')

layout=QgsPrintLayout(p);layout.initializeDefaults();layout.setName('A3 vegetation survey positions');layout.pageCollection().pages()[0].setPageSize('A3',QgsLayoutItemPage.Landscape)
def label(text,x,y,w,h,size=10,bold=False):
    i=QgsLayoutItemLabel(layout);i.setText(text);i.setFont(QFont('DejaVu Sans',size,QFont.Bold if bold else QFont.Normal));i.setMargin(0);layout.addLayoutItem(i);i.attemptMove(QgsLayoutPoint(x,y));i.attemptResize(QgsLayoutSize(w,h));return i
label('Vegetation survey positions at Lochranza',12,9,395,14,22,True)
label('Arran field course | Source workbook updated 24 November 2026, 15:12',12,25,395,8,10)
m=QgsLayoutItemMap(layout);layout.addLayoutItem(m);m.attemptMove(QgsLayoutPoint(12,40));m.attemptResize(QgsLayoutSize(294,220));m.setCrs(crs);m.setLayers([tn,position,boundary,topo]);m.setKeepLayerSet(True);m.setFrameEnabled(True);m.zoomToExtent(extent)
grid=m.grid();grid.setEnabled(True);grid.setIntervalX(500);grid.setIntervalY(500);grid.setGridLineColor(QColor('#cad1d5'));grid.setGridLineWidth(.1);grid.setAnnotationEnabled(True);grid.setAnnotationFont(QFont('DejaVu Sans',7));grid.setAnnotationPrecision(0)
for side in [QgsLayoutItemMapGrid.Left,QgsLayoutItemMapGrid.Right,QgsLayoutItemMapGrid.Top,QgsLayoutItemMapGrid.Bottom]:grid.setAnnotationPosition(QgsLayoutItemMapGrid.InsideMapFrame,side)
grid.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll,QgsLayoutItemMapGrid.Right);grid.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll,QgsLayoutItemMapGrid.Top)
legend=QgsLayoutItemLegend(layout);legend.setTitle('Habitat labels at survey positions');legend.setLinkedMap(m);legend.setAutoUpdateModel(False);lr=legend.model().rootGroup();lr.clear()
for l in [position,tn,boundary]:lr.addLayer(l)
legend.setStyleFont(QgsLegendStyle.Title,QFont('DejaVu Sans',10,QFont.Bold));legend.setStyleFont(QgsLegendStyle.Subgroup,QFont('DejaVu Sans',9));legend.setStyleFont(QgsLegendStyle.SymbolLabel,QFont('DejaVu Sans',9));legend.setBoxSpace(0);legend.setSymbolWidth(5)
layout.addLayoutItem(legend);legend.attemptMove(QgsLayoutPoint(316,41));legend.attemptResize(QgsLayoutSize(91,85))
label('Source coverage',316,143,91,7,11,True)
label(f"{len(main)} displayed coordinate positions\n{len(review)} distant positions held for review\n{len(missing)} occurrence rows lack coordinates\n{len(notes)} positions have target notes",316,154,91,32,9)
label('Reading the map',316,195,91,7,11,True)
label('Colours show recorded habitat groups.\nExact habitat codes and source rows\nare in the attribute tables.\n\nSeveral habitat labels can share a point\nat a habitat boundary.\n\nHabitat polygon boundaries are pending.',316,207,91,49,9)
scale=QgsLayoutItemScaleBar(layout);scale.setStyle('Single Box');scale.setLinkedMap(m);scale.applyDefaultSize();scale.setUnits(QgsUnitTypes.DistanceMeters);scale.setUnitsPerSegment(250);scale.setNumberOfSegments(2);scale.setNumberOfSegmentsLeft(0);scale.setUnitLabel('m');scale.setFont(QFont('DejaVu Sans',8));layout.addLayoutItem(scale);scale.attemptMove(QgsLayoutPoint(19,248))
label('Grid north ↑',270,44,32,8,9,True)
label('Points show recorded positions, not habitat area or independent sampling replicates. Source coordinates have not been moved.',12,266,396,7,9,True)
label('Basemap: Esri and contributors (credits in README). Plot outlines: supplied KML. British National Grid, EPSG:27700.',12,277,396,6,8)
p.layoutManager().addLayout(layout);p.setFileName(str(R/'Arran_Vegetation_Positions.qgz'));assert p.write()
ex=QgsLayoutExporter(layout);pdf=QgsLayoutExporter.PdfExportSettings();pdf.dpi=240
assert ex.exportToPdf(str(R/'exports/Arran_Vegetation_Positions.pdf'),pdf)==QgsLayoutExporter.Success
im=QgsLayoutExporter.ImageExportSettings();im.dpi=120
assert ex.exportToImage(str(R/'exports/Arran_Vegetation_Positions.png'),im)==QgsLayoutExporter.Success
def csvsave(name,rs):
    with (R/'tables'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(rs[0]));w.writeheader();w.writerows(rs)
csvsave('vegetation_positions_spatial_checked.csv',points)
if review:csvsave('vegetation_distant_positions.csv',[r for r,g in review])
checks={'displayed_positions':len(main),'distant_positions':len(review),'unplaced_occurrence_rows':len(missing),'target_note_positions':len(notes),
        'within_declared_plot':sum(r['inside_declared_plot'] for r,g in main),'outside_declared_plot':sum(not r['inside_declared_plot'] for r,g in main),
        'layer_counts':{l.name():l.featureCount() for l in [position,tn,bad,missinglayer,full,bi,boundary]},'qgis':Qgis.QGIS_VERSION}
(R/'spatial_checks.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
