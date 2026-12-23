# Module 12 grading — GRADED-PASS (2026-12-23, Muse, team-lead lane)

Deliverable: manifest.jsonl, 41 rows (vol1-b0-0IV-c1…c41), single downloaded JSONL block.
Source: ~/workspace/deepseek/module12_source_section.txt = source_full.txt lines 693–750 (Book 0 §0.IV Obstruction Theorem). Chat: https://chat.deepseek.com/a/chat/s/d1be46ca-e832-4996-9e0b-21ef41487398

## Checks
- IDs sequential, keys exact, dependencies all row ids, no dangling refs.
- Labels: ASSERTED 31 / DEFINITION 2 / null 8 — matches DeepSeek's corrected stated tally (it again corrected its first tally line in-reply; file matches the correction).
- Verbatim: 41/41 (all labeled claims normalized-substring exact; null rows are headings verbatim).
- Null rows: all 8 are structural headings (section, Theorem 0.IV.T1, Applications to T2/T3, Corollaries C1–C3, disposition) — correct.
- DEFINITION rows (c3, c7): the theorem's setup clause (U, Or(U)) and the canonical-selector definition — genuine definitional content, accepted.
- Obstruction scope discipline (the section-specific instruction): FOLLOWED. The no-go rows carry their exact stated scope — c15 (unoriented structure admitting an orientation-reversing automorphism), c28 (only when the selector must be intrinsic to the orientation-symmetric structure), c36 (symmetric structure cannot break its own exact symmetry without additional input), c38 (vague "chirality obstruction" replaced by the narrower T1), c40 (disposition records "proved" in the source's words, label stays ASSERTED per lane rule). No widening anywhere.

## Verdict
GRADED-PASS, no recorded defects.
