#!/bin/bash
# 04_verify_battery.sh — verification battery for the TCP scram migration
# (GPT design as amended v2; package assembled by Grok, finished by Muse).
#
# Run ON THE HOST as root. Each stage is separately runnable:
#   ./04_verify_battery.sh stageA_baseline|stageB_roles|stageD_consumers|stageE_tcp_scram|stageF_cutover
# Prints PASS/FAIL/NOT RUN per check; a stage exits non-zero if any check
# FAILs. Never prints a credential.
#
# Corrections to Grok's draft (Muse): (1) no set -e — a battery must report
# every check, not abort on the first failure; (2) administrative queries go
# through `su postgres -c psql -h /tmp` (the stack's proven operator path) —
# the draft's bare `psql -h /tmp` as root defaults to a nonexistent "root"
# role; (3) role assertions pass -U <role> explicitly so the peer map is what
# is actually tested; (4) the Gwen queue test connects AS gwen_training_runner;
# (5) negative tests use -w + PGCONNECT_TIMEOUT so they can never hang on a
# prompt.

PKG_DIR="${PKG_DIR:-/root/tcp-scram-package}"
FAILS=0
PASS() { echo "PASS: $*"; }
FAIL() { echo "FAIL: $*"; FAILS=$((FAILS+1)); }
NOT_RUN() { echo "NOT RUN: $*"; }

admin_q() { # admin_q <db> <sql> — query as postgres via su (operator path)
  su postgres -c "/usr/local/pgsql/bin/psql -h /tmp -d $1 -tAc \"$2\""
}

stageA_baseline() {
  echo "=== stageA_baseline ==="
  local err
  err=$(admin_q postgres "SELECT count(*) FROM pg_hba_file_rules WHERE error IS NOT NULL")
  [ "$err" = "0" ] && PASS "pg_hba_file_rules: zero parse errors" || FAIL "pg_hba_file_rules: $err rule(s) with error set"
  if su postgres -c "/usr/local/pgsql/bin/psql -h /tmp -d postgres -tAc 'SELECT 1'" | grep -q 1; then
    PASS "peer-path sanity: su postgres psql over socket succeeds"
  else
    FAIL "peer-path sanity: su postgres psql over socket failed"
  fi
  admin_q postgres "SELECT line_number || '|' || type || '|' || COALESCE(array_to_string(database,','),'') || '|' || COALESCE(array_to_string(user_name,','),'') || '|' || COALESCE(address,'') || '|' || auth_method FROM pg_hba_file_rules ORDER BY line_number" \
    | sed 's/^/BASELINE-HBA /'
  echo "=== stageA_baseline done (fails=$FAILS) ==="; [ "$FAILS" -eq 0 ]
}

stageB_roles() {
  echo "=== stageB_roles ==="
  local role db result cur sup
  for pair in "pgai_rtheory_worker rtheory" "pgai_bible_worker bible" "pgai_artifact_worker artifact_ledger" "gwen_training_runner gwen_training"; do
    role="${pair%% *}"; db="${pair##* }"
    result=$(/usr/local/pgsql/bin/psql -h /tmp -U "$role" -d "$db" -v ON_ERROR_STOP=1 -tAc \
      "SELECT current_user || '|' || rolsuper FROM pg_roles WHERE rolname = current_user" 2>/dev/null)
    cur="${result%%|*}"; sup="${result##*|}"
    if [ "$cur" = "$role" ] && [ "$sup" = "false" ]; then
      PASS "socket login as $role on $db (current_user=$role, rolsuper=false)"
    else
      FAIL "socket login as $role on $db (got '${result:-<no connection>}')"
    fi
  done
  local c
  c=$(admin_q rtheory "SELECT count(*) FROM ai.vectorizer");        [ "$c" = "3" ] && PASS "rtheory ai.vectorizer count = 3"       || FAIL "rtheory ai.vectorizer count = $c (expected 3)"
  c=$(admin_q bible "SELECT count(*) FROM ai.vectorizer");          [ "$c" = "4" ] && PASS "bible ai.vectorizer count = 4"         || FAIL "bible ai.vectorizer count = $c (expected 4)"
  c=$(admin_q artifact_ledger "SELECT count(*) FROM ai.vectorizer"); [ "$c" = "2" ] && PASS "artifact_ledger ai.vectorizer count = 2" || FAIL "artifact_ledger ai.vectorizer count = $c (expected 2)"
  echo "=== stageB_roles done (fails=$FAILS) ==="; [ "$FAILS" -eq 0 ]
}

