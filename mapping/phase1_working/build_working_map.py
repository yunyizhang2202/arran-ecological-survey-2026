"""Build local Phase 1 evidence maps and an editable habitat polygon layer.

Run after scripts/analyse_current.py and mapping/vegetation/build_qgis.py,
using the QGIS Python interpreter. No network access. Existing digitised
habitat features are preserved when rebuilding supporting layers.
"""
from pathlib import Path
import collections
import csv
import json
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from qgis.core import *
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QColor, QFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VEG = HERE.parent / 'vegetation'
for folder in ['data', 'tables', 'exports']:
    (HERE / folder).mkdir(parents=True, exist_ok=True)
app = QgsApplication([], False)
app.initQgis()
p = QgsProject.instance()
existing_project = HERE / 'Arran_Phase1_Working.qgz'
assert p.read(str(existing_project if existing_project.exists() else VEG / 'Arran_Vegetation_Positions.qgz'))
# Continue the saved Phase 1 project. Replace only this builder's layouts and
# supporting layers, retaining custom layers, layouts and habitat geometries.
managed_layouts = {f'{site} {title}' for site in ['North', 'South']
                   for title in ['Phase 1 working evidence', 'provisional habitat boundaries', 'high resolution interpretation']}
for layout in list(p.layoutManager().layouts()):
    if layout.name() in managed_layouts:
        p.layoutManager().removeLayout(layout)
managed_names = {'Habitat polygons - editable', 'Bog Phase 1 field sites (7)',
                 'Bog habitat context only - no Phase 1 plant survey (2)',
                 'Boundaries not yet delineated', 'Source vegetation positions',
                 'Primary imagery cloud / shadow flags (20 m SCL)'}
managed_names.update(f'{site} {suffix}' for site in ['North', 'South']
                     for suffix in ['vegetation positions', 'note positions', 'provisional units', 'survey outline'])
managed_names.update(f'Sentinel-2 {date} - RGB 10 m' for date in ['2026-09-11', '2026-09-28', '2026-10-01', '2025-08-17'])
managed_names.update(['Summer structural reference 2023-06-16 - GE01 source 0.46 m',
                      'NLP 2025 terrain - 1 m average', 'NLP 2025 surface - 1 m average',
                      'NLP 2025 surface minus terrain - structural proxy'])
for layer_id, old_layer in list(p.mapLayers().items()):
    if old_layer.name() in managed_names:
        p.removeMapLayer(layer_id)
for group in list(p.layerTreeRoot().children()):
    if group.name() in {'00 Phase 1 habitat delineation', '04 Imagery by acquisition date'} and not group.children():
        p.layerTreeRoot().removeChildNode(group)
p.setFilePathStorage(Qgis.FilePathType.Relative)
p.setTitle('Arran Phase 1 working map - field evidence and habitat delineation')
crs = QgsCoordinateReferenceSystem('EPSG:27700')
transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'), crs, p)
gpkg = HERE / 'data/phase1_working.gpkg'


