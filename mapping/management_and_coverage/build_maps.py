"""Continue the existing QGIS project with management evidence and survey locations.

Run with /usr/bin/python3 (QGIS). No network, habitat redelineation, spatial
interpolation, survey-radius buffers or inferred operating effort.
"""
from pathlib import Path
import collections
import csv
import hashlib
import json
import os
import re
import sys
import warnings
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--only-bird-pdfs',action='store_true',help='Refresh project/supporting layers, export only the two changed bird plates')
args=parser.parse_args()
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from qgis.core import *
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QColor, QFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from insect_source import load_table
PHASE=HERE.parent/'phase1_working'
for folder in ['data','tables','exports']:
    (HERE/folder).mkdir(exist_ok=True)
app=QgsApplication([],False);app.initQgis()
p=QgsProject.instance()
project=PHASE/'Arran_Phase1_Working.qgz'
assert p.read(str(project))
old_layouts={l.name() for l in p.layoutManager().layouts() if not l.name().startswith('Management / ') and not l.name().startswith('Survey locations / ')}
old_habitats=p.mapLayersByName('Habitat polygons - editable')[0]
habitat_wkb={f['habitat_id']:bytes(f.geometry().asWkb()).hex() for f in old_habitats.getFeatures()}
for layout in list(p.layoutManager().layouts()):
    if layout.name().startswith(('Management / ','Survey locations / ')):
        p.layoutManager().removeLayout(layout)
root=p.layerTreeRoot()
for group in list(root.children()):
    if group.name()=='05 Management and survey locations':
        ids=[n.layerId() for n in group.findLayers()]
        root.removeChildNode(group)
        for lid in ids:p.removeMapLayer(lid)
group=root.addGroup('05 Management and survey locations')
gpkg=HERE/'data/management_and_coverage.gpkg'
crs=QgsCoordinateReferenceSystem('EPSG:27700')
transform=QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'),crs,p)


def read(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig')))


def save(name, rows):
    fields=list(dict.fromkeys(k for r in rows for k in r)) or ['no_rows']
    with (HERE/'tables'/f'{name}.csv').open('w',encoding='utf-8',newline='') as stream:
        w=csv.DictWriter(stream,fields,lineterminator='\n');w.writeheader();w.writerows(rows)


def spatial(lat,lon):
    try:lat,lon=float(lat),float(lon)
    except (TypeError,ValueError):return None
    if not (55.68<=lat<=55.73 and -5.31<=lon<=-5.23):return None
    return QgsGeometry.fromPointXY(transform.transform(QgsPointXY(lon,lat)))


def layer(name,kind,records):
    fields=list(dict.fromkeys(k for r,g in records for k in r)) or ['record_id']
    mem=QgsVectorLayer(f'{kind}?crs=EPSG:27700',name,'memory')
    mem.dataProvider().addAttributes([QgsField(k,QVariant.String) for k in fields]);mem.updateFields()
    features=[]
    for row,geom in records:
        f=QgsFeature(mem.fields());f.setAttributes([str(row.get(k,'')) for k in fields])
        if geom is not None:f.setGeometry(geom)
        features.append(f)
    mem.dataProvider().addFeatures(features)
    opts=QgsVectorFileWriter.SaveVectorOptions();opts.driverName='GPKG';opts.layerName=name
    opts.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteLayer if gpkg.exists() else QgsVectorFileWriter.CreateOrOverwriteFile
    result=QgsVectorFileWriter.writeAsVectorFormatV3(mem,str(gpkg),p.transformContext(),opts)
    assert result[0]==QgsVectorFileWriter.NoError,result
    out=QgsVectorLayer(f'{gpkg}|layername={name}',name,'ogr');assert out.isValid()
    p.addMapLayer(out,False);group.addLayer(out).setItemVisibilityChecked(False)
    return out


def label(lyr,expression,size=6):
    pal=QgsPalLayerSettings();pal.fieldName=expression;pal.isExpression=True
    fmt=QgsTextFormat();fmt.setFont(QFont('DejaVu Sans'));fmt.setSize(size)
    buf=QgsTextBufferSettings();buf.setEnabled(True);buf.setSize(.8);buf.setColor(QColor('white'));fmt.setBuffer(buf)
    pal.setFormat(fmt);lyr.setLabeling(QgsVectorLayerSimpleLabeling(pal));lyr.setLabelsEnabled(True)


outline=p.mapLayersByName('Supplied plot boundaries')[0].clone()
outline.setName('Survey outlines - management context')
outline.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'0,0,0,0','outline_color':'#192e3c','outline_width':'.65'}))
p.addMapLayer(outline,False);group.addLayer(outline)
plots={f['site']:f.geometry() for f in outline.getFeatures()}
plot_layers={}
for site in plots:
    target=outline.clone();target.setName(site+' outline - survey facets');target.setSubsetString(f'"site"=\'{site}\'')
    p.addMapLayer(target,False);group.addLayer(target).setItemVisibilityChecked(False);plot_layers[site]=target


