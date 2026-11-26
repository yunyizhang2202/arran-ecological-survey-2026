> Current execution update, 26 November: insect W1–W10 results received;

Evening preparation only: two compact 170 mm report-figure candidates and one
optional descriptive plot are in `mapping/report_candidates/`, with a three-page
actual-size preview and a 20-row number/unit/source index. New candidate text uses
verified embedded Times New Roman. The canonical QGIS project and 17 layouts are
preserved; no report body or final recommendation has been written.

Afternoon continuation of the same dispatch: new Vegetation Group method/access
evidence is integrated into the existing vegetation and South management plates.
The original GeoPDF supports registration; field sketch precision remains unknown.
T1–T3, A1/A2, stream references and the visible inaccessible sketch are editable,
with source insets and a point-number audit. See `mapping/vegetation_field_evidence/`.
No formal boundary, habitat unit, raw observation or bird/bat location changed.

Current dispatch: **ARRAN-DISPATCH-FINAL-2026-11-26** supersedes earlier tasks.
The accepted coordinate package version 1 now links 65 bird/bat events to 18
address locations (6 count stations / 12 acoustic locations); three remain
outside their declared plot, without snapping or invented GPS accuracy. README
row 31 identifies three other NA periods as recording data unavailable; the two
prior entry omissions remain unresolved. See `results/bird_bat_integration/`, the
updated survey atlas and `results/verification/execution_handoff_2026-11-26.md`.
Buffer figure 2 is archive-only; no full reanalysis was needed for this integration.
> management/access and method-specific survey-location maps are in
> [mapping/management_and_coverage](mapping/management_and_coverage/README.md).
> Updated descriptive evidence is dated 26 November; the 25 November PDF is historical.

# Arran ecological survey, 2026

Data, metadata, annotated analysis code and QGIS mapping for the Lochranza
field survey, MSc Ecology, Evolution and Biodiversity, University of Edinburgh.
This is a working repository for the Professional Skills report.

## Current field-survey analyses

The selected current workbooks are now analysed together by
`python scripts/analyse_current.py`. See [current tables, figures and data
interpretation](results/current/README.md). This includes all 75 insect sweep
event definitions, separates the two tables embedded in the bog occurrence
sheet, applies the confirmed South stream correction in derived fields, and
uses occurrenceStatus for bird/bat detection summaries. Raw workbooks remain
unchanged. Online insect value tables read on 26 November supply all South
woodland W1–W10 results: 19 rows / quantity 24, including explicit W6 absence.
The preserved 24 November XLSX remains an older snapshot, not a new download.
The moth trap-night tables now resolve the documented South date error in
explicit derived fields, preserving all source dates and the strict raw-date
screen. North/South recorded catches are 104/23 across one trap-night each.
The vegetation outputs now include the confirmed occurrence tabs, reported
taxon and habitat tables, DAFOR category counts and a recording-coverage figure.
Source event identifiers remain separate from candidate effort links.

## Current data and maps

`data/raw/` contains the selected group workbooks downloaded on 24 November.
`metadata/sources.csv` records their origins, dates and SHA-256 hashes.
`data/tables/` provides worksheet-by-worksheet CSV exports, retaining original
row numbers, identifiers, blanks and NA values. See the table inventory and
field dictionary in `metadata/`.

The current vegetation map is `mapping/vegetation/Arran_Vegetation_Positions.qgz`.
Keep its adjacent `data/` directory when moving the project. A PDF and PNG are
in `mapping/vegetation/exports/`. The project contains 73 mapped source
positions and 48 positions with target notes. Two distant coordinates and
13 occurrence rows without usable coordinates remain in separate review tables.
Mapped positions are not independent quadrats or habitat polygons.

`mapping/phase1_working/Arran_Phase1_Working.qgz` provides separate North/South
field-evidence layouts, the seven bog Phase 1 survey locations, two contextual
bog locations without vegetation surveys, and an editable habitat polygon
layer. Its export pack includes the map-linked target-note index. Habitat
boundaries now include seven provisional units: three coded candidates,
three mixed units and one woodland-location envelope with no whole-unit code. Undelineated ground remains explicit. The separate boundary-draft PDF
and source-link tables support review; no boundary is field verified. See the
folder README for source and build details.
The August-October imagery search screened 54 scenes from 2026 and 56 from
2025. A dated 11 September 2026 Sentinel-2 background and a clear 17 August
2025 seasonal reference are now supplied with local cloud/shadow checks and
an imagery comparison page. Independent-source work also supplies 16 June 2023 GE01 imagery (0.46 m
source; 0.7 m crop) and 2025 Scottish NLP LiDAR. Six saved layouts now separate
2026 observations from historical structural interpretation. The new S-BG01
wet-bog candidate uses the sampled pool-complex evidence. N-W01 retains its
geometry but loses the unsupported whole-envelope A1 assignment. Field point
N13 remains A1. See [execution handoff](results/verification/execution_handoff_2026-11-25.md).

