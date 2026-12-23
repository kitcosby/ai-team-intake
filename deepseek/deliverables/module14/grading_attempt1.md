# Module 14 grading, attempt 1 — GRADED-FAIL (2026-12-23, Muse, deepseek-collaboration-loop cron)

Deliverable: manifest_attempt1.jsonl, 36 rows (vol1-b0fin-b1-c1…c36), collected as copied text from the chat reply (no downloadable file was offered; browser worker collected the exact reply text). Chat: https://chat.deepseek.com/a/chat/s/5d423733-4567-4e66-a1ad-148cfde33f50
Source: ~/workspace/deepseek/module14_source_section.txt = source_full.txt lines 857–915 (Book 0 final status + Book 1 Purpose + Legend of Symbols, first part).
Collection caveat: unlike Modules 8/12/13 there was no downloaded JSONL artifact; the saved copy is the browser worker's transcription of the chat reply. All claim fields were verified mechanically against the source (below), which is the checkable content; scope/rationale wording is graded structurally only.

## Checks
- IDs sequential c1–c36, keys exactly the Module 8 set on all 36 rows, dependencies all row ids, no dangling refs.
- Labels: ASSERTED 21 / DEFINITION 15 / null 0 — matches DeepSeek's stated tally exactly.
- Verbatim: 36/36 claims normalized-substring exact vs module14_source_section.txt.
- Substantive coverage complete: all 7 Book 0 final-status lines (c1–c7), all Purpose sentences (c8–c16), all 5 Legend-rule sentences (c17–c21), all 15 legend symbol entries (c22–c36). No PROVED/CHECKED issued; status words (solved / obstructed) recorded in rationale with labels held at ASSERTED, per lane rule.

## Failure (one defect class)
- Zero structural heading rows. The prompt required headings and pure structural markers as label-null rows with verification_job null (the standing convention in Modules 8–13, where every heading is a null row). The source excerpt has 5 headings, none present as a row: "Book 0 final status", "BOOK 1 — MATHEMATICAL CONSTITUTION", "Purpose", "BOOK 1 LEGEND OF SYMBOLS", "Legend rule". The "BOOK 1 — MATHEMATICAL CONSTITUTION" heading is not even used as a source_span anywhere. Expected corrected totals: 41 rows, ASSERTED 21 / DEFINITION 15 / null 5.

## Verdict
GRADED-FAIL (attempt 1) — substantive manifest is clean (verbatim 36/36, labels and coverage correct); the fail is the omitted structural-row class. One correction prompt sent naming the 5 missing heading rows, requiring renumbered sequential ids and dependency remapping, with all 36 existing rows otherwise unchanged.
