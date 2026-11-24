from pathlib import Path
from osgeo import ogr
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch,Patch
R=Path(__file__).resolve().parent;O=R/'results';ds=ogr.Open(str(O/'Arran_Habitat_Inventory_Screening.gpkg'))
def get(name):return [(dict(f.items()),json.loads(f.GetGeometryRef().ExportToJson())) for f in ds.GetLayerByName(name)]
plots=get('proposed_plots');peats=get('peat_inventory_5km');woods=get('nwss_inventory_5km')
def patch(ax,g,color,edge='none',lw=.4,z=1):
 polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
 for poly in polys:
  verts=[];codes=[]
  for ring in poly:
   verts+=ring;codes += [MP.MOVETO]+[MP.LINETO]*(len(ring)-2)+[MP.CLOSEPOLY]
  ax.add_patch(PathPatch(MP(verts,codes),facecolor=color,edgecolor=edge,lw=lw,zorder=z))
colors={'0':'#e7e4db','1':'#58395c','2':'#a4687e','3':'#ddad8c','4':'#c7cc9f','5':'#bc7b37','-1':'#b5bdc2','-2':'#cce0ed'}
fig,axs=plt.subplots(1,2,figsize=(11,7));fig.subplots_adjust(left=.08,right=.97,top=.80,bottom=.32,wspace=.27)
for ax,(p,g) in zip(axs,plots):
 for pp,gg in peats:patch(ax,gg,colors.get(pp['importance'],'#eee'))
 for pp,gg in woods:patch(ax,gg,'#397c61',edge='#24523f',lw=.3,z=2)
 patch(ax,g,'none','#203646',2.1,3)
 coords=[pt for ring in g['coordinates'] for pt in ring];xs,ys=zip(*coords);ax.set_xlim(min(xs)-120,max(xs)+120);ax.set_ylim(min(ys)-120,max(ys)+120);ax.set_aspect('equal')
 ax.set_title(p['name']+' plot',loc='left',fontweight='bold');ax.ticklabel_format(style='plain',useOffset=False);ax.tick_params(labelsize=8);ax.set_xlabel('Easting (m)');ax.set_ylabel('Northing (m)')
 ax.annotate('N',xy=(.93,.94),xytext=(.93,.79),xycoords='axes fraction',ha='center',arrowprops={'arrowstyle':'-|>'},fontsize=10)
 xmin,xmax=ax.get_xlim();ymin,ymax=ax.get_ylim();x=xmin+.09*(xmax-xmin);y=ymin+.07*(ymax-ymin);ax.plot([x,x+250],[y,y],color='#203646',lw=3,zorder=4);ax.text(x+125,y+25,'250 m',ha='center',fontsize=8,zorder=4)
fig.suptitle('Woodland and peat inventory screening',x=.08,y=.95,ha='left',fontsize=18,fontweight='bold')
fig.text(.08,.89,'Historical desk evidence over formal course boundaries; not a field habitat map.',fontsize=11)
fig.legend(handles=[Patch(facecolor=colors['0'],label='Peat map: class 0'),Patch(facecolor=colors['5'],label='Peat map: class 5'),Patch(facecolor=colors['1'],label='Peat map: class 1'),Patch(facecolor=colors['3'],label='Peat map: class 3'),Patch(facecolor='#397c61',label='Historical NWSS polygons'),Patch(facecolor='none',edgecolor='#203646',label='Proposed plots')],loc='lower left',bbox_to_anchor=(.07,.17),ncol=3,frameon=False,fontsize=10)
fig.text(.08,.115,'North: class 5 = 19.8%; NWSS overlap = 0.43 ha. South: class 0 = 100%; NWSS overlap = 8.56 ha.',fontsize=10)
fig.text(.08,.075,'Class 0 does not rule out small wet patches. Historical woodland extent/condition requires field confirmation.',fontsize=9)
fig.text(.08,.043,'Sources: NatureScot Carbon and Peatland 2016; Scottish Forestry NWSS (historical baseline); course KML.',fontsize=8)
fig.text(.08,.018,'Retrieved 15 Nov 2026. CRS: EPSG:27700. Woodland drawn above peat classes; see CSV for complete class areas.',fontsize=8)
fig.savefig(O/'Arran_Woodland_Peat_Screening.png',dpi=170);plt.close(fig)
