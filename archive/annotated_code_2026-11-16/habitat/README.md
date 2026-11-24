# Arran — woodland and peat inventory screening

Completed 15 November 2026. Supporting analysis, code and evidence notes for the student's own report planning; not submission prose. Field observations remain September 2026. No site recommendation is made.

## New results

| Desk inventory | North plot | South plot |
|---|---:|---:|
| Formal KML plot area (ha) | 74.97 | 69.68 |
| Carbon and Peatland 2016 Class 5 | 14.82 ha; 19.77% | 0 ha |
| Carbon and Peatland 2016 Class 0 | 60.15 ha; 80.23% | 69.68 ha; 100% |
| Historical NWSS polygons intersecting plot | 1 | 3 |
| NWSS intersection area | 0.43 ha; 0.58% | 8.56 ha; 12.29% |

Both inventories are historical desktop evidence. Class 5 identifies mapped peat soil without recorded peatland vegetation; it is not a measured contemporary peat depth. Class 0 does not exclude local wetland/peat pockets below mapping resolution. The south pond-dipping records and class 0 mapping must therefore coexist, rather than one being used to invalidate the other. No class 1/2 polygon intersects either plot in this extract. This does not establish absence of priority habitat.

All four overlapping NWSS polygons have historical dominant habitat `Upland birchwood` and herbivore impact `Very High`. These describe the baseline survey, not a 2026 impact assessment. Camera deer detections establish occurrence, not current browsing intensity. Seed sources, regeneration and browsing damage need field confirmation before woodland expansion can be evaluated. NWSS does not cover every tree or every woodland and is not the Ancient Woodland Inventory.

## Sources and time/space scope

- NatureScot, Carbon and Peatland 2016. Official interpretation: https://www.nature.scot/professional-advice/planning-and-development/planning-and-development-advice/soils/carbon-and-peatland-2016-map . Dataset is dated 2016, based on historical soil mapping at 1:25,000 where available / 1:250,000 elsewhere and Land Cover Scotland 1988. Catalogue updated 9 January 2025 does not make the underlying data a 2025 field survey. WFS: https://ogc.nature.scot/geoserver/renewables/wfs ; type `renewables:carbonpeatlandmap2016`.
- Class definitions and limitations: https://soils.environment.gov.scot/maps/thematic-maps/carbon-and-peatland-2016-map/ . Class 0 mineral-soil prediction; class 5 peat soil without recorded peatland habitat. The original numeric class is retained.
- Scottish Forestry NWSS: https://www.forestry.gov.scot/native-woodland-survey-scotland-data-explorer . Official inventory catalogue https://www.data.gov.uk/dataset/da3f8548-a130-4a0d-8ddd-45019adcf1f3/native-woodland-survey-of-scotland-nwss records revision 3 February 2014, metadata update 19 June 2024, update frequency not planned. Per-polygon field dates are not in this extract. Current hosted FeatureServer service item `6d27b064fcba471da50c8772ad0162d7`, endpoint in manifest; the owner/source identifies Scottish Forestry. `TYPE`, dominant habitat and historical impact are retained verbatim.
- Course north KML: https://drive.google.com/file/d/18V8hfwXbkzjuBdq-hWO4NlEO2ax5jptp/view ; south KML: https://drive.google.com/file/d/1t0mHWKLuIbSAT08s0Kn18pU4accqHItC/view . Re-fetched this round and byte-matched against integration inputs. Current KML originals are included. The script reconstructs polygons from these originals. The previous derived GeoJSON is checked with a small round-trip tolerance, not used instead of KML for final measurements.
- All web inventory queries: 15 November 2026. Bounding rectangle surrounds a 5 km buffer of the union of the formal plots; returned features are then filtered against the actual buffer. 5 km is a search scope, not an ecological effect radius. Full geometries of selected features can extend outside this scope. Plot areas and distances calculated in EPSG:27700; no coordinate guessing or point movement.

`input/download_manifest.json` preserves exact requests, retrieval date, sizes and SHA256. A NWSS count-only query returned 51 features; all 51 were returned without a transfer-limit flag. WFS numberMatched = numberReturned = 248. Exact buffer retains 49 NWSS / 203 peat polygons. The analyst made no soil/vegetation corrections. One NWSS polygon (11283) has a self-intersection; an OGR MakeValid copy is used for intersections, with before/after area in validation; untouched source response retained. No original files or QGIS project were modified.

