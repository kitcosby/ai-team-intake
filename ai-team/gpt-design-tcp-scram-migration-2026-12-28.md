# GPT Design — PostgreSQL TCP Authentication Migration (trust → scram-sha-256)

- Designer: GPT (ChatGPT lane), briefed by Muse (team lead) 2026-12-28, chat https://chatgpt.com/c/6b32422d-15d0-83e8-95ef-d902180229dc
- Filed verbatim by Muse; filing header only — the design below is GPT's, unedited
- Status: DESIGN ONLY — not authorized for execution; execution is a separate Kit approval

---

Lampy PostgreSQL TCP Authentication Migration

Design specification — trust → scram-sha-256

Prepared for: Claude, team lead; Kit Cosby, system owner
Target: PostgreSQL 16.10 on Lampy
Design date: 2026-12-28
Status: DESIGN ONLY — NOT AUTHORIZED FOR EXECUTION

Overall recommendation: Replace loopback TCP trust authentication with SCRAM authentication, using dedicated least-privilege roles for the currently passwordless consumers. Do not set a password on the PostgreSQL postgres superuser merely to accommodate legacy application connections.

The successful socket peer-auth migration of 2026-12-27 remains untouched.

1. Design objectives and governing principles

The migration should achieve the following:

No ordinary application or background worker receives passwordless TCP access as PostgreSQL superuser.

Every legitimate TCP consumer authenticates using SCRAM-SHA-256.

Each consumer receives only the database privileges its workflow requires.

PostgreSQL socket peer authentication remains operational.

The existing password-bearing consumers continue working without unnecessary credential rotation.

Every transition is independently testable and reversible.

No passwords appear in chat, documentation, command lines, repository files, or unrestricted process environments.

The migration does not require a PostgreSQL restart.

CHECKED: PostgreSQL 16.10 supports the proposed SCRAM authentication method.

CHECKED: The socket configuration already uses peer authentication and is independent of the proposed TCP authentication changes.

PROVED (from supplied verified state): The two general loopback TCP trust entries are the authentication paths that currently permit the passwordless consumers to connect.

DESIGN RULE: No production configuration, role, password, application, or supervisor modification is authorized by this document.

2. Passwordless consumers: architectural alternatives

The important distinction is between eliminating the authentication weakness and eliminating unnecessary superuser privileges.

Changing the password on postgres would address the first problem but not the second.

2.1 Option A — Password on the postgres role

Set a SCRAM password on the existing postgres superuser and distribute it to T6–T9, T15, and the one-off tooling script.

Advantages:

Smallest immediate application change.

Existing database ownership and permissions remain intact.

No complicated privilege migration.

A single credential can accommodate all existing consumers.

Disadvantages:

Every consumer receives superuser authentication.

Compromise of any worker potentially compromises every database.

A training pipeline, backup script, or vectorizer receives powers unrelated to its purpose.

Credential rotation becomes a coordinated operation across unrelated systems.

The backup process and background workers retain unnecessarily broad authority.

Verdict: REJECT.

This is technically feasible but architecturally wrong. It replaces passwordless superuser access with password-protected superuser access.

That is an improvement in authentication, not in authorization.

2.2 Option B — Dedicated least-privilege roles

This is the recommended approach.

Create separate login roles for the following consumer classes.

Consumer / Proposed role / Database

T6 — rtheory pgai worker / pgai_rtheory_worker / rtheory
T7 — Bible pgai worker / pgai_bible_worker / Bible worker's actual database
T8 — artifact-ledger pgai worker / pgai_artifact_worker / Actual ledger/hive database
T9 — Gwen training runner / gwen_training_runner / gwen_training
T15 — weekly backup/restore verification / artifact_ledger_backup / artifact_ledger
One-off shadow backup / shadow_backup / Actual shadow database

These names are proposed, not verified existing role names.

Each role receives its own independently generated password.

2.2.1 pgai vectorizer workers

T6, T7, and T8 should have separate identities.

For each worker:

CONNECT on its designated database.

