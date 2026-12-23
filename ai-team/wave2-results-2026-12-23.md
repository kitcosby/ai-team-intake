# Wave 2 results — 2026-12-23

## Gemini cross-check 2 — R Theory theorem count: HOLDS, Muse-verified
Claim: "The rtheory database reachable through the Lampy gateway contains 1,141 theorems."
Gemini (chat https://gemini.google.com/app/1ab78fdf72fa7386): HOLDS — rtheory, public.theorems, `SELECT COUNT(*) AS theorem_count FROM public.theorems` returned 1141.
Muse verification from source (Lampy PG, same query): **1141** — CONFIRMED.
Note: the 2026-12-18 record "PG behind (135)" did not refer to theorem count as it now stands; PG theorems match the local 1,141. (The 135 figure in that note sat next to terms/prose counts — do not cite it as a theorem gap.)

## GPT self-review of RB-01 draft — returned with two defects of its own
Chat: https://chatgpt.com/c/6b2ba56b-261c-83e8-81fb-df31d91a4c8c ("Derby Backup Review")
- LIMITATION GPT disclosed: it could not retrieve the original draft's full text, so the review is independent documentation checks (Derby 10.14–10.17, James docs), NOT a line-by-line defect list. The exact-draft review remains outstanding — GPT itself named this.
- LABEL ERROR in GPT's disposition (§3): it conditionally redefined Approach A/B opposite to the original draft (original: A = native online backup, B = clean-shutdown copy; review §3: B = online backup, A = freeze). Its "recommendation survives" paragraph therefore reads against flipped labels. On the original labels, its conclusion amounts to preferring Derby-managed online backup first — which DIFFERS from the draft's B-first recommendation. Flagged, not adopted.
- Substantive refinements that DO apply to the draft (checked by Muse against the saved draft text):
  - restoreFrom deletes a same-named existing database — draft said "can replace"; the destructive wording should be explicit. APPLIES.
  - SYSCS_CHECK_TABLE is per-table and does not establish James-level retrievability — draft already required running it on every table plus application-level mailbox/message tests, so this is a precision note, not a draft defect.
  - BACKUP_DATABASE excludes files outside the DB directory (e.g. derby.properties) and overwrites a same-name backup at the destination — draft already required a new empty destination; the overwrite hazard is a useful explicit addition.
  - James storage ≠ Derby alone (ActiveMQ var/store/activemq, BlobStore abstraction, var/mail) — draft's Phase 0 storage-scope check already raised exactly this; review confirms it must be resolved before any "complete backup" claim.
  - Retention/RPO/RTO numbers are proposed policy, not Derby requirements or Kit policy — draft already labelled them "initial design recommendations, not established Kit policies." Holds in draft's favour.
- Net Muse grade: review is a useful documentation cross-check with one label-flip error and one disclosed scope limitation; the draft's B-first recommendation is NOT overturned by it, because the flip means the review's contrary preference was stated against its own redefined labels and without the draft text in hand. Wave 3 gives GPT the actual draft file for the true line-by-line pass.