def where(geom):
    return ' | '.join(s for s,g in plots.items() if geom and geom.intersects(g)) or 'outside supplied plot polygons'


paths_source=QgsVectorLayer(str(HERE/'source/official_core_paths.geojson'),'source','ogr')
assert paths_source.isValid() and paths_source.crs()==crs
path_rows=[];path_records=[]
for f in paths_source.getFeatures():
    row={'route_id':f['PATH_NAME'],'location':f['LOCATION'],
         'route_form':'Road (official plan Map 1)' if f['PATH_NAME']=='AR13' else 'Adopted core path; surface not classified here',
         'source':'North Ayrshire Council adopted core paths; retrieved 2026-11-25',
         'interpretation':'Route geometry only; not all paths, visitor intensity or ecological impact'}
    path_records.append((row,f.geometry()))
    for site,plot in plots.items():
        path_rows.append(dict(row)|{'plot':site,'distance_to_plot_m':round(f.geometry().distance(plot),2),
                                   'length_inside_plot_m':round(f.geometry().intersection(plot).length(),2)})
paths=layer('Adopted core routes', 'MultiLineString',path_records)
paths.renderer().setSymbol(QgsLineSymbol.createSimple({'line_color':'#99552c','line_width':'.7','line_style':'dash'}))
label(paths,'"route_id" || if("route_id"=\'AR13\',\' road\',\'\')',7)
save('route_plot_relationships',path_rows)

positions=read(HERE.parent/'vegetation/tables/vegetation_positions_spatial_checked.csv')
pos_index={r['point_id']:r for r in positions}
actions={
 'herbivore_impact_check':('H','Check browsing and regeneration','Inspect browsed stems, seedling size classes and deer/sheep signs; consider paired small exclosures with reference plots if feasible.','Separate deer from sheep impacts; quantify repeated impact and regeneration before choosing herbivore action.'),
 'wet_habitat_safeguard_review':('W','Safeguard wet / open habitat','Check wetland extent, hydrology and access vulnerability before choosing tree establishment or route changes.','Confirm peat depth, water pathways and open-habitat objectives before any hydrological works; no ditch prescription.'),
 'rhododendron_identity_extent_check':('R','Verify rhododendron identity and extent','Locate source records and confirm identity, extent and access before evaluating phased control and follow-up regeneration.','Genus-only notes do not establish R. ponticum; confirm mapped extent, treatment feasibility and permissions.'),
 'woodland_regeneration_review':('T','Review woody natural regeneration','Check existing trees, seed sources and seedling establishment, jointly with browsing and wet / open habitat.','Tree presence does not establish woodland across a candidate envelope; retain wet / open objectives and reference plots.')}
evidence=[];management_records=[];at_point=collections.defaultdict(list)
for i,row in enumerate(read(HERE/'source/management_evidence_shortlist.csv'),1):
    loc=pos_index[row['point_id']];geom=spatial(loc['latitude'],loc['longitude']) if loc['map_status']=='shown_at_source_coordinate' else None
    code,title,action,condition=actions[row['candidate_action']]
    units=[f['habitat_id'] for f in old_habitats.getFeatures() if geom and geom.intersects(f.geometry())]
    record={'management_id':f'M{i:03d}','point_id':row['point_id'],'reported_site':row['site'],'priority_code':code,'priority':title,
            'candidate_action':action,'conditions_before_action':condition,'confidence':'Reported field evidence at a source position; extent and intervention suitability unverified',
            'field_date':'2026-09-13 to 2026-09-15','habitat_source':row['habitat_source'],
            'target_note_source':row['target_note_source'],'taxon_labels_source':row['taxon_labels_source'],'source_rows':row['source_rows'],
            'latitude_source':loc['latitude'],'longitude_source':loc['longitude'],'coordinate_plot':where(geom),
            'overlapping_candidate_unit_ids':' | '.join(units),'candidate_unit_boundary_status':'Provisional, low confidence; no field-validated boundary',
            'map_status':'source_position_shown' if geom else 'withheld_distant_source_coordinate'}
    evidence.append(record);management_records.append((record,geom));at_point[loc['point_id']].append(record)
