"""Export a dated imagery comparison using local GDAL crops only."""
from pathlib import Path
import csv
import json
from osgeo import gdal, ogr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

ROOT = Path(__file__).resolve().parent
gdal.UseExceptions()
fig, axes = plt.subplots(1, 3, figsize=(14, 8.5))
choices = [('S2C_30UUG_20260911_1_L2A', '11 September 2026', 2026),
           ('S2C_30UUG_20261001_0_L2A', '1 October 2026', 2026),
           ('S2C_30UUG_20250817_0_L2A', '17 August 2025', 2025)]
outlines = ogr.Open(str(ROOT.parent / 'vegetation/data/arran_vegetation.gpkg'))
layer = outlines.GetLayerByName('plot_boundaries')
xmin, xmax, ymin, ymax = layer.GetExtent()
view = [xmin - 100, xmax + 100, ymin - 100, ymax + 100]
for ax, (identifier, title, year) in zip(axes, choices):
    ds = gdal.Open(str(ROOT / 'imagery' / f'{identifier}_visual.tif'))
    image = ds.ReadAsArray().transpose(1, 2, 0)
    gt = ds.GetGeoTransform()
    extent = [gt[0], gt[0] + gt[1] * ds.RasterXSize,
              gt[3] + gt[5] * ds.RasterYSize, gt[3]]
    ax.imshow(image, extent=extent, interpolation='nearest')
    layer.ResetReading()
    for feature in layer:
        geometry = json.loads(feature.GetGeometryRef().ExportToJson())
        rings = geometry['coordinates'] if geometry['type'] == 'Polygon' else [part[0] for part in geometry['coordinates']]
        for ring in rings:
            ax.add_patch(Polygon(ring, closed=True, facecolor='none', edgecolor='#f7d950', linewidth=1.3))
        centre = feature.GetGeometryRef().Centroid()
        ax.text(centre.GetX(), centre.GetY(), feature.GetField('site'), color='white',
                ha='center', va='center', fontsize=9,
                bbox={'facecolor': 'black', 'alpha': .6, 'edgecolor': 'none', 'pad': 2})
    table = list(csv.DictReader((ROOT / f'tables/seasonal_{year}_08_10_cloud_screen.csv').open()))
    selected = [r for r in table if r['scene_id'] == identifier]
    summary = '\n'.join(f"{r['site']} flags: cloud {float(r['plot_cloud_percent_scl8_9_10']):.1f}%, shadow {float(r['plot_cloud_shadow_percent_scl3']):.1f}%" for r in selected)
    ax.set_title(title + '\nSentinel-2 RGB, 10 m pixels', fontsize=12, weight='bold')
    ax.set_xlabel(summary, fontsize=9, labelpad=10)
    ax.set_xticks([])
    ax.set_yticks([])
    # Common map extent and nearest-neighbour display preserve visible pixel size.
    ax.set_xlim(view[0], view[1])
    ax.set_ylim(view[2], view[3])
    ax.plot([view[0] + 80, view[0] + 280], [view[2] + 80] * 2, color='white', lw=3)
    ax.text(view[0] + 180, view[2] + 110, '200 m', color='white', ha='center', fontsize=8)
fig.suptitle('Arran survey plots: seasonal imagery checked before habitat delineation', fontsize=16, weight='bold')
fig.text(.5, .09, 'Percentages are automated SCL flags (20 m). Residual haze and terrain shadow remain visible; a low cloud flag is not proof of clear ground.', ha='center', fontsize=9)
fig.text(.5, .055, 'September 13 scenes were cloud-obscured. Ten-metre imagery cannot resolve every small habitat boundary.', ha='center', fontsize=9)
fig.text(.5, .02, 'Contains modified Copernicus Sentinel data (2025, 2026). Earth Search COG source; supplied KML outlines. British National Grid.', ha='center', fontsize=9)
fig.tight_layout(rect=[.01, .20, .99, .94])
fig.savefig(ROOT / 'exports/Arran_Seasonal_Imagery_Comparison.pdf', bbox_inches='tight', metadata={'Title': 'Arran seasonal imagery comparison'})
fig.savefig(ROOT / 'exports/Arran_Seasonal_Imagery_Comparison.png', dpi=120, bbox_inches='tight')
print('Exported imagery comparison')
