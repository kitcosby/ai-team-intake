# Module 114 — Grading (2026-12-24, loop lane)

Section: Book 2 §2.X.H — Split boundary versus carrier gluing
Source: source_full.txt lines 10297–10342, verbatim at ~/workspace/deepseek/module114_source_section.txt
Chat: https://chat.deepseek.com/a/chat/s/2c365b19-5b11-4693-ad0c-29f25cff1db3
Deliverable: deliverables/module114/manifest.jsonl (downloaded JSONL artifact, graded from the file only)

## Verdict: GRADED-PASS as corrected

- Rows: 27 (vol1-b2-2XH-c1–c27), sequential, no duplicates or gaps; the 23 non-empty source lines are all covered, with the two proof paragraphs split into their constituent sentences (T13 proof → c5–c7, T14 proof → c20–c22).
- Keys: exactly the Module 8 set in order (id, claim, source_span, scope, rationale, dependencies, verification_job, label) on every row.
- Dependencies: all row ids from this manifest only; no self-dependencies.
- Labels per the corrected file: ASSERTED 20 / null 7. Correction applied in the record copy: the three pure heading rows (c2 Theorem 2.X.T13, c8 Theorem 2.X.T14, c23 Corollary 2.X.C6) and the standalone connective row (c16 "and") flipped ASSERTED→null per the settled heading convention and the Module 112 connective-fragment precedent (field-level diff-verified: only those 4 label fields differ from the preserved original, manifest_attempt1.jsonl).
- DeepSeek's stated tally (27 rows — ASSERTED 25 / null 2) matched neither the file as returned (ASSERTED 24 / null 3) nor the corrected file — report-line slip only.
- Verbatim: 27/27 claims exact against the source section under normalized line-joins; every non-empty source line covered, including the standalone connective lines "for a sine-zero seam or" (c11), "for a cosine-zero seam." (c13), and "and" (c16).
- Glyph counts identical in claims and source: — ×4, − ×2, ∎ ×2, ε ×2. Encoding-clean.
- Null rows are exactly the 7 structural/connective rows in the corrected file: §2.X.H heading (c1), Theorem 2.X.T13 heading (c2), "Proof." marker (c4), Theorem 2.X.T14 heading (c8), standalone "and" (c16), "Proof." marker (c19), Corollary 2.X.C6 heading (c23).
- Scope preserved exactly: T13's componentwise bounded extension on each closed-quadrant component (adjacent closures kept distinct, incompatible endpoint values not required to coincide); T14's carrier gluing ((0,+1/2) sine-zero, (0,−1/2) cosine-zero) versus the two split Saw endpoint states (ε_−,0) and (0,ε_+), with the identification many-to-one and not invertible without a boundary-side label; and C6's statement that neither representation supplies a physical seam-crossing law. No PROVED/CHECKED upgrades.

CUMULATIVE (loop, 2026-12-24): Volume I intake through Module 114 = 3,670 rows (3,643 through M113 + 27).
