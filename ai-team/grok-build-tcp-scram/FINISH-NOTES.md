# Finish notes — TCP scram migration package (Muse, team lead, 2026-12-28)

Pipeline per Kit's order: GPT designed → Grok coded → Muse finished (verified from source, corrected, packaged). NOTHING in this package has been executed against the live system. Execution is Kit's stage-by-stage decision per 05_RUNBOOK.md.

## Sources
- Design: ../gpt-design-tcp-scram-migration-2026-12-28.md + ../gpt-design-tcp-scram-migration-2026-12-28-amendment-v2.md (GPT, ChatGPT lane)
- Code draft: Grok, https://grok.com/c/91cd9a53-e281-4874-b022-4e89c7699137 (all three parts delivered, no limit hit)

## Verified from source by Muse
- Live pg_hba.conf (17 rules) and pg_ident.conf (2 mappings) — read on-host 2026-12-28; Grok's 03a/03b preserve them rule-for-rule.
- pg_authid password presence per role; password_encryption = scram-sha-256.
- ai.vectorizer REAL schema (pgai 0.12.1): id, name, source_schema, source_table, source_pk, trigger_name, queue_schema, queue_table, queue_failed_table, config, disabled. Destinations are <source>_embedding_store (table) + <source>_embedding (view) in the source schema — verified in rtheory's catalog (theorems/prose_chunks/terms pairs present); queue tables ai._vectorizer_q_N / _failed_N verified.
- gwen_training.calc_jobs is in schema public; the runner's own SQL is SELECT/UPDATE on calc_jobs (runner.py read).
- backup-ledger.sh read in full from the live VM-side source.

## Corrections Muse made to Grok's draft
1. 01_roles_and_grants.sql — Grok's pgai grant blocks read ai.vectorizer columns target_schema/target_table, which do not exist; the file would have failed on first run. Rewritten to the real columns (source/queue/failed + the _embedding_store/_embedding naming), driven by live rows. Gwen section kept (its public.calc_jobs assumption verified true).
2. backup-ledger.sh — Grok's "patched script" was a reconstruction: it invented --no-owner --no-acl (the amended design explicitly rejects changing the restore semantics), a wrong backup directory, a wrong filename scheme, and a count check against a non-existent table (artifact_ledger_work_memories). DISCARDED. Replaced by backup-ledger-socket.sh, produced mechanically from the real script (7 × -h 127.0.0.1 → -h /tmp); backup-ledger-socket.diff proves transport-only.
3. 04_verify_battery.sh — Grok's draft: (a) bare `psql -h /tmp` as root defaults to a nonexistent "root" role — every admin query would have failed; routed through su postgres. (b) Role assertions never passed -U, so the peer map was never actually exercised; fixed. (c) set -e aborted the battery at the first FAIL; replaced with a fail counter. (d) The Gwen test ran as the invoking user, not as gwen_training_runner; fixed. (e) Negative tests could hang on a prompt; -w + PGCONNECT_TIMEOUT added.
4. 05_RUNBOOK.md — Grok had the SQL run four times (once per DB) despite its \c sections; corrected to a single run. HBA/ident changes now explicitly routed through config_gate.py (house rule; Grok's draft showed raw reloads under a "config_gate" heading).

## Kept as Grok delivered (verified correct)
- 02_pg_ident_additions.txt (four lampy_local lines).
- 03a_hba_stageC.conf / 03b_hba_final.conf (rule-for-rule against the live file).
- Consumer changes for the pgai workers (psycopg socket URL form), the Gwen DSN line, and the one-off --host edit.

## Still INCOMPLETE (by design — resolved at execution, under trust fallback)
- Whether the pgai 0.12.1 worker needs any privilege beyond the grants in 01 (e.g. DDL on a missing store): Stage D's per-worker functional test is the check; a miss costs a grant amendment and a retry, not an outage.
- Stage E is manual by design: the eight password-bearing roles prove scram by their consumers working under the Stage C explicit lines; the battery prints the checks, the operator records results.
- The one-off shadow script's full semantics were not read (only its connection line, from the peer-auth verification); its Stage D step is transport-only, same treatment as T15.

## Package contents
01_roles_and_grants.sql · 02_pg_ident_additions.txt · 02b_consumer_changes.md · 03a_hba_stageC.conf · 03b_hba_final.conf · 04_verify_battery.sh · 05_RUNBOOK.md · backup-ledger-socket.sh · backup-ledger-socket.diff · FINISH-NOTES.md
