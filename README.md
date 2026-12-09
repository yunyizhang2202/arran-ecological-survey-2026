# Arran ecological survey, 2026

Survey data, metadata, annotated analysis code and QGIS mapping for two candidate restoration sites near Lochranza, Isle of Arran.

The assessment document is submitted separately. This repository contains the evidence and reproducible work supporting it.

## Start here

| Material | Entry point |
| --- | --- |
| Data, code and map guide | [Deliverables](docs/DELIVERABLES.md) |
| Original survey workbooks | [Raw data](data/raw/) and [source manifest](metadata/sources.csv) |
| Current descriptive results | [Results guide](results/current/README.md) |
| Figure data, references and source records | [Supporting evidence](report/draft/README.md) |
| Habitat map | [Vector figure](report/draft/figures/habitat_evidence.svg) |
| Management and access map | [Vector figure](report/draft/figures/management_access.svg) |
| Bracken sweep catches | [Vector figure](report/draft/figures/bracken_catches.svg) |
| Bird point-count visits with detections | [Vector figure](report/draft/figures/bird_point_counts.svg) and [figure data](report/draft/figures/point_count_figure_data.csv) |
| Target notes at 48 mapped positions | [Target-note index](mapping/phase1_working/tables/target_note_index.csv) |
| Plot areas and SSSI/SPA intersections | [Spatial verification](results/spatial_verification/README.md) |
| Identification resources | [Field guides and apps](metadata/identification_resources_2026-12-09.csv) |

## Data and source versions

Fieldwork took place in September 2026. The six complete workbooks in `data/raw/` are preserved 24-November snapshots. Bounded online insect and bird/bat cell-value extracts from 26 November are stored separately in `data/raw_snapshots/`.

| Survey | Recording units |
| --- | --- |
| Vegetation | 368 occurrence rows; 75 numeric source positions, 73 mapped |
| Terrestrial invertebrates | 75 daytime sampling events and two light-trap nights |
| Birds and bats | 12 point-count visits, 32 bird-audio events and 21 bat-audio events |
| Freshwater and bog | Nine pond-dip sites, two kick-sample sites and seven vegetation points sharing six pond sites and one stream site |
| Mammals | Nine camera-date events and 19 table-referenced photographs |

The 12 updated bird point-count names were checked on 7 December. Their NS/SS prefixes match the existing slope assignments. Current result tables retain the snapshot `eventID` for joins and add `current_eventID`; see the [ID crosswalk](metadata/bird_point_count_id_updates_2026-12-07.csv).

Each method retains its own recording unit. Repeated photographs, acoustic labels and observation rows are kept separate. Habitat boundaries and field-record locations are distinguished in the map guides.

## QGIS projects

- [Canonical habitat project](mapping/phase1_working/Arran_Phase1_Working.qgz) and [guide](mapping/phase1_working/README.md): 17 layouts.
- [Derived map project](mapping/report_candidates/Arran_Report_Candidates.qgz) and [guide](mapping/report_candidates/README_ZH.md): 19 layouts.
- [Survey-location atlas](mapping/management_and_coverage/exports/Arran_Survey_Locations.pdf): nine survey methods.
- [Management/access atlas](mapping/management_and_coverage/exports/Arran_Management_and_Access.pdf).
- [Vegetation Group field-map evidence](mapping/vegetation_field_evidence/README.md).

Keep the `mapping/` directory structure when moving a project. The paired maps use the same 1:20,000 scale. SVG figures preserve vector lines and labels; their Sentinel background retains its native spatial resolution.

## Reproduce the descriptive outputs

Run from the repository root:

```bash
python scripts/restore_map_assets.py
python -m pip install -r requirements-current.txt
python scripts/export_source_tables.py
python scripts/analyse_current.py
python scripts/verify_current.py
```

After rebuilding bird tables and location joins, run `python scripts/sync_bird_point_count_ids.py` to add the checked current identifiers. Map rebuilds use the QGIS Python environment; project-specific commands are documented with each map project.

## Attribution and reuse

Field records were collected by the survey teams. Group data and third-party mapping assets retain their existing attribution and terms.

ChatGPT assisted with literature searches, coding, data checks and text revision, and provided guidance on using QGIS.

[Workflow history](docs/REVIEWED_VERSIONS.md) distinguishes preserved source snapshots from current results. Manuscript files and drafting/review notes were removed from the current branch on 9 December; earlier commits retain the version history.
