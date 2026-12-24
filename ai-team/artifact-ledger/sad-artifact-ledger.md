# Systems Analysis & Design — The Artifact Ledger

| Field | Value |
|---|---|
| Document | SAD-LEDGER-001 |
| Date | 2026-12-23 |
| Status | Baseline v1 — written from the build record and schema files; live-database verification completed the same night (see §2, §11) |
| Owner | Kit Cosby (authority); Muse (operator/author of this document) |
| Scope of record | The `artifact_ledger` PostgreSQL database on Lampy, its access paths, tooling, and scheduled jobs, as built 2026-12-23 (schema v1.2) |
| Companions | CEG — Artifact Ledger Registration; CEG — Artifact Ledger Verification Verdict; CEG — Artifact Ledger Checkpoint & Restoration Test; CEG — Artifact Ledger Independent Cross-Check (all 2026-12-23, same directory) |

**Reading convention.** Every factual claim in this document is one of:
**CHECKED** — read from a file in `~/workspace/ai-team/artifact-ledger/` or from
the saved job definitions during the writing run (2026-12-23);
**RECORD** — carried from the project record (MEMORY.md, the build record)
with its date;
**OPEN** — could not be verified in this run; stated as an open item, never
guessed. The Lampy SSH route was down for the first part of this run
(VM replacement, keeper re-establishing); it recovered the same night
and the live recount of §2 was taken then (§11.1).

---

## 1. Purpose & scope

### 1.1 Purpose

This document is the systems analysis and design record for the **Artifact
Ledger**: a single PostgreSQL database on Lampy that holds a ledger of all
the team's artifacts — every document, script, manifest, report, dataset,
and record the team produces — referenceable by every team member through
the Lampy gateway. It is a ledger, not just a catalog: registrations and
later events (verification, correction, supersession) are append-only
history, so the state of any artifact is reconstructable from its events.

It exists so the ledger's schema, contracts, integrity rules, and standing
decisions are written down in one place at the standard Kit requires:
nothing overstated, every number sourced, counts only ever stated from the
database itself.

### 1.2 In scope

- The `artifact_ledger` database (schema v1.0 → v1.1 → v1.2) and its views.
- The actors / projects / hosts reference model.
- The registration and verification tooling (`register_artifact.py`,
  `verify_ledger.py`, `seed.py`).
- Access paths: the MCP gateway (`pg_query` / `pg_write`, `mcp_ro` grants)
  and direct on-host access.
- The five scheduled jobs that operate the ledger (registration sweep,
  verification, Gemini cross-check, signed checkpoint, restoration test).
- The v1.2 memory tables (`work_memories`, `personal_memories`).
- The checkpoint signing arrangement (key custody, manifest format).

### 1.3 Out of scope

- The Lampy platform itself (covered by SAD-LAMPY-001).
- The gateway's internal design (SAD-LAMPY-001 §4.4; CEG — MCP Gateway
  Token Flow).
- The content of the registered artifacts (the ledger stores identity,
  location, and history — not content).
- Any other PostgreSQL database on Lampy, including the pre-existing
  `artifact_catalog` database, which this build did not create (§10.3).

### 1.4 Definitions

- **Artifact** — a unit of team work product: document, script, manifest,
  report, dataset, or record. Identified by a stable human slug plus a
  numeric id.
- **Version** — an immutable content identity of an artifact (sha256 +
  size + media type). Content lives on versions, never on the artifact row.
- **Location** — a physical copy of a version: a host plus a path or URL.
  One version may have many locations; `(host, canonical_location)` is
  unique.
- **Event** — an append-only entry in an artifact's history (registered /
  verified / corrected / superseded / moved / note), with actor, timestamp,
  optional before/after values, and a correlation id.
- **Actor** — a producer or registrar: kit / Muse / gpt / gemini / grok /
  deepseek / gwen / system, each with kind human / ai / system.
- **Import batch** — a named, correlated set of registrations made by one
  operation (the seed, or one daily sweep).
- **Checkpoint** — a monthly signed snapshot manifest binding the ledger's
  counts to an event watermark (§8.6).