## Acoustic and vegetation evidence access this round

- Current course Data and its Bird and Bat Group folder: workbook and protocol only; no raw acoustic files therein.
- Existing acoustic work folder https://drive.google.com/drive/folders/1cgUKwgwOpGybK4vVQPAmjGZ8wmjDa5rU : BatDetect2 Output and Metadata were empty; Data/Bats was empty. This is the checked scope, not proof no recording exists elsewhere. The previous 16 anomalous event-name positives remain unverified. No classifier label was accepted or rejected from geography alone.
- Current Vegetation Group folder https://drive.google.com/drive/folders/1rOsKz_eHBhRbrWAfiSIl8OnveOsbg4C- has only `veg data.url`. Its target resolves textually to a Harvard SharePoint workbook, `event_ipt_VegGroup_v2.xlsx`. SharePoint fetch returned an internal error. The target contents were not accessible; this is not evidence the target workbook is empty or unchanged. No measured habitat polygons or target notes obtained. Future vegetation checks should target this workbook or new actual files, not merely repeat the folder listing.
- Formal task remains in progress, deadline 9 December 2026, 14:00 UK time. Learn/submission portal not checked. No messages, submissions or public publication performed.

## Files and fields

- `input/`: unmodified WFS/EsriJSON responses, metadata, count control, current course KML, derived boundary cross-check and request manifest.
- `results/peat_plot_classes.csv`: site, original `importance` code, union overlap hectares, fraction of formal plot, plot hectares, source and interpretation. `unmapped` is complement of inventory coverage; floating-point residuals are negligible. Class areas are unioned before summing.
- `results/nwss_plot_relationships_5km.csv`: every plot × each selected NWSS polygon; `polygon_id` is SCPTDATA_I; historical type/habitat/impact/invasive percentage; polygon overlap hectares and plot percentage; minimum distance in metres (0 when intersecting). Zero overlap is not ecological absence. Invasive percentage describes the historical polygon, not the clipped part or 2026 site.
- `results/plot_inventory_summary.csv`: plot area, peat coverage, summed class areas, union woodland intersection and minimum distance.
- `results/spatial_validation.json`: completeness, geometry processing, area controls. `input_sha256.json`: frozen input identities.
- `results/Arran_Habitat_Inventory_Screening.gpkg`: four EPSG:27700 layers: proposed_plots, peat_inventory_5km, nwss_inventory_5km, plot_inventory_intersections. Load as extra desktop inventory layers into QGIS; they are not measured Phase I habitat. Attribute fields in GPKG are strings to retain source values; calculations are numeric in CSVs.
- `results/Arran_Woodland_Peat_Screening.png`: desk map; historical woodland overlays peat colours, so the CSV gives complete underlying class areas.

## Reproduce and acceptance

Requires Python 3 + GDAL/OGR/OSR; matplotlib for the optional map. Debian system Python used in this run.

```
python3 analyse_inventories.py
python3 plot_inventory.py
```

Run from any working directory; relative files resolve from the scripts. Network is not required for either command. Optional `download_inputs.py` refreshes public inventory snapshots and their manifest; retain the frozen originals for reproducing this dated result. It does not refresh course boundary files.

Acceptance: source counts/transfer flags, CRS, KML correspondence, valid geometries, union/class area control and within-plot area constraints passed. Independent output-directory rerun CSV/JSON comparisons recorded in reproduction_check.json. GPKG checked by opening all layers and counts; map visually checked. GPKG binary hashes are not required to match (container metadata can vary). No tests make claims about current habitat condition or expert species identification.

## Report evidence links and next work

- Methods: inventory sources, historical dates, 5 km query scope, actual KML and CRS, field verification limitations.
- Results / desk study: measured geometric relationships to historical inventories; retain their dates and scale.
- Discussion planning: peat-depth/vegetation survey where class 5 occurs; preserve locally mapped wetlands; verify birchwood extent, regeneration and browsing. These are questions to evaluate, not final restoration prescriptions.
- Field habitat Results: still require vegetation group workbook, measured polygons and target notes.

Unique next step: add official Ancient Woodland Inventory relationships and dated, spatially scoped historical species evidence. Acoustic verification remains blocked on original WAV/model output; vegetation remains blocked on readable group material. Other analysis can proceed.