USAGE on the required schemas.

SELECT on source tables that the vectorizer reads.

SELECT, INSERT, UPDATE, and DELETE on the embedding tables it maintains, as actually required by the worker.

Appropriate sequence privileges where sequences are used.

EXECUTE on the necessary functions.

Any specifically required privileges on pgai-managed objects.

The workers should not receive:

Superuser.

CREATEDB.

CREATEROLE.

Broad access to unrelated databases.

Ownership of unrelated schemas or tables.

An important implementation detail: pgai workers may need to interact with extension-owned functions and objects. The precise grants must be determined from the actual deployed pgai version, vectorizer configuration, and worker SQL.

INCOMPLETE: The exact database/schema/table privilege inventory has not been supplied. It must be inspected before creating these roles.

Do not assume that granting access to the embedding table alone is sufficient.

2.2.2 Gwen training pipeline

Proposed role: gwen_training_runner.

Database: gwen_training.

This role should receive the privileges necessary to execute its training workflow.

Depending on the actual workflow, that may include:

CONNECT.

Schema USAGE.

SELECT, INSERT, UPDATE, and DELETE on workflow tables.

Sequence privileges.

Required function execution.

Object creation or modification within a dedicated training schema, if the runner genuinely performs DDL.

Prefer a dedicated schema owned by gwen_training_runner, where practical.

This would permit the runner to manage its own training objects without becoming a database-wide superuser.

If the existing workflow requires database-wide DDL, extensions, or ownership changes, those requirements must be documented individually.

INCOMPLETE: The actual Gwen pipeline's SQL and object-creation requirements need on-host verification.

2.2.3 Artifact-ledger backup and restore verification

Proposed role: artifact_ledger_backup.

This is the most interesting privilege-design case because it performs two different operations:

Dump the production artifact ledger.

Restore the dump into a scratch database and verify it.

The production read requirement can potentially be satisfied with PostgreSQL's predefined role:

pg_read_all_data

This provides broad read access to tables, views, and sequences, subject to relevant security semantics such as row-level security.

Additional schema access and dump-specific requirements must be checked.

The backup role should have:

CONNECT to artifact_ledger.

Read access to all required ledger objects.

The ability to create its scratch database.

Ownership of its scratch database so it can subsequently drop it.

Necessary privileges to restore the dump into that scratch database.

A useful design is:

Grant CREATEDB to artifact_ledger_backup.

Have it create a uniquely named scratch database owned by itself.

Restore using --no-owner --no-acl if compatible with the verification objective.

Drop the scratch database after successful verification.

This avoids requiring the backup role to impersonate the original production object owners.

However, there is an important qualification.

A restore using --no-owner --no-acl does not verify restoration of original ownership and permission metadata in the same way as a full privileged restore.

If the existing verification script specifically tests ownership and ACL restoration, the proposed restricted restore procedure may not be equivalent.

INCOMPLETE: The actual T15 pg_dump, pg_restore, and psql arguments must be inspected before finalizing this privilege model.

Do not automatically grant pg_write_all_data or superuser privileges to solve restore problems.

If extensions, database-level objects, or privileged restoration operations are required, identify the specific requirements and design a separate restricted verification mechanism.

2.2.4 One-off shadow backup

Proposed role: shadow_backup.

It should have access only to the shadow database and only the read privileges required for dumping it.

It should not share the production artifact-ledger backup password.

Its infrequent execution makes it especially important not to overlook during the migration.

Recommendation: Create it as a separate identity, even if the script is expected to run only once.

Alternatively, retire the script explicitly if it is obsolete. Do not leave it silently dependent on the old trust rule.

2.3 Option C — Narrower HBA carve-out

A possible proposal is to retain trust authentication for selected connections from 127.0.0.1.

For example, trust could be restricted to particular database and role combinations.

However, PostgreSQL HBA cannot distinguish which operating-system process or Unix user initiated a TCP connection.

An entry such as:

host rtheory postgres 127.0.0.1/32 trust