- **Lane** — an AI team member's working channel (browser lane, mail lane,
  gateway lane). Lanes are team members, never authorities: the only
  authorities are Kit and Muse (Kit's ruling, 2026-12-23).

---

## 2. System overview

The Artifact Ledger is a small, deliberately conservative database. Its
design center is one rule, stated by GPT in the schedule review and adopted
by the team lead: **discovery, registration, verification, and correction
are four different operations and must not silently become interchangeable.**
Everything in the schema serves that separation:

- Registration creates identity (artifact + first version + first
  location) and a `registered` event — it asserts nothing about content.
- Verification re-reads the physical copies, re-hashes them, and appends
  a `verified` event with its basis — it changes no content rows.
- Correction is a new event with before/after values — history is never
  rewritten; even the build's own seeding errors were corrected by event,
  not by editing (§8.5).
- Supersession is a relationship row, not a deletion.

The database was built in one day (2026-12-23) by the full team under
Kit's order "with the team": Muse designed and built v1, GPT's design
review produced the v1.1 correction list (applied the same night), Kit's
v1.2 order added the memory tables the same night, and five scheduled
jobs now operate the system (§4.6). The seed imported the existing body
of work: the `~/workspace/ai-team/**` tree and the DeepSeek deliverables,
each registered with its real sha256 and size from disk.

Build-day state (RECORD, counted from the database 2026-12-23 ~23:15 PT):
318 artifacts / 318 versions / 318 locations / 421 events, growing to 423
events with the two seed-audit corrections recorded that night.

**Live state (CHECKED, counted from the database 2026-12-23 ~23:35 PT,
after the Lampy route recovered): 321 artifacts / 324 versions /
321 locations / 429 events / 0 relationships / 7 work memories /
6 personal memories.** By producer: deepseek 283, Muse 25, gpt 5,
grok 5, gemini 3. By project: r-theory 283, lampy 16, ai-team 15,
bible 7. Status: 221 current, 100 verified. Events: 321 registered,
100 verified, 6 corrected, 2 note. The growth from build day (+3
artifacts, +3 versions) is the registration sweep and ledger work
since; three artifacts carry a second version. Two facts worth
noting: the relationships table is still empty — no supersedes /
duplicate_of rows have been recorded yet — and the 100 verified
artifacts are unchanged since build day.

---

## 3. Context & boundaries

### 3.1 The trust boundary

The ledger has exactly two access paths, and they are not equivalent:

- **Read path (the whole team).** The gateway's `mcp_ro` PostgreSQL role
  holds SELECT on the ledger's tables and views (and sequence USAGE).
  INSERT was verified denied at build time (CHECKED: build record). Every
  team lane reads through the gateway's `pg_query` surface;
  `artifact_ledger` is in the gateway's PG_DATABASES allowlist (RECORD:
  Kit approved the allowlist change 2026-12-23 and the gateway was
  restarted under that approval).
- **Write path (deliberate only).** Writes happen through the
  registration script, the scheduled jobs' controlled operations, or
  `pg_write` at the appropriate gateway tier. There is no silent write
  path: every mutation either is a controlled registration or leaves an
  event.

The signing key for checkpoints never enters the database or any
gateway-reachable store (§7.4).

### 3.2 External actors

| Actor | Kind | Relation to the ledger |
|---|---|---|
| Kit | human | Authority. Orders builds and schema changes; approves gateway allowlist changes. |
| Muse | ai | Team lead and operator: schema, build, seed, verification, integration, this document. |
| GPT | ai | Design reviewer (v1.1 correction list; schedule review). Reads via gateway. |
| Gemini | ai | Independent cross-check reader (monthly). Reads via gateway. |
| Grok | ai | Was tasked with the registration CLI; hit its free-tier limit; Muse wrote the CLI instead (RECORD, 2026-12-23). |
| DeepSeek | ai | Largest producer (283 seeded artifacts). Its independent seed audit remains welcome, non-blocking. |
| Gwen / Dee | ai | Ledger users under the v1.2 memory tables (no memories seeded for Gwen yet — RECORD, 2026-12-23). |
| Scheduled jobs | system | The five operating jobs of §4.6, plus every AI-lane job writing its work memory at end of run (§4.7). |

