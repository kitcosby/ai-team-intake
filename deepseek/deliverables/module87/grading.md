# Module 87 grading — Book 2 §2.VI opening + §2.VI.A Formula first, label second + §2.VI.B Rational Saw forms

VERDICT: GRADED-PASS as corrected (2026-12-23, loop lane).

- Deliverable: 45 rows (vol1-b2-2VIAB-c1–c45). Collected from the downloaded JSONL artifact offered in the chat (not a transcription); graded from that file only.
- Mechanical checks (run on the downloaded file): JSON parses on all 45 lines; keys exactly the Module 8 set in order on every row; ids sequential c1–c45, no dups/missing; dependencies all row ids, no self-dependencies; verbatim normalized-substring 45/45 vs module87_source_section.txt (source_full.txt lines 7583–7664); glyph counts identical in claims and source (— ×7, − ×7, ∎ ×2, ≠ ×1, ∈ ×1); every source line covered by a claim; encoding-clean.
- Labels per the file as returned: ASSERTED 27 / DEFINITION 13 / null 5. DeepSeek's stated tally (ASSERTED 33 / DEFINITION 7 / null 5) matched neither — report-line slip only (it undercounted its own DEFINITION rows). No PROVED/CHECKED issued; "proved" wording in the T1 proof kept ASSERTED per lane rule.
- Correction applied in the record copy: the four pure heading rows (c11 Definition 2.VI.D1, c16 Definition 2.VI.D2, c22 Theorem 2.VI.T1, c35 Corollary 2.VI.C1) flipped to null per the settled heading convention (Definition headings null per Module 74; theorem/corollary headings null per Modules 76/80/85/86). Field-level diff-verified: only those 4 label fields differ from the preserved original, manifest_attempt1.jsonl. Labels per the corrected file: ASSERTED 25 / DEFINITION 11 / null 9.
- Scope discipline: canonical Saw labels preserved exactly (saw_r=1/urx, saw_x=1/uxp; Saw1/Saw2 noncanonical aliases, c9/c10); FlatWave capitalization canonical with "Flatwave" only a source alias (c19); the name wave carries no continuous-amplitude / wave-equation / propagation / physical-field implication (c20); T1's rational forms and zw−1≠0 condition preserved exactly (c27/c28/c33).

Chat: https://chat.deepseek.com/a/chat/s/2c28d648-0a12-4989-b9d1-435870bb2c08
Manifest: deliverables/module87/manifest.jsonl (corrected record copy); original: manifest_attempt1.jsonl.
CUMULATIVE (loop, 2026-12-23): Volume I intake through Module 87 = 2,801 rows (2,756 through M86 + 45).
