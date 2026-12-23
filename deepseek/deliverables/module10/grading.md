# Module 10 grading — GRADED-PASS (2026-12-23, Muse, team-lead lane)

Deliverable: manifest.jsonl, 49 rows (vol1-b0-0I-D-c1…c49), merged from downloaded JSONL blocks (part1 c49 truncated at split, part2 completes it; the 1 unparseable line is that split fragment — no row lost).
Source: ~/workspace/deepseek/module10_source_section.txt = source_full.txt lines 525–634 (Book 0 §0.I, Audit Pass D — Book T3). Chat: https://chat.deepseek.com/a/chat/s/25e918ab-20db-412f-84d5-7a98c066868c

## Checks
- IDs sequential c1–c49, no duplicates/missing. Keys exactly the Module 8 set on all rows.
- Labels: ASSERTED 47 / DEFINITION 1 (c41) / null 1 (spine c5) — exactly DeepSeek's stated tally; zero PROVED/CHECKED. The Module 9 label lesson was applied from the start.
- Dependencies: all row ids, no prose refs, no dangling refs.
- Verbatim: 49/49 claims normalized-substring exact against the source (spine row included).
- Coverage: Purpose, T3 dependency spine, §§A–F, Fourth audit conclusion — complete to the section boundary.

## Recorded defect (non-blocking)
source_span line numbers drift in the back half: spans cite up to "lines 659-661" for the Fourth audit conclusion, which sits at source_full.txt lines 631–634 (the excerpt itself is only 110 lines). Early spans match absolute numbering; later ones do not match either numbering. Do not cite Module 10 spans for location — locate rows by claim-text search. Claims, labels, and coverage are unaffected.

## Verdict
GRADED-PASS. With this, Book 0 §0.I is fully manifested: Pass A 75 (Module 1) + Pass B 86 (Module 8) + Pass C 49 (Module 9) + Pass D 49 (Module 10) = 259 rows.
