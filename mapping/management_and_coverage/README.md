# Management evidence, access and survey locations

Execution date: 26 November 2026. Open the continued project at
`../phase1_working/Arran_Phase1_Working.qgz`. It retains the original six
layouts and seven provisional habitat geometries, and adds two management
layouts and nine method layouts (17 in total). The new editable layers are
in `data/management_and_coverage.gpkg`, EPSG:27700.

## Afternoon field-evidence continuation

The original Vegetation Group Method map GeoPDF and nine original rasters are
now retained under `../vegetation_field_evidence/`. Embedded geographic controls
support registration of five T1–T3 sketch segments, six topographic stream
components, A1/A2 and the visible inaccessible sketch, with unknown field
precision. Both the existing vegetation plate and South management plate now
show this evidence with a labelled source inset. Formal KML and seven provisional
habitat geometries remain unchanged; there are still 17 layouts and 23 current
figure entries. No habitat inference from coloured pins or sampled-area estimate.
Two pin-number conflicts remain flagged; original records and coordinates stay.
See [source, registration, point-number audit and rebuild](../vegetation_field_evidence/README.md).

The coordinator's 26-Nov 16:15 targeted bird/bat recheck is recorded separately in
`metadata/bird_bat_target_followup_2026-11-26_afternoon.json`; the three known
issues remain unresolved. It is not a new complete workbook download.

## Readable outputs

- `exports/Arran_Management_and_Access.pdf`: North and South management/access maps.
- `exports/North_Management_and_Access.pdf` and `South_Management_and_Access.pdf`: separate plates.
- `exports/Arran_Survey_Locations.pdf`: nine method plates, each showing both plots.
- `exports/Arran_Survey_Methods_and_Gaps.pdf`: recording units, nominal effort, missingness and monitoring priorities.
- `../../results/report_evidence/Arran_Descriptive_Evidence_2026-11-26.pdf`: updated five-page descriptive pack.
- `../../results/report_evidence/figure_inventory_2026-11-26.csv`: 23 current figure/map entries, units, input versions and supported claims.

## Evidence and interpretation

The 56 management-priority records refer to 41 existing source positions.
Each retains source rows, field evidence, a candidate action, conditions,
confidence, dates and any intersecting provisional habitat unit IDs. Multiple
priorities can occur at one position: H browsing/regeneration, W wet/open
habitat, R rhododendron identity/extent, T woody regeneration. These are point
evidence and conditional management leads, not intervention boundaries or
an inference from note frequency. Genus-only rhododendron notes are not
automatically verified as R. ponticum.

Official adopted route geometries were supplied in the coordinator's dated
exploration package. Their exact source query, credit and acquisition date
are retained in `source/core_paths_source.json`. Recalculated intersection
lengths in the North plot are AR12 473.67 m and AR13 280.26 m; AR13 is a road
in the official plan. No retrieved adopted route intersects the South plot.
These routes do not represent all paths, visitor intensity or measured damage.
No universal access buffer or closure is prescribed.

Management plates use dated 16 June 2023 GE01 imagery for orientation.
Survey plates use 11 September 2026 Sentinel-2, 10 m. Existing habitat units
remain provisional and low confidence; unclassified ground is not filled by
interpolation. Image credits, north arrows, scales and dates are on the plates.

## Survey units and retained gaps

| Method | Source unit count | Distinct mapped coordinates | Important unresolved information |
|---|---:|---:|---|
| Vegetation | 75 source coordinate positions | 73 | Two distant positions withheld; 13 separate occurrence rows lack coordinates |
| Insect sweep | 75 source events | 67 | Eight positions unresolved; seven bog rows have provisional event aliases |
| Moth traps | 2 trap-night events | 2 | One night per slope; effective operating time unknown |
| Bird point counts | 12 visits at 6 confirmed stations | 6 | Converted address positions; field GPS accuracy unknown |
| Bird/bat acoustics | 53 processing events, 12 address locations | 12 | NA: 3 recording-data unavailable, 2 prior entry omissions; device histories and effective effort unresolved |
| Cameras | 9 camera-date events, 3 camera IDs | 2 | Camera3 position, actual relocation/operating histories and unassigned device failure |
| Pond dips | 9 sites | 9 | Six within-site replicates are not six independent sites |
| Kick samples | 2 stream sites | 2 | South source-zero marker does not prove all stream biodiversity absent |
| Bog Phase 1 plants | 7 sites | 7 | Distinct from the 9 aquatic locations; first two habitat descriptions are not extra plant surveys |