management=layer('Management evidence - one row per priority','Point',management_records)
summary_records=[]
for pid,rr in sorted(at_point.items()):
    loc=pos_index[pid];geom=spatial(loc['latitude'],loc['longitude']) if loc['map_status']=='shown_at_source_coordinate' else None
    record={'point_id':pid,'priority_codes':'/'.join(sorted({r['priority_code'] for r in rr})),
            'management_ids':' | '.join(r['management_id'] for r in rr),'reported_site':loc['site'],
            'coordinate_plot':where(geom),'source_rows':loc['source_rows']}
    summary_records.append((record,geom))
summary_layer=layer('Management evidence - combined location labels','Point',summary_records)
summary_layer.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':'#fff9d8','outline_color':'#172c38','size':'2.2','outline_width':'.4'}))
label(summary_layer,'"point_id" || \' \' || "priority_codes"',6.6)
save('management_evidence',evidence)
for action,(code,title,_,__) in actions.items():
    lyr=management.clone();lyr.setName(title);lyr.setSubsetString(f'"priority_code"=\'{code}\'')
    color={'H':'#b66b25','W':'#287eaa','R':'#a43574','T':'#34713f'}[code]
    lyr.renderer().setSymbol(QgsMarkerSymbol.createSimple({'color':color,'size':'2.6','outline_color':'white','outline_width':'.3'}))
    p.addMapLayer(lyr,False);group.addLayer(lyr).setItemVisibilityChecked(False)

unit_context=old_habitats.clone();unit_context.setName('Seven provisional units - management context')
unit_context.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color':'211,198,225,45','outline_color':'#695974','outline_style':'dash','outline_width':'.45'})))
p.addMapLayer(unit_context,False);group.addLayer(unit_context).setItemVisibilityChecked(False)

# Result state and coordinate status are separate fields. Null geometry remains
# in the editable layer/table, so missing locations do not disappear from counts.
records=[]
def observation(method,ident,lat,lon,state,basis,date='',effort='',source='',location_key='',extra=None):
    geom=spatial(lat,lon)
    row={'method':method,'record_id':ident,'result_state':state,'latitude':lat,'longitude':lon,
         'location_status':'recorded_coordinates' if geom else 'location_unresolved',
         'coordinate_plot':where(geom),'date':date,'nominal_effort':effort,'effective_effort':'unknown',
         'result_basis':basis,'source':source,'source_location_key':location_key}
    row.update(extra or {});records.append((row,geom))

for r in positions:
    observation('vegetation',r['point_id'],r['latitude'] if r['map_status']=='shown_at_source_coordinate' else '',r['longitude'] if r['map_status']=='shown_at_source_coordinate' else '',
                'reported_detection','DAFOR and habitat source rows; position is not an independent quadrat',source=r['source_rows'],location_key=r['point_id'],extra={'reported_site':r['site'],'source_occurrence_rows':r['occurrence_rows'],'latitude_source':r['latitude'],'longitude_source':r['longitude']})
inv=read(ROOT/'results/current/insect/events.csv');invo=read(ROOT/'results/current/insect/occurrences.csv')
for r in inv:
    oo=[o for o in invo if o['eventID_analysis']==r['eventID']]
    state='reported_detection' if any(o['status_analysis']=='present' for o in oo) else 'explicit_nondetection' if oo and all(o['status_analysis']=='recorded_zero' for o in oo) else 'result_missing_or_unknown'
    method='moth_trap' if r['method']=='moth_trap' else 'insect_sweep'
    observation(method,r['eventID'],r['latitude'],r['longitude'],state,'Source occurrenceStatus; exact-link eligibility and taxon ranks remain separate',r['eventDate'],
                '1 nominal trap-night; approximately 12 h' if method=='moth_trap' else r['declared_size']+' '+r['size_unit'],r['source_file']+':'+r['source_row'],r['eventID'],
                {'coordinate_basis':r['coordinate_basis'],'event_join':'provisional bog alias' if any(o['event_join']=='provisional_bog_alias' for o in oo) else 'exact',
                 'source_occurrence_rows':r['source_occurrence_rows'],'duplicate_occurrence_ids':any(o['duplicate_occurrenceID']=='True' for o in oo)})
