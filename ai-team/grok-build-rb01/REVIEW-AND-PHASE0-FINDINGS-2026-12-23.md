# Grok Build #1 — james_phase0_inventory.py: Muse review + Lampy test run (2026-12-23)

Artifact: james_phase0_inventory.py (2,197 lines, stdlib only), built by Grok in Build Beta mode,
chat https://grok.com/c/fe4469dc-7fe3-48f0-8164-dfc2b91396f3. Saved from the page download; compiles clean.

## Code review (Muse)
- Read-only verified by inspection AND by scan: no open-for-write, no os.remove/unlink/rename/mkdir,
  no shutil, no subprocess, no socket/urllib/requests anywhere in the file. sys.dont_write_bytecode set.
- Secret hygiene: skips secret-like file names (jmxremote.password, keystore, jmxremote.access were
  skipped in the run) and redacts password-like keys in printed settings.
- Deviation from spec, disclosed by Grok itself: adds exit 2 (multiple candidate homes, none
  disambiguated) where the spec said nonzero only when no home can be determined. Accepted — it is
  documented in the header and is the conservative behavior.

## Test run on Lampy (2026-12-23, via lampy-ssh2.sh, python3 -B, exit 0) — full output: phase0_run1.txt
- James home: /opt/james/james-server-jpa-guice (found via the running JVM's -Dworking.directory)
- Derby database: /opt/james/var/store/derby — 3,951,260 bytes apparent, 133 files.
  URL jdbc:derby:../var/store/derby;create=true from conf/james-database.properties.
  derby.properties ABSENT (searched 5 locations). Log device: none configured — transaction log
  lives inside the database directory (INCLUDED_IN_DATABASE, not double-counted).
- ActiveMQ store: /opt/james/james-server-jpa-guice/var/store/activemq — 33,825,032 bytes, 4 files
  (KahaDB db-1.log is 32 MiB of it). NOTE: under the app dir's var/, NOT beside the Derby dir.
- BlobStore: NOT FOUND — no blob.properties, no var/blob. Script flags its own inference
  (bodies are BLOBs in Derby on this Spring JPA app) as inference, not a located path.
- conf/: /opt/james/james-server-jpa-guice/conf — 81,138 bytes, 33 files.
- var/mail: exists, empty. Filesystem: ~977 GB free on / — space is not a constraint.
- Independent spot-check (du/find on Lampy): file counts match exactly (Derby 133, conf 33);
  du byte totals run slightly higher than the script's apparent-size sums because du counts
  directory entries and the live KahaDB journal grows between reads. No discrepancy of substance.

## Phase 0 conclusion for RB-01
Backup scope on THIS install = Derby dir + ActiveMQ store + conf dir (~37.9 MB total).
No separate log device, no separate BlobStore. GPT's draft warning is confirmed live: a Derby-only
backup would silently miss the 32 MB ActiveMQ journal and all configuration.
