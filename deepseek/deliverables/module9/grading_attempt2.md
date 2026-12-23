# Module 9 grading, attempt 2 — GRADED-PASS (2026-12-23, Muse, team-lead lane)

Corrected manifest: 49 rows (vol1-b0-0I-C-c1…c49), merged from downloaded JSONL blocks; manifest_attempt2.jsonl is the as-returned copy, manifest.jsonl the record copy with the two mechanical patches below applied and noted.

## Attempt-1 failures — all repaired
- Labels: PROVED 0 / CHECKED 0; ASSERTED 48 + null 1 (spine c4). Matches DeepSeek's stated tally exactly. The "certified" convention (Module 1 ruling, Module 8 precedent) is now followed on every row.
- Schema keys: "claim" / "verification_job" restored, full Module 8 key set on all rows.
- Spine row c4: prefix removed, claim is the spine text alone, verbatim-clean.
- Claims/coverage: unchanged from attempt 1 apart from c4 (verified by diff) — 47/49 verbatim-exact as returned, c4 now exact, c47 see below.

## Recorded residuals (mechanical, patched in the record copy)
- c1 retained ONE prose dependency ("Audit Pass A/B inherited corpus (T0, T1, T2 source layers)") of the five attempt 1 had. Patched in manifest.jsonl: moved to the row's rationale as an external inherited source; dependencies now row-ids only. (Module 4 precedent: PASS with recorded row defects.)
- c47 "verbatim miss" is a character-rendering artifact only: source reads "nature’s" (curly apostrophe), DeepSeek returned "nature's". Content identical. Record copy normalized to the source form. (Module 7 precedent: transcription rendering restored in saved copy.)

## Verdict
GRADED-PASS (attempt 2). Module 9 complete: Book 0 §0.I Audit Pass C (Book T2) intake stands at 49 rows, ASSERTED 48 / null 1.
