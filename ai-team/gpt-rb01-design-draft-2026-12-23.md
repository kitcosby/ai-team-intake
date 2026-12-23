# RB-01 — Lampy Mail Store Backup and Recovery Design
Source: ChatGPT (browser, Kit's Free plan), Wave 1 assignment from Muse team lead, 2026-12-23. Chat: https://chatgpt.com/c/6b2ba4b6-5440-83e8-9aba-308df8ed9c85 ("Derby Backup Design")
Status: DESIGN DRAFT — unverified by Muse against James/Derby docs at save time; no production changes made by GPT.

Status: Design draft for Muse review and Kit approval
Classification: Design only — no production changes, no live-system inspection, no commands executed.
Scope: Apache James mail store backed by a single-file Derby database containing the seven team mailboxes.

## 1. Executive recommendation

Adopt a scheduled, quiesced backup with an independent restore-verification procedure as the initial production backup strategy.

The proposed sequence is:

1. Schedule a short maintenance window.
2. Stop Apache James cleanly.
3. Confirm that James has terminated and Derby has released the database.
4. Copy the complete Derby database directory, including every required database file.
5. Preserve a separate copy of the backup off the Lampy WSL filesystem.
6. Start James again and verify mail service.
7. Restore the backup into an isolated Derby/James test environment.
8. Verify database integrity, mailbox accessibility, and representative message contents.
9. Record hashes, timestamps, backup identity, and verification results.

This approach deliberately trades a short, planned interruption for a much stronger consistency guarantee.

For a one-person operation, operational simplicity matters. An easily understood procedure that can be repeated and independently tested is preferable to an elaborate backup system whose consistency depends on poorly understood interactions between James, Derby, and the filesystem.

Important distinction: A backup is not proven usable merely because its files were copied successfully. The proof is a successful restore into an isolated environment followed by application-level verification.

## 2. Backup approaches evaluated

Approach A — Derby native online backup

Classification: Supported by Apache Derby; applicability to Lampy UNVERIFIED.

Derby provides a native online backup procedure:

SQL
CALL SYSCS_UTIL.SYSCS_BACKUP_DATABASE('/backup/path');

This is not a James-specific export facility. It is a Derby database operation.

Apache Derby documentation explicitly supports backing up a running database using this procedure. Derby coordinates the backup so that it can copy the database files, including data, transaction logs, and database JAR files, while allowing concurrent transactions in normal circumstances.

Operational requirements

- Establish the exact Derby version.
- Establish whether James exposes an accessible JDBC connection to the embedded database.
- Establish the actual database owner and permissions.
- Confirm that the procedure is supported by the deployed Derby version.
- Confirm the complete database location and any separately configured log location.
- Ensure that the backup destination is new and empty.

Disruption required: Normally none. This is specifically designed for online operation.

Restoration procedure:

- Preserve the original backup unchanged.
- Create an isolated Derby environment.
- Use Derby's restoreFrom=path connection attribute to restore the database.
- Open the restored database.
- Run database consistency checks.
- Test mailbox access through an appropriately configured isolated James instance.

Derby's documented restoration mechanism is:

Plain text
jdbc:derby:databaseName;restoreFrom=/backup/path

The restore operation can replace an existing database of the same name in the target Derby home. Therefore, restoration must use an isolated target, never the production database location.

Potential silent failures:

- The procedure is run against the wrong database.
- The backup succeeds but an external blob store or other mail-data dependency is omitted.
- The backup directory is reused incorrectly.
- The backup is copied but never tested with an actual restore.
- The database is restorable but the corresponding James configuration or credentials are unavailable.
- A non-default transaction-log location is overlooked.

Verification:

- Check every database table using Derby's SYSCS_UTIL.SYSCS_CHECK_TABLE.
- Confirm successful database startup.
- Verify the expected seven mailbox identities.
- Retrieve representative messages and verify their contents.
- Compare message counts or other available baseline statistics.

Derby itself recommends checking the consistency of a backup before discarding the previous backup.

Assessment: Potentially the best long-term solution because it avoids routine James downtime. However, we should not assume that the required JDBC access is available in Lampy's deployed James configuration.

Approach B — Scheduled quiesce, clean shutdown, and filesystem copy

Classification: Established Derby-supported offline backup method. Recommended initial implementation.

This is the most straightforward approach.

Derby's documentation explicitly requires the database to be shut down before copying its directory using ordinary filesystem operations.

Disruption required:

- Planned James shutdown.
- Database becomes unavailable during the copy.
- Planned James restart.
- Actual downtime depends on database size, storage speed, and startup time.

Backup procedure:

- Stop new mail submissions or otherwise establish the maintenance boundary.
- Stop James cleanly.
- Confirm that its process has exited.
- Confirm that Derby has shut down.
- Copy the entire database directory to a new backup destination.
- Preserve file permissions and timestamps where practical.
- Calculate SHA-256 hashes for the backup files.
- Copy the backup to an independent storage location.
- Restart James.
- Verify normal mail service.

The complete database directory must be copied, not selected individual files.

Restoration procedure:

- Stop James in the recovery environment.
- Preserve the damaged database separately.
- Copy the backup into the correct database location.
- Restore any separately stored database logs or dependencies if applicable.
- Confirm ownership and permissions.
- Start Derby and James.
- Run database consistency checks.
- Test all seven mailboxes.

Potential silent failures:

- James has not actually terminated when the copy begins.
- A background Java process still holds the database open.
- Only part of the database directory is copied.
- A separate log directory is omitted.
- The copy silently encounters permission errors.
- The backup destination is on the same physical storage as the original and is lost with it.
- The backup is internally consistent but lacks other required application data.

Verification:

A separate restore test is mandatory.

The backup should be restored into a separate test environment, with the following checks:

- Derby starts — Pass
- Database consistency checks — Pass
- Seven mailbox identities — All present
- Mailbox access — All accessible
- Representative message retrieval — Successful
- Message content — Matches expected originals
- Attachment retrieval, if applicable — Successful
- Original backup remains unchanged — Pass

Assessment: Strongest initial option for a one-person operator. The procedure is understandable, auditable, and does not depend on uncertain live-backup integration.

Approach C — Filesystem snapshot of the database or WSL disk image

Classification: Conditionally safe; snapshot implementation must be established.

There are two materially different scenarios.

C1. Snapshot while Derby is running

A normal filesystem or virtual-disk snapshot taken while Derby is writing is not automatically a valid Derby backup.

A snapshot may capture data files and transaction logs at different stages of an update. A crash-consistent snapshot might be recoverable, but that does not establish that it will be recoverable in every circumstance.

A filesystem snapshot must not be treated as an application-consistent backup without a documented consistency mechanism.

C2. Snapshot after clean shutdown

A snapshot of the WSL virtual disk after James and Derby have stopped is a much stronger option.

It can capture the entire environment, including:

- Derby database files.
- Associated database logs.
- James configuration.
- Other application storage.
- Potentially other data needed to reconstruct the mail service.

Disruption required:

- Live snapshots: potentially none, but consistency is not guaranteed.
- Offline snapshots: shutdown of James and potentially WSL, depending on the snapshot mechanism.

Restoration procedure:

- Preserve the original virtual disk image.
- Create a separate recovery instance or cloned WSL environment.
- Restore the snapshot into that instance.
- Confirm filesystem integrity.
- Start the restored James environment.
- Verify Derby and mailbox access.
- Test message retrieval and attachments.

Potential silent failures:

- The snapshot is crash-consistent but not application-consistent.
- The snapshot captures the wrong virtual disk.
- A snapshot is mistaken for an independent backup even though it resides on the same physical device.
- The image is incomplete or corrupted.
- Recovery depends on machine-specific configuration or secrets that were not included.
- A snapshot restores successfully but contains an inconsistent application state.

Verification:

A full clone must boot independently, start James, and pass the mailbox and message-retrieval tests.

A successful snapshot operation or successful virtual-disk mount is insufficient evidence.

Assessment: Useful as an additional disaster-recovery layer. It is not my recommended first backup because it adds WSL-specific recovery complexity and potentially captures much more than is necessary.

Approach D — Ordinary live filesystem copy with Derby running

Classification: UNSAFE as a standalone backup method.

This means copying the database directory with ordinary commands while Derby remains operational, without invoking Derby's backup or freeze procedures.

Disruption required: None.

Restoration procedure: Copy the files back and attempt to start Derby.

Why this is unsafe:

Derby writes database pages and transaction logs as part of its normal operation. An ordinary filesystem copy does not coordinate with those writes.

The resulting files may represent different moments in the database's update cycle.

Potential consequences include:

- Inconsistent data and transaction logs.
- Failed database startup.
- Recovery failure.
- Missing or incomplete committed transactions.
- A backup that appears complete by file count and size but cannot be restored.

Apache Derby explicitly warns against ordinary filesystem backup while the database is active unless the database has been frozen using its supported mechanism.

Verification: Attempting to start the copied database is useful, but does not turn an unsafe backup method into a sound one. A successful start still requires integrity and application-level checks.

Assessment: Reject this method.

Approach E — Derby freeze/copy/unfreeze

Classification: Supported Derby online backup technique; Lampy applicability UNVERIFIED.

This is an important alternative to the ordinary live copy.

Derby provides:

SQL
CALL SYSCS_UTIL.SYSCS_FREEZE_DATABASE();

After freezing, the operator copies the database directory using filesystem tools.

The database is then unfrozen:

SQL
CALL SYSCS_UTIL.SYSCS_UNFREEZE_DATABASE();

Derby's documentation describes this as a supported method of online backup. The freeze operation places the database in a state where it can safely be copied.

Disruption required:

- No full James shutdown is inherently required.
- Database writes are held during the freeze/copy interval.
- The actual effect on James mail-processing operations must be tested.

Restoration procedure:

Use the copied database as an offline backup and restore it into an isolated Derby environment.

Potential silent failures:

- The freeze operation fails or is applied to the wrong database.
- The copy does not complete.
- The database remains frozen because unfreeze is not executed.
- A separate database or log directory is omitted.
- James operations time out or accumulate while writes are frozen.

Verification:

Same database and application-level restore tests as Approach A and B.

Assessment: Technically attractive, but introduces more operational hazards than the native online backup procedure. It should not be introduced without testing the exact Derby/JDBC setup and ensuring that unfreeze is guaranteed even after a copy failure.

## 3. Comparison and recommendation

- A. Native Derby online backup — James downtime: None normally; Derby consistency: Supported; Operational complexity: Medium
- B. Clean shutdown and copy — James downtime: Short planned outage; Derby consistency: Strong; Operational complexity: Low
- C. WSL disk snapshot — James downtime: Depends on method; Derby consistency: Conditional; Operational complexity: High
- D. Ordinary live copy — James downtime: None; Derby consistency: Unsafe; Operational complexity: Low, but unacceptable risk
- E. Freeze/copy/unfreeze — James downtime: Normally none; Derby consistency: Supported when correctly executed; Operational complexity: High

Recommended strategy: two-stage adoption

Stage 1 — Establish the first verified backup using Approach B.

The first backup should use the already-understood maintenance-window process. This avoids making the team's first recovery artifact dependent on an untested online-backup integration.

Stage 2 — Evaluate Approach A for routine backups.

Once the first backup and restoration procedure are proven, investigate Derby's native online backup capability.

If it works reliably with the deployed James version, it offers an attractive way to reduce routine mail-service interruptions.

The maintenance-window backup remains the fallback and periodic independent recovery test.

Suggested retention policy

For a one-person operation, I recommend starting with:

- Three most recent daily backups.
- Four weekly backups.
- Three monthly backups.
- One additional backup before any major James, Derby, or storage migration.

These are initial design recommendations, not established Kit policies.

Every backup should have:

- Unique timestamped directory.
- Backup method and software versions.
- Database identity and source location.
- Completion timestamp.
- SHA-256 manifest.
- Off-machine copy status.
- Restore-verification status.
- Recovery notes.

Storage independence is essential. A backup on the same WSL virtual disk is not adequate protection against loss of that disk.

At least one verified copy must exist outside the Lampy host's primary storage failure domain.

## 4. First-backup runbook

Runbook RB-01-01: Initial verified Apache James/Derby backup

Status: Proposed — requires Kit authorization.

Phase 0 — Preparation

No production changes during preparation.

1. Identify the deployed Apache James version.
2. Identify the Derby version.
3. Establish the actual database directory.
4. Establish whether the database uses a separate transaction-log location.
5. Establish the James service name and its supported clean shutdown procedure.
6. Establish the backup destination.
7. Establish the independent off-machine destination.
8. Confirm sufficient free storage at both destinations.
9. Record the expected seven mailbox identities: kit, muse, gpt, gwen, gemini, grok, claude
10. Establish baseline mailbox counts and select representative messages for later comparison.

Important storage-scope check

Do not assume the Derby directory necessarily represents every piece of mail-related data.

Apache James documentation describes separate storage components under its var directory, including Derby, ActiveMQ, and other storage components. Its documentation also identifies the Derby store as the default location for mailbox data in the relevant configuration.

Before approving the backup, determine whether Lampy's deployment uses:

- Derby for mailbox metadata and message content.
- An external blob store for message bodies or attachments.
- Separate queue or spool storage.
- External configuration, credentials, or encryption material needed for recovery.

If any component is required to retrieve messages, it must be included in the recovery design.

Phase 1 — Establish the maintenance window

- Kit approves a specific restart window.
- Notify the team that mail service will temporarily be unavailable.
- Check whether any unusually long-running mail-processing or storage operation is underway.
- Establish the start time.
- Confirm that the independent backup destination is accessible.
- Record the pre-backup operational state.

Abort conditions:

- Backup destination unavailable.
- Insufficient storage.
- Uncertainty about database location.
- Unexpected James process or database activity.
- Uncertainty about which files are required for a complete recovery.

Do not improvise a live filesystem copy if the shutdown procedure fails.

Phase 2 — Clean shutdown and backup

- Stop James using its established service-management mechanism.
- Wait for the process to terminate.
- Verify that no James JVM remains active.
- Verify that Derby has shut down cleanly.
- Record the shutdown completion time.
- Copy the complete Derby database directory to a newly created, timestamped backup directory.
- Include any separately located database logs and other required database files.
- Record the copy exit status.
- Check that the source and destination file inventories agree.
- Generate SHA-256 hashes for the backup files.
- Generate a manifest containing filenames, sizes, and hashes.
- Do not overwrite a previous backup.

Phase 3 — Independent backup storage

- Copy the completed backup to storage outside Lampy's primary WSL disk.
- Recalculate the SHA-256 hashes at the destination.
- Compare the destination hashes with the original backup manifest.
- Record the off-machine copy as successful only if the hashes agree.

A successful local copy is not a successful disaster-recovery backup until an independent copy exists.

Phase 4 — Restore production service

- Restart James using the established service-management mechanism.
- Confirm that James starts successfully.
- Verify that Derby opens normally.
- Verify SMTP, IMAP, and other relevant mail interfaces.
- Verify access to all seven mailboxes.
- Confirm that new messages can be received and retrieved.
- Record the restart completion time.

The backup procedure should not be considered operationally complete until normal mail service has been restored.

Phase 5 — Prove the backup is restorable

This is the most important phase.

A separate test environment must be used. Never perform the test restore over the production database.

5.1 Prepare the recovery environment

- Create an isolated James/Derby environment.
- Use the compatible Java and Derby versions.
- Reproduce the relevant database configuration.
- Ensure the recovery environment cannot send or receive production mail.
- Ensure it cannot accidentally connect to production queues or external storage.

5.2 Restore the backup

- Use Derby's supported offline restore or restoreFrom mechanism, as appropriate for the database layout.
- The restore target must be separate from production.

Record:

- Backup identifier.
- Restore start and completion times.
- Derby version.
- Restore errors or warnings.
- Resulting database location.

5.3 Run database integrity checks

Run Derby's SYSCS_UTIL.SYSCS_CHECK_TABLE consistency function against every applicable table.

The exact SQL and enumeration procedure must be confirmed against the installed Derby version.

A successful database boot alone is not sufficient.

5.4 Run application-level tests

- Derby database opens — No startup errors
- Database integrity — All applicable checks pass
- kit mailbox — Accessible
- muse mailbox — Accessible
- gpt mailbox — Accessible
- gwen mailbox — Accessible
- gemini mailbox — Accessible
- grok mailbox — Accessible
- claude mailbox — Accessible
- Message retrieval — Representative messages retrieved
- Message content — Matches source baseline
- Attachments — Successfully retrieved where applicable
- Message counts — Match the recorded baseline, accounting for backup timing

The baseline must represent the exact backup point. Messages received after shutdown or after the baseline was recorded must not be incorrectly treated as missing from the backup.

5.5 Record the verification result

The restore test should produce a durable report containing:

- Backup ID.
- Backup timestamp.
- Original source.
- Independent destination.
- SHA-256 manifest.
- Derby startup result.
- Table-integrity results.
- Seven-mailbox test results.
- Representative message identifiers.
- Attachment test results.
- Any discrepancies.
- Final PASS/FAIL determination.

Acceptance criterion:

The initial backup is declared VERIFIED only when:

- The backup exists independently of the production storage.
- Its hashes match the original backup manifest.
- Derby successfully restores it into an isolated environment.
- Database consistency checks pass.
- All seven mailboxes are accessible.
- Representative messages and required attachments can be retrieved and validated.

If any mandatory test fails, the backup is NOT VERIFIED.

Retain the previous recovery artifacts until the new backup has passed all checks.

## 5. Open questions requiring Kit's decision

These are policy and operational decisions, not matters to assume on Kit's behalf.

- First maintenance window — When may James be stopped for the initial backup?
- Independent destination — Where should the authoritative off-machine backup reside?
- Encryption — Must backup files be encrypted at rest, and who controls recovery keys?
- Retention — Approve the proposed 3 daily / 4 weekly / 3 monthly policy?
- Recovery objective — What is the acceptable maximum data loss (RPO)?
- Recovery time — What is the acceptable time to restore mail service (RTO)?
- Routine backup — Should Derby native online backup be investigated for regular operation?
- Full recovery scope — Should the backup cover only mail data, or the complete James environment, including queues and configuration?
- Restore testing — Approve periodic isolated restore tests, for example monthly?

Decisions I recommend Kit make first

There are three immediate decisions:

1. Authorize the initial restart window. This allows the first consistent backup to be established.
2. Designate independent backup storage. Without this, we have no meaningful protection against loss of Lampy's primary storage.
3. Approve the full recovery scope. Seven mailboxes must mean seven recoverable mailboxes with their messages and attachments, not merely seven database identities.

The remaining operational details can be established during implementation.

## 6. Technical uncertainties and evidence classification

I want to distinguish documented Derby capabilities from facts about Lampy's particular deployment.

- Derby supports offline database-directory backups — Documented
- Derby supports online backup using SYSCS_BACKUP_DATABASE — Documented
- Derby supports freeze/copy/unfreeze — Documented
- Derby supports restoration using restoreFrom — Documented
- Derby provides table-consistency checking — Documented
- Lampy's deployed James exposes the necessary JDBC connection — UNVERIFIED
- Lampy's Derby version supports the proposed procedure — UNVERIFIED
- The database uses the default James storage layout — UNVERIFIED
- All seven mailboxes and all message bodies are contained exclusively in Derby — UNVERIFIED
- The database has no separately located transaction logs — UNVERIFIED
- A WSL snapshot mechanism is available and application-consistent — UNVERIFIED

Primary technical references

These are the relevant Apache documentation sources for implementation review:

- Apache Derby — Backing up and restoring databases.
- Apache Derby — Online backup procedures.
- Apache Derby — Offline backups.
- Apache Derby — Restoring a database from a backup copy.
- Apache Derby — Maintaining database integrity.
- Apache James — Monitoring storage folders.

## 7. Final design position

My recommendation to Muse and Kit is:

Establish a clean-shutdown, independently stored, successfully restored backup before attempting to optimize backup availability.

Then investigate Derby's native online backup as the next improvement.

There is no reason to accept routine downtime indefinitely if Derby's own backup mechanism can safely eliminate it. Equally, there is no reason to make the team's first backup depend on an integration that has not yet been tested.

The most important principle for RB-01 is:

A backup is not a recovery capability until someone has demonstrated that it can restore the mail service and recover actual correspondence.

That is the standard I would use to close this issue.

Proposed disposition: DESIGN_COMPLETE — AWAITING KIT DECISIONS

No production changes have been made, no live systems have been accessed, and no backup has been claimed to exist.
