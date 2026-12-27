# AI Team Intake — Architecture

> Living document — last full review: 2026-12-27; reviewed HEAD: `564ef206b7479f312ac1eb427401b7a20b9a3c10` (branch `main`). First program-standard architecture doc for this repo, created when Kit added it to the maintained diagram set (2026-12-27). Built bottom-up per program standard: entity/store inventory and ERD first, level-1 DFD built out from the stores, context diagram last. Grounded in the files at the reviewed HEAD; the repo's own `README.md` remains the narrative record and this file renders the same system in context / level-1 DFD / ERD form.

## 1. System overview

This repository is the public, on-the-record work product of the AI team Kit Cosby leads through Muse as team lead: GPT, Gemini, Grok, DeepSeek, and Gwen, coordinated from the browser and over Lampy mail (OBSERVED: `README.md`). Its governing rule: everything here is graded or verified from source by the team lead before it counts; an AI's summary of its own work is never the record — the files are (OBSERVED: `README.md`).

Three subsystems:

- **DeepSeek claim-manifest intake** (`deepseek/`) — the largest part of the repo (331 of 553 files under `deepseek/deliverables/` alone, counted at the reviewed HEAD). DeepSeek produces per-section claim manifests for the R Theory Volume I source text — one JSONL row per claim with id, claim, source_span, scope, rationale, dependencies, verification_job, label — and Muse grades every module from the downloaded file before the next is prompted (OBSERVED: `README.md`, `deepseek/QUEUE.md`). Cumulative intake through Module 124: **3,915 rows** across Modules 1–124 (4,089 manifest rows total; 174 rows in Modules 4–7 are November non-intake tasks and are excluded from the intake cumulative), with 124 module directories and 134 grading files on disk (OBSERVED: `README.md`; `deepseek/state.json` `current_module: 124`; directory counts taken at the reviewed HEAD). Modules 2–3 produced a QA report and an acceptance-test draft, not manifests (OBSERVED: `README.md`, `deepseek/QUEUE.md`). Labels are ASSERTED / INCOMPLETE / STANDARD / DEFINITION / null; source wording "certified" stays ASSERTED in-manifest with "certified" recorded in the rationale — never upgraded (OBSERVED: `README.md`).
- **Team work products** (`ai-team/`) — the capability matrix and lane assignments, the GPT assignment queue, the artifact-ledger design/schemas/tooling, the Bible PostgreSQL sync record and loader, the RB-01 mail-store backup build record, the James mail-pipeline design, and the Muse cognitive-loop survey/CEG research documents (OBSERVED: `ai-team/CAPABILITY_MATRIX.md`, `ai-team/GPT-QUEUE.md`, `ai-team/artifact-ledger/`, `ai-team/bible-pg-sync/`, `ai-team/grok-build-rb01/`, `ai-team/mail-pipeline/PIPELINE.md`, `ai-team/muse-operations/`).
- **Deploy tooling** (`tools/`) — `deploy_gate.py`, the enforced verify → deploy → verify gate for Lampy production changes to the MCP gateway and the Bible app, and `verify_deploy_gate_chain.py`, its independent hash-chain verifier (OBSERVED: `tools/deploy_gate.py` header; the gate originates in the RAD pipeline tools and is included here at Kit's direction, OBSERVED: `README.md`).

Held out of this public repo by design: raw Lampy mailbox dumps, the mail-access scripts, the REQ-001 evidence package (until its fix deploys), and any operational material naming credentials or secrets paths (OBSERVED: `README.md`).

There is no database *in* this repository: its own persistence is files (JSONL manifests, Markdown records, JSON state). The one relational schema it carries — the artifact ledger's — defines a database that lives on Lampy PostgreSQL; the schema files are in-repo deliverables and are modeled in §4.2 (OBSERVED: `ai-team/artifact-ledger/schema.sql`, `schema_v11.sql`, `schema_v12.sql`).

## 2. Context diagram

```mermaid
flowchart LR
    KIT["Kit Cosby - Owner"]
    CLAUDE["Muse - Team lead and grader"]
    DEEPSEEK["DeepSeek - Intake producer, browser chat"]
    GPT["GPT - Design and review lane"]
    GEMINI["Gemini - Cross-check lane"]
    GROK["Grok - Build and programming lane"]
    RSRC["R Theory Volume I source text"]
    LEDGER["Lampy PostgreSQL - artifact_ledger database"]
    LAMPY["Lampy production services - gateway and Bible app"]
    MAIL["Apache James mail - Lampy"]

    KIT -->|"rulings, lane rules, approvals"| SYS
    CLAUDE -->|"module prompts, grading verdicts, repo commits"| SYS
    SYS -->|"graded intake record, team work products"| CLAUDE
    RSRC -->|"source sections for intake"| SYS
    DEEPSEEK -->|"claim manifests, QA and test deliverables"| SYS
    SYS -->|"one module prompt at a time"| DEEPSEEK
    GPT -->|"designs, plans, reviews"| SYS
    GEMINI -->|"cross-checks and inventories"| SYS
    GROK -->|"backup tooling, patches, phase inventories"| SYS
    SYS -->|"registration and verification records"| LEDGER
    LEDGER -->|"ledger counts and verification state"| SYS
    SYS -->|"gated production changes"| LAMPY
    MAIL -->|"lane assignments and reports"| SYS
    SYS -->|"work-memory and report mail"| MAIL

    subgraph SYS["AI Team Intake repository"]
        CORE["Intake lane, team work products, deploy tooling"]
    end
```

## 3. Level-1 DFD

```mermaid
flowchart LR
    KIT["Kit Cosby - Owner"]
    CLAUDE["Muse - Team lead and grader"]
    DEEPSEEK["DeepSeek - Intake producer, browser chat"]
    GPT["GPT - Design and review lane"]
    GEMINI["Gemini - Cross-check lane"]
    GROK["Grok - Build and programming lane"]
    RSRC["R Theory Volume I source text"]
    LEDGER["Lampy PostgreSQL - artifact_ledger database"]
    LAMPY["Lampy production services - gateway and Bible app"]

    D1[("D1 Module queue - deepseek/QUEUE.md")]
    D2[("D2 Lane state - deepseek/state.json")]
    D3[("D3 Source sections and prompts - deepseek/moduleN_source_section.txt, moduleN_prompt.txt")]
    D4[("D4 Claim manifests - deepseek/deliverables/moduleN/manifest.jsonl")]
    D5[("D5 Grading records - deepseek/deliverables/moduleN/grading.md")]
    D6[("D6 Calibration pack - deepseek/calib, deepseek/deliverables/calib")]
    D7[("D7 Count-correction record - deepseek/CUMULATIVE-COUNT-CORRECTION-2026-12-23.md")]
    D8[("D8 Team coordination records - ai-team/CAPABILITY_MATRIX.md, ai-team/GPT-QUEUE.md")]
    D9[("D9 Artifact-ledger design and tooling - ai-team/artifact-ledger")]
    D10[("D10 Infrastructure work records - ai-team/bible-pg-sync, ai-team/grok-build-rb01, ai-team/mail-pipeline")]
    D11[("D11 Research and operations documents - ai-team/muse-operations, cross-checks, roundtable")]
    D12[("D12 Deploy gate tooling - tools/deploy_gate.py, tools/verify_deploy_gate_chain.py")]

    RSRC -->|"next unaudited source section"| P1
    KIT -->|"lane rules and rulings"| P1
    P1["1.0 Prepare and queue modules"] -->|"module entries and statuses"| D1
    P1 -->|"verbatim source section and prompt files"| D3
    P1 -->|"lane status"| D2
    D3 -->|"prompt with source section"| P2
    P2["2.0 Produce claim manifests"] -->|"sent module prompt"| DEEPSEEK
    DEEPSEEK -->|"manifest JSONL and module deliverables"| P2
    P2 -->|"downloaded manifest files"| D4
    D4 -->|"manifest under grade"| P3
    D3 -->|"source section for verbatim diff"| P3
    P3["3.0 Grade deliverables from source"] -->|"grading record with verdict"| D5
    P3 -->|"updated module status and cumulative count"| D2
    P3 -->|"count corrections"| D7
    P3 -->|"graded-pass signal for next module"| P1
    D6 -->|"calibration snippet and expected labels"| P4
    P4["4.0 Calibrate the producer lane"] -->|"calibration runs, outputs, gradings"| D6
    P4 -->|"calibration status"| D2
    CLAUDE -->|"lane assignments"| P5
    GPT -->|"designs, plans, reviews"| P5
    GEMINI -->|"cross-checks"| P5
    GROK -->|"build deliverables"| P5
    P5["5.0 Coordinate team lanes"] -->|"capability matrix and assignment queue"| D8
    P5 -->|"survey and CEG research documents"| D11
    D9 -->|"schemas, register and verify tools"| P6
    P6["6.0 Register and verify artifacts"] -->|"registrations, re-hash verifications"| LEDGER
    LEDGER -->|"ledger counts and verification state"| P6
    P6 -->|"build and verification records"| D9
    P7["7.0 Execute infrastructure work packages"] -->|"sync and backup records, loaders, scripts"| D10
    P7 -->|"sync and backup operations"| LAMPY
    GROK -->|"backup scripts and inventories"| P7
    GPT -->|"sync plan"| P7
    D12 -->|"gate and chain verifier"| P8
    P8["8.0 Gate production deploys"] -->|"verified production changes"| LAMPY
    LAMPY -->|"pre and post-flight server state"| P8
```

Process notes:

- **1.0 Prepare and queue modules** — Muse locates the next unaudited Volume I section in dependency order, saves it verbatim as a source-section file, writes the module prompt, and records the module in the queue with status QUEUED / SENT (OBSERVED: `deepseek/QUEUE.md` module entries).
- **2.0 Produce claim manifests** — DeepSeek sees one module at a time via browser chat and returns a manifest JSONL (some modules return a QA report or test draft instead); only the downloaded file is saved to the deliverables store — worker reproductions in chat prose are never graded (OBSERVED: `deepseek/QUEUE.md` lane rules; `deepseek/deliverables/module106/grading.md` collection note).
- **3.0 Grade deliverables from source** — Muse grades from the downloaded artifact only: verbatim diff against the source section, label fidelity against the source's own status wording (no upgrades; "certified" stays ASSERTED), ID sequence and dependency-reference checks, and tally reconciliation. The verdict (GRADED-PASS / GRADED-FAIL / BLOCKED) and the corrected cumulative count land in the grading record and lane state; the 2026-12-23 count correction (+31 too high from Module 44 onward in chat-reported totals) is the standing example of why file counts govern (OBSERVED: `deepseek/deliverables/module106/grading.md`, `deepseek/CUMULATIVE-COUNT-CORRECTION-2026-12-23.md`, `deepseek/state.json`).
- **4.0 Calibrate the producer lane** — the calibration pack (5-claim snippet, Muse-only ground truth, deterministic checker runs) gates the lane: Module 0 / 0b established verbatim, label, and script-determinism standards before production intake (OBSERVED: `deepseek/calib/ground_truth.json`, `deepseek/deliverables/calib/grading_v3.md`).
- **5.0 Coordinate team lanes** — assignments follow the capability matrix (each AI works the lane its demonstrated strengths fit; Grok Build is the programming lane, GPT design/review only, Gemini bounded cross-checks); GPT assignments are tracked in the GPT queue with the rule that artifacts are pasted into the prompt, never retrieved by GPT (OBSERVED: `ai-team/CAPABILITY_MATRIX.md`, `ai-team/GPT-QUEUE.md`).
- **6.0 Register and verify artifacts** — the ledger tooling in D9 (schema, `register_artifact.py`, `verify_ledger.py`, `seed.py`, backup scripts) operates on the external Lampy `artifact_ledger` database: registration establishes existence and provenance (slug, location, sha256), verification re-hashes the file at its recorded location; the two are never interchangeable (OBSERVED: `README.md`, `ai-team/artifact-ledger/schema.sql`, `ai-team/artifact-ledger/DESIGN.md`). Ledger counts as of 2026-12-26: 385 artifacts / 393 versions / 498 events / 100 verified; `work_memories` 163 rows, `personal_memories` 16 rows (OBSERVED: `README.md`).
- **7.0 Execute infrastructure work packages** — executed-and-verified team work whose records live here: the Bible PostgreSQL sync (89 books / 42,086 verses, 13 checks passing) and the RB-01 mail-store backup (clean-shutdown, hash-identical, restore test 21/21 tables) (OBSERVED: `ai-team/bible-pg-sync/SYNC-RECORD-2026-12-23.md`, `ai-team/grok-build-rb01/RB01-FIRST-BACKUP-RECORD-2026-12-23.md`).
- **8.0 Gate production deploys** — `deploy_gate.py` runs pre-flight battery → atomic swap + restart → post-flight verify for the gateway and Bible app, appending one record per run to its own hash-chained evidence file on Lampy; `verify_deploy_gate_chain.py` re-verifies the chain independently, sharing no code with the gate (OBSERVED: `tools/deploy_gate.py`, `tools/verify_deploy_gate_chain.py` headers).

## 4. ER diagrams

### 4.1 Intake lane (files in `deepseek/`)

```mermaid
erDiagram
    MODULE ||--o{ INTAKE_ROW : "contains"
    INTAKE_ROW ||--o{ ROW_DEPENDENCY : "declares"
    INTAKE_ROW ||--o{ ROW_DEPENDENCY : "is depended on by"
    MODULE ||--o{ GRADING : "is graded by"
    MODULE ||--o{ SOURCE_SECTION : "is prepared from"
    LANE_STATE ||--o{ MODULE : "tracks status of"
    CALIBRATION_PACK ||--o{ GRADING : "calibration gradings"

    MODULE {
        int module_no PK "QUEUE.md section; state.json current_module"
        string section_ref "e.g. Book 2 section 2.IX.G"
        string source_lines "span in source_full.txt"
        string status "QUEUED, SENT, RETURNED, GRADED-PASS, GRADED-FAIL, BLOCKED"
        string chat_url "DeepSeek chat link, recorded in grading"
    }
    INTAKE_ROW {
        string id PK "e.g. vol1-b2-2IXGHIJled-c1"
        int module_no FK "deliverables/moduleN directory"
        string claim "verbatim claim text"
        string source_span "source heading or span"
        string scope "scope statement"
        string rationale "incl. source status wording"
        string verification_job "proposed verification job"
        string label "ASSERTED, INCOMPLETE, STANDARD, DEFINITION, or null"
    }
    ROW_DEPENDENCY {
        string row_id PK,FK "dependent row"
        string depends_on_row_id PK,FK "row it depends on"
    }
    GRADING {
        int module_no PK,FK "one grading file per attempt"
        string attempt PK "grading.md, grading_attempt1.md, ..."
        string verdict "GRADED-PASS or GRADED-FAIL"
        int row_count "rows in the graded file"
        string label_tally "per-label counts from the file"
        string verbatim_result "e.g. 51/51 under stated normalization"
        string manifest_sha256 "sha256 of the graded artifact"
        int cumulative_rows "intake cumulative after this module"
    }
    SOURCE_SECTION {
        int module_no PK,FK "moduleN_source_section.txt"
        string source_file "R Theory Volume I source_full.txt"
        string line_span "verbatim line range"
    }
    LANE_STATE {
        string lane PK "deepseek - state.json singleton"
        int current_module "124 at reviewed HEAD"
        string current_status "latest module verdict summary"
        string calibration_status "GRADED-PASS 2026-11-27"
        int cumulative_rows "3915 through Module 124"
    }
    CALIBRATION_PACK {
        string pack PK "calib - snippet plus ground truth"
        int expected_claims "5"
        string expected_labels "per-claim expected label map"
        string reference_values "numeric reference values, Muse only"
    }
```

Notes:

- The standard row schema above is the Module 8 key set, exact on every row of the later modules (OBSERVED: `deepseek/deliverables/module106/manifest.jsonl`, `module100`, `module124` key sets; grading for Module 106: "keys exactly the Module 8 set in order on every row").
- Module 1 uses an earlier variant schema — `claim_number, verbatim_claim, source_file, proposed_label, proposed_job, label_rationale, dependencies, id` (OBSERVED: `deepseek/deliverables/module1/manifest.jsonl`). The two schemas are not silently merged in this model; the variant is recorded here.
- `dependencies` is a JSON array of row ids inside each manifest row; ROW_DEPENDENCY is its junction expansion. All dependency refs must be row ids — prose dependency refs were a graded defect in Module 9 attempt 1 (OBSERVED: `deepseek/QUEUE.md`, Module 9 entry).
- Split manifests exist (`manifest_part1.jsonl` / `manifest_part2.jsonl`, e.g. Module 10) and are deduplicated by row id at grading time (OBSERVED: `deepseek/QUEUE.md`, Module 8 entry).
- The ground truth in the calibration pack is Muse-only and is never shown to DeepSeek (OBSERVED: `deepseek/QUEUE.md`, Module 0 entry).

### 4.2 Artifact ledger schema (in-repo schema files; database lives on Lampy)

```mermaid
erDiagram
    ACTOR ||--o{ ARTIFACT : "produces"
    ACTOR ||--o{ ARTIFACT : "registers"
    ARTIFACT ||--o{ ARTIFACT_VERSION : "has versions"
    ARTIFACT_VERSION ||--o{ ARTIFACT_LOCATION : "is located at"
    HOST ||--o{ ARTIFACT_LOCATION : "hosts"
    ARTIFACT ||--o{ ARTIFACT_EVENT : "accrues events"
    ACTOR ||--o{ ARTIFACT_EVENT : "acts in"
    ARTIFACT ||--o{ ARTIFACT_RELATIONSHIP : "relates from"
    ARTIFACT ||--o{ ARTIFACT_RELATIONSHIP : "relates to"
    ACTOR ||--o{ WORK_MEMORY : "writes"
    ARTIFACT ||--o{ WORK_MEMORY : "may be related to"
    ACTOR ||--o{ PERSONAL_MEMORY : "records"
    ARTIFACT ||--o{ ARTIFACT : "supersedes"

    ACTOR {
        bigint id PK "identity"
        string name UK "kit, Muse, gpt, gemini, grok, deepseek, gwen, system"
        string kind "human, ai, or system"
    }
    ARTIFACT {
        bigint id PK "identity"
        string slug UK "unique slug"
        string title "not null"
        string kind "document, script, manifest, report, dataset, record, code, data, other"
        string host "vm, lampy, laptop, github"
        string location "not null; unique with host"
        string sha256 "char 64, nullable"
        string status "draft, current, verified, shipped, superseded, archived"
        int produced_by FK "actor id"
        bigint supersedes_id FK "artifact id, nullable"
        int registered_by FK "actor id"
    }
    ARTIFACT_VERSION {
        bigint id PK "identity"
        bigint artifact_id FK "unique with version_number"
        int version_number "unique with artifact_id"
        string sha256 "char 64"
        bigint size_bytes "nullable"
    }
    ARTIFACT_LOCATION {
        bigint id PK "identity"
        bigint version_id FK "artifact_versions id"
        int host_id FK "hosts id; unique with canonical_location"
        string canonical_location "unique with host_id"
    }
    HOST {
        int id PK "identity"
        string name "host name - v1.1"
    }
    ARTIFACT_EVENT {
        bigint id PK "identity"
        bigint artifact_id FK "not null"
        string event "registered, verified, corrected, superseded, moved, note"
        int actor FK "actor id, nullable"
    }
    ARTIFACT_RELATIONSHIP {
        bigint id PK "identity - v1.1"
        bigint artifact_id FK "relationship endpoints in schema_v11.sql"
    }
    WORK_MEMORY {
        bigint id PK "identity"
        int actor_id FK "not null"
        string task "not null"
        string summary "not null"
        string outcome "nullable"
        bigint related_artifact_id FK "nullable"
    }
    PERSONAL_MEMORY {
        bigint id PK "identity"
        int actor_id FK "not null"
        string memory "not null"
        string kind "nullable"
    }
```

Notes:

- Modeled from the in-repo schema files: v1 (`schema.sql`: actors, artifacts, artifact_events), v1.1 (`schema_v11.sql`: projects, hosts, artifact_versions, artifact_locations, artifact_relationships, import_batches), v1.2 (`schema_v12.sql`: work_memories, personal_memories) (OBSERVED: the three schema files). Attribute lists above are the key columns; full DDL is in the schema files.
- `work_memories` is append-only — what the team's recurring processes actually did and found; every scheduled AI-lane job ends by writing one. `personal_memories` holds individual members' own recorded memories. The two are not interchangeable (OBSERVED: `README.md`, `schema_v12.sql` header).
- PROJECT and IMPORT_BATCH entities exist in `schema_v11.sql` but their columns were not individually modeled here; `artifacts.project` is a text column in v1 (OBSERVED: `schema.sql`, `schema_v11.sql` table list). INFERRED: the v1.1 projects table supersedes the v1 text column in the live database — the live Lampy schema was not inspected for this doc.
- This repo does not hold the ledger's data — only its design, schemas, tools, reviews, and records. The database itself is an external entity in §2/§3 (OBSERVED: `README.md` — "built 2026-12-23 in `artifact_ledger` on Lampy").

## 5. Grounding and open items

- OBSERVED: repo layout, file counts, manifest/grading/state formats, queue rules, ledger schemas and counts — all from the files at HEAD `564ef206` as cited inline.
- INFERRED: the v1.1 projects-table supersession note in §4.2; process boundaries in the DFD where a lane's work spans several record files (processes are grouped by the repo's own lane/work-package structure).
- UNVERIFIED: the live Lampy `artifact_ledger` schema and counts beyond the README's 2026-12-26 figures; whether the deploy-gate copy in `tools/` is byte-identical to the rad-pipeline original (the README states it was "found in the RAD pipeline tools; included here at Kit's direction" — no hash comparison was performed for this doc).
- The REQ-001 OAuth fix is built and verified in the development clone and NOT deployed; its evidence package is deliberately absent from this repo until the fix ships (OBSERVED: `README.md`). It is therefore not modeled as a subsystem here.
