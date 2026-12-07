7 December naming update: bird/bat CSVs retain the dated `eventID` and add `current_eventID` for the shared workbook names. All twelve point-count slope prefixes match prior assignments; observations and counts are unchanged. After rebuilding dated inputs, run `python scripts/sync_bird_point_count_ids.py`.

# Current descriptive analyses

Rebuilt from the preserved 24-November XLSX snapshots and the insect / bird-bat online
cell-value extractions read on 26 November (workbook listed modified
25 November 15:23, Daniel Allan, and 20:04, James Cavanagh). The four TSV tables
preserve copied values at declared ranges; they are not full replacement XLSX
downloads. Acquisition scope, row counts and hashes are in the two
`metadata/*_online_snapshot_2026-11-26.json` manifests.
`python scripts/analyse_current.py` performs no network refresh or raw edits.

| Survey | Event definitions used | Observation records used |
|---|---:|---:|
| Terrestrial invertebrates | 77: 75 non-moth sampling events and 2 moth trap-nights | 258 rows |
| Bog / freshwater | 18: 9 pond-dip, 2 kick and 7 Phase 1 | 15 aquatic rows and 38 Phase 1 plant rows |
| Birds / bats | 65: 12 point counts, 32 bird-audio and 21 bat-audio | 522 rows |
| Mammal cameras | 9 camera-date events | 19 table-referenced photographs |
| Vegetation | 9 event definitions; 12 source occurrence event identifiers | 368 rows from the two confirmed occurrence tabs |

These are different units and must not be added into a biological sample size.
Observation rows include source zero or missing markers where present.

## Insects

`insect/events.csv` uses 69 definitions from the refreshed online combined
table and eight additional definitions from `insect_habitats.xlsx`.
Thirteen overlapping definitions are counted once, retaining both sources.
The updated combined source explicitly supplies west longitudes and finer
coordinate precision for these woodland definitions; no sign is guessed.
Two additional invalid event longitudes (North AG3/AG4) use unique agreeing
coordinates explicitly present in their occurrence rows, with original event
coordinates retained in source fields. Eight events still have unresolved
numeric positions. There are 36 North and 39 South non-moth sampling events and two moth events. The retained source SN code does not erase the field-protocol distinction: accessible vegetation used sweep-netting, while woodland used branch-beating.

All 77 defined events now have occurrence rows. South woodland W1–W10 has
19 rows and 24 reported quantities: nine events have detections and W6 is an
explicit `absent` / 0 record. The original 239 rows' values are unchanged;
19 occurrence rows and 13 event definitions were added to the combined table.
The complete row/cell comparison is in `results/verification/insect_source_diff_2026-11-26.*`.

Of 258 occurrence rows, 251 join exactly after recovering blank event IDs
from occurrence IDs. Seven North bog rows retain a provisional BG1/Bog1–BO1
alias and remain excluded from strict exact-link summaries. Duplicate occurrence
IDs and the raw-date moth screen remain separately flagged. No missing stratum
is assigned a zero. See `south_woodland_event_results.csv` for the ten new results.

![South woodland event results](insect_south_woodland.svg)

The bracken subset has 15 North and 14 South events. Reported quantities are
145 and 85 respectively, including 105 and 65 ticks. Excluding ticks gives
40 and 20. These are recorded quantities, not an estimated habitat population.
The North and South bracken dates differ, and sampling is constrained by access.

![Bracken event records](insect_bracken.svg)

## Moth trap-night records

`insect/moth_occurrences.csv` retains all 38 trap observation rows and adds
explicit collection-date and eligibility fields. `moth_event_summary.csv`
describes one trap-night per hill: North 27 rows / 104 recorded quantities;
South 11 rows / 23 recorded quantities. `moth_reported_taxon_summary.csv`
preserves reported taxon labels and source Excel row references.

The South source dates run from 15 to 25 September, while the uniquely linked
event is dated 14 September. Confirmed Methods v4 section 2.4 specifies one
night, 13 September evening to 14 September morning. The separate moth-derived
collection date is therefore 14 September; source dates and date-conflict flags
are retained. The generic `eligible_exact` field is still false on these 11
rows because it describes uncorrected date consistency, not the resolved
moth-specific eligibility. Do not use it to silently omit the South trap from
the separate moth table. Eleven additions to `audit/derived_changes.csv` and
`metadata/moth_date_resolution.json` document this decision.

