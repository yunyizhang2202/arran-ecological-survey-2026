"""Preserve GeoPDF controls and explicit method vectors; no habitat extraction."""
from pathlib import Path
import hashlib,json
import fitz
from pypdf import PdfReader

HERE=Path(__file__).resolve().parent
source=HERE/'source/Method_map_original.pdf'
reader=PdfReader(source);page=reader.pages[0];view=page['/VP'][0];measure=view['/Measure']
assert len(reader.pages)==1 and measure['/Subtype']=='/GEO'
doc=fitz.open(source);fp=doc[0];draw=fp.get_drawings()
def line_items(index):
    items=draw[index]['items'];assert all(x[0]=='l' for x in items)
    return [[[float(p.x),float(p.y)] for p in item[1:]] for item in items]
output={'source':'source/Method_map_original.pdf','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'page_size_points':[float(v) for v in fp.rect[2:]],'viewport_bbox_pdf_bottom_left':list(map(float,view['/BBox'])),
 'geographic_controls_lat_lon':list(map(float,measure['/GPTS'])),'normalized_controls':list(map(float,measure['/LPTS'])),
 'source_crs_wkt':str(measure['/GCS']['/WKT']),
 'paths':[],'access':[],'numbered_pins':[]}
# Explicit visible red method segments: T3 left, T1 left, T2 left,
# T3 right and T1 right. There is no invented connecting segment.
for i,name,person in [(216,'T3','Ross / Xiuh / Chloe'),(217,'T1','Ross'),(218,'T2','Xiuh / Chloe'),(219,'T3','Ross / Xiuh / Chloe'),(220,'T1','Ross')]:
    assert draw[i]['layer']=='polylineLayer' and draw[i]['color'][0]>.78 and draw[i]['color'][1]<.2
    output['paths'].append({'source_drawing_index':i,'kind':'transect_segment','label':name,'team':person,'segments':line_items(i)})
for i in range(221,227):
    assert draw[i]['layer']=='polylineLayer' and draw[i]['color'][1]>.95
    output['paths'].append({'source_drawing_index':i,'kind':'stream_reference','label':'Topographic-map stream reference','segments':line_items(i)})
# The grey sketch contour is split at the map-frame clipping edges. Keep all
# ordered endpoints and the explicit frame-edge closures separately auditable.
output['inaccessible_visible_contour']={'source_drawing_index':215,'segments':line_items(215),
 'closure_rule':'Connect consecutive subpaths along the viewport frame only; visible clipped part of group sketch, not a surveyed area.'}
for i,name in [(227,'A1'),(229,'A2')]:
    assert draw[i]['layer']=='pointLayer';point=draw[i]['items'][0][1]
    output['access'].append({'label':name,'source_drawing_index':i,'pdf_point':[point.x,point.y],
      'anchor':'tip of the original smaller source pin; enlarged overlay is not a second entrance'})
for item in fp.get_image_info():
    if item['width']==21 and item['height']==29:
        x0,y0,x1,y1=item['bbox']
        output['numbered_pins'].append({'image_number':item['number'],'pdf_bbox':list(item['bbox']),
          'pdf_point':[(x0+x1)/2,(y0+y1)/2],'interpretation':'Source marker image centre (coordinate anchor checked against source rows); visual comparison only until checked against original featurePoint/event rows.'})
(HERE/'data/geopdf_vectors_page.json').write_text(json.dumps(output,indent=2)+'\n')
# This is an explicitly labelled source-map inset, not a newly georeferenced
# habitat raster. The image crop leaves the complete original PDF untouched.
fp.get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(36,54,756,504),alpha=False).save(HERE/'data/method_map_panel.png')
print({'source_pdf_pages':1,'geospatial_viewport':True,'method_segments':5,'stream_segments':6,'entrances':2,'source_pin_images':len(output['numbered_pins'])})