bird_inventory=read(ROOT/'results/bird_bat_integration/event_location_and_recording_status.csv')
bird_raw={r['eventID']:r for r in load_table('Sampling Events','bird_bat')}
for r in bird_inventory:
    raw=bird_raw[r['eventID']]
    state=r['recording_data_state'] if r['coverage']=='NA_or_blank_only' else 'reported_detection' if int(r['positive_taxon_label_cells']) else 'explicit_nondetection'
    observation('bird_point_count' if r['method']=='point_count' else 'acoustic',r['eventID'],r['decimalLatitude'],r['decimalLongitude'],state,
                'Status-based taxon-label detection cells; no inferred individual counts',r['event_date'],str(raw.get('samplingEffort') or ''),
                raw['source_file']+':Sampling Events:'+r['source_event_row'],str(raw.get('locality') or ''),
                {'processing_method':r['method'],'station':r.get('station',''),'reported_site':r.get('site',''),
                 'source_occurrence_rows':r['source_occurrence_rows'],'device_identity':'Not inferred from processing events or source locality text',
                 'location_status':'converted_source_address','latitude_source':raw.get('decimalLatitude',''),'longitude_source':raw.get('decimalLongitude',''),
                 'source_snapshot_address':r['source_snapshot_address'],'current_source_address':r['current_source_address'],
                 'source_correction_applied':r['source_correction_applied'],'coordinateUncertaintyInMeters':r['coordinateUncertaintyInMeters'],
                 'coordinate_basis':r['conversion_source']+'; '+r['conversion_date'],
                 'inside_declared_plot':r['inside_declared_plot'],'distance_to_declared_plot_m':r['distance_to_declared_plot_m'],
                 'recording_data_state':r['recording_data_state'],'NA_interpretation':r['NA_interpretation'],
                 'recording_state_basis':r['recording_state_basis']})
for r in read(ROOT/'results/current/mammal/events.csv'):
    observation('camera',r['eventID'],r['latitude_analysis'],r['longitude_analysis'],
                'reported_detection' if int(r['referenced_photo_rows']) else 'result_missing_or_unknown',
                'Table-referenced photographs; empty event has no verified absence',r['date_analysis'],r['nominal_camera_days']+' nominal camera-days',
                'data/raw/mammals.xlsx:Sampling Events:'+r['source_row'],r['CameraID'],{'camera_id':r['CameraID'],'source_occurrence_rows':r['referenced_photo_rows'],
                 'failure_note':'Methods report one device failed from outset; identity/timing not assigned to this table row'})
aquatic={r['eventID']:r for r in read(ROOT/'results/current/bog/aquatic_event_summary.csv')}
phase={r['eventID']:r for r in read(ROOT/'results/current/bog/phase1_site_summary.csv')}
for r in read(ROOT/'results/current/bog/events.csv'):
    method=r['method'];result=phase.get(r['eventID_analysis'],{}) if method=='phase1' else aquatic.get(r['eventID_analysis'],{})
    source_count=result.get('plant_label_rows','') if method=='phase1' else result.get('source_occurrence_rows','')
    state='explicit_nondetection' if 'zero' in result.get('observation_state','') else 'reported_detection' if int(source_count or 0) else 'result_missing_or_unknown'
    observation('bog_phase1' if method=='phase1' else method,r['eventID_analysis'],r['latitude'],r['longitude'],state,
                'Phase 1 plant list' if method=='phase1' else 'Aquatic source records, method kept separate',r['date_analysis'],
                '120 nominal dips / site (2 samplers x 10 x 6)' if method=='pond_dip' else '60 nominal kicks / site (10 x 6)' if method=='kick_sample' else 'Phase 1 site; DAFOR categories',
                'data/raw/bog.xlsx:Sampling Events:'+r['source_row'],r['eventID_analysis'],{'source_occurrence_rows':source_count,'source_event_id':r['eventID_source']})

coverage=layer('Survey records - location and result status','Point',records)
rows=[r for r,g in records];save('survey_event_location_inventory',rows)
save('unresolved_survey_locations',[r for r,g in records if g is None])
vegetation_unlocated=read(ROOT/'results/current/vegetation/rows_without_coordinates.csv')
save('vegetation_occurrence_rows_without_coordinates',vegetation_unlocated)
layer('Vegetation unlocated occurrence rows (13)','Point',[(r,None) for r in vegetation_unlocated])
bird_locations=read(ROOT/'results/bird_bat_integration/survey_location_summary.csv')
location_records=[]
for row in bird_locations:
    geometry=spatial(row['decimalLatitude'],row['decimalLongitude']);assert geometry is not None
    distance=geometry.distance(plots[row['site']])
    assert abs(distance-float(row['distance_to_declared_plot_m']))<.02
    assert plots[row['site']].intersects(geometry)==(row['inside_declared_plot']=='True')
    row['map_label']=row['location_id']+('*' if row['inside_declared_plot']=='False' else '')
    if row['survey_method']=='acoustic':
        row['map_label']+=' '+row['event_count']+'e'
        if int(row['events_recording_data_unavailable'])+int(row['events_prior_entry_omission']):
            row['map_label']+=' /'+str(int(row['events_recording_data_unavailable'])+int(row['events_prior_entry_omission']))+'NA'
    location_records.append((row,geometry))