def load_csv(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig')))


def csv_save(name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row)) or ['no_rows']
    with (HERE / 'tables' / f'{name}.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def layer(name, geometry_type, fields, records):
    memory = QgsVectorLayer(f'{geometry_type}?crs=EPSG:27700', name, 'memory')
    memory.dataProvider().addAttributes([QgsField(key, QVariant.String) for key in fields])
    memory.updateFields()
    features = []
    for record, geometry in records:
        feature = QgsFeature(memory.fields())
        feature.setAttributes([str(record.get(key, '')) for key in fields])
        if geometry is not None:
            feature.setGeometry(geometry)
        features.append(feature)
    memory.dataProvider().addFeatures(features)
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = 'GPKG'
    options.layerName = name
    options.actionOnExistingFile = (QgsVectorFileWriter.CreateOrOverwriteLayer if gpkg.exists()
                                    else QgsVectorFileWriter.CreateOrOverwriteFile)
    result = QgsVectorFileWriter.writeAsVectorFormatV3(memory, str(gpkg), p.transformContext(), options)
    assert result[0] == QgsVectorFileWriter.NoError, result
    saved = QgsVectorLayer(f'{gpkg}|layername={name}', name, 'ogr')
    assert saved.isValid()
    p.addMapLayer(saved, False)
    return saved


def label_layer(target, expression, size=8, force=False):
    settings = QgsPalLayerSettings()
    settings.fieldName = expression
    settings.isExpression = True
    settings.displayAll = force
    fmt = QgsTextFormat()
    fmt.setFont(QFont('DejaVu Sans', size))
    fmt.setSize(size)
    buffer = QgsTextBufferSettings()
    buffer.setEnabled(True)
    buffer.setSize(.8)
    buffer.setColor(QColor('white'))
    fmt.setBuffer(buffer)
    settings.setFormat(fmt)
    target.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    target.setLabelsEnabled(True)


positions = p.mapLayersByName('Vegetation positions by habitat group')[0]
notes = p.mapLayersByName('Target notes')[0]
outlines = p.mapLayersByName('Supplied plot boundaries')[0]
topo = p.mapLayersByName('Topographic context (Esri and contributors)')[0]
imagery_layers = []
image_group = p.layerTreeRoot().addGroup('04 Imagery by acquisition date')
image_dates = []
for year in [2026, 2025]:
    selection = HERE / 'imagery' / f'selected_scenes_{year}_08_10.json'
    if selection.exists():
        scenes = json.loads(selection.read_text())
        for scene in scenes[:3 if year == 2026 else 1]:
            date = scene['properties']['datetime'][:10]
            image_dates.append((scene['id'] + '_visual.tif', f'Sentinel-2 {date} - RGB 10 m'))
for file_name, title in image_dates:
    file = HERE / 'imagery' / file_name
    if file.exists():
        raster = QgsRasterLayer(str(file), title, 'gdal')
        assert raster.isValid(), str(file)
        p.addMapLayer(raster, False)
        image_group.addLayer(raster).setItemVisibilityChecked(not imagery_layers)
        imagery_layers.append(raster)
background = imagery_layers[0] if imagery_layers else topo
summer = None
summer_path = HERE / 'imagery/Wayback_GE01_20230616_context.tif'
if (HERE / 'imagery/high_resolution_search/selected_summer_high_resolution.json').exists():
    summer = QgsRasterLayer(str(summer_path), 'Summer structural reference 2023-06-16 - GE01 source 0.46 m', 'gdal')
    assert summer.isValid()
    p.addMapLayer(summer, False)
    image_group.addLayer(summer).setItemVisibilityChecked(False)
lidar_ready = (HERE / 'imagery/lidar_2025/lidar_source_manifest.json').exists()
if lidar_ready:
    for file_name, name in [('NLP_2025_dtm_1m_context.tif', 'NLP 2025 terrain - 1 m average'),
                             ('NLP_2025_dsm_1m_context.tif', 'NLP 2025 surface - 1 m average'),
                             ('NLP_2025_surface_minus_terrain_1m.tif', 'NLP 2025 surface minus terrain - structural proxy')]:
        raster = QgsRasterLayer(str(HERE / 'imagery/lidar_2025' / file_name), name, 'gdal')
        assert raster.isValid()
        if 'minus' in file_name:
            shader = QgsColorRampShader()
            shader.setColorRampType(QgsColorRampShader.Interpolated)
            shader.setColorRampItemList([QgsColorRampShader.ColorRampItem(v, QColor(c), str(v) + ' m')
                                         for v, c in [(-1, '#e7e4db'), (0, '#f6f2dd'), (2, '#c7d9a2'),
                                                      (5, '#73aa74'), (10, '#287a64'), (20, '#15475b')]])
            function = QgsRasterShader()
            function.setRasterShaderFunction(shader)
            renderer = QgsSingleBandPseudoColorRenderer(raster.dataProvider(), 1, function)
            renderer.setClassificationMin(-1)
            renderer.setClassificationMax(20)
            raster.setRenderer(renderer)
        else:
            raster.setRenderer(QgsHillshadeRenderer(raster.dataProvider(), 1, 315, 45))
        p.addMapLayer(raster, False)
        image_group.addLayer(raster).setItemVisibilityChecked(False)
if imagery_layers:
    # The existing opaque topographic raster would otherwise obscure imagery.
    p.layerTreeRoot().findLayer(topo.id()).setItemVisibilityChecked(False)
    outlines.renderer().setSymbol(QgsFillSymbol.createSimple({'color': '0,0,0,0',
                                                            'outline_color': '#f7d950', 'outline_width': '.65'}))
notes.setLabelsEnabled(False)
label_layer(positions, '"point_id" || \'  \' || "phase1_codes"', 7)
position_rows = load_csv(VEG / 'tables/vegetation_positions_spatial_checked.csv')
note_index = []
for feature in notes.getFeatures():
    record = {key: feature[key] for key in ['note_id', 'point_id', 'site', 'phase1_codes',
                                           'habitat_names', 'target_notes', 'source_rows']}
    note_index.append(record)
csv_save('target_note_index', sorted(note_index, key=lambda r: (r['site'], r['point_id'])))
csv_save('vegetation_position_index', position_rows)

bog_events = load_csv(ROOT / 'results/current/bog/events.csv')
bog_summary = {row['eventID']: row for row in load_csv(ROOT / 'results/current/bog/phase1_site_summary.csv')}
bog_records = []
context_records = []
for event in bog_events:
    if event['method'] == 'phase1':
        summary = bog_summary[event['eventID_analysis']]
        record = {'map_id': 'BP' + event['eventID_analysis'].rsplit('-', 1)[-1],
                  'eventID': event['eventID_analysis'], 'site': 'South',
                  'phase1_codes': summary['phase1_codes'], 'latitude': event['latitude'],
                  'longitude': event['longitude'], 'target_notes': summary['target_notes'],
                  'plant_record_rows': summary['plant_label_rows'],
                  'source': 'Excel Bog (1), Sampling Events and embedded Phase 1 occurrence table',
                  'evidence_status': 'Field Phase 1 survey point; no habitat boundary supplied'}
        q = transform.transform(float(event['longitude']), float(event['latitude']))
        bog_records.append((record, QgsGeometry.fromPointXY(q)))
    elif event['eventID_analysis'] in ['SS-INV-PD-139-1', 'SS-INV-PD-139-2']:
        record = {'map_id': 'C' + event['eventID_analysis'].rsplit('-', 1)[-1],
                  'eventID': event['eventID_analysis'], 'site': 'South',
                  'habitat_description': 'Wet modified bog, subsequently confirmed by team',
                  'latitude': event['latitude'], 'longitude': event['longitude'],
                  'evidence_status': 'Aquatic sample location; no Phase 1 plant survey was completed here',
                  'source': 'Excel Bog (1), Sampling Events; team clarification supplied by user'}
        q = transform.transform(float(event['longitude']), float(event['latitude']))
        context_records.append((record, QgsGeometry.fromPointXY(q)))
bog = layer('bog_phase1_points', 'Point', list(bog_records[0][0]), bog_records)
bog.setName('Bog Phase 1 field sites (7)')
bog.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name': 'triangle', 'color': '#277c9d',
                                                      'outline_color': 'white', 'size': '3.6'}))