## Run the current preparation

After cloning, first run `python scripts/restore_map_assets.py` to reconstruct
the exact offline rasters from their checked binary parts. The ready-to-open
delivery ZIP already includes the complete rasters. No network is needed.

```bash
python scripts/export_source_tables.py
python scripts/analyse_current.py
python scripts/verify_current.py
python mapping/vegetation/prepare_data.py
/usr/bin/python3 mapping/vegetation/build_qgis.py
/usr/bin/python3 mapping/vegetation/verify_qgis.py
```

The current analysis needs openpyxl, matplotlib and numpy; tested versions are
in `requirements-current.txt`. The source-table export needs openpyxl. GIS steps need the Python interpreter
provided with QGIS (tested with QGIS 3.40.6). Dependencies for older statistical
analyses are listed in `requirements.txt` and the archived environment file.
The current workflow uses only the supplied local inputs. It does not refresh
web sources or change the raw workbooks.

The isolated reproduction check leaves `results/current/` unchanged. The
25-November verification reproduced all 36 CSV/JSON files and 5 SVG figures
byte-for-byte. See [verification and specific outstanding questions](results/verification/README.md)
for scope, environment, output hashes and team-evidence dependencies.

## Analysis history

Earlier annotated scripts for insects, birds/bats, bog, mammals, desk study,
habitat inventories and historical records are browsable under
`archive/annotated_code_2026-11-16/`. They belong to a dated input snapshot;
they have not been silently rerun against the new workbooks.

Their tabular offline workflow, source tables, saved review annotations and
verified outputs are preserved as 2 ZIP parts in `archive/`. Original camera
photographs are omitted; the runner uses metadata-only camera analysis. Restore it with:

```bash
python scripts/restore_historical_workflow.py --out restored_20261116
```

Then follow the extracted README and `run_all.py`. The historical code's fixed
validation totals refer to its own dated inputs, not the 24-November data.

## Current interpretation and outstanding data

- Vegetation uses the confirmed final `Associated Occurances - South ^` tab
  and the original North occurrence tab. Alternate tabs are not added together.
- Source habitat labels and codes are retained. Several habitats at the same
  coordinate represent a confirmed habitat boundary.
- Five incorrect vegetation years are corrected to 2026 only in a derived
  table, retaining the source date.
- Habitat mapping proceeds independently from shared raw field records, supplied
  survey outlines and independently acquired public-service imagery. No Xiuh
  map, boundary, imagery or personal cartographic product is requested or awaited.
  Field point codes support type; polygon extent and mixed-unit dominance remain
  explicit interpretation questions.
- Bird/bat data now use online values read 26 November, listed modified
  25 November 20:04; the complete 24 November XLSX remains preserved.
  `SS-BBS-AUBI-E159-2` and `SS-BBS-AUBI-M169-1`, previously confirmed as entry
  omissions, still contain NA. They are not non-detections. The coordinating
  conversation corrected its 25-November claim: only listing metadata was checked.
  The present execution separately read those cells on 26 November. All 522
  occurrence values reconcile; two event-locality spellings changed. See
  metadata/bird_bat_online_snapshot_2026-11-26.json and the dated source diff.
  The earlier provenance correction remains in bird_bat_target_checks_2026-11-25.json.
  They do not constitute a complete new workbook download.
- `SS-BBS-AUBA-E139-1` has one occurrence without a matching Sampling Events
  identifier. See `mapping/vegetation/tables/bird_bat_current_issues.csv`.
- Bog data use `Excel Bog (1).xlsx`: nine aquatic bog sample sites and seven
  Phase 1 survey sites. The first two sites were described as wet modified bog;
  do not invent two missing Phase 1 vegetation surveys.
- The stream event with raw identifier `NS-INV-KS-149-1` at
  equipment.synthetic.chill is confirmed South; the raw prefix is retained as
  a known input error. The source workbook has not been overwritten.
- Latest insect allocations supersede earlier versions. Historical outputs
  remain dated evidence until the analyses are explicitly refreshed.
- Audio detections, camera photographs and mixed-rank taxon labels require
  their own interpretation and are not automatically individuals or species richness.

## Data management and reuse

The repository is private while class data and the assessment are being worked
on. Original group data are not assigned a new open licence. Third-party
basemaps, official datasets and GBIF records retain their original attribution
and terms; see the relevant source and module README files. Course lectures,
login information and email exports are not included.

Stable event identifiers, separate source and derived data, documented missing
values, standard CSV exports and annotated code support transparent reuse.
Private visibility alone is not an unrestricted open-data release. Assessment
access and any final release should follow the course's submission instructions.

AI assistance was used for coding, data checks and map preparation. The student
must review the code and results and describe actual AI use in the submitted
acknowledgement. This repository does not contain a completed assessment report
or claim that the work has been submitted.
