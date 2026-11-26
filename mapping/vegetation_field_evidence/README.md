# Vegetation Group field-method evidence — afternoon continuation, 26 November 2026

This is the data/map part of ARRAN-DISPATCH-FINAL-2026-11-26, continued from
2544c0cc. It adds field access and method evidence to two existing layouts:
`Survey locations / vegetation` and `Management / South`. There are still
17 layouts, with the same formal KML outlines and seven provisional habitat
geometries. No abundance/detection analysis or habitat assignment was changed.

## Inputs and attribution

`source/` preserves the nine original PNG/JPG images from coordinator package
version 1 (`libfile_f5df701ed8d4819181550a6f664218e2`) and the original one-page
Method map PDF, successfully downloaded directly from the school's Vegetation
Group/Figs folder during this continuation. The direct connector returned an
invalid-sharing-key error; the signed-in browser opened and downloaded the PDF.
No sign-in or password input was necessary. No editable original GIS source layer
was available in the accepted directory package; the original GeoPDF provided
usable geometry and registration controls.

The PDF was listed modified 26-Nov 11:47; nine raster images 26-Nov 13:08. Those
are file dates, not imagery capture dates. The original map's 10/1/2026 label is
not adopted as an imagery date. Full per-file hashes, source/derived relations,
acquisition time and credits are in `source_manifest.json`. Source imagery
credits: OS, Esri, HERE, Garmin, iPC, Microsoft, Vantor. New field evidence comes
from the Vegetation Group map and field-team explanation; ArcGIS is the tool.

## Registration and editable evidence

The original PDF contains a /GEO viewport, four geographic control corners and
explicit vector sketch paths. Page coordinates are fitted in its source Web
Mercator system, then transformed to WGS84/BNG. Maximum corner fit residual is
0.489 source-Mercator metres; **this is not field GPS or sketch accuracy**. That
field uncertainty remains unknown. Coordinates are not obtained by moving the
existing field points or fitting the new figure to the nearest observations.

`data/vegetation_field_evidence.gpkg` supplies four editable EPSG:27700 layers:

| Evidence | Features | Meaning and limit |
|---|---:|---|
| T1–T3 segments | 5 | T1 Ross; T2 Xiuh / Chloe; T3 all three. Five separately drawn segments, not five independent transects or a continuous sampled strip. |
| Stream reference | 6 | Explicit source sketch components drawn from a topographic basemap; not six new surveyed channels, verified channel boundaries or measured widths. |
| Field entrances A1/A2 | 2 | Source pin-tip locations, indicative only; not public rights, adopted routes or visitor-intensity measurements. |
| Inaccessible sketch | 1 | Visible clipped grey-hatched access-constraint sketch. Two source subpath gaps are closed only along the original viewport edge and logged. This is not the complete unsurveyed area or a habitat polygon. |

The source sketch can extend beyond the formal KML. It remains as drawn; it does
not replace or snap to the formal survey outline. We do not calculate its area,
coverage percentage, strip width or stream width. The labelled original-map
inset accompanies both updated maps so the qualitative source remains visible.
The inset's background imagery date is explicitly unknown. Its displayed scale
and white outline do not override the generated maps' scale or formal KML.

## Point numbers and original records

The 51 embedded numbered pin images correspond to 50 distinct existing South
positions. Their **image-centre** anchors agree with original-coordinate
positions within 0.16–2.82 m. Balloon tips are decoration for those image pins:
using their tips instead would create a roughly 30 m offset. This is checked
against source rows, not used to change coordinates or infer field accuracy.
The two vector entrance icons are a separate schematic source, explicitly
anchored at their source pin tips and retaining unknown field precision.

`tables/source_pin_label_review.csv` records all 51 visually read numbers,
marker colours (identifiers only), original featurePoint values, event IDs,
source rows and distances. Numbering restarts and some original positions carry
multiple featurePoint values. Two visible conflicts are retained:

| PDF image | Visible number | Existing position | Original featurePoint | Treatment |
|---|---|---|---|---|
| 17 (blue) | 19 | S02 | 18 | Flag mismatch; no source edit or coordinate move. |
| 46 (blue), overlaid by image 47 | 2, then 1 | S39 | 1 | Retain overlapping source markers and conflict; not a second survey. |

The seven detail images are overlapping views, used to review adjacent markers
and the same field records. No new seven sites, habitats or independent surveys
are added. No point colour is converted to a habitat class, and no nearest-point
habitat interpolation is performed. Hidden/overpainted PDF habitat graphics or
text are not promoted to adopted habitat evidence; the visible method evidence
is the scope of this extraction. Existing habitat units are unchanged.

## Bird/bat follow-up and outputs

Only the three-row local review table receives the coordinator's 26-Nov 16:15
online follow-up: rows 516/517 remain NA, orphan row 360 remains unmatched in
Sampling Events. It is coordinator evidence, not a new complete XLSX download
or full-table diff by this execution. Metadata:
`metadata/bird_bat_target_followup_2026-11-26_afternoon.json`. No result, effective
recording duration, event or address is filled. SA1 failure is not transferred to
SA2. The 65-event / 18-address integration stays unchanged.

Existing map exports are replaced at the same paths under
`mapping/management_and_coverage/exports/`:
`Survey_Locations_vegetation.pdf`, `South_Management_and_Access.pdf`, and their
nine-/two-page bundles. The method table and 23-entry figure inventory are
updated; no extra body figure is added for each source raster. The working
project remains `mapping/phase1_working/Arran_Phase1_Working.qgz`.
Buffer figure 2 is still archive-only. Deer literature is handled by the other
conversation; no deer-density estimate or new animal investigation is added.

## Rebuild only the affected stages

```bash
python mapping/vegetation_field_evidence/prepare_geopdf.py
QT_QPA_PLATFORM=offscreen /usr/bin/python3 mapping/vegetation_field_evidence/prepare_geometry.py
QT_QPA_PLATFORM=offscreen /usr/bin/python3 mapping/vegetation_field_evidence/integrate_maps.py
python mapping/management_and_coverage/prepare_report_outputs.py
QT_QPA_PLATFORM=offscreen /usr/bin/python3 mapping/phase1_working/verify_working_map.py
QT_QPA_PLATFORM=offscreen /usr/bin/python3 mapping/vegetation_field_evidence/verify_project.py
python scripts/verify_vegetation_afternoon.py
```

Primary Python needs PyMuPDF / pypdf; QGIS Python needs numpy / pyproj. The
manual source-number review is retained as reviewed evidence. A complete older
map rebuild should be followed by this integration stage to retain these two
updated layouts. No external requests are required for offline rebuilds.
