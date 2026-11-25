# Provisional habitat boundary interpretation

Seven explicit manual tracing definitions are in `manual_boundary_drafts.json`.
They are converted to the GeoPackage's editable `phase1_habitat_polygons`
layer by `build_boundary_drafts.py`. No line was supplied as a field-mapped
habitat boundary. Every feature is marked provisional with low boundary
confidence and requires student review.

Three candidate patches retain 2026 field codes: S-W01 (A1.1, broadleaved
woodland), N-B01 (C1, bracken) and S-BG01 (E1.7, wet modified bog / pool complex).
The source code is a provisional patch hypothesis, not proof of its extent.
N08 records Pteridium aquilinum as Dominant. N13 and S33 have tree/woodland
records; they lie approximately 4-5 m from the manually traced woody margins.
No woodland subtype or bracken subcode is invented.

N-M01, N-M02 and S-M01 are broad interpretation units containing multiple
confirmed source habitats. They have no assigned dominant Phase 1 code.
Their labels and IDs must not be treated as new JNCC habitat codes or as
evidence that each entire unit is one habitat. Point classifications and the
user's confirmation of boundary records are accepted; they are not reopened
as unconfirmed data. What remains unresolved is the extent and dominance of
habitats across polygons.

## Imagery and tracing frames

The principal seasonal reference is 17 August 2025 Sentinel-2 RGB (10 m),
compared with clear portions of 11/28 September and 1 October 2026 imagery.
Tracing-frame enlargement makes the image easier to inspect but adds no
spatial detail. Vertex coordinate precision is not boundary accuracy.

Only the two narrow woody-margin sketches also use the older 7 April 2025
Esri World Imagery context. The August-October imagery cannot resolve their
canopy edges. The user preferred those months but allowed older reference
imagery; this exception is explicit in each relevant feature. Separate
metadata queries at the North and South woodland records both return
20250407 and nominal source resolution 0.5 m. The cached service rendering
samples approximately 1 m ground pixels before display enlargement.
Esri attribution: Source: Esri, Vantor, Earthstar Geographics, and the GIS
User Community. The seasonal-source attribution is: Contains modified
Copernicus Sentinel data (2025, 2026). Third-party imagery retains its terms.

The manual pixel vertices and complete map frames are retained so the
geometries can be rebuilt without interpreting the images again. April
frames are transformed from EPSG:3857 to EPSG:27700; seasonal frames are
already in British National Grid. All units are clipped to the supplied
study outlines. Earlier traced candidates take priority where sketches
touch, avoiding overlapping units. The remaining area is retained in a
separate `undelineated_areas` layer and is not given a habitat class.

## Evidence and validation

`tables/candidate_boundary_source_links.csv` records the relationship of
each linked point to a unit, including original codes, target notes and
source workbook rows. A 30 m association screen labels nearby points for
review; it is not a measured positional-error model. No site coordinate is
moved. The three coded patches use only their stated source record.

All polygon geometries are checked for validity, overlap and containment in
the supplied plots. Candidate and undelineated geometric areas reconcile to
each plot. These are checks on the drawing, not ecological validation.
Geometry coverage must not be reported as verified habitat area, habitat
proportions or survey completeness. Known bog survey points do not acquire
invented bog boundaries. No area is filled by nearest-point interpolation.

The classification approach follows the distinction between habitat codes,
mapped boundaries and explanatory target notes in the [JNCC Phase 1 handbook](https://data.jncc.gov.uk/data/9578d07b-e018-4c66-9c1b-47110f14df2a/handbook-phase-1-habitat-survey-revised-2016.pdf).
Where unit dominance is unsupported, this draft leaves the polygon code
blank instead of asserting majority cover or arbitrary proportions.

Run `build_boundary_drafts.py` with QGIS Python to seed an empty layer.
Existing features are preserved unless `--replace-generated` is explicitly
used; even then reviewed or non-generated features block replacement.
The normal `build_working_map.py` rebuild never replaces the polygon layer.
AI assistance produced the desk tracing and code; the student must review
the interpretation and describe actual assistance in the assessment.


## Independent-source revision of 25 November

The original six-unit specification is retained under `history/`. Its six
geometries are unchanged. N-W01 now has no whole-envelope A1 code: the June
2023 summer image and 2025 LiDAR do not establish a continuous woodland strip.
The N13 field classification remains A1 and is still shown in the evidence
layouts and source tables. This is a boundary/extent decision, not a change
to the group's observation.

S-BG01 follows the visible central wet-vegetation/pool texture in the saved
2023 tracing frame. Seven 2026 Bog Phase 1 E1.7 sites supply its candidate
classification evidence; six are inside the clipped polygon and BP2 is
approximately 17 m away. Existing western mixed geometry takes priority on
overlap. Small pool features are not given an invented open-water code or
percentage. The complete low-confidence outer extent remains provisional.
The new frame records its own BNG extent and pixel dimensions; it does not
reuse the old seasonal frame coordinates.

`all_boundary_field_evidence.csv` adds all same-slope vegetation and bog points
inside/within 30 m of a unit, separately from deliberately selected tracing
support. `boundary_imagery_quality.csv` contains native 20 m SCL screening by
unit and plot for all six retained scenes. `lidar_structural_review.csv` keeps
validity, heights and threshold pixel frequencies separate from habitat cover.
These are interpretation checks, not field verification.
