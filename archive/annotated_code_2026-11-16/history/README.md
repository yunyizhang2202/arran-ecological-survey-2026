# Arran — ancient woodland and dated historical-record screening

Analysis completed 15 November 2026. This package contains supporting data, annotated code and evidence notes for the student's own planning and interpretation, not report submission prose. All original course observations remain unchanged.

## Historical records: explicitly partial result

The initial GBIF query reported 12,089 records. 10,200 contiguous results were retrieved and frozen; 1,889 were not retrieved after HTTP 503 errors and a failed time-partition retry. This is an incomplete search, not a completed record inventory. Exact 5 km filtering retains 9,089 from the retrieved subset; 1,111 are outside the true buffer. Among retained records, reported uncertainty is ≤100 m for 1,428, 101–1,000 m for 4,272, >1,000 m for 917, and missing/nonpositive for 2,472. There are 67 publisher datasets. Do not compare record totals between plots.

Twelve records (six per plot) have a reported uncertainty circle entirely inside the relevant plot; these are review candidates, not 12 verified independent observations. The review table includes source/date/flags. In particular, the two south-plot beetle records dated 11 September 2024 appear to repeat the same taxon/date/position across publishers; they are not two independent ecological detections. No threatened-species or habitat-presence claim is made from candidate labels. Airborne bird observations may record observer location rather than a plot's habitat use.

## Ancient Woodland Inventory: completed result

| Formal plot | AWI intersection | Plot share | Intersecting inventory polygons |
|---|---:|---:|---:|
| North | 0.531 ha | 0.709% | 1 |
| South | 6.622 ha | 9.504% | 2 |

All three intersecting polygons have ANTIQ_CODE `2a`, ANTIQUITY `Ancient (of semi-natural origin)`, MAP_ORIGIN `ASNO1860`. These are historical-map classifications, not dates of individual trees or an expert confirmation of current habitat extent/condition. North intersects WOOD_ID 23932 (`GLEN CHALMADALE`); south intersects 23936 and 23901 (source site names blank; no names invented). AWI and the earlier NWSS are different inventories and their areas must not be added or substituted for one another. Both may overlap the same ground.

Source: NatureScot WFS, layer `habitatsandspecies:awi`, https://ogc.nature.scot/geoserver/habitatsandspecies/wfs . Downloaded 15 November 2026. Official catalogue https://www.data.gov.uk/dataset/c2f57ed9-5601-4864-af5f-a6e73e977f54/ancient-woodland-inventory-scotland shows dataset creation 18 September 2010 and metadata update 19 June 2024; these are not field-survey dates. The historical basis uses Roy c1750 / first-edition OS c1860 maps. Official interpretation: https://www.nature.scot/doc/guide-understanding-scottish-ancient-woodland-inventory-awi (page updated 2 March 2023). AWI is provisional and may omit important woodland; absence from AWI is not proof a wood lacks antiquity. Current condition and continuity need field/historical-map verification. This analysis makes no current statutory-policy assessment.

Copyright NatureScot. Contains Ordnance Survey data © Crown copyright and database right 2026. Source catalogue attribution/licence conditions apply to reused inventory material.

## Spatial and temporal scope

- Geometry comes directly from course `proposed_northsite.kml` and `proposed_southsite.kml`, the same byte-validated originals used in the preceding inventory run. Current Drive listings show no newer boundary modification. Sources: https://drive.google.com/file/d/18V8hfwXbkzjuBdq-hWO4NlEO2ax5jptp/view and https://drive.google.com/file/d/1t0mHWKLuIbSAT08s0Kn18pU4accqHItC/view . Original files and hashes included. No base QGIS package was needed or edited.
- Areas/distances are calculated in British National Grid EPSG:27700. Initial query is the rectangle enclosing the union of formal boundaries buffered by 5 km. Offline geometry filtering uses the actual 5 km buffer, not its bounding rectangle. Search distance is an evidence retrieval scope, not an ecological impact radius.
- AWI query matched and returned all 23 bbox features. 21 intersect the actual 5 km buffer. All selected geometries valid; no repairs required. Plot intersections are unioned for totals, preventing overlapping polygons from double counting.
- GBIF search includes all published taxonomic groups, including coastal/marine records in the search area; it is not a terrestrial sampling design. Date window 1 January 2010 to 11 September 2026, ending before the course fieldwork. Filters: PRESENT, has coordinates, no GBIF geospatialIssue flag. Taxonomic rank not restricted: a label index is not species richness.
- Only published coordinate centres inside the query rectangle are retrieved. A record with a centre outside it and an uncertainty radius reaching into the area may be missed. No claim of exhaustive local records is made. This is a GBIF-accessible subset, not a complete NBN/local records centre search. No contacts made.

## Historical-record interpretation rules

Coordinates and reported uncertainty are retained; none are guessed. An absent/nonpositive uncertainty is unknown, never treated as zero error. Coarse records can inform regional context but are not proof of plot occurrence. Each retained record is related separately to each plot using its reported uncertainty radius. `reported_uncertainty_circle_within_plot` is a geometric classification only, not expert confirmation of species identity, wild status, or coordinate accuracy. Generalized/withheld records remain regional-only. No exact historical-record point map was produced.