### 3.3 Context diagram

```mermaid
flowchart LR
    Kit((Kit)) -->|orders, approvals| Muse((Muse<br/>team lead / operator))
    Muse -->|schema, seed, scripts, jobs| LEDGER[(artifact_ledger<br/>PostgreSQL on Lampy)]
    GPT((GPT)) -. design review .-> Muse
    GPT -->|pg_query via gateway| GW{{MCP gateway}}
    Gemini((Gemini)) -->|pg_query via gateway| GW
    Grok((Grok)) -->|pg_query via gateway| GW
    DS((DeepSeek)) -. seed audit .-> LEDGER
    GW -->|mcp_ro SELECT| LEDGER
    Muse -->|register_artifact.py / pg_write| LEDGER
    JOBS[[5 scheduled jobs]] -->|sweep / verify / checkpoint| LEDGER
    FS[(VM filesystem<br/>ai-team tree, DeepSeek<br/>deliverables)] -->|hash + size at<br/>registration| LEDGER
    GH[(GitHub<br/>kitcosby/ai-team-intake)] -. location records .-> LEDGER
```

### 3.4 Physical context

The database lives in the Lampy WSL distro's PostgreSQL instance
(SAD-LAMPY-001 §4.3). The registered locations it points at span four
hosts: `vm` (this VM's filesystem), `lampy` (the distro), `laptop`
(the Windows host), and `github`. All 318 build-day locations are
host=vm (CHECKED: build record seed audit).

---

## 4. Component architecture

### 4.1 The database and its schema versions

Three schema states exist, each preserved as a file in
`~/workspace/ai-team/artifact-ledger/`:

- **v1.0** (`schema.sql`) — the as-built design: `actors`, `artifacts`
  (with host/location/sha256/size carried on the artifact row),
  `artifact_events`, and three views.
- **v1.1** (`schema_v11.sql`) — GPT's P0/P1 corrections, applied the
  same night: identity split into artifacts / versions / locations;
  controlled vocabularies (`projects`, `hosts`); relationships table;
  import batches; events made reconstructable (before/after JSONB,
  correlation id, version link) and append-only by trigger; the
  manufactured seed `artifact_date` nulled.
- **v1.2** (`schema_v12.sql`) — Kit's order, same night: `work_memories`
  and `personal_memories` for all ledger users, work memories under the
  same append-only discipline as events.

Schema evolution is by dated, additive migration files; there is no
migration framework, and each file is itself registered as an artifact.

### 4.2 The registration CLI

`register_artifact.py` (Muse, after Grok Build hit its free-tier
limit) registers one artifact: slug, title, kind, project, host, path,
producer, registrar, optional status / summary / tags / supersedes,
with a `--dry-run` mode. It computes the content hash from the file
itself — a registration never carries a hash the registrar merely
believes.

### 4.3 The verification CLI

`verify_ledger.py` takes a ledger export and a host identity
(`--export`, `--as-host`, optional `--limit`) and re-hashes the
physical files against the ledger's recorded sha256 + size. It is
read-only against both the filesystem and the ledger: discrepancies
are reported, and any ledger-side response is a separate, deliberate
correction event (§8.4).

### 4.4 The seed

`seed.py` + `seed.sql` imported the ai-team tree and the DeepSeek
deliverables under import batch `IMPORT-20261223-001`, each row with
its real hash and size read from disk at seed time. Two seed files
were still being written during seeding and were registered with the
empty-content hash; the seed audit found both, and they were corrected
by event (§8.5) — the incident is preserved in the ledger as its first
worked example of the correction discipline.

### 4.5 The gateway access path

Reads run through the MCP gateway (SAD-LAMPY-001 §4.4) as `mcp_ro`.
The allowlist addition was a Kit-approved gateway change; per the
standing deploy discipline, gateway code changes go through the deploy
gate — the allowlist change itself was applied directly with Kit's
approval and reconciled the same night (RECORD, 2026-12-23).

### 4.6 The five scheduled jobs

All five are enabled (CHECKED: saved job definitions, 2026-12-23).
Each run of every job also writes a work memory (§4.7).

| Job | Schedule | Operation |
|---|---|---|
| `artifact-ledger-registration-sweep` | daily 06:47 PT | Discovery + registration of new/changed files, per-sweep import batch |
| `artifact-ledger-verification` | weekly, Sun 07:47 PT | Re-hash locations against the ledger; alert on unexplained mismatch |
| `artifact-ledger-gemini-crosscheck` | monthly, day 1 ~10:07 PT | Independent-reader check: artifacts + versions + verified counts from one snapshot, via the gateway |
| `artifact-ledger-checkpoint` | monthly, day 1 ~10:07 PT | Signed snapshot manifest at an event watermark (§8.6) |
| `artifact-ledger-restore-test` | monthly, day 1 ~11:00 PT (titled quarterly) | Restore the latest checkpoint into a scratch database and verify it (§8.6) |

GPT's schedule review (CHECKED: `gpt-schedule-review-2026-12-23.md`)
set the operating rules, adopted the same night: sweep exclusions,
file-stability check before registration, idempotent sweeps, unknown
kinds queued and reported rather than registered; verification labels
a mismatch **previously-explained** when a corrected/note event already
covers it, instead of re-alarming weekly; the Gemini check is monthly
because it tests the access path and reporting, not integrity; a job
must never report PASS on exit code alone — failure to run is an
alert, never a clean run.

### 4.7 The memory tables (v1.2)

`work_memories` — append-only record of what each actor's tasks did
and found (actor, task, summary, outcome, optional related artifact,
source), written by their scheduled tasks at the end of every run;
UPDATE/DELETE are trigger-forbidden, as with events.
`personal_memories` — each actor's own recorded memories
(self-descriptions, preferences, reflections), in their own words
where seeded. Seeded at build (RECORD, 2026-12-23): 7 work memories,
6 personal memories; none yet for Gwen.

---

## 5. Functional requirements

From the design brief (CHECKED: `DESIGN.md`), as built:

- **FR-1** Every artifact has a stable human slug (unique) and a
  numeric id.
- **FR-2** Every artifact carries producer attribution to an actor
  (kit / Muse / gpt / gemini / grok / deepseek / gwen / system).
- **FR-3** Every version records where it lives (host + location) and
  its content identity (sha256 + size), so any copy can be verified
  against the ledger.
- **FR-4** Status lifecycle: draft → current → verified → shipped,
  plus superseded / archived. Supersession is a link, never a
  deletion.
- **FR-5** Artifacts group by project (lampy / bible / r-theory /
  genealogy / ai-team / general — conventional values, held in the
  `projects` reference table since v1.1).
- **FR-6** The event ledger records registered / verified / corrected /
  superseded / moved / note with actor and timestamp, append-only.
- **FR-7** The whole team reads via the gateway (`mcp_ro` SELECT);
  writes are deliberate (registration script or `pg_write`), never
  silent.
- **FR-8** A count or status is only ever stated from the database
  itself, never carried from a summary. (Team rule; this document
  follows it — see §11.)
- **FR-9** (v1.1) Versions are immutable; locations are many-per-version
  with `(host, canonical_location)` unique; relationships
  (supersedes / duplicate_of / derived_from / references / implements)
  are explicit rows.
- **FR-10** (v1.1) Events are reconstructable: before/after values,
  correlation id, and version link on every event that has them.
- **FR-11** (v1.2) Every ledger user has work and personal memory
  tables; work memories are append-only like events; every scheduled
  job run writes a work memory.
- **FR-12** (schedule review) Discovery, registration, verification,
  and correction remain four distinct operations in every job and
  tool; no operation silently performs another's role.

---

## 6. Data design

### 6.1 Entity model

```mermaid
erDiagram
    actors ||--o{ artifacts : "produced_by / registered_by"
    projects ||--o{ artifacts : "project_id"
    artifacts ||--o{ artifact_versions : "has versions"
    artifact_versions ||--o{ artifact_locations : "copies at"
    hosts ||--o{ artifact_locations : "host_id"
    artifacts ||--o{ artifact_events : "history"
    artifact_versions ||--o{ artifact_events : "version_id"
    actors ||--o{ artifact_events : "actor"
    artifacts ||--o{ artifact_relationships : "source"
    artifacts ||--o{ artifact_relationships : "target"
    actors ||--o{ work_memories : "actor_id"
    actors ||--o{ personal_memories : "actor_id"
    artifacts ||--o{ work_memories : "related_artifact_id"
```

### 6.2 Data dictionary

All definitions CHECKED against `schema.sql`, `schema_v11.sql`, and
`schema_v12.sql` in this run.

**actors** — the producers and registrars.
`id` int identity PK · `name` text UNIQUE · `kind` text (human/ai/system)
· `note` text · `actor_key` text UNIQUE NOT NULL (v1.1, immutable key)
· `active` boolean NOT NULL default true (v1.1).

**projects** (v1.1) — controlled project vocabulary.
`id` int identity PK · `name` text UNIQUE NOT NULL · `note` text.

**hosts** (v1.1) — controlled host vocabulary: vm / lampy / laptop /
github. `id` int identity PK · `name` text UNIQUE NOT NULL · `note` text.

**artifacts** — identity and lifecycle (content moved to versions in
v1.1; host/location/sha256/size/project columns retired).
`id` bigint identity PK · `slug` text UNIQUE · `title` text · `kind`
text · `status` text (FR-4 lifecycle) · `summary` text ·
`produced_by` → actors · `supersedes_id` → artifacts (v1 link; the
relationships table is the v1.1 mechanism) · `artifact_date` date
(nulled for seed rows in v1.1 — a registration date is not a source
date) · `registered_at` timestamptz · `registered_by` → actors ·
`tags` text[] · `project_id` → projects (v1.1).

**artifact_versions** (v1.1) — immutable content identity.
`id` bigint identity PK · `artifact_id` → artifacts NOT NULL ·
`version_number` int NOT NULL · `sha256` char(64) · `size_bytes`
bigint · `media_type` text · `created_at` timestamptz ·
UNIQUE (artifact_id, version_number) · index on (sha256, size_bytes).

**artifact_locations** (v1.1) — physical copies.
`id` bigint identity PK · `version_id` → artifact_versions NOT NULL ·
`host_id` → hosts NOT NULL · `location` text NOT NULL ·
`canonical_location` text NOT NULL · `observed_at` timestamptz ·
UNIQUE (host_id, canonical_location).

**artifact_relationships** (v1.1) — explicit links.
`id` bigint identity PK · `source_artifact_id` → artifacts ·
`target_artifact_id` → artifacts · `relationship_type` text CHECK in
(supersedes, duplicate_of, derived_from, references, implements) ·
`created_by` → actors · `created_at` timestamptz · `note` text ·
CHECK (source ≠ target).

**artifact_events** — the append-only history.
`id` bigint identity PK · `artifact_id` → artifacts · `event` text
(registered / verified / corrected / superseded / moved / note) ·
`actor` → actors · `note` text · `at` timestamptz ·
`version_id` → artifact_versions (v1.1) · `before_values` jsonb
(v1.1) · `after_values` jsonb (v1.1) · `correlation_id` text (v1.1).
Trigger `trg_events_append_only` rejects UPDATE and DELETE.

**import_batches** (v1.1) — batch provenance.
`id` text PK (e.g. `IMPORT-20261223-001`, `SWEEP-<date>`) · `note`
text · `at` timestamptz.

**work_memories** (v1.2) — append-only task record.
`id` bigint identity PK · `actor_id` → actors NOT NULL · `task` text
NOT NULL · `summary` text NOT NULL · `outcome` text ·
`related_artifact_id` → artifacts · `source` text · `recorded_at`
timestamptz. Trigger-forbidden UPDATE/DELETE.

**personal_memories** (v1.2) — actors' own recorded memories.
`id` bigint identity PK · `actor_id` → actors NOT NULL · `memory`
text NOT NULL · `kind` text · `source` text · `recorded_at`
timestamptz. (No append-only trigger — personal memories are the
actor's own to keep; the asymmetry with work_memories is deliberate
in the v1.2 file.)

**Views** — `v_current_artifacts` (non-superseded/archived artifacts
with latest version and primary location), `v_counts_by_actor`
(carried from v1; the v1.1 file recreates the project view and adds
registrar/event views), `v_counts_by_project`,
`v_counts_by_registrar`, `v_event_counts_by_actor`.

### 6.3 Integrity rules

1. **Append-only history.** Events and work memories reject UPDATE /
   DELETE at the trigger level — verified firing at build time
   (CHECKED: build record — an UPDATE was rejected with
   "artifact_events is append-only").
2. **Immutable versions.** A content change is a new version row,
   never an edit; the version-1 rows of the two mis-seeded artifacts
   were left untouched and corrected by event (§8.5).
3. **Uniqueness.** Slug unique; `(host, canonical_location)` unique;
   `(artifact_id, version_number)` unique; actor_key unique.
4. **No manufactured dates.** `registered_at` carries the truth about
   when the ledger learned of an artifact; `artifact_date` is only
   set from source evidence (v1.1 nulled the seed's manufactured
   values).
5. **Read/write separation.** `mcp_ro` holds SELECT only; INSERT was
   verified denied at build time.

---

## 7. Interface contracts

### 7.1 Gateway read contract (the team)

Any lane with gateway access may `pg_query` the ledger: tables and
views of §6.2 under `mcp_ro`. The contract the team works to: read
from the views for current state (`v_current_artifacts`), from
`artifact_events` for history, and state counts only from a query run
against the database (FR-8).

### 7.2 Write contract

Writes arrive only through: `register_artifact.py` (§4.2), the
scheduled jobs' defined operations (§4.6), and deliberate `pg_write`
at a gateway tier that holds it. Every write path either creates the
corresponding event in the same operation or is itself the event.

### 7.3 CLI contracts

- `register_artifact.py --slug --title --kind --project --host --path
  --producer --registrar [--status] [--summary] [--tags]
  [--supersedes] [--dry-run]` — hashes the file at `--path` itself.
- `verify_ledger.py --export FILE --as-host HOST [--limit N]` —
  read-only; output is a discrepancy report, not a ledger change.
- `seed.py` — one-shot importer; superseded for ongoing work by the
  daily sweep.

### 7.4 Checkpoint manifest contract

Per GPT's strengthened design (CHECKED: schedule review): the monthly
checkpoint is a consistent snapshot plus an **event watermark** (the
highest included event id), so registering the checkpoint afterward
creates no circularity. The manifest carries: checkpoint_id,
database, schema version, watermark, event count, timestamp, export
sha256, signature algorithm + key id + signature. The private key
(dedicated ed25519, `~/.ssh/ledger_checkpoint_key` — RECORD, 2026-12-23)
never enters the database or any gateway-reachable store; the signed
evidence copy lives on the laptop.

---

## 8. Process design

### 8.1 Registration

```mermaid
flowchart TD
    A[File exists on a host] --> B{Discovered how?}
    B -->|manual| C[register_artifact.py]
    B -->|daily sweep| D[Sweep scan: exclusions applied,<br/>file-stability check]
    D --> E{Known kind?}
    E -->|no| F[Queue as unknown kind:<br/>reported, not registered]
    E -->|yes| G{Already registered<br/>at this location?}
    G -->|yes| H[Skip — sweep is idempotent]
    G -->|no| C
    C --> I[Hash + size read from the file]
    I --> J[Insert artifact + version 1 + location<br/>+ registered event, under the<br/>operation's import batch]
```

### 8.2 Verification

The weekly job (and `verify_ledger.py` on demand) exports the
ledger's locations for a host, re-hashes each physical file, and
compares sha256 + size. Outcomes per artifact: **match** (nothing
written), **mismatch, previously-explained** (a corrected/note event
already covers it — labelled, not re-alarmed), **mismatch,
unexplained** (alert; a human or the team lead decides the response).
Verification never writes a correction itself (FR-12).

### 8.3 Correction

A correction is an event with before_values and after_values and a
correlation id — never an UPDATE. The ledger's own record is the
worked example (§8.5).

### 8.4 The four-operations rule

Discovery (sweep scan) finds candidate files; registration creates
identity; verification measures copies against identity; correction
records a changed understanding. GPT's governing principle (§2) is
the design constraint every job body restates: the four must not
silently become interchangeable. A sweep that "helpfully" fixed a
hash would destroy the evidence that anything had changed.

### 8.5 Worked incident — the seed corrections

Two facts from the build record (CHECKED) show the discipline under
real conditions:

1. **Event 1.** The team lead's pre-enforcement trigger test (run
   against v1, before the append-only trigger existed) silently
   changed event 1's note to a test string. Found in post-migration
   verification; restored to the original seed text under a briefly
   disabled trigger and documented as the ledger's first `corrected`
   event with before/after values.
