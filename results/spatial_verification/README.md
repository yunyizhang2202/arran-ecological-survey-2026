# Course plots and official designation boundaries — 5 December 2026

MINIMAL-AUTHOR-REVISION, L32/D32 reduced scope r2. This is a small reproducible boundary check, not a new habitat map or biological analysis. Original course KML and current official NatureScot designation features were used independently of the friend's report.

| Plot | Original KML area (ha) | Arran Northern Mountains SSSI intersection (ha) | Plot within SSSI |
| --- | ---: | ---: | ---: |
| North | 74.966026 | 0 | 0% |
| South | 69.680490 | 63.933636 | 91.752564% |

Reader-facing rounding: **North 74.97 ha; South 69.68 ha, of which 63.93 ha (91.8%) intersects the SSSI**. North is outside that SSSI (nearest boundary approximately 212 m). Both plots also lie outside the **Arran Moors SPA** boundary already cited in the report; their nearest distances to that SPA are approximately 3.84 km. Only these two named designations were checked; this is not an all-designations inventory.

- [Four-row result CSV](plot_designation_overlap_2026-12-05.csv): original plot areas, intersection areas/percentages and boundary distances, with designation/PA code and calculation method.
- [Calculation/source manifest](calculation_manifest_2026-12-05.json): input fingerprints, explicit transformation, versions, geometry checks and numerical cross-checks.
- [Reproduction script](../../scripts/verify_designation_overlap.py).
- [Original course KML](../../mapping/vegetation/source/proposed_sites.kml), kept unchanged.
- [Cached official boundary features and metadata](source/), queried without geometry simplification or coordinate quantisation.

## Sources and selection

NatureScot's official ArcGIS service, owned by `SNH_Maps`:

- [SSSI layer 0](https://services1.arcgis.com/LM9GyVFsughzHdbO/ArcGIS/rest/services/Sites_of_Special_Scientific_Interest/FeatureServer/0), `PA_CODE = 90`, exact name Arran Northern Mountains, status Current: one feature. [Official metadata](https://services1.arcgis.com/LM9GyVFsughzHdbO/arcgis/rest/services/Sites_of_Special_Scientific_Interest/FeatureServer/0/metadata?f=html&format=default) links the official download formats and states EPSG:27700; metadata revision is 16 October 2025. Live layer/item edit information is separately preserved, not treated as the boundary's revision date. The selected feature's UPDATED field is retained verbatim.
- [SPA layer 0](https://services1.arcgis.com/LM9GyVFsughzHdbO/ArcGIS/rest/services/Special_Protection_Areas/FeatureServer/0), `PA_CODE = 8614`, exact name Arran Moors, status Current: all 13 parts. Unioned before intersection to avoid duplicate counting. The official feature-count responses verify complete selections.
- [NatureScot boundary map for SSSI 90](https://www.nature.scot/sites/default/files/site-special-scientific-interest/90/sssi-map.pdf) corroborates the site identity (2010 map); areas were calculated from vector features rather than traced from that map.

Actual request URLs and returned service/item metadata are in `source/`. Data were retrieved and the calculation checked on 5 December 2026; this does not redate the older official metadata or course boundary.

Attribution: **(Copyright Scottish Natural Heritage) Contains Ordnance Survey data © Crown copyright and database right (2023)**. Official metadata makes the data available under the Open Government Licence v3.

## Calculation

Run from the repository root in QGIS Python:

```bash
QT_QPA_PLATFORM=offscreen /usr/bin/python3 scripts/verify_designation_overlap.py
```

The original KML contains two named polygons in EPSG:4326. Both are transformed to EPSG:27700 using the manifest's explicit inverse OSGB36-to-WGS84 (6) datum operation and British National Grid projection. Its stated datum-operation accuracy is 2 m; it does not establish field-boundary accuracy. Official geometries are requested directly in their native EPSG:27700. Intersection and area use Cartesian polygon geometry; square metres are divided by 10,000 for hectares, and the overlap denominator is each original KML plot's area.

All input and union geometries passed validity checks. No repairs, buffering, snapping or simplification were applied. A second calculation parses KML coordinates independently, applies the same explicit pipeline through pyproj and intersects official polygons through OGR; plot and intersection areas agree within 0.01 m². This checks input handling/projection and geometry calculation, not a second independent survey.

The friend's 63.95 ha was not copied: the reproducible result is 63.933636 ha, still 91.8% at one decimal. Their unknown processing settings are not inferred from the small numerical difference.

## Use in the manuscript

Replace the earlier statement that designation-boundary relationships were unestablished with the verified named-site relationships above. Intersection establishes designated extent only: it does not locate individual notified habitat features, measure their condition, prove animal use or establish restoration benefit. The result alone does not rank whole-plot restoration value or force a change to the core recommendation. No Phase 1 polygon, map style, QGIS project or figure was changed for this check.