still permits any local process capable of connecting to that TCP endpoint to authenticate as postgres to rtheory.

Restricting the database and role narrows the exposure but does not establish process identity.

An IP-plus-role trust exception is therefore not a defensible replacement for SCRAM.

Verdict: REJECT.

The socket peer mechanism already provides the appropriate operating-system identity boundary.

TCP should use password authentication.

2.4 Overall decision

Approach / Authentication improvement / Least privilege / Recommendation

Password on postgres / Yes / No / Reject
Dedicated roles / Yes / No reliable process isolation / Reject
Dedicated roles / Yes / Yes / Adopt
Restricted trust exceptions / Partial / No reliable process isolation / Reject

PROPOSED DECISION: Dedicated roles, individual credentials, and SCRAM for all loopback TCP connections.

3. Credential delivery and storage

Credential handling is part of the security design, not an implementation detail to postpone.

3.1 Storage

All credentials must reside in locked in-distro files.

Required permissions:

0600

Files must be owned by the operating-system account that needs to read them.

No passwords in:

Supervisor command lines.

Process arguments.

Git repositories.

Application source files.

Configuration committed to Git.

Chat messages.

Design documents.

Shell command history.

Unrestricted environment files.

3.2 Recommended PostgreSQL passfile

Use PostgreSQL's standard password-file mechanism.

For example, an application-specific passfile can contain an entry of the form:

127.0.0.1:5432:rtheory:pgai_rtheory_worker:<SECRET>

The actual password must never be placed in the example or documentation.

Permissions: 0600

The consumer receives the location through: PGPASSFILE

This exposes a file path, not the password.

Separate passfiles are preferable for unrelated consumer classes, particularly where their operating-system accounts differ.

3.3 Supervisor delivery

The current pgai worker connection strings contain:

postgresql://postgres@127.0.0.1:5432/...

The proposed replacement must not become:

postgresql://role:password@127.0.0.1:5432/...

That would put credentials into supervisor command lines and potentially /proc process listings.

Instead:

Remove the passwordless superuser identity from the connection configuration.

Set the appropriate database username.

Deliver PGPASSFILE through the consumer's restricted environment.

Ensure the passfile is readable by the actual worker process.

Verify the effective environment and connection behavior without printing secrets.

Supervisor does not automatically provide a universal env_file facility equivalent to every other service manager.

The exact delivery mechanism must therefore be designed against Lampy's existing supervisor configuration.

A wrapper that reads a protected file is one possibility, but it must not put the password into the wrapper's command line or expose it through diagnostic output.

CHECKED: A PostgreSQL passfile is a supported alternative to embedding passwords in connection strings.

INCOMPLETE: The exact supervisor environment-delivery mechanism and ownership arrangement have not yet been verified.

3.4 Password creation

Set role passwords through an authenticated administrative PostgreSQL session.

The preferred operator interaction is an interactive password-setting mechanism, rather than embedding a password in SQL submitted through a shell command.

The password must be stored using SCRAM-SHA-256 verifiers.

Before setting any passwords, verify the effective PostgreSQL password-encryption setting.

Do not assume the setting is already correct merely because SCRAM authentication is supported.

4. The postgres superuser password

Recommendation: Do not set one as part of this migration.

There is no demonstrated requirement for a PostgreSQL superuser password after the passwordless TCP consumers are migrated.

The operator's existing administrative path is:

su postgres
psql

The socket HBA rule remains:

local all all peer map=lampy_local

The identity mapping remains:

root     → postgres
postgres → postgres

The proposed TCP migration does not alter either of these.

Therefore:

The postgres operating-system account continues authenticating through peer.

Root continues authenticating through the configured peer mapping.

Administrative socket access continues without a database password.

No restart is needed to preserve this behavior.

The final TCP SCRAM rule will not grant passwordless access to postgres, because that role has no password.

A TCP connection as postgres will consequently fail authentication.

This is intentional.

PROVED from the supplied configuration: Socket peer authentication and TCP host authentication use different HBA record types.