On 7 December a field participant confirmed that each trap operated for 12 hours, from 19:30 on 13 September to 07:30 on 14 September. The original summary field is blank. See the [participant confirmation in the report source crosswalk](../../report/draft/full_report_source_crosswalk_2026-12-05.csv). No hourly catch rate, standardised species richness or replicated
slope-effect test is calculated. Trap catches remain separate from sweep-net
records. The methods v4 source document was read but not changed.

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
omissions, `SS-BBS-AUBI-E159-2` and `SS-BBS-AUBI-M169-1`, are NA in the
24-November local snapshot and in the online table independently read on
26 November (listed modified 25 November 20:04). All 522 source occurrence rows
reconcile with the old snapshot. Only event localities at source rows 63/65
changed from `requiring.spread.cyber` to `requiring.speared.cyber`; these are
retained directly. The accepted 26-Nov coordinate package version 1 now joins all 65 defined events to 18 converted address locations (six count stations and 12 acoustic locations); derived coordinates and boundary checks are in `../bird_bat_integration/`, with field GPS uncertainty left blank. The earlier 25-November
online-check claim was corrected separately: that earlier check saw listing
metadata only. The present cell evidence has its own acquisition manifest and
`results/verification/bird_bat_source_diff_2026-11-26.*`. The raw 24-Nov workbook README row 31 explicitly explains NA as failed recordings or periods without WAV files. The other three NA-only events are therefore recording-data unavailable, rather than unknown-cause or successful non-detections. The two prior confirmed entry omissions retain their specific history pending original-record evidence; neither category is filled with zero.
One positive bat row lacks a matching event definition; it remains an
occurrence-only detection and does not acquire inferred effort or position.

The point-count figure uses the protocol-verified 12 visits at six stations.
All bird/bat address positions are now mapped. Three addresses remain 5.13–23.66 m outside their declared plots, without snapping. Address conversions do not identify devices or effective recording effort, so no comparable slope-level detection rate is estimated.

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

## Vegetation

`vegetation/` uses only the confirmed final South occurrence tab and the
original North occurrence tab. It retains 368 source rows: 69 North and 299
South. Numeric coordinates give 21 North and 54 South source positions.
Thirteen South occurrence rows have no usable coordinates. These counts
describe recording coverage; they are not counts of independent quadrats.

DAFOR abbreviations and case are expanded to the five original ordinal
categories. One mixed Dominant/Abundant value remains mixed and two blanks
remain missing. No numeric abundance scale or sum of DAFOR scores is assigned.
The source taxon labels are retained exactly after whitespace cleanup, so
spelling variants and genus-level labels have not become verified species.
The reported-taxon table gives source row references and position counts.
Unequal recording effort prevents interpreting label totals as a standardised
North/South richness comparison.

`event_link_inventory.csv` keeps source identifiers separate from effort.
252 occurrence rows have exact event-definition matches. Another 76 rows
have an R-suffix candidate match, retained as a candidate only. Forty rows use
identifiers without a matching event definition. All observations remain in
the descriptive tables; candidate or unmatched keys acquire no inferred effort.
The five confirmed year corrections are applied in derived date fields only.

Habitat tables describe the number of recorded positions for each source code,
not polygon area. Boundary positions can contribute to more than one code.
For the current QGIS position map and its spatial screening, see
`mapping/vegetation/README.md` in the repository root. Independent habitat
mapping uses the shared field evidence and separately sourced imagery. The
26-November Vegetation Group GeoPDF and nine images now supplement method/access
evidence; see `mapping/vegetation_field_evidence/README.md`. They do not by
themselves validate complete habitat extents. The updated map evidence audit is in
`mapping/phase1_working/delineation/evidence_review_checks.json`.

![Vegetation DAFOR records](vegetation_dafor_records.svg)

## Reading the tables

- `source_row` identifies the source worksheet row, including its header,
  in the preserved XLSX or explicitly dated online cell-value extraction.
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
