# Arran ecological survey, 2026

Data, descriptive analyses, QGIS projects and the ecological assessment of two candidate rewilding sites near Lochranza, Isle of Arran.

## Final report

**Rewilding choices at Lochranza: an ecological assessment of two candidate sites**

[Read the PDF](report/draft/full_report_2026-12-05_EN.pdf) · [Download the Word document](report/draft/full_report_2026-12-05_EN.docx) · [Report sources and checks](report/draft/README.md)

The final English report has 15 A4 pages, 4,342 prose words including its 173-word executive summary, two maps, two biodiversity figures, two editable tables and 38 cited references. It recommends phased restoration on South, starting with assessment of invasive rhododendron on wet ground and a local trial to protect native regeneration, while North retains its existing management.

The date in the report filenames identifies the original drafting series; the linked files contain the final English version completed on 8 December 2026.

## Explore the evidence

| Material | Entry point |
| --- | --- |
| Deliverables and directory guide | [Deliverables](docs/DELIVERABLES.md) |
| Preserved survey workbooks | [Original data](data/raw/) and [source manifest](metadata/sources.csv) |
| Current biological summaries | [Results and interpretation](results/current/README.md) |
| Two maps used in the report | [Habitat evidence](report/draft/figures/habitat_evidence.png) and [management/access](report/draft/figures/management_access.png) |
| Biodiversity figures | [Bracken sweep catches](report/draft/figures/bracken_catches.png) and [birds recorded on point counts](report/draft/figures/bird_point_counts.png) |
| Editable QGIS projects and map sources | [Habitat project](mapping/phase1_working/README.md) and [report map guide](mapping/report_candidates/README_ZH.md) |
| Target notes grouped at 48 mapped positions | [Target-note index](mapping/phase1_working/tables/target_note_index.csv) |
| Plot areas and official SSSI/SPA intersections | [Reproducible spatial check](results/spatial_verification/README.md) |
| References cited in the final report | [BibTeX](report/draft/full_report_references_2026-12-05.bib) and [reference audit](report/draft/reference_audit_2026-12-07.json) |
| Trace observations and sources into the report | [Current evidence updates](report/draft/final_evidence_updates_2026-12-08.csv) and [dated source crosswalk](report/draft/full_report_source_crosswalk_2026-12-05.csv) |
| Earlier drafts and preparation material | [Version history](docs/REVIEWED_VERSIONS.md) |

## Data and source versions

Fieldwork took place in September 2026. The six complete workbooks in `data/raw/` are preserved 24-November snapshots. Bounded online insect and bird/bat cell-value extracts from 26 November are stored separately in `data/raw_snapshots/`; they are not replacement complete workbooks.

| Survey | Recording units used in the descriptive summaries |
| --- | --- |
| Vegetation | 368 occurrence rows; 75 numeric source positions, 73 mapped |
| Terrestrial invertebrates | 75 non-light-trap sampling events and two light-trap nights |
| Birds and bats | 12 point-count visits, 32 bird-audio events and 21 bat-audio events |
| Freshwater and bog | Nine pond-dip sites, two kick-sample sites and seven vegetation points sharing six pond sites and one stream site |
| Mammals | Nine camera-date events and 19 table-referenced photographs |

The 12 updated bird point-count event names were checked on 7 December. Their NS/SS prefixes match the existing slope assignments. Current result tables retain the snapshot `eventID` for joins and add `current_eventID`; see the [ID crosswalk](metadata/bird_point_count_id_updates_2026-12-07.csv).

Each method retains its own sampling unit. Repeated photographs, acoustic labels and observation rows are not pooled into a count of independent animals. Habitat units are provisional; source locations and interpreted habitat extents are distinguished in the map guides.

## QGIS and map outputs

- [Arran_Phase1_Working.qgz](mapping/phase1_working/Arran_Phase1_Working.qgz): canonical habitat project, 17 layouts.
- [Arran_Report_Candidates.qgz](mapping/report_candidates/Arran_Report_Candidates.qgz): derived project, 19 layouts, including the two report-map layouts.
- [Survey-location atlas](mapping/management_and_coverage/exports/Arran_Survey_Locations.pdf): nine survey methods.
- [Management and access atlas](mapping/management_and_coverage/exports/Arran_Management_and_Access.pdf).
- [Vegetation Group field-map evidence](mapping/vegetation_field_evidence/README.md): source map, sketches and editable schematic features.

Keep the complete `mapping/` directory structure when moving a project. The two report maps use the same 1:20,000 scale. Their PDFs embed Times New Roman; editing the layouts requires the font to be installed. The optional bracken plot and buffer experiments are supporting or historical materials, not additional figures in the final report.

## Reproduce the descriptive outputs

Run from the repository root after cloning:

```bash
python scripts/restore_map_assets.py
python -m pip install -r requirements-current.txt
python scripts/export_source_tables.py
python scripts/analyse_current.py
python scripts/verify_current.py
```

Map rebuilds require the Python environment supplied with QGIS. Additional commands and dependencies are documented with each map project. After rebuilding bird tables and their location joins, run `python scripts/sync_bird_point_count_ids.py` to add the checked current identifiers again. The workflow preserves the dated raw inputs.

## Attribution and reuse

Field records were collected by the survey teams. Original group data and third-party mapping assets retain their existing attribution and terms; no blanket open-data licence is assigned.

ChatGPT supported literature searches, coding, data checks, map preparation, QGIS guidance, and writing and revision of the report text. The final report includes its tool-use account.

Dated drafts, preparation notes and archived workflows are retained for traceability. Use the final report and current results above for the accepted conclusions; use the [version guide](docs/REVIEWED_VERSIONS.md) for historical material.