DESIGN DECISION: Preserve the current passwordless postgres role and make its normal administrative path socket-only.

If a future requirement genuinely needs remote or TCP superuser access, that should be a separate security decision.

5. HBA migration mechanics

This is the central operational design.

PostgreSQL HBA processing is first-match.

The proposed migration uses that property to introduce SCRAM access incrementally without immediately removing the existing trust fallback.

5.1 Existing ordering

The supplied 17 active entries establish this structure:

Lines / Existing purpose / Treatment

1–4 / bible_search_prod_ro rejection / Preserve
5–11 / Variant API restrictions and exceptions / Preserve
12 / Local peer authentication / Preserve
13–14 / General loopback TCP trust / Migration target
15 / Local replication peer / Preserve
16–17 / Loopback TCP replication trust / Decide separately

The first 11 entries must remain unchanged.

The socket peer entries must also remain unchanged.

5.2 Stage A — Baseline evidence

Before making any changes:

Capture the current effective HBA rules.

Capture the existing role and password-presence inventory.

Record current database connectivity for each consumer.

Run the actual consumer-class tests described in Part 7.

Record the existing worker processes and their status.

Record the current configuration hash and relevant configuration-gate audit evidence.

Verify:

SELECT * FROM pg_hba_file_rules;

Check for parsing errors.

Record the baseline result, including the actual trust entries.

No authentication behavior should change during this stage.

Rollback: None required. This is read-only.

5.3 Stage B — Create dedicated roles and establish privileges

Create the five proposed consumer identities, plus the separate shadow-backup identity.

Set their passwords.

Grant the required privileges only after the actual database objects and workflows have been inspected.

Do not modify the HBA file yet.

Do not change existing consumers yet.

Verification:

Each new role exists.

Each role has LOGIN.

Each role has a SCRAM verifier.

Each role has the correct database permissions.

Each role lacks superuser.

Each role lacks unnecessary role-management and database-creation permissions, except the explicitly justified backup CREATEDB.

Existing postgres role remains unchanged.

Test the new identities over the socket as an administrator where appropriate to verify their privileges independently of TCP authentication.

This stage establishes identities and authorization without changing the old connections.

Rollback: Remove the newly created roles and their associated grants, after confirming that no consumer has begun using them.

Do not drop a role that has acquired owned production objects without separately resolving ownership.

5.4 Stage C — Insert explicit SCRAM entries above trust

Use config_gate.py for every HBA modification.

The existing trust entries must remain temporarily.

The new entries should be inserted after line 12 and before the general trust rules.

The precise entries depend on the actual database and role names.

The conceptual arrangement is:

# Existing special rules — unchanged

local all all peer map=lampy_local

# Temporary migration-specific SCRAM entries
host rtheory pgai_rtheory_worker 127.0.0.1/32 scram-sha-256
host <bible-db> pgai_bible_worker 127.0.0.1/32 scram-sha-256
host <ledger-db> pgai_artifact_worker 127.0.0.1/32 scram-sha-256
host gwen_training gwen_training_runner 127.0.0.1/32 scram-sha-256
host artifact_ledger artifact_ledger_backup 127.0.0.1/32 scram-sha-256
host <shadow-db> shadow_backup 127.0.0.1/32 scram-sha-256

# Existing trust fallback — temporary
host all all 127.0.0.1/32 trust
host all all ::1/128 trust

This is a structural illustration, not an executable configuration.

Important: The actual database names and consumer connection destinations must be verified before writing the entries.

The existing consumers with password-bearing roles can also receive explicit SCRAM entries above trust.

This includes:

mcp_ro

mcp_rw

forum

bible_stage_ro

bible_app_stage_flask

bible_app_stage_api

bible_app_api

bible_search_stage_ro

The existing Hebrew variant API is already using SCRAM and should not need a new exception.

The production variant search rejection must remain unchanged.

For IPv6, insert corresponding ::1/128 entries for any consumer that genuinely uses IPv6. The verified inventory currently identifies the TCP consumers as using IPv4, so do not add unnecessary exceptions.