bird_points=layer('Bird and bat survey address locations (18)','Point',location_records)
save('bird_bat_survey_address_locations',[r for r,g in location_records])
for method in ['bird_point_count','acoustic']:
    rows_for_method=[(r,g) for r,g in location_records if r['survey_method']==method]
    lyr=layer('Address locations - '+method,'Point',rows_for_method)
    symbols=[]
    for state,color,shape,title_state in [
        ('reported_detection','#276b65','circle','Location has source detections'),
        ('detections_and_unavailable_or_missing','#985c9c','diamond','Location has detections and NA periods'),
        ('recording_data_unavailable','#737983','square','Recording data unavailable'),
        ('entry_omission_unresolved','#d38b25','triangle','Prior entry omission unresolved')]:
        symbols.append(QgsRendererCategory(state,QgsMarkerSymbol.createSimple({'name':shape,'color':color,'size':'3','outline_color':'white','outline_width':'.35'}),title_state))
    lyr.setRenderer(QgsCategorizedSymbolRenderer('location_result_state',symbols));label(lyr,'"map_label"',7)
    # Save individual processing/visit events separately; map unique addresses.
    if method=='bird_point_count':bird_station_layer=lyr
    else:acoustic_location_layer=lyr
methods=[('vegetation','Vegetation record positions'),('insect_sweep','Sweep-net source events'),('moth_trap','Moth trap-night events'),
         ('bird_point_count','Bird point-count visits'),('acoustic','Bird / bat acoustic processing events'),('camera','Camera-date events'),
         ('pond_dip','Pond-dip sites'),('kick_sample','Stream kick-sampling sites'),('bog_phase1','Bog Phase 1 plant sites')]
notes={
 'vegetation':'368 occurrence rows, 75 numeric source positions: 73 shown and two distant positions withheld. Thirteen occurrence rows lack numeric coordinates. Available transect/event IDs do not define a surveyed line or independent quadrats.',
 'insect_sweep':'75 event definitions all have source results. Eight numeric locations remain unresolved. South W1-W10 now have 19 rows / quantity 24, including explicit W6 zero. Source protocol says four sweeps; do not combine mixed taxon ranks into species richness.',
 'moth_trap':'Two nominal trap-nights, one per slope, 13-14 September. Twelve hours is protocol duration, not validated operating time. South source dates are resolved only in separate derived fields.',
 'bird_point_count':'Twelve visits at six stations, joined to the supplied converted source addresses. N1-N3 / S1-S3 label stations, not separate repeat visits. Coordinates represent survey locations; field GPS uncertainty is unknown. Ten-minute visits remain nominal.',
 'acoustic':'32 bird / 21 bat processing events at 12 source-address locations, not 53 devices or nights. Five bird events remain NA: three periods have no recording data under README row 31; two retain prior entry-omission histories. Effective operating duration is unknown. Labels show processing events (e) and NA periods; A IDs are address labels, not device IDs.',
 'camera':'Nine camera-date rows, three camera IDs, 6.5 nominal camera-days; effective operating time unknown. Two events have no photo-table entries, not verified absence. One failed device is reported but cannot be assigned to an event. Camera3 numeric placement remains unresolved; relocation history is not reconstructed.',
 'pond_dip':'Nine aquatic sites. Each has six within-site replicates under the nominal 120-dip protocol; these do not become 54 independent sites. This layer is separate from the seven Phase 1 plant sites.',
 'kick_sample':'Two stream sites, one per source slope after the confirmed South identifier correction. Sixty nominal kicks per site, six within-site replicates. A source zero is a reported aquatic non-detection, not zero stream biodiversity.',
 'bog_phase1':'Seven Phase 1 plant sites. The first two aquatic sites have habitat descriptions only and are not two additional plant surveys. Do not combine these sites with the main vegetation positions as independent replicated samples.'}
