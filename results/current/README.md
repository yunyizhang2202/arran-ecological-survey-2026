# Current descriptive analyses

Rebuilt from the selected 24-November 2026 source workbooks by
`python scripts/analyse_current.py`. `validation.json` records reconciliation
checks and SHA-256 hashes for all six raw workbooks. No network refresh, original
camera photograph access, or source-workbook edit occurs during the rebuild.

| Survey | Event definitions used | Observation records used |
|---|---:|---:|
| Terrestrial invertebrates | 77: 75 sweep points and 2 moth traps | 239 rows |
| Bog / freshwater | 18: 9 pond-dip, 2 kick and 7 Phase 1 | 15 aquatic rows and 38 Phase 1 plant rows |
| Birds / bats | 65: 12 point counts, 32 bird-audio and 21 bat-audio | 522 rows |
| Mammal cameras | 9 camera-date events | 19 table-referenced photographs |

These are different units and must not be added into a biological sample size.
Observation rows include source zero or missing markers where present.

## Insects

`insect/events.csv` combines the 56 event definitions in `insects.xlsx` with
the 21 in `insect_habitats.xlsx`. The resulting sweep-point allocations are
North 36 and South 39. Their source occurrence rows are all in the combined
insect workbook, not the habitat-only workbook.

There are no occurrence rows for the 10 South woodland event definitions
`SS-INS-SN-159-W1` through `W10` in these selected sources. The existing Drive
insect folder contained the same combined workbook; no separate woodland
workbook was found in the filename search. These events remain defined but
their catches are not assigned zero.

232 occurrence rows link exactly after recovering blank event IDs from
occurrence-ID suffixes. Seven North bog rows use BG1/Bog1 while the event table
uses BO1. The script retains a provisional join to the sole North bog event on
that date, with `event_join=provisional_bog_alias`; exact-only summaries keep
these seven rows separate. The raw labels remain available for checking.

The bracken subset has 15 North and 14 South events. Reported quantities are
145 and 85 respectively, including 105 and 65 ticks. Excluding ticks gives
40 and 20. These are recorded quantities, not an estimated habitat population.
The North and South bracken dates differ, and sampling is constrained by access.

![Bracken event records](insect_bracken.svg)

## Bog and freshwater

The occurrence worksheet contains two distinct tables, separated by a second
header row. Parsing the entire sheet with its first header would put habitat
codes into the scientific-name column. The current script separates the
15 aquatic observations from 38 Phase 1 plant observations.

Hope's confirmed correction maps source event `NS-INV-KS-149-1` to South in
derived fields. It now links to the occurrence row already labelled
`SS-INV-KS-149-1`. Original identifiers remain intact. Nine pond-dip sites and
seven Phase 1 sites are separate surveys. No two extra Phase 1 lists are invented.

The source describes 6 x 10 dips. The confirmed method describes two samplers
each taking 10 dips per replicate, for nominal 120 dips over six replicates.
This nominal effort is recorded separately; no effective-effort rate is calculated.
DAFOR values remain categories and are not summed across plant species.

![Aquatic records](bog_aquatic_records.svg)

## Birds and bats

Detection summaries use the group's confirmed `occurrenceStatus` field.
137 rows have a zero status but a positive quantity; the quantity does not
override the status. All source rows are retained for transparency.

An event + exact reported taxon label + class defines a detection cell.
Repeated labels are collapsed only for the detection summary, with original
rows listed. There are two repeated cells; quantities are not added to infer
independent individuals. Spelling variants and mixed identifications remain
unmerged, so label counts are not validated species richness.

Five bird-audio events contain only NA. The two previously confirmed entry
omissions, `SS-BBS-AUBI-E159-2` and `SS-BBS-AUBI-M169-1`, remain NA. Other NA
events are not automatically classified as omissions or non-detections.
One positive bat row lacks a matching event definition; it remains an
occurrence-only detection and does not acquire inferred effort or position.

The point-count figure uses the protocol-verified 12 visits at six stations.
Acoustic North/South placements and effective recording effort remain outside
the scope of a comparable slope-level detection-rate estimate.

![Bird point counts](bird_point_count_records.svg)

## Mammals

The current table has 19 distinct camera + image keys, including 15 red-deer,
3 red-squirrel and 1 domestic-cat photograph records. These are photograph
records, not 19 independent animals. Event summaries use the maximum reported
animals in one photograph rather than a summed animal abundance.

Swapped coordinate columns are repaired only in explicit derived fields,
corroborated by the occurrence columns. Camera3 still has an unresolved
longitude sign/placement; no guessed coordinate is supplied. The 6.5 nominal
camera-days are kept separate from unknown effective operating effort.
Two camera-date events have no table entries; they are not confirmed absences.
Original camera photographs are not included or read by this workflow.

![Camera-table records](mammal_photo_records.svg)

## Reading the tables

- `source_row` identifies the original Excel row, including its header.
- Source fields are retained alongside derived analysis fields.
- `eventID_analysis` is the analysis join key; the original ID is retained.
- `recorded_quantity` is a descriptive source sum for the indicated unit.
- `status_analysis=unknown` or an empty numeric cell means missing/unknown,
  never an automatically assigned zero.
- `event_join=provisional_bog_alias` is a candidate alias, not an exact raw match.
- `repeated_label_cell` preserves uncertainty in repeated source records.
- `audit/derived_changes.csv` records data transformations and their basis.
- `audit/issues.csv` lists current linkage and missing-entry issues.

The ecological report, final species interpretation and site recommendations
are separate from these code-generated checks and descriptive outputs.
