# Module 6 grading — GRADED-PASS 2026-11-27

Chat: https://chat.deepseek.com/a/chat/s/b24f0c4e-d37b-4139-9fa7-62ffd0745252
Manifest: deliverables/module6/manifest.jsonl (33 rows, m6-r1–m6-r33)
Reality listing: ~/workspace/deepseek/module6_reality_listing.txt (prepared by the loop: 33 entries — 15 LOCAL, 18 URL)

## Mechanical grading (per QUEUE.md spec: fully mechanical filesystem re-check of every row)
- Rows: 33/33, ids sequential m6-r1..m6-r33, schema exact.
- Tally: ALIGNED 15 / UNVERIFIABLE-FROM-EXCERPTS 18 / MISSING 0 / MOVED 0 / DESCRIPTION-MISMATCH 0.
- evidence_counterpart: 33/33 exact substrings of module6_reality_listing.txt.
- evidence_source: 33/33 exact substrings of DOCUMENTATION.md.
- Status consistency: every LOCAL exists=yes row is ALIGNED; every URL row is UNVERIFIABLE-FROM-EXCERPTS (listing marked them URL-only; the loop did not fetch URLs).
- Filesystem re-check (independent of the listing): all 15 local files exist, sizes match the listing exactly, first headings match the listing exactly. DOCUMENTATION.md's "verified present on disk at save time" still holds for every local entry.
- Item fields: verbatim for URL/bundled rows; for 9 local rows (r9–r12, r16–r19, r31) the item strips the source's backticks and, for the bundled bible-project line, expands the shared folder prefix per file — the same normalization accepted in Modules 4/5 grading. No invented identifiers, paths, sizes, or headings anywhere.

## Sync outcome
No MISSING / MOVED / DESCRIPTION-MISMATCH rows — no document edits arise and no bugs are filed. URL entries (18) remain UNVERIFIABLE from this module's excerpts by design; verifying them would require fetching the GitHub/live URLs, which was out of this module's prepared scope.