label_layer(bog, '"map_id" || \'  \' || "phase1_codes"')
context = layer('bog_context_points', 'Point', list(context_records[0][0]), context_records)
context.setName('Bog habitat context only - no Phase 1 plant survey (2)')
context.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name': 'square', 'color': '0,0,0,0',
                                                          'outline_color': '#a46815', 'outline_width': '.6', 'size': '3.5'}))
label_layer(context, '"map_id"')
csv_save('bog_phase1_position_index', [row for row, _ in bog_records])
csv_save('bog_context_position_index', [row for row, _ in context_records])

polygon_fields = ['habitat_id', 'site', 'phase1_code', 'habitat_label', 'boundary_basis',
                  'verification_status', 'confidence', 'supporting_point_ids', 'target_note_ids',
                  'imagery_source', 'imagery_date', 'survey_date', 'delineator', 'decision_notes']
# Never replace user-drawn habitat geometries on a rebuild.
habitats = QgsVectorLayer(f'{gpkg}|layername=phase1_habitat_polygons', 'Habitat polygons - editable', 'ogr') if gpkg.exists() else None
if habitats is None or not habitats.isValid():
    habitats = layer('phase1_habitat_polygons', 'MultiPolygon', polygon_fields, [])
else:
    p.addMapLayer(habitats, False)
