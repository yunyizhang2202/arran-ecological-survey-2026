> Afternoon continuation, 26 November: the existing vegetation and South
> management layouts now include registered group-reported method/access
> sketches and source-map insets. The original GeoPDF and nine rasters,
> point-number audit and precision limits are in
> [vegetation field evidence](../vegetation_field_evidence/README.md).
> Layout count remains 17; formal KML and seven provisional units are unchanged.

> 26 November continuation: the same QGIS project now also contains two
> management/access and nine method-location layouts (17 total). The original
> six layouts and seven habitat geometries remain. See
> [management and survey-location outputs](../management_and_coverage/README.md).

# Phase 1 working maps and field evidence

Open `Arran_Phase1_Working.qgz` with the repository's `mapping/vegetation/`
folder in its current neighbouring location. Six saved print layouts separate
North and South observation, provisional-habitat and summer-reference views; the PDF pack combines these with a 48-position field-note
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
  verification status, confidence and decisions. It now contains seven provisional
  units. Rebuilding supporting layers preserves these polygons.

The separate `exports/Arran_Phase1_Boundary_Draft.pdf` contains North/South
boundary drafts and a review sheet. Three candidates retain source codes
A1.1, C1 and E1.7. Three mixed units and the N-W01 woodland-location
envelope have no assigned whole-unit code. Remaining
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

Decision of 25 November: complete the mapping independently using shared raw
field records, supplied survey outlines and independently acquired imagery.
Do not request or await Xiuh's map, boundaries, imagery or personal cartographic
products. The existing provisional geometries remain editable and are reviewed
against all available field evidence.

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
/usr/bin/python3 mapping/phase1_working/audit_map_evidence.py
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


## Independent high-resolution and structural sources, 25 November

`screen_high_resolution_sources.py` screened source metadata for 70 archive
releases from the 199-release Esri Wayback catalogue, over the full public
survey context. Actual capture dates are retained separately from archive
publication dates. The selected summer image is GE01, **16 June 2023**, native
source resolution 0.46 m, reported source accuracy 5 m. The local crop uses
0.7 m pixels and no sharpening. It is a historical structural reference, not
a 2026 observation. `North_High_Resolution_Interpretation.pdf` and its South
counterpart show this background with a dated September 2026 inset.

`acquire_lidar_context.py` queries the JNCC catalogue with a WKT footprint,
then clips the 2025 Scottish National LiDAR Programme paired DSM/DTM tiles.
Native resolution is 0.5 m; the local structural layers average to 1 m. The
collection's capture window is 19 May-31 December 2025; the exact local day
has not been established. Both supplied plots have 100% valid paired coverage.
DSM minus DTM remains a structural surface-height proxy: buildings, processing
effects and vegetation type are not separated. Negative differences remain.
`tables/lidar_structural_review.csv` is not a habitat-cover table.

These independent sources support two actual interpretation changes: N-W01
keeps its original geometry as a review envelope, but has no whole-unit A1
code; the source N13 woodland record is unchanged. S-BG01 is a low-confidence
E1.7 wet-vegetation/pool-complex candidate. Six of the seven bog Phase 1 sites
lie inside it and BP2 lies about 17 m from the clipped edge. The visible pool
edge is not treated as the hydrological or peatland boundary. The original
six-unit specification is preserved in `delineation/history/`.

The refreshed evidence index contains 78 spatial field links and 54 unit/plot
SCL checks. `primary_imagery_quality_flags` marks actual 20 m quality-cell
footprints, not habitat uncertainty buffers. Residual haze is not quantified.

After cloning run `python scripts/restore_map_assets.py` before opening the
project. This reconstructs four exact rasters from bounded binary parts, with
per-part and whole-file SHA-256 checks; existing differing files are preserved.
The direct delivery package already has complete rasters. All acquisition
scripts are separate optional refresh steps; offline map building uses local
inputs. Source manifests and archived metadata are adjacent to the imagery.

Source references: https://github.com/Esri/wayback-core and
https://github.com/jncc/scottish-lidar . Imagery retains Esri/Maxar/provider
terms. Scottish LiDAR: Open Government Licence v3; Crown copyright Scottish
Government, Crown copyright and database right (2025).
