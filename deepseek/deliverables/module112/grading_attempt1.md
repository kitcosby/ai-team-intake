# Module 112 — Grading attempt 1 (2026-12-24, loop lane)

Section: Book 2 §2.X.F — Why H remains smooth while FlatWave jumps
Source: source_full.txt lines 10215–10250, verbatim at ~/workspace/deepseek/module112_source_section.txt
Chat: https://chat.deepseek.com/a/chat/s/634824e9-94e4-41c2-922d-20c7135c2c7d
Deliverable: deliverables/module112/manifest_attempt1.jsonl (downloaded JSONL artifact, graded from the file only)

## Verdict: GRADED-FAIL (attempt 1)

- Rows: 10 (vol1-b2-2XF-c1–c10), sequential, no duplicates or gaps.
- Keys: exactly the Module 8 set in order on every row.
- Dependencies: all row ids from this manifest only; no self-dependencies.
- Labels per the file: ASSERTED 6 / null 4 — DeepSeek's stated tally matched exactly. Null rows are exactly the 4 structural rows (section heading c1, Theorem 2.X.T11 heading c2, "Proof." marker c4, Corollary 2.X.C4 heading c8). No PROVED/CHECKED upgrades.
- Verbatim: 10/10 claims are normalized-substring exact against the source section under both normalizations.
- Glyph counts identical in claims and source: — ×3, ∈ ×1, · ×6, ∎ ×1, → ×1, ± ×1. Encoding-clean.
- FAILURE — coverage: 17/18 non-empty source lines covered. The standalone connective line "and" between the proof identity saw_r·saw_x=|sin 2x|/4=|H| (c5) and FlatWave=sgn(H). (c6) is omitted from every claim. The section must be covered completely to its boundary; a dropped source line is a coverage failure under the lane's grading spec (Modules 81/105 carry a standalone "and" as its own row; Modules 92/97 carry connective fragments as rows).

Correction requested: return the full corrected manifest with the omitted "and" line covered (as its own row or joined to an adjacent claim, with ids/dependencies renumbered consistently if a row is inserted), all other rows unchanged in claim text, labels, and glyphs.