habitats.setName('Habitat polygons - editable')
categories = []
for code, title, color, style in [('A1', 'A1 - woodland candidate', '73,145,82,105', 'solid'),
                                  ('A1.1', 'A1.1 - broadleaved woodland candidate', '73,145,82,105', 'solid'),
                                  ('C1', 'C1 - bracken candidate', '218,153,65,110', 'solid'),
                                  ('E1.7', 'E1.7 - wet modified bog candidate', '45,165,170,100', 'solid'),
                                  ('', 'Mixed / unresolved - dominant code not assigned', '220,156,245,160', 'b_diagonal')]:
    symbol = QgsFillSymbol.createSimple({'color': color, 'style': style,
                                         'outline_color': '#edcfff' if not code else '#4d3f56', 'outline_width': '.5', 'outline_style': 'dash'})
    categories.append(QgsRendererCategory(code, symbol, title))
habitats.setRenderer(QgsCategorizedSymbolRenderer('phase1_code', categories))
for field, values in [('verification_status', ['provisional imagery interpretation', 'supported by field observations', 'field-verified boundary']),
                      ('confidence', ['low', 'moderate', 'high'])]:
    habitats.setEditorWidgetSetup(habitats.fields().indexOf(field), QgsEditorWidgetSetup('ValueMap', {'map': [{v: v} for v in values]}))
metadata = habitats.metadata()
metadata.setAbstract('Provisional desk-traced interpretation units. A unit with a source code is a habitat-boundary hypothesis; an empty code means dominance across the mixed unit is unresolved. No boundary is field verified. Source plot outlines are survey limits, not habitat boundaries.')
habitats.setMetadata(metadata)
label_layer(habitats, 'coalesce("habitat_id",\'\') || \'  \' || coalesce("phase1_code",\'\')')
tree = p.layerTreeRoot()
working = tree.insertGroup(0, '00 Phase 1 habitat delineation')
working.addLayer(habitats)
working.addLayer(bog)
working.addLayer(context)
undelineated = QgsVectorLayer(f'{gpkg}|layername=undelineated_areas', 'Boundaries not yet delineated', 'ogr')
if undelineated.isValid():
    p.addMapLayer(undelineated, False)
    working.addLayer(undelineated)
    undelineated.renderer().setSymbol(QgsFillSymbol.createSimple({'color': '190,190,190,65',
                                                                 'style': 'solid', 'outline_style': 'no'}))
quality = QgsVectorLayer(f'{gpkg}|layername=primary_imagery_quality_flags', 'Primary imagery cloud / shadow flags (20 m SCL)', 'ogr')
if quality.isValid():
    p.addMapLayer(quality, False)
    working.addLayer(quality)
    quality.renderer().setSymbol(QgsFillSymbol.createSimple({'color': '255,255,255,150',
                                                            'style': 'cross', 'outline_style': 'no'}))


def add_label(layout, value, x, y, width, height, size=10, bold=False):
    item = QgsLayoutItemLabel(layout)
    item.setText(value)
    item.setFont(QFont('DejaVu Sans', size, QFont.Bold if bold else QFont.Normal))
    item.setMargin(0)
    layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(x, y))
    item.attemptResize(QgsLayoutSize(width, height))
    return item


