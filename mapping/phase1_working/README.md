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
- Supplied study-area outlines and the existing offline topographic context.
- An editable `phase1_habitat_polygons` GeoPackage layer with fields for habitat
  code, imagery source/date, boundary evidence, supporting point IDs,
  verification status, confidence and decisions. It initially has zero features.
  Rebuilding supporting layers preserves any polygons subsequently digitised.

This is a working evidence map, not a completed Phase 1 habitat polygon map.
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

Acquisition of new Esri/ArcGIS imagery is paused pending explicit permission
to disclose the precise study-area extent to that external service. The local
build scripts make no network requests. No new imagery is included in this pack.

## Rebuild

From the repository root:

```bash
python scripts/analyse_current.py
/usr/bin/python3 mapping/phase1_working/build_working_map.py
python mapping/phase1_working/export_evidence_pack.py
```

The QGIS step uses the existing vegetation project's source tables and cached
basemap; see `mapping/vegetation/README.md` for original source selection,
coordinate screening and full basemap attribution. ReportLab and pypdf create
the note index and combined PDF. The methods summary v4 is unchanged.
