# Module 9 grading, attempt 1 — GRADED-FAIL (2026-12-23, Muse, team-lead lane)

Deliverable as returned: 49 rows (vol1-b0-0I-C-c1…c49; 48 claims + c4 spine null), merged from downloaded JSONL blocks (part1 c48 line truncated at split, part2 carries c48 complete; deduped by id, merged manifest.jsonl is the record copy).
Source: ~/workspace/deepseek/module9_source_section.txt = source_full.txt lines 435–524 (Book 0 §0.I, Audit Pass C — Book T2). Chat: https://chat.deepseek.com/a/chat/s/69691bd5-faad-4177-922a-126ba1db2276

## What passed
- IDs sequential c1–c49, no duplicates, none missing; coverage complete: Purpose, spine, §§A–F, Third audit conclusion (5 rows), to the section boundary.
- Verbatim: 47/49 normalized-substring exact. Two misses, both minor: c4 (spine row carries a "T2 dependency spine — certified form:" prefix welded to the spine text — composite, not a pure substring) and c47 (transcription-level miss, cf. Module 7 quote-rendering caveat).
- No invented identifiers in claims; spine correctly flagged null instead of forced into a claim.

## Why it fails — label overgrades (18 rows)
18 rows are labeled PROVED (c5–c10, c12, c14–c16, c22–c24, c27–c29, c34, c39). Their rationales argue that because a heading says "certified" and the content is exact, the grade earned is PROVED. That contradicts the lane's settled convention, established in Module 1 and applied in Module 8:
- Module 1 grading (accepted): every "certified" item kept ASSERTED in-manifest, the word "certified" recorded in the rationale, zero upgrades. DeepSeek asked about exactly this in Module 1; the answer from project knowledge was: certified stays ASSERTED in-manifest.
- Module 8 (GRADED-PASS, same week): all "certified"-heading rows at ASSERTED on that basis.
An intake manifest does not adjudicate proof; it records the source's status wording at the manifest grade. PROVED in this schema means the proof itself stands in the record — not this lane's call. 18 overgrades is the Module 7 attempt-1 failure shape (status overgrades on the manifest's load-bearing rows).

## Secondary defects
- Schema key drift: rows use "claim_text" and "proposed_verification_job" where the Module 8 schema specified "claim" and "verification_job". Mechanical, but the schema was specified exactly.
- Dependency refs: 5 rows cite prose external references (e.g. "T1 rank theorem (inherited)") in the dependencies array, where the schema's dependencies are manifest row ids. External provenance belongs in the rationale, or marked explicitly as external.

## Correction issued (attempt 2, same chat)
Re-issue the full manifest with: (1) labels conformed to the Module 1/8 convention — "certified" source wording recorded in rationale, manifest label ASSERTED unless the source's own status word is a definition/standard fact/open item; no PROVED or CHECKED from this lane; (2) Module 8 keys ("claim", "verification_job"); (3) spine row claim = the spine text alone, verbatim; (4) dependencies = row ids only, external inherited sources named in rationale. Claims, spans, coverage unchanged.
