# RB-01 — first restorable James backup: EXECUTED AND VERIFIED (2026-12-23)

Authorization: Kit, 2026-12-23 ~09:27 PT — "It would be acceptable to interrupt our scheduled
program we have no big events on live. Please proceed."
Approach: B (clean shutdown + full directory copy) per GPT's design draft and both reviews.
Scope: established by Grok Build's Phase 0 inventory the same morning (see
REVIEW-AND-PHASE0-FINDINGS-2026-12-23.md).

## Execution
- 09:27 PT: supervisorctl stop james — STOPPED, no JVM process. (db.lck file remained on disk
  after process exit; shutdown cleanliness was proven by the restore test below, not assumed.)
- Copy (cp -a, source quiesced) to /var/backups/james/rb01-20261223T092744/ on the Lampy distro:
  derby/ (133 files), activemq/ (4 files), conf/ (33 files) — 37,953,711 bytes total.
  SHA-256 manifests computed on source and copy while down: IDENTICAL for all three trees.
  Manifests stored inside the backup dir as MANIFEST-{derby,activemq,conf}.sha256.
- James restarted: RUNNING (pid 264457), IMAP 1143 + IMAPS 1993 listening.
  Live check: IMAP login as Muse@ OK, 7 mailboxes, INBOX 19 messages. Downtime ≈ 2 minutes.

## Isolated restore test (GPT's VERIFIED standard)
- Backup Derby copied to /tmp (isolated), booted standalone with James's own
  derby-10.14.2.0.jar, Java 17 single-file launcher (first attempt failed on my own bug —
  SYSCS_CHECK_TABLE is a function, not a procedure; fixed and re-run).
- SYSCS_UTIL.SYSCS_CHECK_TABLE: 21/21 tables pass, 0 failures.
- Data readback from the restored copy: APP.JAMES_USER 7 (all seven accounts),
  JAMES_MAILBOX 19, JAMES_MAIL 120, JAMES_DOMAIN 2, JAMES_SUBSCRIPTION 16.
- Test copy shut down cleanly (XJ015) and the test dir was removed.

## Status
RB-01 first backup: VERIFIED on-machine.

## Retention policy (Kit, 2026-12-23)
"Currently my scale is monthly and a quarter ago three months it would be easier to
redo than recapture." Recorded as: monthly backup cadence; retain one quarter
(newest 3 monthly backups); older backups are pruned — past a quarter, redoing is
easier than recapturing, so older copies carry no value.
Implemented the same day: /usr/local/bin/james-rb01-backup.sh on the distro
(sha256 1e10dd10…; exact copy of the verified manual procedure + restore test +
prune-to-3) and cron `rb01-monthly-james-backup` (monthly on the 1st, morning,
America/Los_Angeles; first run 2027-01-01). Silent on success; escalates on failure.

Off-machine copy: CLOSED by Kit's decision 2026-12-23 — "I'm willing to accept
the risk of a total loss of our emails." No off-machine copy will be built; the
on-machine monthly backups (one quarter retained) are the whole strategy, and
total loss on disk/machine failure is accepted. RB-01 is fully closed.