for site in ['North', 'South']:
    positions.setSubsetString(f'"site" = \'{site}\'')
    notes.setSubsetString(f'"site" = \'{site}\'')
    outline_features = [f for f in outlines.getFeatures() if f['site'] == site]
    extent = QgsRectangle(outline_features[0].geometry().boundingBox())
    for feature in positions.getFeatures():
        extent.combineExtentWith(feature.geometry().boundingBox())
    extent.scale(1.13)
    layout = QgsPrintLayout(p)
    layout.initializeDefaults()
    layout.setName(f'{site} Phase 1 working evidence')
    layout.pageCollection().pages()[0].setPageSize('A3', QgsLayoutItemPage.Landscape)
    add_label(layout, f'{site} hillside: Phase 1 field evidence', 12, 8, 395, 14, 22, True)
    subtitle = (f'WORKING MAP | Field observations over {background.name()}'
                if imagery_layers else 'WORKING MAP | Recorded habitat labels and notes | Habitat polygons awaiting imagery interpretation')
    add_label(layout, subtitle, 12, 25, 395, 8, 10)
    # Clone the filtered point layers so both saved layouts keep their own sites.
    pos = positions.clone()
    pos.setName(f'{site} vegetation positions')
    p.addMapLayer(pos, False)
    ref = working.addLayer(pos)
    ref.setItemVisibilityChecked(False)
    nt = notes.clone()
    nt.setName(f'{site} note positions')
    p.addMapLayer(nt, False)
    working.addLayer(nt).setItemVisibilityChecked(False)
    layers = [nt, pos, outlines, background]
    if site == 'South':
        layers = [bog, context, nt, pos, outlines, background]
    item = QgsLayoutItemMap(layout)
    layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(12, 41))
    item.attemptResize(QgsLayoutSize(295, 218))
    item.setCrs(crs)
    item.setLayers(layers)
    item.setKeepLayerSet(True)
    item.zoomToExtent(extent)
    item.setFrameEnabled(True)
    legend = QgsLayoutItemLegend(layout)
    legend.setTitle('Field evidence')
    legend.setLinkedMap(item)
    legend.setAutoUpdateModel(False)
    lr = legend.model().rootGroup()
    lr.clear()
    for lyr in [pos, nt] + ([bog, context] if site == 'South' else []) + [outlines]:
        lr.addLayer(lyr)
    for style in [QgsLegendStyle.Title, QgsLegendStyle.Subgroup, QgsLegendStyle.SymbolLabel]:
        legend.setStyleFont(style, QFont('DejaVu Sans', 8))
    legend.setSymbolWidth(4)
    legend.setWrapString(' - ')
    layout.addLayoutItem(legend)
    legend.attemptMove(QgsLayoutPoint(316, 41))
    legend.attemptResize(QgsLayoutSize(89, 95))
    add_label(layout, 'Using this sheet', 316, 183, 89, 7, 11, True)
    add_label(layout, 'Point labels: map ID + recorded code.\nIDs link to the field-note index.\n\nColour indicates a broad habitat group.\nSeveral codes can share a boundary point.\n\nPlot outlines are survey limits.\nPoint labels do not define habitat area.', 316, 194, 89, 50, 9)
    north_label = add_label(layout, 'Grid north', 273, 45, 32, 7, 8, True)
    north_arrow = add_label(layout, '^', 290, 50, 10, 8, 18, True)
    for north_item in [north_label, north_arrow]:
        north_item.setBackgroundEnabled(True)
        north_item.setBackgroundColor(QColor(255, 255, 255, 225))
    scale = QgsLayoutItemScaleBar(layout)
    scale.setStyle('Single Box')
    scale.setLinkedMap(item)
    scale.applyDefaultSize()
    scale.setUnits(QgsUnitTypes.DistanceMeters)
    scale.setUnitsPerSegment(100)
    scale.setNumberOfSegments(2)
    scale.setNumberOfSegmentsLeft(0)
    scale.setUnitLabel('m')
    scale.setFont(QFont('DejaVu Sans', 8))
    scale.setBackgroundEnabled(True)
    scale.setBackgroundColor(QColor(255, 255, 255, 225))
    layout.addLayoutItem(scale)
    scale.attemptMove(QgsLayoutPoint(20, 247))
    add_label(layout, 'Field evidence sheet. Provisional habitat units and imagery quality flags are shown in the separate habitat layouts.', 12, 265, 396, 8, 9, True)
    credit = ('Contains modified Copernicus Sentinel data (2026). RGB 10 m; SCL quality 20 m. Supplied KML outlines. EPSG:27700.'
              if imagery_layers else 'Basemap: Esri and contributors (full credits in mapping/vegetation/README.md). Supplied KML outlines. EPSG:27700.')
    add_label(layout, credit, 12, 278, 396, 6, 8)
    p.layoutManager().addLayout(layout)
    exporter = QgsLayoutExporter(layout)
    pdf = QgsLayoutExporter.PdfExportSettings()
    pdf.dpi = 200
    assert exporter.exportToPdf(str(HERE / 'exports' / f'{site}_Phase1_Working_Map.pdf'), pdf) == QgsLayoutExporter.Success
    png = QgsLayoutExporter.ImageExportSettings()
    png.dpi = 100
    assert exporter.exportToImage(str(HERE / 'exports' / f'{site}_Phase1_Working_Map.png'), png) == QgsLayoutExporter.Success

