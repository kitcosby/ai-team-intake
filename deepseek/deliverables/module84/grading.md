# Module 84 grading — Book 2 §2.V.E Reciprocal double-angle forms

GRADED-PASS 2026-12-23 (loop lane).

- Deliverable: manifest.jsonl, 13 rows (vol1-b2-2VE-c1–c13), single DeepSeek reply, no download offered; saved copy is the browser worker's transcription, claim fields mechanically verified vs source.
- Chat: https://chat.deepseek.com/a/chat/s/a9d327a3-a1b0-4efd-a48e-f965d2f20d55
- Input: source_full.txt lines 7405–7428, verbatim at ~/workspace/deepseek/module84_source_section.txt.

## Mechanical checks (run by Muse from the saved file)
- IDs sequential c1–c13, no duplicates or gaps.
- Keys exactly the Module 8 set on every row (id, claim, source_span, scope, rationale, dependencies, verification_job, label).
- Dependencies all row ids of this manifest; no self-dependencies.
- Labels: ASSERTED 9 / null 4 — matches DeepSeek's stated tally exactly (no tally slip).
- Verbatim: 13/13 claims are normalized-substring exact vs module84_source_section.txt; every nonblank source line is covered by some claim.
- Glyph counts identical in claims vs source: ∈ ×2, Σ ×1, · ×1, — ×4.
- Null rows are exactly the 4 structural rows (section heading, Corollary C6 heading, Corollary C7 heading, Clarification CL2 heading).
- CL2 non-scope preserved exactly: the section does not use the extensions to assign seam values; no widening.
- The Clarification CL2 body paragraph was split at the sentence boundary into c10/c11 — accepted per lane precedent for sentence-level rows.

## Noted defect (not graded down)
- c2's verification_job proposes showing the UNA sum and product "equal 4·sin 2x and 4·|sin 2x| respectively up to sign". The §2.V closures are the reciprocals: urx+uxp = 4/sin 2x and urx·uxp = 4/|sin 2x|. The proposed job misstates the identity it would check. The claim fields — the graded deliverable — are exact; the defect is confined to one auxiliary proposal field and is recorded here so no later lane executes that job as written.

## Verdict
PASS. Cumulative Volume I intake through Module 84 = 2,681 + 13 = 2,694 rows.
