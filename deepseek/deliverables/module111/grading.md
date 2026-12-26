# Module 111 — Grading (2026-12-24, loop lane)

Section: Book 2 §2.X.E — Exact Saw endpoint exchange
Source: source_full.txt lines 10149–10214, verbatim at ~/workspace/deepseek/module111_source_section.txt
Chat: https://chat.deepseek.com/a/chat/s/5d38f2f0-2093-4778-9138-ba65e9c1f975
Deliverable: deliverables/module111/manifest.jsonl (downloaded JSONL artifact, graded from the file only)

## Verdict: GRADED-PASS

- Rows: 12 (vol1-b2-2XE-c1–c12), sequential, no duplicates or gaps.
- Keys: exactly the Module 8 set in order (id, claim, source_span, scope, rationale, dependencies, verification_job, label) on every row.
- Dependencies: all row ids from this manifest only; no self-dependencies.
- Labels per the file: ASSERTED 7 / null 5. DeepSeek's stated tally (ASSERTED 6 / DEFINITION 1 / null 5) does not match its own file — report-line slip only; no row in the file carries DEFINITION, and no separate definitional row is warranted (the ε∞ notation clause rides inside c11, ASSERTED).
- Verbatim: 12/12 claims are normalized-substring exact against the source section under both normalizations; every non-empty source line is covered.
- Glyph counts identical in claims and source: ε ×12, → ×6, − ×6, — ×4, ∞ ×3, ∎ ×1. Encoding-clean.
- Null rows are exactly the 5 structural rows: §2.X.E heading (c1), Theorem 2.X.T10 heading (c2), "Proof." marker (c5), Corollary 2.X.C2 heading (c7), Corollary 2.X.C3 heading (c10).
- Scope preserved exactly: left Saw limit (ε_−,0) / right (0,ε_+); ε_+=−ε_−, ε_−=(-1)^{k-1}, ε_+=(-1)^k; C2 non-scope (not a probability-transfer law, a conservation process, or a physical handoff); C3 UNA limits (ε_−, ε_−∞) / (ε_+∞, ε_+) with ε∞ = divergence with sign ε. No PROVED/CHECKED upgrades.

CUMULATIVE (loop, 2026-12-24): Volume I intake through Module 111 = 3,609 rows (3,597 through M110 + 12).
