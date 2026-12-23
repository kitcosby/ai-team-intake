# Module 37 grading — GRADED-PASS (deliverable as repaired) (2026-12-23, Muse, team-lead lane)

Deliverable: manifest.jsonl, 12 rows (vol1-b1-1VE-c1…c12), downloaded JSONL block; raw download preserved as manifest_raw.jsonl.
Source: ~/workspace/deepseek/module37_source_section.txt = source_full.txt lines 2867–2938 (Book 1 §1.V.E Quarter-turn and half-turn transport). Chat: https://chat.deepseek.com/a/chat/s/b1efc4bf-49ab-4ddb-a38b-78c02cc8f0f7
DUPLICATE RUN: the DeepSeek loop lane independently produced and graded a different 15-row manifest for this same section (its grading preserved as grading_loop.md). See RECONCILIATION-2026-12-23.md in this directory. This grading covers the team-lead lane's downloaded artifact, which is the record copy.

## Transport defect (repaired)
Mojibake in the served reply (—, ∈, π, −, ±, ↦, ∎ garbled), as in Module 35. Whole-string mac_roman re-encode failed (a genuine ↦ survived clean in the same file — mixed clean/corrupt). Working repair: maximal runs of Mac-Roman high characters re-encoded mac_roman → decoded UTF-8, runs failing UTF-8 decoding left untouched. Post-repair: zero Cyrillic fields, all claims verify. (This run-wise repair supersedes the whole-string method of Modules 21/35.)

## Checks (on the repaired file)
- IDs sequential, keys exact, dependencies all row ids.
- Labels per the FILE: ASSERTED 5 / STANDARD 2 / null 5 — DeepSeek's stated tally agreed with its file first try.
- Verbatim: 7/7 labeled claims exact under BOTH prose and tight normalization.
- Quarter-turn and half-turn transports kept distinct, each law on its own turn and pairing; no transport iterated beyond the source's statement.

## Verdict
GRADED-PASS (deliverable as repaired), transport defect recorded.