stageD_consumers() {
  echo "=== stageD_consumers ==="
  # Gwen queue test AS the runner role, in a rolled-back transaction.
  if /usr/local/pgsql/bin/psql -h /tmp -U gwen_training_runner -d gwen_training -v ON_ERROR_STOP=1 -q <<'EOSQL'
BEGIN;
SELECT id FROM calc_jobs FOR UPDATE SKIP LOCKED LIMIT 1;
ROLLBACK;
EOSQL
  then
    PASS "Gwen queue test: SELECT ... FOR UPDATE SKIP LOCKED as gwen_training_runner (rolled back)"
  else
    FAIL "Gwen queue test as gwen_training_runner failed"
  fi
  # T15 — the real backup, socket-patched build (side effects: writes a dump
  # under /var/backups/artifact-ledger and creates+drops the scratch DB only).
  echo "T15: running $PKG_DIR/backup-ledger-socket.sh (the one step with side effects)"
  if [ -f "$PKG_DIR/backup-ledger-socket.sh" ]; then
    if bash "$PKG_DIR/backup-ledger-socket.sh"; then
      PASS "T15: socket backup + full-fidelity restore test completed"
    else
      FAIL "T15: backup-ledger-socket.sh exited non-zero"
    fi
  else
    NOT_RUN "T15: $PKG_DIR/backup-ledger-socket.sh not staged on host — set PKG_DIR or stage the package"
  fi
  # Identity re-check after consumer config changes (same assertions as B).
  stageB_roles_identity_only() { :; }
  local role db result
  for pair in "pgai_rtheory_worker rtheory" "pgai_bible_worker bible" "pgai_artifact_worker artifact_ledger" "gwen_training_runner gwen_training"; do
    role="${pair%% *}"; db="${pair##* }"
    result=$(/usr/local/pgsql/bin/psql -h /tmp -U "$role" -d "$db" -tAc "SELECT current_user" 2>/dev/null)
    [ "$result" = "$role" ] && PASS "post-change identity: $role on $db" || FAIL "post-change identity: $role on $db (got '${result:-<none>}')"
  done
  echo "=== stageD_consumers done (fails=$FAILS) ==="; [ "$FAILS" -eq 0 ]
}

stageE_tcp_scram() {
  echo "=== stageE_tcp_scram ==="
  # The eight password-bearing roles keep credentials in their own consumers'
  # config sources (gateway.py's password files, forum-secrets.env, the bible
  # env files). This stage does not scrape secrets. For each role it emits the
  # exact manual check; a role is PASS only when the operator records a real
  # scram login (e.g. via the consumer's own smoke test in the runbook).
  local role
  for role in mcp_ro mcp_rw forum bible_stage_ro bible_app_stage_flask bible_app_stage_api bible_app_api bible_search_stage_ro; do
    NOT_RUN "TCP scram for $role: manual check — connect as the consumer does (its own config source) to host=127.0.0.1 and confirm the session authenticates (post-Stage-C the explicit scram line governs this role); record the result in the stage evidence"
  done
  echo "=== stageE_tcp_scram done (manual checks outstanding by design) ==="; [ "$FAILS" -eq 0 ]
}

stageF_cutover() {
  echo "=== stageF_cutover ==="
  if PGCONNECT_TIMEOUT=5 PGPASSWORD="" /usr/local/pgsql/bin/psql -w "host=127.0.0.1 dbname=postgres user=postgres" -tAc "SELECT 1" >/dev/null 2>&1; then
    FAIL "negative: passwordless TCP as postgres unexpectedly succeeded"
  else
    PASS "negative: passwordless TCP as postgres correctly failed"
  fi
  if PGCONNECT_TIMEOUT=5 PGPASSWORD="definitely-not-the-real-password" /usr/local/pgsql/bin/psql -w "host=127.0.0.1 dbname=postgres user=mcp_ro" -tAc "SELECT 1" >/dev/null 2>&1; then
    FAIL "negative: wrong-password TCP as mcp_ro unexpectedly succeeded"
  else
    PASS "negative: wrong-password TCP as mcp_ro correctly failed"
  fi
  local err
  err=$(admin_q postgres "SELECT count(*) FROM pg_hba_file_rules WHERE error IS NOT NULL")
  [ "$err" = "0" ] && PASS "final pg_hba_file_rules: zero parse errors" || FAIL "final pg_hba_file_rules: $err rule(s) with error set"
  if su postgres -c "/usr/local/pgsql/bin/psql -h /tmp -d postgres -tAc 'SELECT 1'" | grep -q 1; then
    PASS "peer-path sanity after cutover: socket admin path intact"
  else
    FAIL "peer-path sanity after cutover: socket admin path BROKEN"
  fi
  echo "=== stageF_cutover done (fails=$FAILS) ==="; [ "$FAILS" -eq 0 ]
}

case "${1:-}" in
  stageA_baseline)  stageA_baseline ;;
  stageB_roles)     stageB_roles ;;
  stageD_consumers) stageD_consumers ;;
  stageE_tcp_scram) stageE_tcp_scram ;;
  stageF_cutover)   stageF_cutover ;;
  *) echo "Usage: $0 <stageA_baseline|stageB_roles|stageD_consumers|stageE_tcp_scram|stageF_cutover>"; exit 1 ;;
esac
