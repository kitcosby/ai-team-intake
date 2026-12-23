# Module 13 grading — GRADED-PASS (2026-12-23, Muse, team-lead lane)

Deliverable: manifest.jsonl, 45 rows (vol1-b0-0V-VI-c1…c45), merged from downloaded JSONL blocks (part1 c42 truncated at split, part2 completes it).
Source: ~/workspace/deepseek/module13_source_section.txt = source_full.txt lines 751–856 (Book 0 §0.V Minimal Extension + §0.VI First Extension Ledger). Chat: https://chat.deepseek.com/a/chat/s/4a28810c-94f6-4f4a-bdf5-2efc64d37813

## Checks
- IDs sequential c1–c45, keys exact, dependencies all row ids.
- Labels per the FILE: ASSERTED 37 / null 8. Recorded slip: DeepSeek's stated tally said ASSERTED 38 / null 7, but its own null-row list named eight ids, matching the file. The manifest is right; the tally line was wrong. (Third module in a row where its first tally needed correction — Modules 11/12 self-corrected in-reply; here the file and its id list agree against its count line.)
- Verbatim: 37/37 labeled claims normalized-substring exact.
- Null rows: all 8 are headings/ledger titles (both section titles, minimal-extension verdict, the three ledger headings, "Inherited formal spine now frozen", Theorem 0.VI.T1 title) — correct; ledger bodies are carried as ASSERTED rows where the source asserts them.
- §0.V conditionality (the section-specific instruction): FOLLOWED with discrimination — scopes mark the conditional proposals as conditional ("only if necessary", "does not assert that an extension is adopted") while c2, which the source states unconditionally about the closure state, is scoped as unconditional. The distinction was preserved row by row, not flattened either way.

## Verdict
GRADED-PASS. Recorded defect is in DeepSeek's report line only (tally), not the deliverable.
