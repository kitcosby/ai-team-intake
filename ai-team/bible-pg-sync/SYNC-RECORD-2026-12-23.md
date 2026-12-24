# Bible PG sync — execution record — 2026-12-23

Authorized: Kit, main chat 2026-12-23 12:23 PT ("Proceed with sync"),
relayed to the team-lead side chat. Plan: GPT's Bible PG sync-and-retire
plan (design of record: ../gpt-bible-pg-sync/PLAN-SUMMARY-2026-12-23.md).
Settled target: 89 books / 42,086 verses from bible_v2.db (transferred
copy md5-verified fa00f1eea2f294615e39b7a113679497 both sides).
Tools: sync_loader.py + verify_battery.py in this directory.

## Step 0 — snapshot
pg_dump (custom format) of the live bible DB before any load:
lampy:/var/backups/pg-bible/bible-pre-sync-20261223.dump
(4,265,421,964 bytes).

## Step 1 — rehearsal
bible_search_stage_20261109 judged NOT active (its only access path is
the gateway read allowlist; no service or code consumer found), so per
plan the rehearsal ran on a temp clone (bible_rehearsal_20261223,
TEMPLATE bible) and search_stage was left untouched. Two loader defects
found and fixed during rehearsal: (1) PG enforces FKs the SQLite source
does not — combined TRUNCATE of the refresh set + multi-pass FK-ordered
loading; (2) a NOT IN anti-join in the first battery draft was replaced
with LEFT JOIN anti-joins (same result, minutes faster). Rehearsal
battery: all checks pass after one battery correction (see source
properties). Rehearsal DB dropped at cleanup.

## Step 2 — bible replacement + verification (target-side)
Built bible_next_20261223 as a TEMPLATE clone of bible (PG-native
tables — embedding stores, geez/greek/hebrew verse tables, *_bak_* —
carried over untouched), refreshed all 53 shared corpus tables from
SQLite, created the 3 corpus tables PG lacked (lxx_alignment 54,826;
meqabyan_gloss 13,233; meqabyan_words 62,560; mcp_ro SELECT granted).
Battery on the replacement — ALL PASS:
- per-table counts: 56/56 tables equal to source
- books 89; verses 42,086, ids contiguous 1..42,086
- per-book verse counts: equal to source for all 89 books
- kjv_words.strongs violations: target 176,042 = source 176,042 = gate
  (zero new)
- orphans (word_alignment.verse_id / .kjv_word_id, kjv_words.verse_id,
  glosses.strongs): 0 target, 0 source
- spot-checks: KJV word sequences identical for Gen 1:1, Tobit 1:1,
  4 Ezra 1:1 + 7:1, Enoch 1:1, Ascension of Isaiah 1:1
- schema diff vs old bible: +3 tables named above, zero column diffs on
  shared tables, identical view sets

## Step 3 — cutover
Rename swap (gateway pg_connect is per-call, so no restart/config
change): bible -> bible_gen66_20261223 (rollback target, intact);
bible_next_20261223 -> bible. Post-cutover gateway-path read test as
mcp_ro (the gateway's own route): 89 books, 42,086 verses, 4 Ezra 947
verses, meqabyan_words readable. PASS.

## Step 4 — bible_search_prod_20261111
Consumers identified: gateway read-only pg_query allowlist only
(gateway.py PG_DATABASES); no live service depends on its contents.
Replacement built by TEMPLATE clone; refreshed books/verses/words only.
word_variants needed no refresh: content hash (sha256 over ordered
rows) identical between old PG copy and current source — so the
528,565 word_variant_embeddings keyed to it remain valid; embeddings,
embedding_meta (14) and words_merge_rollback_20261112 (264,217)
verified count-identical in the replacement. Per-book verse counts
match source (89 books). Rename swap: old preserved as
bible_search_prod_gen66_20261223; replacement took the allowlisted
name. mcp_ro read test: 89 / 42,086 / embeddings 528,565. PASS.

## Source properties found (faithfully reproduced, NOT sync defects)
- Books 93 (Meqabyan I) and 101 (4 Baruch) have zero kjv_words in the
  source — no word-level KJV layer exists for them yet.
- word_variants cover books 1–66 only (all 542,553 rows); none for
  books 67+ in the source.
- PG-native embedding stores in bible still cover the pre-expansion
  corpus: the new books have no PG embeddings yet (embedding pipeline
  work, outside this sync's scope).

## Untouched, per authorization
bible_dump_audit_20261112, bible_reconcile_20261111,
bible_restore_verify_20261106, bible_greek_bridge_test_20261106,
bible_hebrew_variant_shadow_20261107 (HOLD/PRESERVE — retirement is a
separate Kit ruling); bible_app, bible_app_debug,
bible_app_pwa_stage_20261109, gwen_lab_bible, bible_search_stage_20261109.

## Notes
- bible_gen66_20261223 and bible_search_prod_gen66_20261223 are not in
  the gateway allowlist (by design — they are rollback targets, not
  reading copies). Rollback = rename back; no data was dropped.
- Scratch (transferred SQLite copy, loader, logs) removed from Lampy
  /tmp at cleanup. Loader + battery retained in this directory.