Record counts are publication records, not independent organisms, abundance, survey effort or complete diversity. Records may be duplicated across providers. Equal GBIF IDs would be combined for the derived unique-ID table (all frozen source pages retained); this snapshot has no repeated GBIF IDs; repeated occurrence identifiers across different GBIF IDs are flagged rather than silently removed. Taxonomic/geographic data flags remain in the derived table. Event-date ranges extending past the cutoff are excluded from the historical index and counted separately, as are unresolved dates. Unknown identifications are not replaced with guessed species. Historical records do not verify the course's anomalous bat labels.

GBIF official API documentation: https://techdocs.gbif.org/en/openapi/v1/occurrence . Coordinate uncertainty definition: https://techdocs.gbif.org/en/data-use/download-formats and https://techdocs.gbif.org/en/data-publishing/data-quality-recommendations . API snapshots retain dataset keys, occurrence identifiers, source links, dates, licences and issues. Dataset links in the index resolve to original publisher metadata. This REST snapshot has no newly minted download DOI; use original dataset/record citations and retrieval date, not an invented citation. Each source licence remains applicable; some sources are CC-BY-NC. No public publication or commercial reuse performed.

## Reproduce

Requires Python 3, GDAL/OGR/OSR; matplotlib for the optional AWI map. System Python 3 used here. No network needed for analysis.

```
python3 analyse_awi.py
python3 analyse_records.py
python3 plot_awi.py
```

`--output-dir` is available for independent result-directory reproduction. `download_inputs.py` is the original public-data query; later offsets returned HTTP 503. `download_partitioned.py` implements a date-partitioned retry and cache reuse, but this attempt timed out. `freeze_snapshot.py` records and copies only the successful contiguous original-query pages into `input/gbif_snapshot`; `snapshot_manifest.json` explicitly marks the search incomplete. Analyse only that frozen directory; later downloads do not change its results. A refresh changes the dated evidence snapshot; retain included raw inputs when reproducing this version.

## Output fields and acceptance

- `awi_plot_relationships_5km.csv`: every plot × selected AWI polygon; source IDs/name/category/map origin, intersection hectares, plot percentage and minimum distance. `awi_plot_summary.csv`: union areas, plot shares, intersecting polygon counts, nearest distance.
- `Arran_Ancient_Woodland.gpkg`: formal_plots, awi_5km and awi_plot_intersections, all EPSG:27700. Add to QGIS as desk evidence, not measured Phase I habitat polygons. Attributes retained as strings in GPKG; calculations numeric in CSV.
- `Arran_Ancient_Woodland.png`: visually checked desktop inventory map.
- `historical_records_5km.csv`: unique GBIF ID, taxon key/names/rank/class, event date/year, published coordinates and uncertainty, uncertainty category, generalized/withheld flag, dataset/occurrence identity, basis, licence, issues and evidence URLs.
- `historical_record_plot_relationships.csv`: each retained GBIF record × plot; point-to-plot distance, whether its centre is inside, reported uncertainty and geometric interpretation; `identity_expert_verified=false` throughout.
- `historical_taxon_label_index.csv`: source taxon-key/name/rank labels with record counts, first/last supplied event dates, ≤100m uncertainty record counts and dataset provenance. Not a list of verified plot species or a diversity comparison.
- `historical_dataset_index.csv`: dataset keys, record counts and source links. `gbif_issue_counts.csv`: retained issue flags. Repeated occurrence-identifier file exists only if repeated IDs occur.
- `plot_record_review_candidates.csv`: geometric candidates for original-source/identity review. `cross_publisher_duplicate_candidates.csv`: same reported species/date/rounded coordinates in multiple datasets, flagged without deletion or merging.
- `*_validation.json`, `input_sha256.json`, `reproduction_check.json`: query/row controls, spatial checks, raw hashes and independent rerun results.

## Acceptance in this run

Complete AWI count/CRS/geometry/area controls passed. GBIF pages have unique IDs and stable reported total, but query completeness failed and is recorded as such. All 10,200 frozen retrieved rows are accounted for by the exact-buffer inclusion/exclusion control; no unknown coordinate uncertainty was converted to zero. Independent output-directory rerun compares derived CSV/JSON bytes; GPKG layer/count/CRS and map visual checks are separate. Raw snapshot inputs retain their SHA256. The GBIF partial retrieval is a remaining source limitation, not an analysis test failure concealed as success.

## Evidence-to-report planning and next step

Methods evidence: official inventories, historical reference dates, 5 km scope, geospatial workflow, GBIF filters and uncertainty rules. Results evidence: desk-inventory overlaps and qualified historical records; keep separate from September field results. Discussion planning: retain existing ancient woodland features/connectivity; verify habitat condition, browsing and wet-ground constraints before choosing restoration footprints. This is an evidence checklist, not final recommendations or submission text.

Current blockers: original WAV/model outputs still unavailable in previously checked acoustic folders; vegetation URL target was unreadable at last attempt (17:33–17:40 on 15 November), so target contents remain unverified. Current Vegetation Group listing still contains only the URL shortcut. No claim it is empty/unchanged at the external target. No repeated read of the same unavailable target or empty acoustic folders this round.

Unique next independent step: assemble the existing group analyses and desk packages into one documented, locally reproducible workflow with a source/output index, preserving source and version identities. Continue original acoustic/habitat verification only when supporting material becomes available. Do not publish a repository or generate submission prose.
