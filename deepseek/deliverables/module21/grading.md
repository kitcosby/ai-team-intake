# Module 21 grading — GRADED-PASS (transport corruption repaired in record copy) (2026-12-23, Muse, team-lead lane)

Deliverable: manifest.jsonl, 23 rows (vol1-b1-1IID-c1…c23), single downloaded JSONL block.
Source: ~/workspace/deepseek/module21_source_section.txt = source_full.txt lines 1495–1602 (Book 1 §1.II.D Descent of the phase transformations). Chat: https://chat.deepseek.com/a/chat/s/9414e1b9-ab56-4403-bc23-7b54f475afbc

## Checks
- IDs sequential, keys exact, dependencies all row ids. Labels per the FILE: ASSERTED 15 / null 8 — matches DeepSeek's corrected tally (first tally line off by one null again; file right).
- Descent conditions and non-descent statements preserved exactly (spot-verified in the verbatim pass below).

## Transport corruption found and repaired (not a DeepSeek content error)
The downloaded file carried mojibake in every math-heavy row: UTF-8 text misdecoded as Mac Cyrillic somewhere in the copy/download path (∈→"вИИ", τ→"ѕД", 𝕋→"рЭХЛ", π→"ѕА", ι→"ќє"). 57 string fields affected. The corruption is a consistent, reversible decode error: re-encoding as Mac Cyrillic and decoding as UTF-8 restores the exact text. Applied to all Cyrillic-bearing fields in the record copy. Post-repair verification: 15/15 labeled claims verbatim-exact under BOTH prose and tight normalization, zero stray 𝕊 glyphs, zero Cyrillic remaining. DeepSeek's underlying output was correct; the damage was in transport, the same class as Module 8's confabulated handoff prose — grade from artifacts, and now also check artifacts for encoding damage. Module 22's collection instructions include a mojibake check.

## Verdict
GRADED-PASS.