effort=[];facet_layers={}
for method,title in methods:
    rr=[(r,g) for r,g in records if r['method']==method]
    spatial_keys={bytes(g.asWkb()).hex() for r,g in rr if g is not None}
    counts=collections.Counter(r['result_state'] for r,g in rr)
    effort.append({'method':method,'recording_unit':title,'source_records':len(rr),'records_with_numeric_locations':sum(g is not None for r,g in rr),
                   'distinct_mapped_coordinate_locations':len(spatial_keys),'records_with_unresolved_locations':sum(g is None for r,g in rr),
                   'records_with_detections':counts['reported_detection'],'records_with_explicit_nondetection':counts['explicit_nondetection'],
                   'records_with_missing_or_unknown_results':counts['result_missing_or_unknown']+counts['recording_data_unavailable']+counts['entry_omission_unresolved'],
                   'records_with_recording_data_unavailable':counts['recording_data_unavailable'],
                   'records_with_prior_entry_omission':counts['entry_omission_unresolved'],
                   'unique_source_locality_labels':len({r['source_location_key'] for r,g in rr if r['source_location_key']}),
                   'additional_unlocated_occurrence_rows':len(vegetation_unlocated) if method=='vegetation' else '',
                   'effective_effort':'unknown; no comparable detection rate calculated','interpretation':notes[method]})
    lyr=layer('Locations - '+method,'Point',rr)
    categories=[]
    for state,color,shape,title_state in [('reported_detection','#2a7767','circle','Source detections'),('explicit_nondetection','#397ca9','square','Explicit source non-detection'),('result_missing_or_unknown','#d38b25','triangle','Result missing / unknown'),('recording_data_unavailable','#737983','square','Recording data unavailable'),('entry_omission_unresolved','#d38b25','triangle','Prior entry omission unresolved')]:
        symbol=QgsMarkerSymbol.createSimple({'name':shape,'color':color,'outline_color':'white','outline_width':'.35','size':'2.5'})
        categories.append(QgsRendererCategory(state,symbol,title_state))
    lyr.setRenderer(QgsCategorizedSymbolRenderer('result_state',categories));facet_layers[method]=lyr
facet_layers['bird_point_count']=bird_station_layer
facet_layers['acoustic']=acoustic_location_layer
bird_site_layers={}
for method in ['bird_point_count','acoustic']:
    for site in ['North','South']:
        filtered=facet_layers[method].clone()
        filtered.setName('Address locations - '+method+' - '+site)
        assert filtered.setSubsetString('"site" = '+"'"+site+"'")
        p.addMapLayer(filtered,False);group.addLayer(filtered).setItemVisibilityChecked(False)
        bird_site_layers[(method,site)]=filtered
save('method_effort_and_completeness',effort)

priorities=[
 {'priority':'Resolve remaining spatial / deployment metadata','trigger':'Bird point-count / acoustic coordinates are now linked to 18 addresses. Eight insect events, Camera3 and 13 vegetation rows remain unlocated; two vegetation positions are distant.',
  'next_observation':'Retain the completed bird coordinate conversion; reconcile only remaining original coordinates and actual deployment history when existing evidence is available.',
  'decision_affected':'Where evidence supports habitat or access action; no spatial coverage or absence conclusion until resolved.'},
 {'priority':'Repeat method-matched baseline','trigger':'Sweep dates differ by slope, single moth night and unequal / unknown audio or camera operating time.',
  'next_observation':'Repeat the same methods and taxonomic resolution across habitat, topography and route-distance strata; log timing, failures and subsamples.',
  'decision_affected':'Whether apparent differences persist under comparable effort; no site ranking from current counts.'},
 {'priority':'Regeneration and wet / open habitat','trigger':'Browsed hawthorn / grazing notes and wetland source records overlap possible woody recovery priorities.',
  'next_observation':'Measure seedlings, browse signs, peat / hydrology and reference plots; repeat through time and consider paired small exclosures.',
  'decision_affected':'Natural regeneration versus keeping wet / open habitat; conditions for local planting or herbivore action.'},
 {'priority':'Access and rhododendron field checks','trigger':'Adopted routes intersect the North plot; rhododendron notes give identity / extent leads, not impact measurements.',
  'next_observation':'Verify plant identity and patches; record visitor / dog use and repeat path-condition and sensitive-receptor observations.',
  'decision_affected':'Whether and where phased control, targeted interpretation or route planning is justified; no automatic closures or buffers.'}]
save('monitoring_priorities',priorities)


def add_text(layout,text,x,y,w,h,size=9,bold=False):
    item=QgsLayoutItemLabel(layout);item.setText(text)
    font=QFont('DejaVu Sans');font.setPointSizeF(size);font.setBold(bold);item.setFont(font)
    item.setFontColor(QColor('#193343'));layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h));return item


