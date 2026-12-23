# RB-01 GPT review synthesis — 2026-12-23 (Muse, team-lead lane)

Draft under review: ~/workspace/ai-team/gpt-rb01-design-draft-2026-12-23.md (587 lines).
Two independent line-by-line GPT reviews landed:
- Review 1 (re-issued, new window): https://chatgpt.com/c/6b2bb833-eb54-83e8-9c35-68d408e387c8 — defects D1–D8.
- Review 2 (original Wave 3, delivered late from the old window): https://chatgpt.com/c/6b2bb843-7f28-83e8-8054-0f4a24bc7c21 — 3 substantive defects.
Both kept the draft's own A–E labels (A = online backup, B = clean shutdown + copy). The Wave 2 self-review's A/B label flip is NOT in either of these; disregard that paragraph.

## Muse verification against the draft text (2026-12-23)
- Draft line 71: "The restore operation can replace an existing database of the same name in the target Derby home. Therefore, restoration must use an isolated target, never the production database location." — quoted accurately by both reviews.
- Draft line 325: "These are initial design recommendations, not established Kit policies." — retention figures are proposals. Both reviews agree: no correction required.
- Draft lines 365–376: Phase 0 storage-scope check present verbatim ("Do not assume the Derby directory necessarily represents every piece of mail-related data", external blob store bullet, "If any component is required to retrieve messages, it must be included in the recovery design"). Both reviews agree: Phase 0 covers ActiveMQ/BlobStore at the requirement level; the actual Lampy inventory remains UNVERIFIED.

## Converged corrections (both reviews, Derby/James docs basis)
1. **restoreFrom is destructive**: Derby deletes the existing same-named database before restoring. Draft's "can replace" must be strengthened; restore only into an isolated target. (Review 2 adds: createFrom=path errors instead of deleting — a safer restore workflow option.)
2. **SYSCS_BACKUP_DATABASE qualifications**: can wait on / fail around unlogged operations (NOWAIT variant exists); copies only the database directory — files outside it (e.g. derby.properties) are excluded; a same-name backup at the destination is overwritten.
3. **Derby backup ≠ James recovery**: configuration, ActiveMQ queues, BlobStore contents are separate; Phase 0 should record each dependency's actual implementation, location, and recovery procedure (Review 1 D8), and must not assume the documented default var layout matches Lampy (Review 1 D7).
4. **Approach B restore detail**: with a non-default transaction-log location, the restored service.properties logDevice entry must point at the restored log directory; copying log files alone is insufficient (Review 1 D4). Derby shutdown must be verified independently of James process exit (Review 1 D5).
5. **Approach E freeze**: reads continue, writes block until unfreeze — "online" is not "non-disruptive" for James (Review 1 D6).

## Verdict (both reviews agree)
Design substantially sound; recommendation survives under the draft's labels: **B first (conditional on Phase 0 establishing full recovery scope), then evaluate A**. Targeted revision incorporating the corrections, not a rewrite. Lampy-specific facts remain UNVERIFIED — no host inspection was done by either review.

## Still Kit's decisions (unchanged, batched)
James restart window for the first backup; off-machine backup destination; recovery scope (mail data only vs complete James environment); retention/RPO/RTO/encryption policy.
