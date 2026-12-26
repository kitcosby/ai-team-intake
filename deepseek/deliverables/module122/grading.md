# Module 122 — Book 2 §2.XI.F Carrier information recoverable from Ψ_U

VERDICT: GRADED-PASS as corrected 2026-12-24 (loop lane)

- Rows: 18 (vol1-b2-2XIF-c1–c18), parsed from the downloaded JSONL artifact only.
- Labels per corrected file: ASSERTED 13 / DEFINITION 1 / null 4. DeepSeek's stated tally line (19 rows; null 3 / DEFINITION 1 / ASSERTED 15) matched neither the file as returned (18 rows; 14/1/3) nor the corrected file — report-line slip only.
- Verbatim: 18/18 claims are normalized-substring exact against module122_source_section.txt under both normalizations (whitespace-join and whitespace-insensitive).
- Coverage: every non-empty source line covered (36/36); section ends at Corollary 2.XI.C6's closing sentence (c18, the two closing source paragraphs carried as the single closing sentence they form).
- Keys: exact Module 8 key set in order on all rows. IDs sequential, no duplicates/missing. Dependencies: all row ids in this manifest, no self-dependencies.
- Glyphs: counts identical in claims and source (− ×9, Ψ ×7, ² ×5, — ×3, ≠ ×2, √ ×1, ∎ ×1, π ×1). Encoding-clean, no mojibake.
- Null rows in the corrected file are exactly the 4 structural rows: §2.XI.F heading (c1), Theorem 2.XI.T5 heading (c2), "Proof." marker (c7), Corollary 2.XI.C6 heading (c15). DEFINITION is c3 only (the Let-block introducing u=Re Ψ_U, v=Im Ψ_U).
- Correction applied in the record copy: c15 (Corollary 2.XI.C6 heading) flipped ASSERTED→null per the settled heading convention (field-level: only that one label field differs from the preserved original, manifest_attempt1.jsonl).
- Scope preserved exactly: T5 carrier reconstruction H=1/(u+v) with sgn V=sgn(u−v), V=0 exactly when u=v, and the square-root branch form when u≠v; C6 information-equivalence on D with phase recovered modulo π, and the Ψ_U/(H,V) difference restricted to analytic behavior at the seam, not interior information content. No PROVED/CHECKED issued.

Input: source_full.txt lines 10779–10850, verbatim at ~/workspace/deepseek/module122_source_section.txt. Ids vol1-b2-2XIF-c<N>.
Chat: https://chat.deepseek.com/a/chat/s/c8722200-f200-44d5-ae4a-90cfb63411b3
CUMULATIVE (loop, 2026-12-24): Volume I intake through Module 122 = 3,856 rows (3,838 through Module 121 + 18).