def map_item(layout,layers,site,x,y,w,h):
    item=QgsLayoutItemMap(layout);layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h))
    item.setCrs(crs);item.setLayers(layers);item.setKeepLayerSet(True)
    rect=QgsRectangle(plots[site].boundingBox());rect.scale(1.12);item.zoomToExtent(rect);item.setFrameEnabled(True)
    item.setFrameStrokeColor(QColor('#9bacae'));item.setFrameStrokeWidth(QgsLayoutMeasurement(.2))
    add_text(layout,'N\n↑',x+w-12,y+2,10,17,11,True)
    bar=QgsLayoutItemScaleBar(layout);bar.setStyle('Single Box');bar.setLinkedMap(item);bar.applyDefaultSize()
    bar.setUnits(Qgis.DistanceUnit.Meters);bar.setUnitsPerSegment(100);bar.setNumberOfSegments(2);bar.setNumberOfSegmentsLeft(0);bar.setUnitLabel('m')
    bar.setFont(QFont('DejaVu Sans',7));layout.addLayoutItem(bar);bar.attemptMove(QgsLayoutPoint(x+3,y+h-12))
    return item


def new_layout(name,title,subtitle):
    layout=QgsPrintLayout(p);layout.initializeDefaults();layout.pageCollection().pages()[0].setPageSize('A3',QgsLayoutItemPage.Landscape)
    layout.setName(name);p.layoutManager().addLayout(layout)
    add_text(layout,title,10,7,400,13,18,True);add_text(layout,subtitle,10,23,400,12,8.5)
    return layout


def export(layout,name):
    if args.only_bird_pdfs and name not in {'Survey_Locations_bird_point_count','Survey_Locations_acoustic'}:return
    settings=QgsLayoutExporter.PdfExportSettings();settings.dpi=170
    assert QgsLayoutExporter(layout).exportToPdf(str(HERE/'exports'/f'{name}.pdf'),settings)==QgsLayoutExporter.Success
    png=QgsLayoutExporter.ImageExportSettings();png.dpi=100
    assert QgsLayoutExporter(layout).exportToImage(str(HERE/'exports'/f'{name}.png'),png)==QgsLayoutExporter.Success


summer=p.mapLayersByName('Summer structural reference 2023-06-16 - GE01 source 0.46 m')[0]
background=p.mapLayersByName('Sentinel-2 2026-09-11 - RGB 10 m')[0]
for site in ['North','South']:
    layout=new_layout('Management / '+site,site+' plot: management evidence and adopted routes',
                      'Field evidence: September 2026. Historical background: GE01, 16 June 2023 (0.46 m source / 0.7 m crop). Prepared 26 November 2026.')
    map_item(layout,[summary_layer,paths,plot_layers[site],unit_context,summer],site,10,40,268,215)
    add_text(layout,'Management leads at source positions',286,40,124,12,11,True)
    content='H  Browsing / regeneration check\nW  Wet / open habitat safeguard\nR  Rhododendron identity / extent\nT  Woody natural regeneration\n\nLetters can overlap at one location.\nSource IDs link to the evidence table.\n\nDark solid line: supplied plot\nPurple dashed: seven provisional units\nBrown dashed: adopted core routes\nAR13 is a road in the official plan.\n\nRoute intersection in North:\nAR12: 473.67 m; AR13: 280.26 m.\nSouth: no intersection with these\nadopted core routes. Other paths\nand informal access may exist.\n\nNo visitor counts, measured tourism\nimpact, management boundaries,\nengineering areas or fixed exclusion\nbuffers are inferred.'
    add_text(layout,content,286,55,124,180,9)
    add_text(layout,'Before intervention: repeat seedling and\nbrowse plots; check wetland hydrology;\nconfirm rhododendron identity / extent;\nreview seed sources and establishment.',286,192,124,30,9)
    add_text(layout,'Field evidence and candidate actions',286,232,124,10,10,True)
    add_text(layout,'tables/management_evidence.csv\nConditions precede any intervention.',286,245,124,20,8.5)
    add_text(layout,'Imagery: Esri World Imagery / GE01, Maxar and contributors, Wayback release 2025-09-04. Routes: North Ayrshire Council (retrieved 25 Nov 2026); contains OS data © Crown copyright.\nPoints remain at reported coordinates even where a source slope label disagrees. Provisional units are context only; undelineated land remains unclassified. No field-verified habitat area is implied.',10,265,400,23,8)
    export(layout,site+'_Management_and_Access')

