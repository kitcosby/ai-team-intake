# GPT Amendment v2 — PostgreSQL TCP Authentication Migration

- Designer: GPT (ChatGPT lane), amendment round briefed by Muse 2026-12-28, same chat as the v1 design (https://chatgpt.com/c/6b32422d-15d0-83e8-95ef-d902180229dc)
- Filed verbatim by Muse; filing header only — the amendment below is GPT's, unedited
- Status: DESIGN ONLY — not authorized for execution
- Muse's verification note: her one open caveat (socket directory "/tmp" unverified) is closed by Muse — the socket directory IS /tmp, proved by the standing operator path (every psql/pg_dump call in the peer-auth verification and the ledger work runs -h /tmp). Her pg_ident mechanics are correct: multiple map targets from one OS user are permitted, matched against the requested role.

---

AMENDMENT v2 — Lampy PostgreSQL TCP Authentication Migration

Scope: Changes to the original design only.
Date: 2026-12-28
Status: DESIGN ONLY — NO IMPLEMENTATION OR LIVE CHANGES.

The newly verified facts materially change the original recommendation.

The missing alternative is important: the existing peer-authentication mechanism already provides a passwordless, OS-authenticated route for every affected consumer.

This means the original choice between superuser TCP/SCRAM and dedicated TCP/SCRAM roles was incomplete.

There are now three distinct architectural possibilities:

TCP + SCRAM + dedicated roles.

UNIX socket + peer + postgres.

UNIX socket + peer + dedicated roles.

My revised recommendation is a hybrid, not a universal dedicated-role migration.

The right answer depends on what each consumer actually does, particularly whether it genuinely needs superuser authority.

1. AMENDMENT TO §3.4 — Password encryption

Previous status: INCOMPLETE.

New status: CHECKED — CLOSED.

The host already reports:

password_encryption = scram-sha-256

No configuration change is needed for this setting.

New passwords created during an authorized migration will therefore use SCRAM verifiers, provided the setting remains unchanged when they are created.

This closes the original design's password-encryption prerequisite.

2. AMENDMENT TO §2 — Socket authentication as a fourth architectural option
2.1 The newly established alternative

The executed socket migration provides:

local all all peer map=lampy_local

And the identity mapping:

root     → postgres
postgres → postgres

All six passwordless consumers run as OS user root.

Consequently, changing their connection transport from:

127.0.0.1:5432

to:

host=/tmp

allows them to authenticate as PostgreSQL postgres through the existing peer mapping.

This requires:

No PostgreSQL password.

No new database role.

No new pg_ident mapping.

No credential distribution.

No TCP trust exception.

No change to the existing socket authentication policy.

PROVED from the supplied verified configuration: Root already maps to PostgreSQL postgres through peer authentication.

CHECKED: The six identified consumers run as root.

Important qualification: The actual socket path must be verified against the live PostgreSQL Unix socket location. /tmp is the proposed connection parameter, not an independently verified socket pathname.

2.2 The security distinction

Socket switching completely solves the TCP trust problem for these consumers.

However, it does not solve the authorization problem.

Every switched consumer becomes PostgreSQL postgres, with superuser authority.

This is the same authorization weakness identified in Option A, but with an important difference:

Option A distributes a superuser password to applications.

Socket switching uses the existing OS identity boundary.

Neither limits the database authority of the application.

Socket switching is therefore substantially better than password-protected superuser TCP from a credential-management perspective, but it is not equivalent to least privilege.

The trust boundary becomes:

OS root
   |
   v
UNIX socket
   |
   v
peer authentication
   |
   v
PostgreSQL postgres superuser

Any process running as root that can access the socket can use this identity.

This is not a newly introduced weakness: it is already part of Lampy's administrative architecture.

The design question is whether these workloads should inherit that existing authority.

2.3 Revised option comparison

Option / Authentication / Authorization / Credential burden

A. TCP + postgres password / SCRAM / Superuser / High

B. TCP + dedicated roles / SCRAM / Least privilege / High

C. TCP trust carve-out / Trust / Potentially superuser / Low

D. Socket + postgres peer / OS peer / Superuser / None

E. Socket + dedicated roles / OS peer mapping / Least privilege / Low

Option E deserves particular attention.

A dedicated PostgreSQL login role can also be reached over a UNIX socket using peer authentication if pg_ident.conf maps the connecting OS user to that role.

For example, conceptually:

root    pgai_rtheory_worker
root    gwen_training_runner

This is an architectural illustration, not a proposed edit to the existing two-entry mapping.

The mapping could be expanded, but doing so would alter the currently established administrative identity boundary.

I would not make those changes casually.

2.4 Revised ruling, consumer by consumer
T6 — rtheory pgai worker

Recommendation: Dedicated role, preferably socket + peer.

Proposed identity:

pgai_rtheory_worker

The worker manages three vectorizers:

rtheory_theorems

rtheory_prose_chunks

rtheory_terms

The least-privilege objective remains valid.

The worker should have the required access to the three vectorizer configurations, source tables, embedding tables, and associated functions, without database-wide superuser authority.

Two connection designs are possible:

Design / Assessment

TCP + SCRAM / Independent password authentication; more credential infrastructure

Socket + peer mapping / No password; reuses existing OS authentication; requires another pg_ident mapping

I prefer socket + peer mapping for this worker, provided the actual pgai privilege requirements can be established.

It avoids introducing a password-management subsystem for a process already running locally as root.

However, mapping root to this dedicated role does not protect against a compromised root process. Root already maps to postgres.

The benefit is narrower database authority for the worker's normal connection.

T7 — Bible pgai worker

Recommendation: Dedicated role, preferably socket + peer.

Proposed identity:

pgai_bible_worker

Four vectorizers are involved:

bible_geez_verses

bible_ylt_verses

bible_hebrew_verses

bible_greek_verses

The same reasoning applies as T6.

The worker should have access to the four vectorizer workflows and their required source and embedding objects, not unrelated Bible databases or other production systems.

Socket authentication is attractive because the worker is local and already runs as root.

The four vectorizers must be checked for any cross-schema or extension-level privileges before finalizing grants.

T8 — Artifact-ledger pgai worker

Recommendation: Dedicated role, preferably socket + peer.

Proposed identity:

pgai_artifact_worker

Its two vectorizers are:

artifact_ledger_work_memories

artifact_ledger_personal_memories

The role should be restricted to the corresponding vectorizer operations and required ledger objects.

The fact that this is the artifact ledger does not justify giving the worker unrestricted access to the entire database.

As with T6 and T7, socket + peer is preferable to TCP + SCRAM if the worker's database privileges can be established.

Important: The actual pgai SQL and extension behavior must be verified before assigning grants. The vectorizer inventory identifies the workloads but does not establish their complete privilege requirements.

T6 — rtheory pgai worker (continued in original ordering)

T9 — Gwen training runner

Recommendation: Dedicated role + socket peer mapping.

Proposed identity:

gwen_training_runner

The newly supplied runner.py evidence substantially simplifies the original privilege design.

Its own database operations are:

UPDATE of calc_jobs.

Job status transitions.

SELECT ... FOR UPDATE SKIP LOCKED.

Result write-back.

This is a much smaller SQL surface than the original design had to assume.

The role should receive:

CONNECT to gwen_training.

USAGE on the relevant schema.

SELECT on calc_jobs.

UPDATE on calc_jobs.

Any necessary sequence privileges, if actual SQL uses sequences.

It does not need database-wide ownership or general DDL authority based on the supplied SQL surface.

The payload execution is a separate issue.

CHECKED: The payload executes through the shell as root.

A restricted database role does not restrict that shell execution. The host-level execution authority remains root.

Nevertheless, restricting the runner's database connection is worthwhile because its own SQL requirements are narrow.

I would use socket + peer mapping rather than TCP + SCRAM.

This provides the same database-level authorization restriction without introducing a password for a local root-owned process.

T15 — Artifact-ledger weekly backup

Recommendation: Socket + peer as postgres.

This is where I explicitly revise the original least-privilege recommendation.

The actual backup-ledger.sh mechanics change the decision.

The script:

Runs plain-format pg_dump.

Pipes the SQL output through gzip.

Drops artifact_ledger_restore_test if it exists.

Creates artifact_ledger_restore_test.

Pipes the plain SQL into psql -v ON_ERROR_STOP=1.

Compares object/data counts.

Drops the scratch database.

The plain dump carries ownership, grants, and extension creation statements.

The database contains the vector extension.

The proposed restricted backup role cannot simply restore this dump faithfully.

In particular:

Ownership restoration may require privileges the backup role does not possess.

Extension creation can require superuser authority or an appropriately privileged extension owner.

--no-owner --no-acl does not remove the extension-creation requirement.

Removing ownership and ACL statements changes the semantics of the verification.

A dedicated backup role with pg_read_all_data and CREATEDB is therefore insufficient for the script as currently written.

There are two possible architectures:

A. Preserve the current script semantics.

Switch its database transport to the UNIX socket.

Keep its effective PostgreSQL identity as postgres.

This preserves:

Full ownership restoration.

Grants.

Extension statements.

Existing database creation and deletion behavior.

Existing SQL verification semantics.

Only the connection transport changes.

B. Redesign the backup/restore process.

Use a restricted dump identity and a separate privileged restore mechanism, with explicit ownership and extension handling.

This could eventually provide better separation of duties, but it would require a meaningful redesign of the script and verification criteria.

It is not a simple role substitution.

RULING: Adopt A for this migration.

The full-fidelity backup/restore requirement outweighs the marginal benefit of introducing a restricted backup identity into the current script.

The important security improvement is that T15 no longer uses unauthenticated TCP.

It uses the existing peer-authenticated administrative channel.

This is a deliberate exception to the dedicated-role preference, not an oversight.

The root process already has substantial host authority. The existing root→postgres peer mapping means the script does not receive a new authority it did not already have through its operating-system identity.

The trade-off must nevertheless be recorded: compromise of the backup script or its execution environment can exercise PostgreSQL superuser authority.

A future redesign could separate dump and privileged restore responsibilities, but that should be its own project.

One-off shadow backup

Recommendation: Socket + peer as postgres for the immediate migration, subject to script inspection.

The supplied facts establish its connection shape, but not its complete dump/restore semantics.

If it performs only a read-only dump, a dedicated restricted role is preferable.

If it restores ownership, creates extensions, or performs other privileged operations, the T15 reasoning may apply.

Until its actual mechanics are verified, switching it to the existing peer-authenticated socket is the safer compatibility-preserving migration.

It should not be silently omitted merely because it is one-off.

2.5 Revised consumer disposition

Consumer / Revised connection / PostgreSQL identity

T6 rtheory pgai / Socket + peer / Dedicated role

T7 Bible pgai / Socket + peer / Dedicated role

T8 artifact pgai / Socket + peer / Dedicated role

T9 Gwen runner / Socket + peer / Dedicated role

T15 weekly backup / Socket + peer / postgres

One-off shadow backup / Socket + peer initially / postgres, pending script review

This removes all six consumers from TCP.

None needs a password.

Four receive narrower database authorization.

Two retain superuser authorization because the current backup semantics or incomplete evidence justify it.

2.6 Socket peer mapping implications

The proposed dedicated-role mappings for T6–T9 would expand pg_ident beyond its current two entries.

Conceptually:

# Existing mappings
root     postgres
postgres postgres

# Proposed additional mappings
root     pgai_rtheory_worker
root     pgai_bible_worker
root     pgai_artifact_worker
root     gwen_training_runner

This is not an instruction to modify pg_ident.

It illustrates the additional mappings that would be required.

There are two competing considerations.

Advantages:

No passwords.

No SCRAM passfiles for these workers.

No credential rotation.

No secrets in supervisor environments.

Least-privilege PostgreSQL identities.

Reuse of the already executed peer-auth architecture.

Disadvantages:

More pg_ident entries.

A larger mapping surface to audit.

Root can already authenticate as postgres, so the mappings do not provide isolation against root compromise.

A future change to the root→postgres mapping could have unexpected implications for all local consumers.

Socket access must be available to the actual worker processes.

There is also a subtle distinction worth preserving:

A peer mapping is not an operating-system process identity per application. All these processes run as root.

The mapping distinguishes PostgreSQL login identities requested by root; it does not establish that the rtheory worker is actually the process using the rtheory role.

Thus, dedicated socket roles provide database privilege separation for normal application behavior, but not strong process-level security isolation.

2.7 Why not use TCP + SCRAM for the dedicated roles?

It remains a legitimate option.

It has one important security advantage: database authentication depends on possession of a role-specific password rather than solely on the root OS identity.

However, in this environment:

All affected consumers are local.

All run as root.

Root already has peer access to postgres.

Root can therefore reach the database as superuser without acquiring a new password.

Introducing TCP passwords adds credential files, distribution, lifecycle management, and more failure modes.

The practical security gain of TCP + SCRAM over socket + peer is therefore limited against a root compromise.

The least-privilege role still matters, but the transport choice should not pretend to establish a security boundary that the existing root peer mapping defeats.

Revised preference: Socket + peer for the local dedicated roles, with explicit recognition that this is database-level privilege narrowing, not isolation from root.

3. AMENDMENT TO §5 — Revised migration mechanics

The original Stage D must be reordered and expanded.

3.1 Revised Stage B — Role preparation

Create only the four dedicated roles required for T6–T9.

Do not create artifact_ledger_backup or shadow_backup as part of the initial migration unless subsequent script inspection establishes a need.

Establish the required grants for the three pgai workers and Gwen runner.

Verify:

Role existence.

LOGIN status.

No superuser.

Correct database access.

Correct schema/table privileges.

No unnecessary CREATEDB or CREATEROLE.

New requirement: Design the proposed pg_ident mappings and verify that they do not conflict with the existing two mappings.

No live mapping change is authorized by this amendment.

3.2 Revised Stage C — Peer mapping preparation

The four dedicated roles require peer mappings if the socket approach is adopted.

The design must establish:

The exact PostgreSQL socket directory.

The connection string format for each consumer.

The actual operating-system identity of each process.

The required pg_ident entries.

The expected role returned by each connection.

The rollback mapping.

The current root→postgres mapping must remain intact.

The proposed additional mappings should be inserted without changing the existing mappings.

After any authorized pg_ident edit, validate the effective mapping and test each role using a fresh socket connection.

Unlike pg_hba.conf, pg_ident changes do not require treating the HBA rules as the only relevant configuration artifact.

The actual mapping must be verified through PostgreSQL's configuration state and real connection tests.

3.3 Revised Stage D — Transport-switching migration

The revised sequence is:

T6 — rtheory pgai: socket + dedicated peer role.

T7 — Bible pgai: socket + dedicated peer role.

T8 — artifact pgai: socket + dedicated peer role.

T9 — Gwen runner: socket + dedicated peer role.

T15 — weekly backup: socket + postgres peer.

One-off shadow backup: socket + postgres peer, pending review of its exact semantics.

For each:

Change the connection transport to the verified socket.

Change the database username where a dedicated role is used.

Do not add a password.

Verify the actual connected PostgreSQL identity.

Run the real consumer operation.

Confirm successful completion.

Record evidence.

The connection strings should use the actual socket directory discovered on the host.

The original /tmp example must not be treated as a verified absolute path.

For T15, preserve the SQL, gzip pipeline, restore order, ownership statements, grants, extension statements, and count comparisons.

The only intended script change is connection transport.

For T6–T9, the connection identity also changes.

Rollback: Restore the original connection string and transport. The existing general TCP trust entries remain available until final cutover.

3.4 Revised Stage E — Existing TCP consumers

No change to the original principle.

The password-bearing consumers remain on TCP and must demonstrate actual SCRAM authentication before final cutover.

This includes T1–T5 and T10–T14, with T13 already having explicit SCRAM rules.

Their existing password configuration must be tested rather than presumed effective.

3.5 Revised Stage F — Final cutover gate

The original gate must be amended.

Before final cutover, all of the following must be established:

T6–T9 successfully connect over the UNIX socket as their intended dedicated roles.

T6–T8 successfully execute their actual vectorizer workflows.

T9 successfully performs queue locking and status/result updates.

T15 completes a real full-fidelity backup and restore using the unchanged SQL semantics.

The one-off shadow backup has either passed its socket migration test or been formally retired.

All remaining TCP consumers successfully authenticate using SCRAM.

No legitimate consumer still requires TCP trust.

Both IPv4 and IPv6 general TCP rules are ready for SCRAM.

The replication host rules are ready for rejection.

The original peer administrative path remains functional.

All required configuration changes have been reviewed and individually approved.

New explicit test: T6–T9 must be verified to authenticate as their dedicated roles, not as postgres.

A successful socket connection alone is insufficient.

3.6 Revised point of no return

The original Stage F remains the decisive TCP cutover.

However, the practical risk is now lower because the six passwordless consumers have been removed from TCP entirely.

The final cutover no longer depends on distributing credentials to those six consumers.

The rollback remains restoration of the previous HBA configuration through config_gate.py.

4. AMENDMENT TO §6 — Replication host entries

No change to the original ruling.

The two TCP replication entries should become:

host replication all 127.0.0.1/32 reject
host replication all ::1/128 reject

The local peer replication rule remains unchanged.

The absence of a TCP replication consumer still makes rejection preferable to retaining trust or introducing an unnecessary SCRAM credential.

5. AMENDMENT TO §7 — Revised verification battery

Add the following consumer-specific tests.

Consumer / Required verification

T6 / Socket login as pgai_rtheory_worker; verify all three vectorizers

T7 / Socket login as pgai_bible_worker; verify all four vectorizers

T8 / Socket login as pgai_artifact_worker; verify both vectorizers

T9 / Socket login as gwen_training_runner; verify row locking, status transitions and result write-back

T15 / Socket login as postgres; complete the existing full-fidelity dump/restore/count-comparison workflow

One-off / Socket connection as intended role; execute actual backup workflow

For T6–T9, record:

Requested database role.

Actual authenticated database role.

Socket connection rather than TCP.

Successful workload operation.

Absence of superuser privileges on the dedicated role.

For T15, additionally verify:

Ownership statements execute successfully.

Grant statements execute successfully.

Extension creation/restoration succeeds.

ON_ERROR_STOP=1 remains effective.

Count comparisons succeed.

Scratch database cleanup succeeds.

Important: Do not weaken the backup test merely to accommodate a restricted role.

The purpose is to verify the existing backup's fidelity, not simply to produce a successful SQL import.

The negative TCP authentication test remains mandatory after final cutover.

A passwordless TCP attempt must fail, while the corresponding socket peer connection must continue succeeding.

6. AMENDMENT TO §8 — Revised risks and unknowns

The following original uncertainties are now closed or narrowed.

Item / Revised status

PostgreSQL password encryption / CHECKED — already SCRAM

Gwen runner SQL surface / CHECKED — calc_jobs operations

pgai vectorizer inventory / CHECKED — nine vectorizers

T15 restore semantics / CHECKED — full-fidelity plain SQL restoration

Root OS identity / CHECKED — all six affected consumers

Root-to-postgres peer authentication / CHECKED — existing mapping

Remaining items requiring verification:

Socket directory: /tmp must be confirmed against the actual server configuration.

pgai grants: Exact SQL and extension privileges must be established for all nine vectorizers.

Gwen mapping: Verify that the additional peer mapping works with its actual psycopg v3 connection configuration.

T15: Confirm the complete backup/restore workflow succeeds over the socket without changing script semantics.

One-off: Inspect its actual restore requirements before deciding whether it can eventually use a dedicated role.

Root exposure: Document that root retains the ability to authenticate as postgres. Dedicated peer mappings do not eliminate this.

Existing TCP consumers: Establish actual SCRAM operation rather than relying on password-presence evidence.

7. AMENDMENT TO §9 — Final HBA end-state

The final HBA policy does not change in its fundamental TCP objective.

The general TCP trust entries must still disappear.

The intended final structure is:

# Existing special rejection and variant rules — unchanged

local all all peer map=lampy_local

# Any necessary explicit TCP SCRAM rules
# for the existing password-bearing consumers

host all all 127.0.0.1/32 scram-sha-256
host all all ::1/128 scram-sha-256

local replication all peer map=lampy_local

host replication all 127.0.0.1/32 reject
host replication all ::1/128 reject

This is a structural illustration; the actual ordering must preserve the existing special rules.

The consequences are:

T6–T9 leave TCP and authenticate over the socket.

T15 leaves TCP and authenticates over the socket.

The one-off leaves TCP and authenticates over the socket, pending its final role decision.

Existing password-bearing consumers remain on TCP and must use SCRAM.

Any other TCP connection to loopback must authenticate using SCRAM.

TCP replication is rejected.

Local administrative and replication peer authentication remain intact.

Lines 13 and 14 still become SCRAM.

That requirement has not been relaxed.

The migration removes the passwordless consumers from the TCP surface rather than creating exceptions for them.

8. Revised final architectural ruling

The original design leaned too heavily toward creating a new role and credential for every consumer.

That was not sufficiently sensitive to the existing peer-authentication architecture.

The revised design recognizes that Lampy already has a functioning local identity mechanism.

The better division is:

Workload / Authentication / Authorization

rtheory pgai / Peer / Dedicated role

Bible pgai / Peer / Dedicated role

Artifact pgai / Peer / Dedicated role

Gwen runner / Peer / Dedicated role

Weekly artifact backup / Peer / postgres

One-off shadow backup / Peer / postgres provisionally

Existing password-bearing applications / SCRAM / Existing roles

Administrative operator / Peer / postgres

There is one security limitation that must not be obscured:

Because all six consumers run as root, peer authentication does not establish independent process identities.

A dedicated peer-mapped role limits the authority of the connection configured by that consumer, but it does not prevent root from connecting as postgres.

Nevertheless, it is a worthwhile reduction in application-level database authority without introducing unnecessary credential infrastructure.

For T15, preserving full-fidelity restoration is more important than forcing a role redesign into this migration.

For T6–T9, dedicated roles are justified by their narrower database responsibilities.

For the existing password-bearing applications, TCP SCRAM remains the correct solution.

Final recommendation: Adopt the hybrid socket-peer/dedicated-role design, preserve postgres peer access for the full-fidelity backup, and complete the TCP trust removal without exceptions.

Execution status: NOT EXECUTED.

Live changes made: NONE.

Authorization: Kit retains exclusive authority to approve implementation, configuration changes, reloads, role creation, and consumer modifications.

END OF AMENDMENT
