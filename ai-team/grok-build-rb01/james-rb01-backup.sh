#!/bin/bash
# james-rb01-backup.sh — RB-01 monthly backup of the Lampy Apache James store.
# Policy (Kit, 2026-12-23): monthly cadence; retain one quarter (3 backups);
# anything older is easier to redo than recapture, so it is pruned.
# Approach B: clean shutdown + full directory copy (Derby + ActiveMQ + conf),
# SHA-256 manifest match against the quiesced source, restart, then an
# isolated restore test of the Derby copy (boot + SYSCS_CHECK_TABLE all tables).
# Exits nonzero on any failed step. Prints a short summary on stdout.
set -euo pipefail

SUP="supervisorctl -c /etc/supervisor/conf.d/lampy.conf"
APP=/opt/james/james-server-jpa-guice
DERBY_SRC=/opt/james/var/store/derby
AMQ_SRC=$APP/var/store/activemq
CONF_SRC=$APP/conf
ROOT=/var/backups/james
TS=$(date +%Y%m%dT%H%M%S)
DEST=$ROOT/rb01-$TS
DERBY_JAR=$APP/james-server-jpa-app.lib/derby-10.14.2.0.jar

fail() { echo "RB01 BACKUP FAILED: $1" >&2; exit 1; }

mkdir -p "$DEST/derby" "$DEST/activemq" "$DEST/conf"

# 1. Clean shutdown, verified by process exit (not by lock files).
$SUP stop james || fail "supervisorctl stop"
for i in $(seq 1 40); do pgrep -f james-server-jpa-app.jar >/dev/null || break; sleep 3; done
pgrep -f james-server-jpa-app.jar >/dev/null && fail "james process still alive after stop"

# 2. Copy while quiesced; manifests must match exactly.
cp -a "$DERBY_SRC/." "$DEST/derby/"
cp -a "$AMQ_SRC/." "$DEST/activemq/"
cp -a "$CONF_SRC/." "$DEST/conf/"
for pair in "derby:$DERBY_SRC" "activemq:$AMQ_SRC" "conf:$CONF_SRC"; do
  name=${pair%%:*}; src=${pair#*:}
  (cd "$src" && find . -type f | sort | xargs sha256sum) > "$DEST/MANIFEST-$name.sha256"
  (cd "$DEST/$name" && find . -type f | sort | xargs sha256sum) > "/tmp/rb01-$name.dst.sha"
  diff -q "$DEST/MANIFEST-$name.sha256" "/tmp/rb01-$name.dst.sha" >/dev/null || fail "manifest mismatch: $name"
done

# 3. Restart and confirm the mail ports answer.
$SUP start james || fail "supervisorctl start"
up=0
for i in $(seq 1 30); do sleep 3; if (echo > /dev/tcp/127.0.0.1/1143) 2>/dev/null; then up=1; break; fi; done
[ "$up" = 1 ] || fail "IMAP port 1143 not answering after restart"

# 4. Isolated restore test of the Derby copy (James stays up).
RT=/tmp/rb01-restore-test
rm -rf "$RT"; mkdir -p "$RT"
cp -a "$DEST/derby" "$RT/derby"
cat > "$RT/Check.java" <<'JAVA'
import java.sql.*;
import java.util.*;
public class Check {
  public static void main(String[] a) throws Exception {
    Connection c = DriverManager.getConnection("jdbc:derby:" + a[0]);
    Statement s = c.createStatement();
    List<String[]> tables = new ArrayList<>();
    ResultSet r = s.executeQuery("SELECT s.SCHEMANAME, t.TABLENAME FROM SYS.SYSTABLES t JOIN SYS.SYSSCHEMAS s ON t.SCHEMAID=s.SCHEMAID WHERE t.TABLETYPE='T'");
    while (r.next()) tables.add(new String[]{r.getString(1), r.getString(2)});
    int bad = 0;
    PreparedStatement p = c.prepareStatement("VALUES SYSCS_UTIL.SYSCS_CHECK_TABLE(?, ?)");
    for (String[] t : tables) {
      p.setString(1, t[0]); p.setString(2, t[1]);
      try { p.executeQuery(); } catch (SQLException e) { bad++; System.out.println("CHECK FAIL " + t[0] + "." + t[1]); }
    }
    System.out.println("TABLES " + tables.size() + " FAILURES " + bad);
    try { DriverManager.getConnection("jdbc:derby:;shutdown=true"); } catch (SQLException e) { if (!"XJ015".equals(e.getSQLState())) throw e; }
    if (bad > 0) System.exit(3);
  }
}
JAVA
java -cp "$DERBY_JAR" "$RT/Check.java" "$RT/derby" > "$DEST/restore-test.log" 2>&1 || { cp "$DEST/restore-test.log" /tmp/rb01-restore-fail.log; rm -rf "$RT"; fail "restore test failed (log kept in backup dir)"; }
rm -rf "$RT"

# 5. Prune to one quarter: keep the newest 3 rb01-* backups.
ls -d "$ROOT"/rb01-* 2>/dev/null | sort | head -n -3 | while read -r old; do
  [ "$old" != "$DEST" ] && rm -rf "$old" && echo "pruned $old"
done

echo "RB01 BACKUP OK $DEST ($(du -sb "$DEST" | cut -f1) bytes; restore test: $(grep TABLES "$DEST/restore-test.log"))"
