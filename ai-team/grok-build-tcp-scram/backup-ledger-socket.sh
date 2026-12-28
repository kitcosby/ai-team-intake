#!/bin/bash
# Backup artifact_ledger: dump on host, verify by isolated restore, report hashes.
set -e
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
DIR=/var/backups/artifact-ledger
mkdir -p "$DIR"
OUT="$DIR/artifact_ledger-$STAMP.sql.gz"
pg_dump -h /tmp -U postgres artifact_ledger | gzip -9 > "$OUT"
echo "DUMP_FILE $OUT"
echo "DUMP_SHA256 $(sha256sum "$OUT" | cut -d' ' -f1)"
echo "DUMP_BYTES $(stat -c %s "$OUT")"

# Isolated restore test
TESTDB="artifact_ledger_restore_test"
psql -h /tmp -U postgres -c "DROP DATABASE IF EXISTS $TESTDB" >/dev/null
psql -h /tmp -U postgres -c "CREATE DATABASE $TESTDB" >/dev/null
gunzip -c "$OUT" | psql -h /tmp -U postgres -d "$TESTDB" -v ON_ERROR_STOP=1 -q >/dev/null
echo "RESTORE_COUNTS $(psql -h /tmp -U postgres -d "$TESTDB" -At -c "SELECT (SELECT count(*) FROM artifacts) || '/' || (SELECT count(*) FROM artifact_events) || '/' || (SELECT count(*) FROM work_memories) || '/' || (SELECT count(*) FROM personal_memories)")"
echo "LIVE_COUNTS $(psql -h /tmp -U postgres -d artifact_ledger -At -c "SELECT (SELECT count(*) FROM artifacts) || '/' || (SELECT count(*) FROM artifact_events) || '/' || (SELECT count(*) FROM work_memories) || '/' || (SELECT count(*) FROM personal_memories)")"
psql -h /tmp -U postgres -c "DROP DATABASE $TESTDB" >/dev/null
echo "RESTORE_TEST_DROPPED yes"
