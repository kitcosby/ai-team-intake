# GPT — Bible PG sync-and-retire plan (summary of record) — 2026-12-23

Source: ChatGPT design assignment, team-lead lane.
Chat: https://chatgpt.com/c/6b2c1840-4684-83e8-a77a-0964e90ac685
Full transcript: chat-transcript.pdf in this directory.
Status: DESIGN ONLY — nothing executed; dispositions are for Kit's ruling.

## Dispositions
- bible — SYNC FIRST, by building a verified replacement and cutting the
  gateway over; never mutate the live copy in place; old copy kept as
  rollback until the cutover is observed stable.
- bible_search_prod — SYNC SECOND, subject to consumer confirmation
  (UNVERIFIED: whether it is the active production search backend).
- bible_search_stage — SYNC conditionally: if it is the active staging
  environment, it is the rehearsal for the prod sync; if unused, hold for
  the retirement review instead.
- HOLD / PRESERVE (no sync, no retire): bible_dump_audit_20261112,
  bible_reconcile_20261111, bible_restore_verify_20261106,
  bible_greek_bridge_test_20261106, bible_hebrew_variant_shadow_20261107 —
  each may be evidence of the work its name records; syncing would destroy
  the state it exists to record. Retirement only after the named evidence
  (audit/reconciliation/verification record, test definition, variant
  definition + owner decision) is produced.
- LEAVE AS IS: bible_app, bible_app_debug, bible_app_pwa_stage_20261109
  (application state, not corpus copies), gwen_lab_bible (deliberately
  scoped training corpus; syncing would change the training set).

## Sequencing
0. Freeze the target: rule the authoritative verse total first; snapshot
   the current bible DB. 1. Rehearse on search_stage if active.
2. Build + verify the replacement for bible. 3. Gateway cutover in a
planned window with a named rollback decision-maker and written trigger.
4. Sync search_prod the same way, indexes rebuilt. 5. Retirement review
last; drop order test/shadow -> verify/reconcile -> audit last; final
backup before any drop.

## Verification standard (RB-01 sense, target-side only)
Exactly 89 books, no id reuse; verse total equals the ruled authoritative
total with per-book counts matching; zero NEW kjv_words.strongs FK
violations over 176,042 (total stated); zero orphaned gloss/alignment
rows or a written exception each; schema completeness against a recorded
diff; spot-checks incl. one verse from each of the 23 added books;
gateway read test; search test for search_prod. Any failure: the database
stays "not current" and the old copy is retained.

## Headline open question (Kit / Bible lane)
42,086 (production ship 2026-12-23) vs 41,368 (working SQLite corpus
2026-12-22) — a 718-verse difference at the same 89 books. The plan
refuses to declare any database current until the authoritative total is
ruled and the difference explained. Ten further questions (search
consumers, held-DB owners, lab spec, rollback authority, retention of the
old bible copy) are listed in the full plan.
