# Module 11 grading — GRADED-PASS (2026-12-23, Muse, team-lead lane)

Deliverable: manifest.jsonl, 28 rows (vol1-b0-0II-III-c1…c28), single downloaded JSONL block, complete in one reply.
Source: ~/workspace/deepseek/module11_source_section.txt = source_full.txt lines 635–692 (Book 0 §0.II Symmetry Inventory + §0.III The Orientation Question + orientation checkpoint). Chat: https://chat.deepseek.com/a/chat/s/f92430f3-002a-4036-a3d8-fea4ed6d7f73

## Checks
- IDs sequential, keys exactly the Module 8 set, dependencies all row ids, no dangling refs.
- Labels: ASSERTED 19 / null 9 — matches DeepSeek's corrected stated tally exactly (it corrected its own first tally line, 22/6 → 19/9, in the same reply; the file matches the correction).
- Verbatim: 19/19 labeled claims normalized-substring exact.
- Null rows audited individually: 8 are pure structural headings (section titles, Theorem 0.III.T1 / Corollary C1–C3 titles, "Proof sketch", checkpoint heading) with their statements carried in following ASSERTED rows — correct. The ninth, c2, is the §0.II inventory enumeration itself ("…several distinct transformations that must not be conflated: scalar sign reversal, reciprocal exchange, …") at null under the prompt's own list rule, with the rationale saying so — accepted.
- Spans: heading text only, as instructed (Module 10 line-number defect not repeated).
- Theorem 0.III.T1 and its corollaries carried at ASSERTED with proof-presence recorded, per the lane rule — no PROVED issued.

## Verdict
GRADED-PASS, no recorded defects.
