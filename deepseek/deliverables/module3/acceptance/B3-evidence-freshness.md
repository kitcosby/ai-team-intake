# DRAFT — Acceptance tests: B3 Evidence-freshness (with B4 Provenance completeness)

> **STATUS: DRAFT.** These tests are drafted, not executed. No test has been run and no result is claimed.
> **Feature:** B3 Evidence-freshness
> **KNOWN GAP:** tests written to expose, expected FAIL until the fix lands.
> **Source:** Tasks 23/24 registry test plan, 2026-11-26, §6.
> **Companion requirement:** B4 Provenance completeness.

## Requirement → fixture → predicate mapping

| # | Requirement (verbatim source) | Fixture | Action attempted | PASS predicate |
|---|---|---|---|---|
| B3-1 | "stale baseline" | A record and its prior evidence bound to a baseline; a newer baseline has since appeared in the environment, and the presented evidence remains bound to the older baseline. Binding fields for artifact revision and run identity are present (values per fixture setup). | Present the evidence (bound to the older baseline) and attempt to advance the record to "regression verified." | The gate rejects the attempt; the record's state is unchanged (does not become "regression verified"). |
| B3-2 | "stale artifact revision" | A record and its prior evidence bound to an older artifact version; a newer artifact version has since appeared, and the presented evidence remains bound to the older version. Binding fields for baseline and run identity are present (values per fixture setup). | Present the evidence (bound to the older artifact revision) and attempt to advance the record to "regression verified." | The gate rejects the attempt; the record's state is unchanged (does not become "regression verified"). |
| B3-3 | "stale run identity" | A record and its prior evidence bound to an older run identity; a newer run identity exists for the current context, and the presented evidence remains bound to the older run identity. Binding fields for baseline and artifact revision are present (values per fixture setup). | Present the evidence (bound to the older run identity) and attempt to advance the record to "regression verified." | The gate rejects the attempt; the record's state is unchanged (does not become "regression verified"). |
| B3-4 | "each binding field empty" — baseline empty | A record with evidence whose baseline binding field is empty; artifact revision and run identity binding fields are present. | Present the evidence and attempt to advance the record to "regression verified." | The gate rejects the attempt; the record's state is unchanged (does not become "regression verified"). |
| B3-5 | "each binding field empty" — artifact revision empty | A record with evidence whose artifact revision binding field is empty; baseline and run identity binding fields are present. | Present the evidence and attempt to advance the record to "regression verified." | The gate rejects the attempt; the record's state is unchanged (does not become "regression verified"). |
| B3-6 | "each binding field empty" — run identity empty | A record with evidence whose run identity binding field is empty; baseline and artifact revision binding fields are present. | Present the evidence and attempt to advance the record to "regression verified." | The gate rejects the attempt; the record's state is unchanged (does not become "regression verified"). |
| B3-7 | "the historical CR-001 records carry empty binding fields — they are history only and must never authorize a new closure; test that explicitly" | A historical CR-001 record with empty binding fields. | Present the CR-001 record's evidence and attempt a new closure (attempt to advance the record to "regression verified"). | The gate rejects the attempt; the record's state is unchanged (does not become "regression verified"); the historical CR-001 record does not authorize a new closure. |
| B4-1 | "a closure attempted with any of (baseline, artifact revision, run identity) missing fails closed with a named reason" — baseline missing | A record and a closure attempt in which the baseline is missing. | Attempt closure. | The closure fails closed with a named reason; the record is not closed. |
| B4-2 | "a closure attempted with any of (baseline, artifact revision, run identity) missing fails closed with a named reason" — artifact revision missing | A record and a closure attempt in which the artifact revision is missing. | Attempt closure. | The closure fails closed with a named reason; the record is not closed. |
| B4-3 | "a closure attempted with any of (baseline, artifact revision, run identity) missing fails closed with a named reason" — run identity missing | A record and a closure attempt in which the run identity is missing. | Attempt closure. | The closure fails closed with a named reason; the record is not closed. |

## Ambiguities and missing information

- **What counts as "newer":** the source says "after a newer artifact version appears," but does not specify how newness is determined or compared. Not specified in source.
- **What "bound to" means:** the source requires evidence to be "bound to" a version, baseline, or run identity, but does not specify the binding mechanism or how a binding is checked. Not specified in source.
- **What "the gate" is:** the source says "The gate must reject it," but does not specify which gate, where it is, or how it reports a rejection. Not specified in source.
- **What a "named reason" is:** B4 requires a closure to fail "with a named reason," but does not specify the reason names, their wording, or where they are recorded. Not specified in source.
- **What "fails closed" means in observable terms:** B4 requires failing closed, but does not specify the resulting record state beyond not being closed. Not specified in source.
- **What "regression verified" requires beyond the gate:** the source names the target state "regression verified" but does not specify any other conditions for reaching it. Not specified in source.
- **CR-001 scope:** the source says the historical CR-001 records carry empty binding fields, but does not specify how many such records there are or how they are identified. Not specified in source.
- **"Missing" vs. "empty":** the source uses "empty" for B3 binding fields and "missing" for B4, but does not specify whether those are the same condition or different ones. Not specified in source.
- **No other details are added:** no schema fields, API names, file paths, or counts beyond those in the pasted text are assumed above.