After the edit:

Run pg_hba_file_rules validation.

Confirm zero parsing errors.

Confirm the new entries appear in the intended order.

Confirm the existing special rules remain unchanged.

Reload PostgreSQL configuration using the approved configuration gate.

Recheck pg_hba_file_rules.

Test an authorized SCRAM connection using a newly created role.

At this point, the original trust rules still provide fallback authentication for unmigrated consumers.

Rollback: Remove the newly inserted entries through the configuration gate and reload.

No application rollback should be necessary because the original trust entries remain.

5.5 Stage D — Migrate the passwordless consumers

Migrate one consumer class at a time.

Recommended order:

T6 — rtheory pgai worker.

T7 — Bible pgai worker.

T8 — artifact-ledger pgai worker.

T9 — Gwen training pipeline.

T15 — artifact-ledger weekly backup.

One-off shadow backup.

For each consumer:

Verify its new database role and grants.

Install the protected passfile.

Change the consumer's connection identity.

Configure PGPASSFILE.

Validate the configuration without exposing secrets.

Restart or otherwise reload only that individual consumer when necessary.

Verify a successful TCP connection.

Verify its actual workload, not merely a successful login.

Confirm it is no longer connecting as postgres.

Record evidence.

The exact restart/reload mechanism is consumer-specific and must be established before execution.

Important: The PostgreSQL service itself does not need restarting.

The individual pgai workers may need restarting to load their changed connection configuration.

Rollback at this stage

If a consumer fails:

Restore its previous connection configuration.

Restore its previous supervisor definition if modified.

Restore its previous process state using the approved service-control method.

Leave the general trust entries in place until the problem is resolved.

The old trust path permits recovery of the original consumer, assuming its database and supervisor state have not otherwise changed.

This is a reversible stage.

5.6 Stage E — Migrate existing password-bearing consumers

Although these consumers already have passwords configured, their connections have been admitted by trust.

Therefore, their passwords have not necessarily been exercised.

The explicit SCRAM entries introduced in Stage C should be used to validate them.

Test the following groups:

Group / Roles / Consumers

Gateway reads / mcp_ro / T1, T3, T4
Gateway writes / mcp_rw / T2
Forum / forum / T5
Bible staging Flask / bible_stage_ro, bible_app_stage_flask / T10
Bible staging API / bible_app_stage_api / T11
Bible production API / bible_app_api / T12
Hebrew variant API / bible_variant_api / T13
Staging variant search / bible_search_stage_ro / T14

For each group, establish:

Correct passfile or equivalent secure credential delivery.

Successful TCP authentication using SCRAM.

Successful application-level operation.

No fallback to an unexpected database role.

No authentication errors in application or PostgreSQL logs.

T13 is already configured for SCRAM by the supplied HBA rules, so it serves as an existing positive reference.

INCOMPLETE: Password presence in pg_authid does not prove that every application is actually supplying the corresponding password.

This stage must establish that fact.

Rollback is the same as Stage D: the general trust fallback remains available until the final cutover.

5.7 Stage F — Final cutover

This is the decisive HBA change.

Once all legitimate IPv4 and IPv6 loopback TCP consumers have passed their SCRAM tests, replace:

host all all 127.0.0.1/32 trust
host all all ::1/128 trust

with:

host all all 127.0.0.1/32 scram-sha-256
host all all ::1/128 scram-sha-256

The explicit consumer-specific SCRAM entries can initially remain above these general entries.

They are now redundant for authentication, but retaining them temporarily makes the transition easier to inspect and compare.

They can be consolidated in a later, separately approved cleanup.

The special rejection entries at the top remain untouched.

After editing:

Validate pg_hba_file_rules.

Confirm zero parse errors.

Confirm the general trust entries are gone.

Confirm both general loopback entries use SCRAM.

Confirm the ordering of all earlier special rules.

Reload PostgreSQL configuration through config_gate.py.

Recheck the effective rules.

