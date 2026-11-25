# Phase 1 working maps and field evidence

Open `Arran_Phase1_Working.qgz` with the repository's `mapping/vegetation/`
folder in its current neighbouring location. The two print layouts separate
North and South; the PDF pack combines these with a 48-position field-note
index. The point IDs and source codes can be traced through `tables/`.

## Current content

- 73 vegetation positions, with exact recorded habitat codes in map labels.
- 48 positions with target-note text; source wording and row references retained.
- 7 bog Phase 1 survey sites with their plant-list counts and habitat codes.
- 2 aquatic bog sample sites separately labelled as habitat context. The team
  described them as wet modified bog but did not carry out Phase 1 plant surveys
  there. They are not two additional vegetation surveys.
- Supplied study-area outlines, the offline topographic context, and the dated
  seasonal imagery described below.
- An editable `phase1_habitat_polygons` GeoPackage layer with fields for habitat
  code, imagery source/date, boundary evidence, supporting point IDs,
  verification status, confidence and decisions. It now contains six provisional
  interpretation units. Rebuilding supporting layers preserves these polygons.

The separate `exports/Arran_Phase1_Boundary_Draft.pdf` contains North/South
boundary drafts and a review sheet. Three candidates retain source codes
A1, A1.1 and C1. Three mixed units have no assigned dominant code. Remaining
ground is explicitly retained in the `undelineated_areas` layer. See
`delineation/README.md` and the source-link tables for the exact evidence,
tracing frames and limitations. No boundary is field verified.

This is a working evidence map and provisional delineation, not a completed
Phase 1 habitat polygon map.
The plot outlines delimit study areas, not habitats. Point classifications do
not establish the geometry of a boundary, and the number of points is not a
habitat area. The original vegetation map retains distant and unplaced records
for review; this pack uses the same spatial screening.

## Habitat delineation

Use independently sourced imagery and field evidence to trace recognisable
patches, recording the basis and uncertainty for each polygon. At a transition
or mosaic, preserve uncertainty and mixed habitat evidence. Do not classify
unobserved ground using nearest-point interpolation. Habitat area can be
reported only after a delineation has been reviewed, with its provisional
status stated. Current source codes remain as reported apart from case.

Xiuh described using Digimap imagery and a labelled field-observation map.
Those files have not been received in this snapshot. The working project does
not depend on reusing another student's individual map or boundary geometry.

## Imagery selection, August-October

The user authorised imagery acquisition and requested August, September and
October in both 2026 (primary) and 2025 (reference). Earth Search returned 54
scenes for 2026 and 56 for 2025 over a broad public Arran bounding box. All 110
SCL crops were checked locally against the two supplied plot outlines. Full
catalogue responses are retained compressed, alongside selected scene metadata
and the complete local quality-screen CSVs.

The current primary working background is Sentinel-2 on 11 September 2026,
two days before the first field day. The North plot has 0.05% SCL cloud flags
and 0% cloud-shadow flags; South has 0% and 23.54%, respectively. September 13
scenes have 100% cloud flags on both plots and cannot provide field-day views.
The wider date search did not find a scene with >=95% clear/classified ground
on both plots in 2026. This threshold excludes SCL values other than vegetation,
bare/non-vegetated ground and water; it is a screening convention, not habitat
verification. Main comparisons are 1 October and 28 September 2026.

The reference image is 17 August 2025, with no cloud, cloud-shadow or other
excluded SCL classes in either plot. It is retained as a separate year, not
labelled as a 2026 observation. The earlier April 2025 Esri download lies
outside the preferred season and is not used in these seasonal working maps.

RGB pixels are 10 m and SCL quality pixels 20 m. Percentages refer to automated
flags on rasterised plot interiors, not the whole-tile cloud percentage and not
proof of clear ground. Residual haze is visible in the 11 September image;
later scenes have substantial shadow on the South slope. Small woody patches,
narrow transitions and exact vegetation boundaries cannot be established from
these images alone. Field points and notes remain the basis for classification.
No raster sharpening or fabricated high-resolution detail has been applied.

Sources: [Earth Search STAC](https://earth-search.aws.element84.com/v1),
[Copernicus STAC documentation](https://documentation.dataspace.copernicus.eu/APIs/STAC.html),
and [Sentinel-2 product documentation](https://documentation.dataspace.copernicus.eu/Data/SentinelMissions/Sentinel2.html).
Contains modified Copernicus Sentinel data (2025, 2026). Derived crops are in
British National Grid. Original scene IDs, datetimes and asset URLs are retained.
The local map build makes no network requests; the separate imagery-screening
script performs explicit catalogue and cloud-optimised-raster reads.

## Rebuild

From the repository root:

```bash
python scripts/analyse_current.py
# Only when seeding an empty polygon layer:
# /usr/bin/python3 mapping/phase1_working/build_boundary_drafts.py
/usr/bin/python3 mapping/phase1_working/build_working_map.py
/usr/bin/python3 mapping/phase1_working/export_imagery_comparison.py
python mapping/phase1_working/export_evidence_pack.py
python mapping/phase1_working/export_boundary_review.py
/usr/bin/python3 mapping/phase1_working/verify_working_map.py
```

The QGIS step uses the existing vegetation project's source tables and cached
basemap; see `mapping/vegetation/README.md` for original source selection,
coordinate screening and full basemap attribution. ReportLab and pypdf create
the note index and combined PDF. `check_seasonal_imagery.py --year 2026` (or
2025), run with QGIS/GDAL Python, refreshes the imagery search and quality
screen and downloads small study-area crops from the source COGs. Full
catalogues can be restored from `.json.gz` before replaying the screening.
The methods summary v4 is unchanged.
