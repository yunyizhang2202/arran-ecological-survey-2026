from pathlib import Path
from osgeo import ogr,osr
import xml.etree.ElementTree as E
ogr.UseExceptions();osr.UseExceptions()
R=Path(__file__).resolve().parent;I=R/'input'
def sr(code):
 s=osr.SpatialReference();s.ImportFromEPSG(code);s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);return s
BNG=sr(27700);WGS=sr(4326);to_bng=osr.CoordinateTransformation(WGS,BNG);to_wgs=osr.CoordinateTransformation(BNG,WGS)
def plots():
 out={}
 for n in ['North','South']:
  t=E.parse(I/f'proposed_{n.lower()}site.kml');ring=ogr.Geometry(ogr.wkbLinearRing)
  for v in t.find('.//{*}coordinates').text.strip().split():
   x,y,*_=map(float,v.split(','));ring.AddPoint_2D(x,y)
  g=ogr.Geometry(ogr.wkbPolygon);g.AddGeometry(ring);g.Transform(to_bng);assert g.IsValid();out[n]=g
 return out
