# Current verification index

This index separates checks by source and stage. A passed technical check does
not validate species identification, habitat boundary truth or intervention
effect. It is not assessment submission text.

| Stage | Actual check scope | Evidence |
| --- | --- | --- |
| D27B PACKAGE-AND-QA | Nine aligned sheets/CSV/JSON, 50 citations, original map sizes, two-page Chinese outline, four-page joint review and same-identity saves | [Current promotion manifest](../../report/references/snapshot_2026-11-27/promotion_manifest.json), [save receipts](../../report/references/snapshot_2026-11-27/library_save_receipts.json) |
| 25-November snapshot | Isolated full reproduction for its dated inputs; 36 CSV/JSON and five SVG | [Original reproduction JSON](current_reproduction.json), [historical README](history/README_2026-11-25.md) |
| 26-November online updates | Bounded insect/bird source comparisons and updated descriptive reproduction | [Reproduction](reproduction_2026-11-26.json), [insect diff](insect_source_diff_2026-11-26.json), [bird/bat diff](bird_bat_source_diff_2026-11-26.json) |
| Coordinate/NA integration | 65 defined events to 18 addresses; three outside positions retained; NA three-plus-two; orphan not assigned | [Integration checks](dispatch_final_integration_2026-11-26.json) |
| Afternoon vegetation map | New GeoPDF provenance/registration, point-number conflicts, retained formal KML/seven units and affected PDF exports | [Afternoon checks](vegetation_afternoon_checks_2026-11-26.json) |
| Evening candidates | 170 mm preview, same paired scale, genuine embedded TNR, 20 source-number controls and project relocation | [Candidate checks](../../mapping/report_candidates/readiness_checks.json) |
| 27-Nov focal facts | Eight entries, 34 raw-source links, six main scenarios, read-only boundary checks and one-page embedded-TNR PDF; no biological rerun | [Focal checks](../report_preparation/checks_2026-11-27.json), [handoff](../report_preparation/handoff_2026-11-27.md) |

Read the [27-Nov facts handoff](../report_preparation/handoff_2026-11-27.md), [26-Nov execution handoff](execution_handoff_2026-11-26.md) and
[deliverables guide](../../docs/DELIVERABLES.md) for the reviewed outputs.
The later integration/presentation stages used targeted checks; they did not
rerun unaffected full biological analyses.

## Closed and retained gaps

South woodland W1-W10 observations and the 13 combined-table event definitions
are now present. All 77 insect events have result rows, including W6 explicit
absence/zero. Historical requests for those rows are closed.

The coordinator's last direct targeted school-table check was 26 November
16:15. Two bird events still held NA and the bat event definition was absent.
The execution metadata records that external evidence without claiming a new
full workbook download. No recording-hour, density or occupancy estimate is
produced from nominal windows. Other original unresolved locations and
vegetation candidate effort links remain in their local audit tables.

New Vegetation Group files have been integrated; they are no longer awaited.
Two pin-number conflicts and unknown field-sketch precision are documented.
No further external cartographic product is required to review these maps.

## Reproduce a specific stage

```bash
python -m pip install -r requirements-current.txt
python scripts/verify_current.py --report results/verification/current_reproduction.json
```

Run from an isolated checkout when recreating an older stage; its expected
totals refer to its own input version. Later GIS and candidate commands are in
the mapping-module guides. Raw workbooks are not overwritten or refreshed.
