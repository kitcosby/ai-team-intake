# 05_RUNBOOK.md — TCP scram migration execution runbook (amended design v2)

**Nothing in this package self-executes.** Execution begins only on Kit's word, stage by stage. Socket directory is /tmp. PostgreSQL is never restarted for this migration — reload only (`SELECT pg_reload_conf();`, performed/confirmed through the config gate path for file changes). Package staged on the host at /root/tcp-scram-package/ before Stage B (the battery's PKG_DIR default).

Authorship: Grok draft, corrected by Muse (single-run SQL invocation; hba/ident changes routed through config_gate.py per house rule; battery stage names aligned to the finished battery).

## Stage A — Baseline (no approval needed; read-only)
- Run `04_verify_battery.sh stageA_baseline` on the host as root; file the output as stage evidence.
- Rollback: none. Gate: none.

## Stage B — Roles + ident map (Kit approval)
- Apply `01_roles_and_grants.sql` ONCE: `psql -h /tmp -d postgres -f 01_roles_and_grants.sql` (the file's \c sections cover all four databases; it is idempotent).
- Append `02_pg_ident_additions.txt`'s four lines to pg_ident.conf via config_gate.py; reload; confirm the mappings in pg_ident_file_mappings and zero errors in pg_hba_file_rules.
- Battery: `stageB_roles`.
- Rollback: revert the four ident lines + reload; DROP the four roles (only if no consumer has started using them).

## Stage C — HBA intermediate (Kit approval)
- Replace pg_hba.conf with `03a_hba_stageC.conf` via config_gate.py; reload; pg_hba_file_rules must show zero errors and the eight explicit scram lines above the trust fallback.
- Battery: `stageA_baseline` (parse + peer sanity) — Stage E does the per-role validation.
- Rollback: restore the previous pg_hba.conf via the gate + reload.

## Stage D — Consumer switches (Kit approval)
- Per `02b_consumer_changes.md`, one consumer at a time, in this order: pgai rtheory → pgai bible → pgai artifact_ledger → Gwen runner → ledger backup → one-off shadow script.
- pgai workers: edit the supervisor stanza, `supervisorctl -c /etc/supervisor/conf.d/lampy.conf update` + restart that program only; then confirm from pg_stat_activity that the worker's session is the dedicated role over the socket, and that its vectorizers process (watch ai.vectorizer_status / a queue drain).
- Gwen runner: apply the DSN line, restart gwen-pipeline, confirm a job cycle completes.
- Ledger backup: replace the cron-invoked backup-ledger.sh with `backup-ledger-socket.sh` (VM-side source file the weekly job pipes in); the battery's T15 step exercises it end-to-end.
- One-off: apply the --host=/tmp edit in place on the host.
- Battery: `stageD_consumers` after each consumer (or once after all five, with per-consumer pg_stat_activity evidence recorded between restarts).
- Rollback per consumer: restore its previous connection string/config and restart it; the trust fallback is still live until Stage F.

## Stage E — TCP scram validation (Kit sign-off)
- Battery: `stageE_tcp_scram` prints the eight manual checks. For each password-bearing role, exercise the consumer's own path (gateway read + write calls, a forum page load, staging/prod API requests, variant search) and record that the sessions authenticate — since Stage C, those roles match their explicit scram lines, so a working consumer IS the scram proof; also confirm no new auth failures in the PG log.
- Gate: Kit signs off that all eight passed before Stage F is scheduled.

## Stage F — Final cutover (Kit's SEPARATE cutover approval)
- Preconditions (all must hold): Stages B–E evidence complete; T15 passed on the socket build; the one-off migrated or formally retired; no pg_stat_activity session still arriving as postgres over TCP.
- Replace pg_hba.conf with `03b_hba_final.conf` via config_gate.py; reload; pg_hba_file_rules zero errors; general host lines scram, replication host lines reject.
- Battery: `stageF_cutover` (negative tests + peer sanity), then a full consumer smoke pass.
- Rollback: restore `03a_hba_stageC.conf` via the gate + reload. Deliberate, never automatic.

## Gates summary
| Stage | Kit approval |
|---|---|
| A | No (read-only) |
| B | Yes |
| C | Yes |
| D | Yes |
| E | Sign-off |
| F | Separate cutover approval |