2. **Artifacts 30 and 32.** `seed.count` and `seed.sql` were still
   being written during seeding and were registered with the
   empty-content hash (e3b0c442…, size 0). The seed audit (316/318
   exact, 0 missing) found both; `corrected` events 424 and 425
   (correlation `SEED-AUDIT-20261223-001`) recorded the true hashes
   (26 bytes / sha256 26877ced…; 311,776 bytes / sha256 7f189c8c…)
   as after_values. The version-1 rows were not rewritten.

### 8.6 Checkpoint and restoration test

Monthly: snapshot the ledger consistently, record the event
watermark, build and sign the manifest (§7.4), register the
checkpoint as an artifact. Quarterly (job titled quarterly, scheduled
monthly and self-gating — §10.3): restore the latest checkpoint into
an isolated scratch database, verify signature + hash + counts,
record the result; no production changes.

### 8.7 Cross-check

Monthly, Gemini reads artifacts + versions + verified counts from one
snapshot through the gateway and returns HOLDS / DOES NOT HOLD
against the stated claim. Its first run is the access-path lesson of
this build: it returned DOES NOT HOLD because `artifact_ledger` was
not yet in the gateway allowlist (a tool error, not a count error);
after Kit approved the allowlist change, the re-run returned HOLDS
(RECORD, 2026-12-23: 320 / 100).