positions.setSubsetString('')
notes.setSubsetString('')

# Keep the observation layouts separate from the provisional delineation.
if habitats.featureCount():
    reference_background = next((r for r in imagery_layers if '2025-08-17' in r.name()), background)
    draft_background = background
    for site in ['North', 'South']:
        draft = habitats.clone()
        draft.setName(f'{site} provisional units')
        draft.setSubsetString(f'"site" = \'{site}\'')
        label_layer(draft, '"habitat_id" || if("phase1_code" != \'\', \'  \' || "phase1_code", \'\')', 9, force=True)
        p.addMapLayer(draft, False)
        working.addLayer(draft).setItemVisibilityChecked(False)
        plot = outlines.clone()
        plot.setName(f'{site} survey outline')
        plot.setSubsetString(f'"site" = \'{site}\'')
        p.addMapLayer(plot, False)
        working.addLayer(plot).setItemVisibilityChecked(False)
        point = positions.clone()
        point.setName('Source vegetation positions')
        point.setSubsetString(f'"site" = \'{site}\'')
        point.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'name': 'circle', 'color': '#ffffff', 'outline_color': '#333333', 'size': '1.6'})))
        point.setLabelsEnabled(False)
        p.addMapLayer(point, False)
        working.addLayer(point).setItemVisibilityChecked(False)
        extent = QgsRectangle(plot.extent())
        extent.scale(1.1)
        layout = QgsPrintLayout(p)
        layout.initializeDefaults()
        layout.setName(f'{site} provisional habitat boundaries')
        layout.pageCollection().pages()[0].setPageSize('A3', QgsLayoutItemPage.Landscape)
        add_label(layout, f'{site} hillside: habitat evidence and provisional units', 12, 8, 395, 14, 20, True)
        add_label(layout, '11 September 2026 Sentinel-2 | RGB 10 m | Field records: 13-15 September 2026 | Independent desk interpretation', 12, 25, 395, 8, 10)
        item = QgsLayoutItemMap(layout)
        item.setId(f'{site}_habitat_main')
        layout.addLayoutItem(item)
        item.attemptMove(QgsLayoutPoint(12, 41))
        item.attemptResize(QgsLayoutSize(295, 218))
        item.setCrs(crs)
        draft_layers = ([bog, context] if site == 'South' else []) + [point, draft]
        if quality.isValid():
            draft_layers.append(quality)
        if undelineated.isValid():
            draft_layers.append(undelineated)
        draft_layers.extend([plot, draft_background])
        item.setLayers(draft_layers)
        item.setKeepLayerSet(True)
        item.zoomToExtent(extent)
        item.setFrameEnabled(True)
        legend = QgsLayoutItemLegend(layout)
        legend.setTitle('Provisional interpretation')
        legend.setLinkedMap(item)
        legend.setLegendFilterByMapEnabled(True)
        legend.setAutoUpdateModel(False)
        lr = legend.model().rootGroup()
        lr.clear()
        for lyr in [draft, undelineated, quality] + ([bog, context] if site == 'South' else []) + [point, plot]:
            if lyr.isValid():
                lr.addLayer(lyr)
        for style in [QgsLegendStyle.Title, QgsLegendStyle.Subgroup, QgsLegendStyle.SymbolLabel]:
            legend.setStyleFont(style, QFont('DejaVu Sans', 8))
        legend.setWrapString(' - ')
        legend.setSymbolWidth(4)
        layout.addLayoutItem(legend)
        legend.attemptMove(QgsLayoutPoint(316, 41))
        legend.attemptResize(QgsLayoutSize(89, 105))
        add_label(layout, '17 August 2025 reference | RGB 10 m', 316, 143, 89, 7, 8, True)
        reference = QgsLayoutItemMap(layout)
        reference.setId(f'{site}_habitat_reference')
        layout.addLayoutItem(reference)
        reference.attemptMove(QgsLayoutPoint(316, 152))
        reference.attemptResize(QgsLayoutSize(89, 60))
        reference.setCrs(crs)
        reference.setLayers([plot, reference_background])
        reference.setKeepLayerSet(True)
        reference.zoomToExtent(extent)
        reference.setFrameEnabled(True)
        add_label(layout, 'Reading the units', 316, 216, 89, 6, 9, True)
        add_label(layout, 'Dashed: provisional boundaries; low confidence.\nPurple: mixed / unresolved; no dominant code.\nGrey: undelineated. White cross: SCL flags.\nN-W01: woodland location, extent unresolved.\nE1.7: sampled wet-bog / pool-complex candidate.\nNo boundary is field verified.', 316, 224, 89, 31, 8)
        scale = QgsLayoutItemScaleBar(layout)
        scale.setStyle('Single Box')
        scale.setLinkedMap(item)
        scale.applyDefaultSize()
        scale.setUnits(QgsUnitTypes.DistanceMeters)
        scale.setUnitsPerSegment(100)
        scale.setNumberOfSegments(2)
        scale.setNumberOfSegmentsLeft(0)
        scale.setUnitLabel('m')
        scale.setFont(QFont('DejaVu Sans', 8))
        scale.setBackgroundEnabled(True)
        scale.setBackgroundColor(QColor(255, 255, 255, 225))
        layout.addLayoutItem(scale)
        scale.attemptMove(QgsLayoutPoint(20, 247))
        north = add_label(layout, 'Grid north ^', 274, 45, 31, 8, 8, True)
        north.setBackgroundEnabled(True)
        north.setBackgroundColor(QColor(255, 255, 255, 225))
        add_label(layout, 'Boundary accuracy is unquantified. Unit geometry is not verified habitat area. SCL flags are a 20 m screen; residual haze remains.', 12, 265, 396, 8, 9, True)
        add_label(layout, 'Contains modified Copernicus Sentinel data (2025, 2026). Earth Search / Copernicus. Field data: vegetation and bog workbooks. EPSG:27700.', 12, 278, 396, 6, 8)
        p.layoutManager().addLayout(layout)
        exporter = QgsLayoutExporter(layout)
        pdf = QgsLayoutExporter.PdfExportSettings()
        pdf.dpi = 200
        assert exporter.exportToPdf(str(HERE / 'exports' / f'{site}_Phase1_Boundary_Draft.pdf'), pdf) == QgsLayoutExporter.Success
        import shutil
        shutil.copy2(HERE / 'exports' / f'{site}_Phase1_Boundary_Draft.pdf', HERE / 'exports' / f'{site}_Phase1_Habitat_Map.pdf')
        png = QgsLayoutExporter.ImageExportSettings()
        png.dpi = 110
        assert exporter.exportToImage(str(HERE / 'exports' / f'{site}_Phase1_Boundary_Draft.png'), png) == QgsLayoutExporter.Success
        if summer is not None:
            detailed = p.layoutManager().duplicateLayout(layout, f'{site} high resolution interpretation')
            main = detailed.itemById(f'{site}_habitat_main')
            main.setLayers(([bog, context] if site == 'South' else []) + [point, draft, undelineated, plot, summer])
            frame, available = main.extent(), summer.extent()
            assert frame.width() <= available.width() and frame.height() <= available.height()
            dx = available.xMinimum() - frame.xMinimum() if frame.xMinimum() < available.xMinimum() else available.xMaximum() - frame.xMaximum() if frame.xMaximum() > available.xMaximum() else 0
            dy = available.yMinimum() - frame.yMinimum() if frame.yMinimum() < available.yMinimum() else available.yMaximum() - frame.yMaximum() if frame.yMaximum() > available.yMaximum() else 0
            shifted = QgsRectangle(frame.xMinimum() + dx, frame.yMinimum() + dy,
                                   frame.xMaximum() + dx, frame.yMaximum() + dy)
            assert shifted.contains(plot.extent()), 'Context shift would crop the survey outline'
            main.setExtent(shifted)
            detailed.itemById(f'{site}_habitat_reference').setLayers([plot, background])
            for entry in detailed.items():
                if isinstance(entry, QgsLayoutItemLegend):
                    root = entry.model().rootGroup()
                    for node in list(root.children()):
                        if node.name() == quality.name():
                            root.removeChildNode(node)
                if not isinstance(entry, QgsLayoutItemLabel):
                    continue
                value = entry.text()
                value = value.replace(f'{site} hillside: habitat evidence and provisional units', f'{site} hillside: summer structural reference')
                value = value.replace('11 September 2026 Sentinel-2 | RGB 10 m | Field records: 13-15 September 2026 | Independent desk interpretation',
                                      '16 June 2023 GE01 | Source 0.46 m; displayed at 0.7 m | Compared with September 2026 field evidence')
                value = value.replace('17 August 2025 reference | RGB 10 m', '11 September 2026 comparison | RGB 10 m')
                value = value.replace('Grey: undelineated. White cross: SCL flags.', 'Grey: undelineated; habitat extent unresolved.')
                value = value.replace('Wooded edges also use 7 April 2025 context.', 'Historical structure does not confirm 2026 cover.')
                value = value.replace('Boundary accuracy is unquantified. Unit geometry is not verified habitat area. SCL flags are a 20 m screen; residual haze remains.',
                                      'Historical structural reference. Dashed units retain provisional status. Image date differs from the 2026 field survey.')
                value = value.replace('Contains modified Copernicus Sentinel data (2025, 2026). Earth Search / Copernicus. Field data: vegetation and bog workbooks. EPSG:27700.',
                                      'Main: Esri, Maxar, Earthstar Geographics, GIS User Community. Inset: modified Copernicus Sentinel data (2026). EPSG:27700.')
                entry.setText(value)
            high_exporter = QgsLayoutExporter(detailed)
            assert high_exporter.exportToPdf(str(HERE / 'exports' / f'{site}_High_Resolution_Interpretation.pdf'), pdf) == QgsLayoutExporter.Success
            assert high_exporter.exportToImage(str(HERE / 'exports' / f'{site}_High_Resolution_Interpretation.png'), png) == QgsLayoutExporter.Success

p.setFileName(str(HERE / 'Arran_Phase1_Working.qgz'))
assert p.write()
checks = {'vegetation_positions': positions.featureCount(), 'field_note_positions': notes.featureCount(),
          'bog_phase1_sites': bog.featureCount(), 'bog_context_sites_without_phase1_plant_lists': context.featureCount(),
          'habitat_polygons_digitised': habitats.featureCount(), 'layouts': len(p.layoutManager().layouts()),
          'network_access': False,
          'imagery_status': ('; '.join(layer.name() for layer in imagery_layers)
                             if imagery_layers else 'No imagery files available locally'),
          'complete_phase1_habitat_map': False}
checks['summer_high_resolution_layouts'] = summer is not None
checks['lidar_2025_structural_layers'] = lidar_ready
if habitats.featureCount():
    checks['field_verified_boundaries'] = 0
    checks['units_with_provisional_source_code'] = sum(bool(f['phase1_code']) for f in habitats.getFeatures())
assert checks['vegetation_positions'] == 73 and checks['bog_phase1_sites'] == 7
(HERE / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
print(json.dumps(checks, indent=2))
