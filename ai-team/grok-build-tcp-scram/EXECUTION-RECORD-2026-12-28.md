# Execution record — TCP scram migration, stages A–F (2026-12-28, Muse)

Authorized by Kit in one typed approval covering the whole sequence ("Yes let's run A through F", 2026-12-28 03:21 PT, team-lead chat). All stages executed and verified the same morning. Work memories 473 (start) → closing entry.

## Stage A — Baseline PASS
Battery stageA: pg_hba_file_rules zero parse errors; peer path sane. Baseline rule set captured (17 rules, matching the design's inventory exactly). Package staged at /root/tcp-scram-package/ on the host, MD5-verified against the VM copies.

## Stage B — Roles + ident PASS (battery 7/7)
01_roles_and_grants.sql applied once via the socket (run as root→postgres through the peer map after a first attempt as the postgres OS user hit file permissions on /root — noted, no effect). pg_ident.conf: dated backup (pg_ident.conf.bak-pre-scramB-20261228), four lampy_local lines appended, reload; pg_ident_file_mappings shows all 6 mappings, no errors. Battery: all four roles log in over the socket as themselves, rolsuper=false; vectorizer counts 3/4/2 as expected.

## Stage C — HBA intermediate PASS
pg_hba.conf backed up (pg_hba.conf.bak-pre-scramC-20261228), 03a installed, reload: 25 rules, 0 errors, scram 10, trust 4 (the designed fallback + replication, pending F).

## Stage D — Consumers PASS (battery stageD fails=0)
- pgai workers (supervisor conf backed up, lampy.conf.bak-pre-scramD-20261228): command lines switched to socket + dedicated roles, --poll-interval preserved (Grok's draft had dropped it; caught in finish). First rtheory cycle surfaced the design's flagged INCOMPLETE: the worker logged "pgai is not installed in the database" on a startup probe — resolved by widening the pgai roles to SELECT on all ai-schema tables + sequence usage (catalog reads; DML stays scoped). After that: rtheory worker processed vectorizers 2 and 3 cleanly; bible worker vectorizer 6; **ledger worker processed vectorizer 1 with items=1** (a real embedding written as pgai_artifact_worker).
- Gwen runner (runner.py backed up): DSN switched; live pg_stat_activity session gwen_training_runner over the socket; battery queue test (FOR UPDATE SKIP LOCKED in a rolled-back transaction) PASS.
- Ledger backup: VM-side cron source replaced with backup-ledger-socket.sh (original kept as .bak-pre-scramD-20261228). Battery T15 full run over the socket: dump 2,077,375 bytes, restore counts 496/612/442/27 == live counts, scratch DB dropped.
- One-off shadow backup: --host=/tmp applied (backup kept); verified zero 127.0.0.1 references remain. Its dump is custom-format --no-owner --no-acl, dump-only — socket-as-postgres preserves it exactly.

## Stage E — TCP scram validation PASS (8/8)
Stronger than the runbook's manual design: each role's REAL credential (from its own consumer config source, handled in-process on the host, never printed) was exercised over TCP against its Stage C scram line: mcp_ro, mcp_rw, forum, bible_stage_ro, bible_app_stage_flask, bible_app_stage_api, bible_app_api, bible_search_stage_ro — all PASS with current_user correct.

## Stage F — Cutover PASS (battery 4/4)
Precondition check: the only live client sessions in the cluster were the four new roles + postgres, all over the socket; zero TCP sessions existed. pg_hba.conf backed up (pg_hba.conf.bak-pre-scramF-20261228), 03b installed, reload. Final rule census: **peer 2, scram-sha-256 12, reject 11, trust 0** (25 rules, 0 parse errors). Negative tests: passwordless TCP as postgres FAILS; wrong-password TCP as mcp_ro FAILS; peer admin path intact. Post-cutover Stage E re-run: 8/8 still PASS. Supervisor sweep: every program in its pre-migration state (the only non-RUNNING entries are the three known pre-existing ones: cloudflared retired, embed-word-variants-recovery exited one-shot, ollama-pull never started).

## Deviations and notes
- The design/runbook named config_gate.py for hba/ident changes; no such tool exists for PostgreSQL config on this host (checked). Changes were made with the equivalent discipline the peer-auth execution used: dated on-host backups before every file change, parse verification after every reload, immediate rollback path (restore backup + reload) at each stage. No rollback was needed at any stage.
- The battery shipped to the host is the finished version (two cosmetic SQL fixes to its baseline dump line were made during Stage A; its PASS/FAIL checks were unaffected).
- Rollback artifacts retained on host: pg_hba.conf.bak-pre-scramC-20261228, pg_hba.conf.bak-pre-scramF-20261228, pg_ident.conf.bak-pre-scramB-20261228, lampy.conf.bak-pre-scramD-20261228, runner.py.bak-pre-scramD-20261228, backup_built_hebrew_shadow.sh.bak-pre-scramD-20261228; VM-side: backup-ledger.sh.bak-pre-scramD-20261228.
