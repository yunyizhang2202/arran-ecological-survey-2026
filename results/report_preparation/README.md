# Focal animal and scenario facts | 27 November 2026

**Current D27B delivery:** [Aligned evidence and four-page joint review](../../report/references/README.md).
PACKAGE-AND-QA explicitly transfers packaging to this data side. The earlier
[L27A staging/checks](L27A_staging_2026-11-27/README.md) remain historical source
evidence; their old waiting condition is superseded, with original bytes retained.

Dispatch: `ARRAN-DISPATCH-2026-11-27-EVIDENCE-TO-DECISION`.
Main input baseline: `0694eb5d952fe156e74fa96885dffcc8448000db`.
This is a source-linked preparation package. Ecological significance, impact
ranking, site selection and formal report prose remain outside this data task.

| File | Use |
| --- | --- |
| [Animal review PDF](Arran_Animal_Baseline_Review_2026-11-27.pdf) | One A4 page; 10-point table and 9.5-point notes, genuine embedded Times New Roman |
| [Animal register](animal_evidence_register_2026-11-27.csv) | Eight entries across six focal animal groups, with interpretation and unknowns |
| [Animal source links](animal_source_links_2026-11-27.csv) | 34 exact occurrence/note/photo references and event/location joins |
| [Compact table CSV](animal_method_facts_2026-11-27.csv) | Editable text underlying the one-page table |
| [Six-scenario fact base](site_strategy_factbase_2026-11-27.csv) | N-0/1/2 and S-0/1/2; field facts, map interpretation, method coverage, access and unknowns |
| [Plant source links](site_strategy_source_links_2026-11-27.csv) | 256 scenario-to-source-row links; repeated rows across scenarios are intentional references, not extra observations |
| [Figure crosswalk](figure_evidence_crosswalk_2026-11-27.csv) | C1/C2 scope and exact-source locator in existing detailed atlases |
| [Boundary checks](source_location_boundary_checks_2026-11-27.csv) | 77 retained plant/camera source positions against both supplied polygons; distance is geometric, not field accuracy |
| [Checks](checks_2026-11-27.json) | Source hashes, raw-row checks, units, font identities and unchanged maps/workbooks |
| [Chinese handoff](handoff_2026-11-27.md) | Findings and material external gaps |

The red-squirrel records are three references at **Camera1**, on two dates.
Its North-labelled source coordinate is outside both supplied plots: 347.06 m
from North and 89.34 m from South. It supports surrounding-context presence;
neither a North nor South in-plot-use claim follows. Camera2 is 3.55 m outside
North, with unknown positional accuracy. Camera3 remains unresolved. No camera
is moved or relabelled to match the closest plot.

Meadow pipit has five positive manual visits at four observer stations. The
manual golden-eagle record is **North N3**, source row 64. The separate South
S23/TN27 incidental note is source row 89, source date **13 September**. Neither
station nor vegetation position locates the bird. Seven automatic acoustic
cells remain a separate entry. No source provides confirmed plot dependence,
breeding or nesting for these focal birds.

Inputs remain the complete 24-November mammal/vegetation workbooks and the
26-November bird/bat online cell extraction plus accepted address package v1.
There was no 27-November online workbook or original-image/audio acquisition.
Source-label checking is not independent species identification. Bird source
status controls detections; reported positive quantities do not override zero.

The original twelve-row scenario matrix is unchanged. Its historical
"plant-map acceptance pending" status describes an older preparation stage;
the current fact base uses the already delivered maps. C1/C2 were visually
reviewed: selected supports and simplified labels match their declared scope.
Their PDF bytes, both QGIS project files and all existing habitat geometry
remain unchanged. Detailed points are located through the crosswalk/atlases,
without adding animal distributions, buffers or action boundaries.

The source-number index now has **28 entries**: all 20 existing entries remain
verbatim, followed by D27-01 to D27-08. Entries use source labels for slopes,
which must be read with the explicit camera-location limits.

Reproduce only this addition:

```bash
python scripts/prepare_decision_facts.py --font-dir /path/to/genuine/TimesNewRoman
```

The directory must contain `Times.TTF` and `Timesbd.TTF`; internal PostScript
names are verified. Original font files are not redistributed. QGIS Python
defaults to `/usr/bin/python3` and can be selected with `--qgis-python`.
If rebuilding the original candidates/index, run this stage **after**
`mapping/report_candidates/prepare_review.py` to append the focal entries.
The script never reruns or changes the existing biological analyses.