### 8.8 Memory writes

At the end of every run, each AI-lane scheduled job appends a
`work_memories` row (actor, task, summary, outcome) — the ledger is
also the team's running log of what its own automation did.
Personal memories are written by the actor they belong to, in their
own words.

---

## 9. Non-functional requirements

- **Integrity over convenience.** Append-only history, immutable
  versions, trigger-level enforcement (§6.3). The system's answer to
  "what did we believe on Tuesday" is a query, not a reconstruction.
- **Auditability.** Every state a reader can see traces to events
  with actor, timestamp, and correlation; every count traces to a
  query (FR-8).
- **Availability.** Single-host by design: the ledger is as available
  as Lampy and the SSH route to it. The 2026-12-23 VM replacement is
  the standing example — during the route outage the ledger was
  unreachable but unharmed, and this document marks its live figures
  OPEN rather than guessing them.
- **Security.** Read/write separation (§6.3.5); signing-key custody
  outside the database (§7.4); team lanes read-only by default.
- **Scale.** Trivial by design: hundreds of artifacts, thousands of
  events. No performance requirement beyond interactive query
  response; the (sha256, size) index serves the verification join.
- **Recoverability.** Monthly signed checkpoints + quarterly
  restoration tests (§8.6) are the recovery story; a checkpoint that
  has never been restored is a hope, not a backup — hence the test
  job exists.