`tables/survey_event_location_inventory.csv` retains 244 records in those
different units. It is not a combined biological sample size. Result state
and location status are separate fields. Null geometries remain in the
editable layers and `unresolved_survey_locations.csv`; the 13 vegetation
occurrence rows without coordinates are separately retained in both GPKG
and CSV. Repeated visits can share a coordinate. No point buffers, surveyed
area, unsurveyed-area percentage or cross-method detection rate is calculated.
Bird panels now map unique converted address positions, filtered by the source-assigned plot; repeated processing events are retained in separate editable layers. Three acoustic locations (13 events) lie 5.13–23.66 m outside their declared plot and remain at their original coordinates. The 3 m what3words grid is not field GPS accuracy, which remains blank.

`tables/method_effort_and_completeness.csv` and `monitoring_priorities.csv`
separate nominal effort, failures reported in the methods, missing results,
explicit source non-detections, and additional observations that could change
management choices. A missing photograph entry is not a verified camera absence.

## Input updates

Insect and bird/bat tables were independently read through Excel online Copy
on 26 November. These are preserved UTF-8 value extracts at declared ranges,
not downloaded full replacement XLSX files. Original six XLSX snapshots remain
unchanged. See `metadata/*_online_snapshot_2026-11-26.json` and dated row/cell
comparisons in `results/verification/`.

The insect workbook was listed modified 25 November 15:23 by Daniel Allan.
It adds 13 combined-table event definitions and 19 occurrence rows without
changing common old cells. Overlapping habitat-table definitions are counted
once. All 77 defined insect events now have result rows; South woodland W1–W10
has quantity 24 across 19 rows, with W6 explicitly absent/0. Updated event
coordinates directly support west longitudes for 13 woodland definitions;
AG3/AG4 use unique agreeing occurrence coordinates. Eight other positions
remain unresolved, without sign guessing.

The bird/bat workbook was listed modified 25 November 20:04 by James Cavanagh.
All 522 occurrence rows reconcile with the old workbook. Two event-locality
spellings changed from `requiring.spread.cyber` to `requiring.speared.cyber`.
The two confirmed omissions remain NA and the orphan bat record still lacks
an event. This is new 26-November cell evidence. The coordinator's earlier
25-November check only observed listing metadata; that earlier claim was
corrected separately rather than retrospectively promoted.

Other group file listings were checked, but not re-downloaded or fully
compared this round; their listing dates do not establish cell completeness.
The existing selected vegetation tabs and bog aquatic/Phase 1 separation remain.

## Final dispatch integration

Maintenance key `ARRAN-DISPATCH-FINAL-2026-11-26` replaces the earlier task list.
The accepted coordinate package is version 1, copied verbatim to
`source/bird_bat_coordinates_2026-11-26/`; its source hashes match this checkout.
All 65 event IDs, current source addresses and source rows join exactly to 18
locations. The rejected old `requiring.spread.cyber` coordinate remains audit-only.
No external conversion was repeated. The raw README row 31 explains the three
other NA periods as recording data unavailable; two previously confirmed entry
omissions retain their specific evidence. No original WAV/runtime logs are
available in the accepted inputs, and the orphan bat record receives no location.

`results/bird_bat_integration/` contains the separate event-location/status table,
18-location summary, five-event NA table and three-record focused review. Core
abundance/detection results were not recalculated because their source values did
not change. Buffer figure 2 is archive-only, excluded from the current inventory.

## Rebuild and checks

```bash
python scripts/integrate_bird_locations.py
QT_QPA_PLATFORM=offscreen /usr/bin/python3 mapping/management_and_coverage/build_maps.py --only-bird-pdfs
python mapping/management_and_coverage/prepare_report_outputs.py
QT_QPA_PLATFORM=offscreen /usr/bin/python3 mapping/phase1_working/verify_working_map.py
python scripts/verify_dispatch_integration.py
```

Use the installed QGIS Python for the map builder and bundled analysis
dependencies for the descriptive PDF. Rebuilding does not contact external
services, redelineate habitats or edit raw source values. The optional 2024
bracken service is not included because its raw-value meaning was not yet
verified; it is not required for these management/location outputs.
