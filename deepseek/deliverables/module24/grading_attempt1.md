# Module 24 grading, attempt 1 — GRADED-FAIL (2026-12-23, Muse, DeepSeek loop)

Deliverable: manifest.jsonl, 9 rows (vol1-b1-1IIIB-c1–c9), collected as the browser worker's transcription of the chat reply (no download was offered — Module 14 collection caveat applies; claim fields mechanically verified vs source).
Source: ~/workspace/deepseek/module24_source_section.txt = source_full.txt lines 1767–1830 (Book 1 §1.III.B The common reciprocal-trigonometric domain). Chat: https://chat.deepseek.com/a/chat/s/3b730554-6466-4c65-a990-c08ac38c3be9

## Checks passed
- IDs sequential c1–c9, keys exactly the Module 8 set on all 9 rows, dependencies all row ids.
- Labels per the FILE: ASSERTED 6 / DEFINITION 2 / null 1 — matches DeepSeek's stated tally exactly (tally correct on first attempt). No PROVED/CHECKED issued; theorems/corollaries at ASSERTED, source Definitions at DEFINITION, section heading at null.
- Verbatim: 8/9 claims exact under BOTH prose normalization and tight comparison (after restoring JSON backslash escapes collapsed by transcription at the ℝ\Σ sites — Module 7 precedent; content unchanged).
- Encoding clean: zero Cyrillic/mojibake fields, glyphs ℝ/Σ/τ/π/ℤ/∈/≠ codepoint-correct throughout.

## Failures (3, all verbatim/coverage class)
1. c8 claim formula differs from source by one character: the disjoint-union display lost its subscript marker — manifest "D=⨆{k∈ℤ}Q_k." vs source "D=⨆_{k∈ℤ}Q_k." Verbatim fails under both normalizations. (Transcription preserved "_{" correctly in c4/c5/c9, so this is recorded as a deliverable defect, not a transport artifact.)
2. c4 claim incomplete: Corollary 1.III.C2's statement in the source includes its premise display "τ_{π/2}(Σ)=Σ" ("Because … we have …"); the row carries only the conclusion "τ_{π/2}(D)=D."
3. c9 claim incomplete: Corollary 1.III.C3's closing sentence — "Thus any chart-local statement may carry its quadrant index explicitly rather than relying on an unstated sign convention." — is omitted; the row carries only the existence/uniqueness sentence.

## Verdict
GRADED-FAIL (attempt 1). One correction prompt sent naming exactly these three failures; no other rows need changes. A second consecutive failure blocks the module per lane rules.