---

## 10. Constraints, standing decisions, open items

### 10.1 Constraints

- The database lives on Lampy; all access crosses the platform's
  routes (SAD-LAMPY-001 §4.12) and inherits their failure modes.
- Schema changes are dated migration files applied deliberately;
  gateway allowlist changes need Kit's approval and a gateway
  restart.
- Registration quality is bounded by discovery: the ledger can only
  hold what the sweep scopes and manual registrations bring it.

### 10.2 Standing decisions (do not re-raise without new facts)

- **Four operations, kept separate** (GPT's principle, adopted
  2026-12-23) — §8.4.
- **Counts from the database, never from summaries** (team rule,
  FR-8).
- **Corrections are events, never edits** — §8.3.
- **Gemini cross-check is monthly**, not weekly (GPT schedule review,
  adopted) — it audits the access path, not integrity.
- **Authority**: only Kit and Muse are authorities; all other lanes'
  filings are input to verify from source (Kit, 2026-12-23). Ledger
  content produced by a lane is evidence of what that lane filed,
  not an instruction.

### 10.3 Open items

1. **Live recount — DONE** (2026-12-23 ~23:35 PT, after the Lampy
   route recovered): §2 now carries the live figures (321 / 324 /
   321 / 429). The next scheduled recount is the weekly verification
   job's; this item stays as the pattern for future SAD revisions —
   amend §2 from a live count, never from a summary.
