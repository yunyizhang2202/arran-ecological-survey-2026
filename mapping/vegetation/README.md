# Arran vegetation positions and current bird-data check

Open `Arran_Vegetation_Positions.qgz` after extracting this whole folder. Keep
`data/` beside the project. The project includes an A3 print layout; a PDF and
PNG preview are under `exports/`. The basemap is cached for offline use.

## Vegetation map

The plant source is the class SharePoint workbook updated 24 November 2026 at
15:12. Only `Associated Occurances - South ^` (the confirmed final South tab)
and `Associated Occurrences - North ` are used. The additional northern copy
and the older South tab are not added as extra observations.

- 368 occurrence rows are retained in the prepared table.
- 355 rows have numeric coordinates, representing 75 distinct source coordinate
  pairs when separated by declared slope. These are map positions, not 75
  independent surveys or quadrats.
- 73 positions are shown in the main map. Two positions more than 1 km from
  both supplied plot boundaries are held in a separate review layer. This is
  a screening rule, not a correction or conclusion that the records are invalid.
- The two review positions are N19 (55.708883, -5.245233), approximately
  1.45 km from the supplied plot outlines, and S01 (54.39286, -6.11461),
  approximately 154 km away. Source coordinates and what3words are retained.
- Two displayed North-labelled positions lie outside their declared North
  outline. They have not been moved or assigned to another slope.
- 13 occurrence rows lack usable coordinates and remain in the nonspatial table.
- 48 displayed positions have text in the source TargetNotes field. Generated
  TN labels identify these map features and are not original field note numbers.
- Several habitat labels at one position are retained together, consistent
  with the user's confirmation that shared locations represent habitat boundaries.
- Five incorrect South date years are changed to 2026 in the derived table,
  retaining the original date in a separate field. Source workbooks are unchanged.
- Code capitalisation is standardised for display. Habitat names and codes are
  otherwise retained. Colours indicate broad groups; they are not a complete
  JNCC polygon symbology or a surveyed habitat area estimate.

The source has point coordinates and classification records but no field-mapped
habitat polygons. Independent desk interpretation continues in
`mapping/phase1_working/` using shared raw records, supplied survey outlines
and independently acquired imagery. No Xiuh map, boundaries, imagery or
personal cartographic products are requested or awaited. Keep source dates,
evidence and uncertainty with each unit; do not interpolate habitat areas
from points.

## Bird and bat data, 24 November 2026 at 19:00

The latest workbook was downloaded directly from the class SharePoint Bird and
Bat Group folder, where Clare Duganne is shown as the modifying contributor.
The filename is `event_ipt_template_v2_example_data (2).xlsx`.

It contains 65 actual event definitions: 12 point counts, 32 bird acoustic events
and 21 bat acoustic events. The occurrence table contains 522 keyed rows.
Instruction lines remaining in the event sheet are not counted as sampling events.

The two bird events previously confirmed as omitted during entry still contain
only NA in the latest source:

| Event | Current value | Interpretation |
|---|---|---|
| SS-BBS-AUBI-E159-2 | NA taxon and status | Previously confirmed omission remains unresolved in this download |
| SS-BBS-AUBI-M169-1 | NA taxon and status | Previously confirmed omission remains unresolved in this download |

Three other acoustic bird events contain only NA. The preserved workbook README row 31 explicitly defines these periods as failed recordings or no WAV data. They are recording-data unavailable; the two specific prior entry omissions retain their separate history. None becomes a successful non-detection or zero. The accepted 26-Nov coordinate package version 1 now links 65 defined events to 18 address locations in the continued Phase 1 project; field GPS accuracy remains unknown.

One bat occurrence row, `SS-BBS-AUBA-E139-1`, has no matching Sampling Events
identifier. It reports Nyctalus leisleri with occurrenceStatus 1. The observation
is retained, and no event identity is invented. Remaining
scratch notes about South bats in the event sheet are retained in the raw
workbook and are not by themselves proof that all those entries are still missing.

The detailed event inventory and three focused issues are in `tables/` and
the QGIS table `Latest bird and bat data checks`. This check establishes what is
in the submitted tables, not whether all original audio files were processed.

## Rebuild and provenance

`prepare_data.py` reads the two source workbooks and creates traceable CSVs.
Run it with Python containing openpyxl (read only). `build_qgis.py` builds the
project with QGIS Python. `verify_qgis.py` checks a relocated copy. Source
hashes and feature counts are in the JSON files.

Plant and bird source files are in `source/`; supplied plot outlines are copied
from the existing `proposed sites.kml`. No personal or shared online file was
edited. The general methods summary v4 is unchanged.

Basemap: previously downloaded Esri World Topographic Map, 14 November 2026.
Credits: Esri, HERE, Garmin, Intermap, increment P Corp., GEBCO, USGS, FAO,
NPS, NRCAN, GeoBase, IGN, Kadaster NL, Ordnance Survey, Esri Japan, METI,
Esri China (Hong Kong), OpenStreetMap contributors and the GIS User Community.
CRS: British National Grid (EPSG:27700); input point coordinates WGS84.

## 中文使用说明

解压整个文件夹后打开 `.qgz`，不要单独移动工程文件。现已做好植物生境调查点、
target notes、南北地块边界和离线底图。73个位置显示在主图，另2个偏远坐标保留
在核查图层，13条无可用坐标的物种记录保留在表中。这里只整理有来源的观测点，
生境边界接续独立影像解译，不等待 Xiuh 的个人制图文件。

鸟组完整快照仍为11月24日19:00；11月26日独立取得在线单元格值，两项既有漏录仍为NA；11月25日总协调当时只见列表信息。没有取得新版完整工作簿。原件README第31行说明其余3场NA为录音数据不可用。最新18处地址坐标已接入65事件，未填GPS精度或推断设备数。
另有一条蝙蝠记录没有对应Sampling Events编号，详见核查CSV。原始表、v4文档和
共享文件均未修改。图中的TN编号为本次制图生成，可在属性表查到原始记录行。