Run the complete positive verification battery.

Run the negative authentication tests.

Confirm all expected consumers remain operational.

This is the point of no return in the ordinary operational sequence.

It is not technically irreversible: the previous trust configuration can be restored.

However, it changes the recovery assumptions because an unmigrated consumer will no longer be admitted.

Rollback requires a deliberate HBA restoration through the configuration gate.

The rollback should not be automatic.

5.8 IPv4 and IPv6 considerations

The current inventory reports consumer connections to:

127.0.0.1:5432

However, the final policy covers both IPv4 and IPv6.

The IPv6 entry must not be overlooked merely because the currently identified consumers use IPv4.

An application may later change its connection target to localhost and resolve to ::1.

Both addresses should therefore enforce SCRAM.

6. Replication host entries

Current entries:

host replication all 127.0.0.1/32 trust
host replication all ::1/128 trust

The verified host inventory found no replication consumers.

Three choices exist:

Choice / Assessment

Leave trust / Retains unnecessary authentication bypass
Convert to SCRAM / Enforces authentication for a capability with no identified consumer
Reject / Explicitly denies unused TCP replication access

Recommendation: REJECT.

Replace the two entries with:

host replication all 127.0.0.1/32 reject
host replication all ::1/128 reject

The local replication entry remains:

local replication all peer map=lampy_local

This preserves the socket peer-authentication path.

Why reject instead of SCRAM?

There is no verified TCP replication requirement. Introducing SCRAM would preserve an unnecessary capability and require a credential-management decision without an identified consumer.

An explicit rejection communicates the intended security boundary.

If replication is introduced in the future, it should receive a separate, deliberately configured authentication design.

CHECKED: No replication consumer was found in the supplied on-host inventory.

INCOMPLETE: The absence of a consumer should be reconfirmed immediately before execution.

7. Verification battery

A successful connection is not sufficient evidence that the migration worked.

The tests must establish authentication, authorization, and application functionality.

7.1 Baseline verification

Before any changes, establish the current behavior.

Consumer / Baseline test

T1 gateway read / Execute a real read using mcp_ro
T2 gateway write / Execute an approved non-destructive write-path test using mcp_rw
T3 pg_dump / Perform a representative dump using mcp_ro
T4 artifact catalog / Retrieve an actual catalog record using mcp_ro
T5 forum / Execute a real database-backed forum request
T6 rtheory pgai / Verify worker operation and embedding activity
T7 Bible pgai / Verify worker operation and embedding activity
T8 artifact pgai / Verify worker operation and embedding activity
T9 Gwen / Execute a representative training-pipeline database operation
T10 Bible staging Flask / Exercise an actual staging database-backed endpoint
T11 staging API / Exercise a database-backed staging API request
T12 production API / Exercise a read-only production API request
T13 Hebrew variant API / Exercise an actual variant lookup
T14 staging variant search / Execute a real search
T15 backup / Run a controlled backup and restore verification
One-off tooling / Execute a controlled shadow-database backup test

T15 and the one-off require special attention.

Their infrequent execution makes them poor candidates for relying exclusively on routine application health checks.

7.2 Authentication evidence

For each new dedicated role, verify the connection actually authenticates using SCRAM.

A suitable connection test should explicitly supply the appropriate passfile.

For example, conceptually:

psql -h 127.0.0.1 -U pgai_rtheory_worker -d rtheory

The passfile supplies the password.

Do not place credentials in the command line.

Record:

Database.

Authenticated role.

Connection address.

Successful connection result.

Actual operation result.

For application connections, use PostgreSQL connection evidence and application-level logs where available.

7.3 HBA parse validation

MANDATORY after every HBA edit.

Use:

SELECT *
FROM pg_hba_file_rules;

Check that:

No rule contains an error.

The expected authentication methods appear.

Rule ordering is correct.

No unintended rule has been introduced.

The special rejection rules remain intact.

The parse validation must happen before each reload.

After reload, repeat the inspection to establish that the intended configuration is loaded.

7.4 Negative authentication test