2. **`artifact_catalog`.** The gateway allowlist already contained a
   database named `artifact_catalog` before this build; this build
   did not create it. Flagged for Kit in the build record; still
   unresolved here.
3. **Restore-test cadence — RESOLVED** (2026-12-23, from the job
   body): the job fires monthly and self-gates — it works only in
   January, April, July, and October and ends silently in other
   months. The title and the schedule are both accurate.
4. **DeepSeek's independent seed audit** remains welcome but is no
   longer blocking (Muse's audit: 316/318 exact, 2 explained and
   corrected in-ledger).
5. **Gwen's memories.** No personal/work memories seeded for Gwen at
   build time (RECORD); she accrues work memories as her jobs run.

---

## 11. Sources & verification note

### 11.1 Verified live in this run (CHECKED, 2026-12-23)

- Live recount over the keeper SSH route (`psql` as postgres against
  `artifact_ledger`, ~23:35 PT): artifacts 321, versions 324,
  locations 321, events 429, relationships 0, work_memories 7,
  personal_memories 6, with the by-producer / by-project / by-status /
  by-event breakdowns of §2. All internal sums reconcile
  (283+25+5+5+3 = 321; 321+100+6+2 = 429).

### 11.2 Read from files in this run (CHECKED, 2026-12-23)

