# D27A readiness | L27A current text checkpoint

**Historical D27A handoff.** The later PACKAGE-AND-QA instruction supersedes
the dependency below and assigns packaging to D27B. See the [current release](../../../report/references/README.md).
Original checkpoint and preflight bytes retain their historical meaning.

**Status: preparation complete; final release awaits the aligned L27A package.**
This directory preserves the latest L27A text delivery and directed checks.
It is neither the older v6 analysis nor a completed aligned package.

Source: [L27A current checkpoint](https://app.notion.com/p/425eb78828a58195978acc55d682829c),
`L27A-ALIGN-TEXT-2026-11-27-1`, source main
`bb4a40f770afce79ac2821f43d7406124000f95c`.
The source manifest explicitly says `D27A_final_publish_dependency_satisfied=false`.
The current dispatch requires the actual aligned ZIP version/hash before final
integration, joint PDF creation or execution-package replacement.

## Completed independent work

- Downloaded all 11 Notion attachments; all exact UTF-8 byte lengths and hashes
  agree with the source manifest. Manifest SHA256:
  `170c2eaf8ca2ce6bec2d15bcf0ffb6999359c64e85237c12ef4fedcc58f1170b`.
- Checked all nine sheet value tables: 50 references, 29 claims, 12 original
  scenarios, four access pathways, 11 writing rows, 26 local-evidence entries,
  ten mechanism chains, 18 receptor evaluations and six focal-animal entries.
- All three current core CSVs equal their corresponding workbook value tables.
  All R/A27/vegetation-point/target-note IDs resolve; all six main scenarios
  have three receptor rows with success and adjustment/stop indicators.
- Camera1 distances and Camera2's 3.55 m / unknown field error match D27;
  current woody-receptor rows keep outside-plot context and unknown functional
  links separate from the North source label. No stale "D27 awaited" status
  remains in the current checkpoint text checked here.
- Verified the exact historical v6 ZIP SHA256, CRC and its 177 listed file
  hashes. Its references are an unchanged bibliography input, not aligned
  analytical content. No species status or paper was independently re-reviewed
  in this data-side task.
- Prepared exact file-name mapping, a single-current-entry navigation plan and
  a four-page review plan: original C1, original C2, original animal facts,
  then a compact scenario/receptor table. Preserve original page dimensions;
  new table text must use genuine embedded Times New Roman.

Exact inputs are in `source/`; results and the remaining release condition
are in [preflight_checks.json](preflight_checks.json). None of the temporary
download URLs, access credentials or original historical ZIP is committed.

## What is still required

L27A explicitly reports that its environment could not write the updated
same-identity ZIP/XLSX/review/handoff/outline PDF. Its receipt, checkpoint
manifest and handoff all preserve this dependency. The original files remain
ZIP v6, XLSX v4, review/handoff v5 and outline PDF v0; there is no claimed v7.

Once L27A delivers the actual aligned package, consume that exact Library
version and SHA256, check the updated binary/text agreement, and activate
`report/references/snapshot_2026-11-27/`. Keep the 26-Nov snapshot and old outline
as history, then switch README/navigation to a single current entry, generate
the joint PDF and publish under a fresh main-head lease. Only then replace the
same execution-package identity from its actual current version (currently5).

This checkpoint publication does not satisfy or override that final-release
condition. It does not update the literature-side receipt or claim its work
is complete. No report body, map redrawing, animal distribution, buffer or
intervention boundary has been produced.

## Reproduce this preparation

```bash
python scripts/preflight_alignment_checkpoint.py \
  --checkpoint-dir /path/to/eleven/attachments \
  --v6-zip /path/to/Arran_Literature_Evidence_Pack_2026-11-25.zip \
  --out results/report_preparation/L27A_staging_2026-11-27
python scripts/stage_alignment_checkpoint.py --source /path/to/eleven/attachments
```

The first command accepts only the pinned source manifest and exact v6 hash.
The second preserves matching files idempotently and refuses to overwrite
different staging bytes. The expected input versions are historical provenance,
not a rule that later work must use an old checkpoint.
