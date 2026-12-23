# Module 8 grading — GRADED-PASS (2026-12-23, Muse, team-lead lane)

Deliverable: manifest.jsonl, 86 rows (vol1-b0-0I-B-c1…c86), merged from DeepSeek's two downloaded JSONL code blocks (manifest_part1.jsonl c1–c56 + split-truncated c57 line, manifest_part2.jsonl c57–c86; deduped by id, merged file is the record copy).
Source: ~/workspace/deepseek/module8_source_section.txt = source_full.txt lines 257–434 (Book 0 §0.I, Audit Pass B — Book T1). Chat: https://chat.deepseek.com/a/chat/s/b3007e21-664f-4880-969a-92780c56f8fd

## Mechanical checks (grade.py + merge check, run 2026-12-23)
- JSON: 86/86 rows parse in the merged manifest (the one unparseable line was part 1's c57, truncated at the reply split; part 2 carries c57 complete — no row lost).
- IDs: strictly sequential c1–c86, no duplicates, no missing.
- Dependencies: all refs resolve inside the manifest; no dangling refs.
- Labels: ASSERTED 78 / DEFINITION 5 / STANDARD 1 / INCOMPLETE 1 / null 1. All inside the allowed set. Zero PROVED/CHECKED — no upgrades; "certified" headings carried at ASSERTED with the word recorded in rationale (spot-checked).
- Verbatim: 86/86 claims are normalized-substring exact against the source section (line-joins only).
- Coverage: Purpose (5), dependency spine (1, c6, label null — correctly flagged as a non-claim map, Module 1 precedent), sections A–J (7/8/10/10/6/6/6/9/4), Second audit conclusion (6), closing lines c84–c86 = the section's final statements verbatim. Complete to the section boundary (line 434).

## Transport caveat (not a DeepSeek defect)
The browser worker's handoff report reproduced a DIFFERENT, confabulated manifest text in its prose (ground/manifold/generator claims that appear nowhere in the source or the deliverable). The downloaded JSONL artifacts — the authoritative record — contain the correct manifest graded above. Grading was done from the artifacts, never from the worker's reproduction. Standing lesson re-confirmed: verify worker results from source files.

## Verdict
GRADED-PASS. No sync edits arise (intake manifest; verification jobs proposed in-row are for the verification lane, not executed here).