for method,title in methods:
    row=next(r for r in effort if r['method']==method)
    layout=new_layout('Survey locations / '+method,title+': locations and recording gaps',
                      'Separate recording units. Field dates: 13–16 September 2026 as recorded. Background: Sentinel-2, 11 September 2026, 10 m. Prepared 26 November 2026.')
    for site,x in [('North',10),('South',153)]:
        add_text(layout,site+' supplied plot',x,38,136,10,11,True)
        map_item(layout,[bird_site_layers.get((method,site),facet_layers[method]),plot_layers[site],background],site,x,50,136,175)
        if not row['records_with_numeric_locations']:
            notice=add_text(layout,'Locations not plotted\nNumeric coordinates unavailable\nThis is not an unsurveyed-area map.',x+12,112,112,26,9,True)
            notice.setBackgroundEnabled(True);notice.setBackgroundColor(QColor(255,255,255,230))
    add_text(layout,'Recording units and limitations',298,40,112,13,11,True)
    import textwrap
    wrapped='\n'.join(textwrap.wrap(notes[method],width=43))
    add_text(layout,wrapped,298,56,112,155,9)
    stats=(f"Source records: {row['source_records']}\nRecords with numeric locations: {row['records_with_numeric_locations']}\nDistinct mapped coordinates: {row['distinct_mapped_coordinate_locations']}\nUnresolved location records: {row['records_with_unresolved_locations']}\nDetection / explicit non-detection / unavailable or missing: {row['records_with_detections']} / {row['records_with_explicit_nondetection']} / {row['records_with_missing_or_unknown_results']}")
    if method=='acoustic':stats+='\nNA: 3 recording-data unavailable; 2 prior entry omissions'
    add_text(layout,stats,10,232,284,39,9)
    if method in {'bird_point_count','acoustic'}:
        add_text(layout,'Circle: source detections\nDiamond: detections plus NA periods\n* Source position outside declared plot\nEach panel shows its source-assigned plot.\nNo point was moved or snapped.',298,218,112,36,8.5)
        add_text(layout,'Imagery: ESA / Copernicus Sentinel-2 via Earth Search, 11 Sep 2026, 10 m. Converted addresses: GeocachingToolbox, 26 Nov. WGS84; field GPS accuracy unknown. Three address locations lie 5.13–23.66 m beyond their declared plot.\nThe three recording-unavailable periods are not successful non-detections; the two earlier entry omissions retain their specific evidence. Orphan bat occurrence is not mapped.\n65 defined events join 18 addresses (6 count stations / 12 acoustic locations). Positions do not establish device identity, successful recording duration or animal positions.',10,271,400,20,7.8)
    else:
        add_text(layout,'Green circle: source detection\nBlue square: explicit source non-detection\nAmber triangle: result missing / unknown',298,218,112,29,8.5)
        add_text(layout,'Points show recorded locations only. Repeated visits can occupy one point. No sampling-radius buffers, surveyed-area percentages or unobserved habitat absences are inferred.\nUnlocated records remain in the editable layer and table. Effective effort is unknown; nominal effort is listed separately. Bird address conversions retain unknown field GPS accuracy.\nSentinel-2: ESA / Copernicus, Earth Search. Insect and bird online values read 26 Nov (listed modified 25 Nov 15:23 / 20:04); other groups 24 Nov. See method_effort_and_completeness.csv.',10,271,400,20,7.8)
    export(layout,'Survey_Locations_'+method)

p.setFilePathStorage(Qgis.FilePathType.Relative)
p.setFileName(str(project));assert p.write()
assert {l.name() for l in p.layoutManager().layouts()} >= old_layouts
assert habitat_wkb=={f['habitat_id']:bytes(f.geometry().asWkb()).hex() for f in old_habitats.getFeatures()}
checks={'review_date':'2026-11-26','existing_layouts_preserved':sorted(old_layouts),
        'new_management_layouts':2,'new_method_layouts':len(methods),'total_layouts':len(p.layoutManager().layouts()),
        'management_priority_rows':len(evidence),'management_source_locations':len(at_point),
        'management_unlocated_rows':sum(g is None for r,g in management_records),
        'survey_record_rows':len(rows),'method_counts':effort,'habitat_geometries_unchanged':True,
        'existing_boundary_count':len(habitat_wkb),'no_radius_buffers_or_coverage_percentages':True,
        'bird_bat_events_with_coordinates':65,'bird_bat_unique_address_locations':18,
        'bird_bat_outside_declared_plot_locations':3,'bird_bat_outside_declared_plot_events':13,
        'no_point_snapping':True,'field_coordinate_uncertainty_not_imputed':True,
        'qgis_version':Qgis.QGIS_VERSION,'all_new_layers_valid':all(n.layer().isValid() for n in group.findLayers()),
        'source_hashes':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((HERE/'source').rglob('*')) if f.is_file()}}
(HERE/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps({k:v for k,v in checks.items() if k not in {'method_counts','source_hashes'}},indent=2))