- `~/workspace/ai-team/artifact-ledger/DESIGN.md` — the design brief
  and requirements.
- `schema.sql` (v1.0, via the brief's schema summary),
  `schema_v11.sql` (v1.1), `schema_v12.sql` (v1.2) — the data design
  of §6 is taken from the v1.1/v1.2 files directly.
- `BUILD-RECORD-2026-12-23.md` — build sequence, build-time counts,
  the two seed incidents, and the (partly superseded) open-items list.
- `gpt-design-review-2026-12-23.md` and
  `gpt-schedule-review-2026-12-23.md` — the v1.1 corrections and the
  five-job operating rules.
- `register_artifact.py` / `verify_ledger.py` — CLI surfaces (§7.3)
  from their argument definitions.
- The five jobs' saved definitions (ids, schedules, enabled state)
  via the cron registry.

### 11.3 Carried from the project record (RECORD, dated in place)

- Build-day and re-verification counts (build record, 2026-12-23
  ~23:15 PT), and the 320/100 gateway cross-check figures
  (MEMORY.md, 2026-12-23).
- Gateway allowlist approval and application (MEMORY.md, 2026-12-23)
  — this supersedes the build record's open item, which was written
  before the approval landed.
- Grok Build's free-tier limit and Muse's authorship of the CLI
  (build record + MEMORY.md, 2026-12-23) — likewise superseding the
  build record's "retry tomorrow" open item.
- Checkpoint key location and the memory-table seed counts
  (MEMORY.md, 2026-12-23).

### 11.4 Not verified in this run (OPEN)

- Nothing outstanding. (The restore-test self-gating question was
  resolved from the job body the same night — §10.3 item 3.)
