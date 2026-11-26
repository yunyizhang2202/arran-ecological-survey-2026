# Current-snapshot reproduction and handoff

Checked 25 November 2026 against repository commit
`1aaf07de92040ad9a75f5f06ec4b63744f5c7f38 (baseline) plus the documented moth-date extension` and the six selected workbooks
listed in `metadata/sources.csv`. This is a technical evidence index, not
assessment submission text or an ecological validation of the observations.

## Reproduce without overwriting the baseline

```bash
python -m pip install -r requirements-current.txt
python scripts/verify_current.py --report results/verification/current_reproduction.json
```

The verifier checks workbook SHA-256 hashes against the source manifest, copies
the input workbooks and two analysis modules into a temporary directory, runs
the complete current analysis there, and compares the generated files with
`results/current/`. The checked-in baseline and source workbooks are unchanged.
No network, original photographs or QGIS build is involved.

Result: **36 CSV/JSON outputs and 5 SVG figures byte-identical**. All six input
hashes match the manifest and remain unchanged. Python and package versions,
per-output hashes and difference lists are in `current_reproduction.json`.
The exit status fails on source, analysis or tabular/JSON differences. SVG byte
differences are reported separately because font and renderer versions can
change the image bytes; they still require review before replacing figures.

This run verified the selected repository snapshot. The connected SharePoint
recent-document listing exposed a personal OneDrive, not the class data folder;
it did not establish whether the class workbook changed after 24 November 19:00.
No older bird workbook was substituted. Compare any newly received workbook
against the recorded hash before rebuilding or replacing current outputs.

The current extension adds three moth tables and 11 explicit date-resolution
audit entries. Independent source-workbook row sums confirm North 104 and South
23; all prior source fields on the 38 rows are identical. All 36 unrelated
previous outputs remained byte-identical. See `metadata/moth_date_resolution.json`.

The 25-November Drive search returned only a bird-workbook copy modified
24 November at 13:56, earlier than the selected 19:00 class-source snapshot.
It was not substituted for the current bird data and does not prove class
SharePoint freshness.

## Evidence available for report planning

| Evidence | Current output | Interpretation limit |
|---|---|---|
| Insect effort and missing rows | `results/current/insect/events.csv`, `habitat_sampling_inventory.csv` | 75 sweep definitions and 2 moth events; W1–W10 retain unknown catches |
| Bracken records | `results/current/insect/bracken_summary.csv`, `insect_bracken.svg` | 15 North and 14 South events; quantities 145/85, excluding ticks 40/20; date and slope confounded |
| Bog and stream records | `results/current/bog/` | 9 pond-dip, 2 kick and 7 Phase 1 definitions; aquatic and vegetation tables separate |
| Birds and bats | `results/current/birds_bats/` | 65 event definitions and 522 rows; use occurrenceStatus; unknown events and orphan occurrence remain separate |
| Camera tables | `results/current/mammal/` | 19 photograph references, not 19 independent animals; original photographs not accessed |
| Vegetation recording | `results/current/vegetation/` | 368 rows; DAFOR categories and source taxon labels, not standardised richness or area |
| Habitat boundary review | `mapping/phase1_working/exports/Arran_Phase1_Boundary_Draft.pdf` | Seven provisional units following independent-source review; whole-unit N-W01 code withheld, S-BG01 added; no field-verified habitat area |

## Specific questions requiring team evidence

External follow-up belongs to the coordinating conversation. The execution
review and practical impact are recorded in execution_handoff_2026-11-25.md.
No messages have been sent and no already answered protocol questions are reopened.

| Evidence needed | Exact affected records | Current treatment |
|---|---|---|
| Hannah's already-requested species/count rows | `SS-INS-SN-159-W1` through `W10` | Event definitions retained; missing occurrence rows are neither zero catches nor lost sample sites |
| Completed bird entries or confirmation of their outstanding status | `SS-BBS-AUBI-E159-2`, `SS-BBS-AUBI-M169-1` | Confirmed entry omissions still NA in selected workbook; no non-detection inferred |
| Correct Sampling Events definition or documented correction | `SS-BBS-AUBA-E139-1`, occurrence source row 360 | Occurrence-only detection; no invented effort or placement |
| Whether the five South R-suffix identifiers represent the corresponding defined events, and definitions/corrections for two other keys | `SS-Veg-TS-139-1R`, `149-1R`, `149-2R`, `159-1R`, `159-2R`; `SS-Veg-TS-139-2`, `SS-Veg-TS-159-4` | 76 candidate-linked rows and 40 unmatched rows kept distinct from exact effort links; see `results/current/vegetation/event_link_inventory.csv` |
| Independent habitat interpretation | Existing units and undelineated ground | No Xiuh files are requested or awaited; use independent imagery and shared raw evidence |

The 2026-09-11 Sentinel-2 background and 2025-08-17 reference remain dated
separately. Boundary geometry and QGIS exports were not modified or rerendered
in this verification. The methods v4 document was not edited.

## Execution review, 25 November

The empty-stratum quantity fix is documented in `execution_handoff_2026-11-25.md`.
The current reproduction JSON verifies the revised analysis; `execution_checks.json`
checks missingness, status handling and the locally retained target records.
The bird workbook remains the 24-November 19:00 complete local snapshot.
The separately reported 25-November online checks do not verify other cells.
Map rendering, relocation and evidence checks have their own JSON files under
`mapping/phase1_working/`; analysis reproduction alone does not verify GIS.