After final cutover, perform a deliberate passwordless TCP attempt.

For example, use a dedicated test role or an appropriately isolated test database.

The attempt must:

Use 127.0.0.1.

Use a role that has no valid password supplied.

Avoid any matching trust exception.

Fail authentication.

A wrong-password test is also appropriate.

Expected result:

FATAL: password authentication failed

The exact server error text can vary, but the connection must fail.

Do not use the postgres role as the only negative test. A test with a dedicated non-superuser role proves the general TCP policy is operating as intended.

Also verify that a passwordless socket connection as the mapped administrative operating-system user still succeeds.

That confirms the migration has not damaged peer authentication.

7.5 Evidence recording

Each stage should produce an evidence record containing:

Timestamp.

Stage identifier.

HBA configuration hash.

HBA parse-validation result.

Reload result.

Consumer tested.

Effective database role.

Authentication result.

Functional operation result.

Relevant PostgreSQL/application log references.

Pass/fail determination.

Operator identity.

Never include passwords or SCRAM verifiers in the evidence.

The record should distinguish:

PASS: Actual operation succeeded.

FAIL: Operation failed.

NOT RUN: No execution evidence.

INCOMPLETE: Insufficient evidence to establish the claim.

A configuration change is not proof of successful migration.

8. Risks and unknowns

The following items deserve explicit attention before Kit authorizes execution.

8.1 T15 weekly backup

HIGH RISK — OCCASIONAL EXECUTION

The weekly backup and restore-verification script may continue appearing healthy for days after migration.

A failure may only become visible at its next scheduled run.

The migration must therefore include a manually initiated, controlled verification run before final cutover.

Do not accept a successful pg_dump alone.

Verify the restore procedure as well.

8.2 One-off shadow backup

HIGH RISK — INFREQUENT EXECUTION

This script may be forgotten because it is not part of a continuously running service.

Its old reliance on passwordless postgres TCP must be removed or the script must be formally retired.

A future operator should not discover this dependency only when needing a shadow backup.

8.3 pgai workers

MEDIUM/HIGH RISK

The workers may have implicit privileges arising from their current superuser connection.

Changing their login role could reveal dependencies not obvious from their connection strings.

Potential issues include:

Access to source tables.

Creation or maintenance of embedding tables.

Extension functions.

Sequences.

Background-worker coordination.

Schema ownership.

Cross-schema access.

Each worker requires a real functional test.

8.4 Gwen training runner

MEDIUM/HIGH RISK

Its current postgres identity may conceal a substantial number of implicit privileges.

The actual training workflow must be inspected before narrowing permissions.

A successful connection does not establish that training can complete.

8.5 Existing password-bearing applications

MEDIUM RISK

Their password presence is established, but the fact that they supply passwords to libpq is not.

Potential causes of failure include:

Missing passfiles.

Incorrect passfile permissions.

Wrong database/role matching.

Incorrect password.

Password authentication configuration assumptions.

Application connection pools retaining old sessions.

8.6 IPv6

MEDIUM RISK

The existing consumers are inventoried against IPv4, but the final policy must also cover IPv6.

Any future localhost connection may behave differently from an explicitly configured 127.0.0.1.

8.7 Existing production rejection

CHECKED

The production variant search role is rejected by the earlier special rules.

This migration must not accidentally override that rejection by inserting a broad exception above it.

The special rules remain first.

8.8 Role privilege assumptions

INCOMPLETE

The proposed role names and privilege boundaries are architectural recommendations, not verified facts about the deployed databases.

Before execution, inspect:

Existing schemas.

Table owners.

Sequence owners.

Extensions.

Functions.

Row-level security policies.

Existing role memberships.

Database-level grants.

Actual worker SQL.

Backup/restore arguments.

Do not grant privileges based solely on role names or application descriptions.

8.9 SCRAM compatibility

INCOMPLETE

Verify the actual PostgreSQL client libraries and connection implementations used by:

pgai workers.

Gwen.

Forum.

Bible APIs.

