# Arran ecological survey, 2026

Survey data, descriptive analyses, QGIS maps and report-preparation evidence for
the two candidate rewilding plots near Lochranza, Isle of Arran.

**Current stage: MINIMAL-AUTHOR-REVISION r2, 5 December.** English v0.4
contains only the three authorised local revisions: simpler bird NA wording,
independently verified designation overlap, and an explicit South-first phased
restoration choice with North under current management. The existing ecological
argument, focal animals, maps and six-option comparison remain. Targeted content
and layout checks passed; same-text Markdown, editable Word and PDF are ready for
author review. Earlier versions remain recoverable through Git; no school submission.

## Start here

| What you need | Entry point |
| --- | --- |
| Complete deliverables guide | [成果导航 / deliverables](docs/DELIVERABLES.md) |
| Complete English v0.4: 6,141 prose words including 188-word summary; reviewed Word/PDF | [Read or edit the full draft](report/draft/README.md) |
| Original plot areas and official SSSI/SPA intersections, reproducible small check | [Four-row CSV, sources and method](results/spatial_verification/README.md) |
| Methods/Results facts, original L28C workpages and current missing-data wording | [Writing sources](report/writing_support/README.md) |
| Manuscript figures, editable tables and English captions | [Current selection](report/manuscript_setup/figure_table_manifest.md) |
| Current manuscript writing plan: 15 sections, 7,430-word budget | [Chinese writing plan](report/manuscript_setup/writing_plan_2026-11-28_ZH.md) |
| Current joint review and aligned references | [Four-page PDF](report/references/snapshot_2026-11-27/Arran_Joint_Review_2026-11-27.pdf) / [current entry](report/references/README.md) |
| 27-Nov focal animals and six scenario fact rows | [One-page animal review](results/report_preparation/Arran_Animal_Baseline_Review_2026-11-27.pdf) / [source-linked package](results/report_preparation/README.md) |
| Earlier candidate preview, including optional C3 | [Historical preview](mapping/report_candidates/exports/Arran_Candidate_Figures_Actual_Size.pdf) |
| Candidate figures and source-number index (20 baseline + 8 focal entries) | [Read the guide](mapping/report_candidates/README_ZH.md) |
| Earlier two-page Chinese working outline, retained in the 27-Nov snapshot | [PDF](report/references/snapshot_2026-11-27/Arran_Working_Outline_2026-11-27_ZH.pdf) / [editable text](report/references/snapshot_2026-11-27/outline_selected_2026-11-27_ZH.md) |
| References, claims and six conditional actions | [Evidence library](report/references/README.md) |
| Current biological results and interpretation | [Read results](results/current/README.md) |
| Five-page descriptive evidence review | [Open PDF](results/report_evidence/Arran_Descriptive_Evidence_2026-11-26.pdf) |
| Source-to-output checks and dated handoffs | [Verification index](results/verification/README.md) |

## Figure candidates

| Candidate | Purpose | Files |
| --- | --- | --- |
| C1: paired habitat evidence | Seven provisional units, selected field support and explicit undelineated ground | [PDF](mapping/report_candidates/exports/C1_Habitat_Evidence.pdf) / [PNG](mapping/report_candidates/exports/C1_Habitat_Evidence.png) |
| C2: management and access evidence | Field evidence positions, official routes and group-reported access sketches | [PDF](mapping/report_candidates/exports/C2_Management_Access.pdf) / [PNG](mapping/report_candidates/exports/C2_Management_Access.png) |
| C3: Bracken recorded quantities | Optional descriptive figure; retain only if it adds to the Results table | [PDF](mapping/report_candidates/exports/C3_Bracken_Records.pdf) / [PNG](mapping/report_candidates/exports/C3_Bracken_Records.png) |

The paired maps use the same 1:20,000 scale. New candidate text has verified
embedded Times New Roman. Existing detailed layouts retain their prior styling;
their inclusion here does not mean all earlier figures have been restyled.
No candidate estimates habitat area, comparable slope-level richness or animal
density. Buffer figure 2 remains archive-only and is not selected for the report.

## Editable maps and detailed appendices

