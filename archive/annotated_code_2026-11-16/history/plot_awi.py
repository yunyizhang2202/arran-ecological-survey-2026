from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch,Patch
import json
O=R/'results';ds=ogr.Open(str(O/'Arran_Ancient_Woodland.gpkg'));l=ds.GetLayerByName('awi_5km');fs=[(dict(f.items()),json.loads(f.GetGeometryRef().ExportToJson())) for f in l]
def draw(ax,g,col,edge='none',lw=.4,z=1):
 gg=json.loads(g.ExportToJson()) if not isinstance(g,dict) else g
 polys=gg['coordinates'] if gg['type']=='MultiPolygon' else [gg['coordinates']]
 for poly in polys:
  vv=[];cc=[]
  for ring in poly:vv+=ring;cc += [MP.MOVETO]+[MP.LINETO]*(len(ring)-2)+[MP.CLOSEPOLY]
  ax.add_patch(PathPatch(MP(vv,cc),facecolor=col,edgecolor=edge,lw=lw,zorder=z))
fig,axs=plt.subplots(1,2,figsize=(11,7));fig.subplots_adjust(left=.08,right=.97,top=.80,bottom=.31,wspace=.3)
for ax,(name,g) in zip(axs,plots().items()):
 for p,gg in fs:draw(ax,gg,'#62876a' if p['ANTIQ_CODE']=='2a' else '#c9aa6e','#49634f')
 draw(ax,g,'none','#243646',2,3);x0,x1,y0,y1=g.GetEnvelope();ax.set_xlim(x0-130,x1+130);ax.set_ylim(y0-130,y1+130);ax.set_aspect('equal');ax.set_title(name+' plot',loc='left',fontweight='bold');ax.ticklabel_format(style='plain',useOffset=False);ax.tick_params(labelsize=8);ax.set_xlabel('Easting (m)');ax.set_ylabel('Northing (m)')
 ax.annotate('N',xy=(.94,.94),xytext=(.94,.78),xycoords='axes fraction',ha='center',arrowprops={'arrowstyle':'-|>'})
 x=x0;y=y0-60;ax.plot([x,x+250],[y,y],color='#243646',lw=3);ax.text(x+125,y+25,'250 m',fontsize=8,ha='center')
fig.suptitle('Ancient Woodland Inventory: proposed Arran plots',x=.08,y=.95,ha='left',fontsize=17,fontweight='bold')
fig.text(.08,.89,'Provisional historical-map evidence; current habitat extent requires field verification.',fontsize=11)
fig.legend(handles=[Patch(facecolor='#62876a',label='AWI 2a: semi-natural origin on c1860 maps'),Patch(facecolor='none',edgecolor='#243646',label='Formal plot boundary')],loc='lower left',bbox_to_anchor=(.07,.18),ncol=1,frameon=False,fontsize=10)
fig.text(.08,.13,'North: 0.53 ha (0.71%) overlap. South: 6.62 ha (9.50%) overlap. All intersecting polygons are class 2a.',fontsize=10)
fig.text(.08,.09,'AWI and NWSS have different purposes: their intersection areas must not be added together.',fontsize=9)
fig.text(.08,.055,'Source: NatureScot AWI, retrieved 15 Nov 2026; course KML. CRS: EPSG:27700.',fontsize=8)
fig.text(.08,.025,'Copyright NatureScot. Contains Ordnance Survey data © Crown copyright and database right 2026.',fontsize=8)
fig.savefig(O/'Arran_Ancient_Woodland.png',dpi=170);plt.close(fig)