Gateway.

Backup scripts.

PostgreSQL 16.10 supports SCRAM, but that does not independently prove every deployed client is configured correctly.

8.10 Existing sessions

Changing HBA rules and reloading does not retroactively reauthenticate established database sessions.

Therefore, a successful reload is not proof that all applications are now using SCRAM.

Consumer reconnection and new-session testing are mandatory.

9. Execution sequence and authorization gates

The recommended complete sequence is:

Stage / Action / Required evidence / Kit approval

A / Baseline inventory and tests / Baseline evidence / Before execution
B / Create dedicated roles and grants / Role/privilege verification / Before execution
C / Insert explicit SCRAM rules / Parse validation and reload / Before execution
D / Migrate passwordless workers / Functional consumer tests / Before execution
E / Validate existing password-bearing consumers / SCRAM connection tests / Before execution
F / Replace general trust rules with SCRAM / Complete positive/negative battery / Separate cutover approval
G / Reject TCP replication / Parse validation and reload / Separate approval
H / Remove redundant temporary entries / Final HBA review / Separate cleanup approval

The ordering of F and G may be combined into one final HBA transaction if Kit approves that combined cutover.

I recommend keeping the replication rejection within the final cutover rather than leaving the unnecessary trust entries behind.

Critical gate before Stage F

Do not proceed unless all of the following are true:

All passwordless consumers have been migrated.

All existing password-bearing consumers have passed actual SCRAM tests.

T15 has passed a real backup and restore test.

The one-off tooling script has passed or has been formally retired.

No unexpected TCP consumer still authenticates as postgres.

IPv4 and IPv6 HBA rules are correctly ordered.

The configuration gate has validated the proposed HBA content.

A tested rollback copy of the preceding HBA configuration exists.

The operator has confirmed the socket peer-auth path remains functional.

If any item is incomplete, the final cutover is not authorized by this design.

10. Final recommendations

The architectural decisions I recommend Kit adopt are:

Decision 1 — Dedicated identities.

Do not distribute the postgres superuser credential to application workers, training pipelines, or backup scripts.

Create dedicated login roles.

Decision 2 — Preserve socket administration.

Keep the existing peer authentication and lampy_local mapping unchanged.

Do not set a postgres password merely to support TCP.

Decision 3 — Use SCRAM everywhere on loopback TCP.

The general IPv4 and IPv6 host entries should both become scram-sha-256.

Decision 4 — Eliminate unused TCP replication access.

Change the two TCP replication entries to reject.

Decision 5 — Use staged HBA migration.

Introduce explicit SCRAM entries above the existing trust entries, migrate consumers individually, validate them, and only then remove the general trust fallback.

Decision 6 — Treat backup verification as a first-class migration requirement.

T15 and the one-off script must not be omitted simply because they are not continuously running.

Decision 7 — Preserve evidence and reversibility.

Every HBA edit must be parsed and validated before reload. Every consumer must have a real functional test. The final cutover requires a separate approval.

Final assessment

The socket migration established a sound operating-system identity boundary for local administrative access.

This TCP migration should complete that work by establishing a separate password-authenticated boundary for applications.

The desired final architecture is:

                    LAMPY POSTGRESQL 16.10
                              |
                 +------------+------------+
                 |                         |
             UNIX SOCKET                TCP LOOPBACK
                 |                         |
              PEER AUTH                SCRAM-SHA-256
                 |                         |
           lampy_local map          Dedicated login roles
                 |                         |
          root → postgres            Least privilege
          postgres → postgres               |
                 |                   +-----+------+
                 |                   |     |      |
             ADMINISTRATION        pgai  Gwen  Backup
                                   workers runner

No application worker needs the PostgreSQL superuser merely because it runs on the same machine.

That is the important architectural improvement: not simply requiring passwords, but removing unnecessary authority from the identities that use them.

Execution status: NOT EXECUTED.

Live changes made: NONE.

Kit authorization: NOT REQUESTED OR ASSUMED.

END OF DESIGN
