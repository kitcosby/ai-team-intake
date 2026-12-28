# Consumer configuration changes — Stage D (Grok Part 2, items 1/2/4 as delivered; item 3 superseded, see below)

## 1. pgai vectorizer workers (supervisord program command lines)

Current form: `pgai vectorizer worker -d postgresql://postgres@127.0.0.1:5432/<db>`

Replacements (psycopg URL form, socket + dedicated role):

- rtheory: `pgai vectorizer worker -d "postgresql://pgai_rtheory_worker@/rtheory?host=/tmp"`
- bible: `pgai vectorizer worker -d "postgresql://pgai_bible_worker@/bible?host=/tmp"`
- artifact_ledger: `pgai vectorizer worker -d "postgresql://pgai_artifact_worker@/artifact_ledger?host=/tmp"`

Supervisor action per program: edit the stanza in /etc/supervisor/conf.d/lampy.conf, then `supervisorctl -c /etc/supervisor/conf.d/lampy.conf update` and `restart <program>` — one program at a time, battery check between programs.

## 2. Gwen pipeline runner

Target: /usr/local/gwen-pipeline/runner.py, line 41.
Replacement: `DSN = "host=/tmp dbname=gwen_training user=gwen_training_runner"`
Then restart the gwen-pipeline supervisor program.

## 3. backup-ledger.sh — SUPERSEDED

Grok's Part 2 item 3 was a reconstruction, not a diff: it invented --no-owner --no-acl (which the amended design explicitly rejects), wrong paths and a non-existent table. DISCARDED. The real patch is `backup-ledger-socket.sh` in this package, produced by Muse mechanically from the live script (7 × `-h 127.0.0.1` → `-h /tmp`, nothing else); `backup-ledger-socket.diff` proves transport-only. The script's live path is the VM-side weekly cron invoking it over SSH as root; on the host it runs as root, so the socket peer map (root→postgres) authenticates it unchanged.

## 4. One-off shadow backup

Target: /root/bp-push/lexicon-validation/backup_built_hebrew_shadow.sh
Change: `runuser -u postgres -- pg_dump --host=127.0.0.1` → `--host=/tmp` (one occurrence). It already runs as the postgres OS user, so peer (postgres→postgres) authenticates it.