- **Canonical project:** [Arran_Phase1_Working.qgz](mapping/phase1_working/Arran_Phase1_Working.qgz), 17 layouts.
- **Derived candidate project:** [Arran_Report_Candidates.qgz](mapping/report_candidates/Arran_Report_Candidates.qgz), 19 layouts including the two new candidate layouts.
- [Nine-method survey-location atlas](mapping/management_and_coverage/exports/Arran_Survey_Locations.pdf).
- [North/South management atlas](mapping/management_and_coverage/exports/Arran_Management_and_Access.pdf).
- [Method units, completeness and monitoring needs](mapping/management_and_coverage/exports/Arran_Survey_Methods_and_Gaps.pdf).
- [Vegetation Group method/access evidence](mapping/vegetation_field_evidence/README.md), including the original GeoPDF, nine source images, 14 editable schematic features and a source-number audit.
- [Detailed habitat interpretation and imagery](mapping/phase1_working/README.md).

Keep the complete `mapping/` directory structure when moving a project. The
canonical project was not replaced by the derived candidate project.

## Survey coverage and source versions

| Survey | Current recording units | Important distinction |
| --- | --- | --- |
| Vegetation | 368 occurrence rows; 75 numeric source positions, 73 mapped | Records/positions are not independent quadrats or habitat area |
| Terrestrial invertebrates | 77 events: 75 non-moth sampling events plus two moth trap-nights | Sweep-netting and woodland branch-beating protocols must be distinguished |
| Birds/bats | 65 defined events: 12 point-count visits, 32 bird-audio and 21 bat-audio events | Six count stations plus 12 acoustic address locations; events are not independent devices/animals |
| Freshwater/bog | Nine pond-dip sites, two kick-sample sites and seven separate Phase 1 plant sites | Within-site replicates and separate methods are not pooled as independent sites |
| Cameras | Nine camera-date events; 19 table-referenced photographs | Photographs may repeat animals; effective operation remains unknown |

The six complete workbooks in `data/raw/` remain the preserved **24 November**
snapshots. Insect and bird/bat online cell-value extracts were read on **26
November** at documented ranges; they are not full replacement XLSX downloads.
Raw identifiers, missing values, corrections and source rows remain traceable.
South woodland W1-W10 results are present, including explicit W6 absence/zero.

See [28 source-number entries with units and denominators](mapping/report_candidates/core_numbers_and_sources.csv),
[source manifest](metadata/sources.csv), [field dictionary](metadata/field_dictionary.csv)
and [current results](results/current/README.md). Counts from different methods
must not be added into a single biological sample size or used to rank plots.

## Rebuild the reviewed outputs

After cloning, restore the offline map assets first. The delivery ZIP already
contains complete rasters; a fresh Git clone reconstructs them from checked parts.

```bash
python scripts/restore_map_assets.py
python -m pip install -r requirements-current.txt
python scripts/export_source_tables.py
python scripts/analyse_current.py
python scripts/verify_current.py
```

GIS rebuilds need the Python interpreter supplied with QGIS. Additional map and
candidate commands, dependencies and font checks are in the relevant mapping
guides. Editing/rebuilding new candidates requires genuine Times New Roman;
reading the embedded-font PDFs does not require installing it. The workflow
does not refresh web sources or overwrite raw workbooks.

## Limits that remain material

- All seven habitat units remain provisional; formal supplied plot boundaries,
  field record points and interpreted habitat extents are different objects.
- Two bird events, `SS-BBS-AUBI-E159-2` and `SS-BBS-AUBI-M169-1`, still contain NA
  at the coordinator's last direct source check, 26 November 16:15. Three other
  NA periods are recording-data unavailable under the source README rule.
- Bat occurrence `SS-BBS-AUBA-E139-1` has no matching event definition. It is
  retained without an inferred location or recording effort.
- Effective acoustic/camera operation and key automatic identifications are
  not fully validated. No hourly detection rate, density or occupancy is inferred.
- Two Vegetation Group pin-number conflicts are retained without changing raw
  point values. Access sketches do not establish exact surveyed area, public
  rights or visitor pressure.

These limits constrain specific claims; they do not prevent descriptive
report planning. External follow-up is coordinated in one place rather than
repeated across analysis threads.

## History and reuse

The [version guide](docs/REVIEWED_VERSIONS.md) distinguishes reviewed evidence,
later presentation work and historical snapshots. Earlier annotated code and
tabular workflows remain in `archive/`; the [historical restoration script](scripts/restore_historical_workflow.py)
restores their dated inputs without silently replacing current results.

This repository is private while class data and the assessment are being worked
on. Original group data and third-party basemaps retain their existing terms
and attribution; no new open-data licence is assigned. Login information,
personal email exports and course lecture files are not included. AI assistance
was used for coding, data checks and map preparation; actual use must be reviewed
and acknowledged as required by the assignment. This is not a submitted report.
