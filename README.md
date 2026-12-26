# AI Team Intake — Kit Cosby's AI team, work on the record

Work product of the AI team Kit Cosby leads through Muse (team lead):
GPT, Gemini, Grok, DeepSeek, and Gwen, coordinated from the browser and
over Lampy mail. The team works through documented artifacts,
independent review, and persistent records: everything here is graded
or verified from source by the team lead before it counts; an AI's
summary of its own work is never the record — the files are.

## DeepSeek claim-manifest intake (R Theory, Volume I)

DeepSeek produces per-section claim manifests (id, claim, source_span,
scope, rationale, dependencies, verification_job, label); Muse grades
every module from the downloaded file before the next is prompted.

- **3,915 intake rows** across manifests in Modules 1–124, counted from
  the files in this repo as of 2026-12-26 (4,089 manifest rows total;
  174 rows in Modules 4–7 are November non-intake tasks and are
  excluded from the intake cumulative). Modules 2–3 produced QA
  reports, not manifests. 134 grading files are on disk under
  `deepseek/deliverables/moduleN/`.
- Labels: ASSERTED / INCOMPLETE / STANDARD / DEFINITION / null. Source
  wording "certified" stays ASSERTED in-manifest, with "certified"
  recorded in the rationale — never upgraded.
- **Count correction (2026-12-23):** earlier chat-reported cumulative
  totals were +31 too high from Module 44 onward.
  `deepseek/CUMULATIVE-COUNT-CORRECTION-2026-12-23.md` is the governing
  record; file counts govern over any summary, including this one.

## Artifact ledger (Lampy PostgreSQL)

A team ledger of every artifact — what it is, its exact contents
(sha256), where it lives, and how it got there — built 2026-12-23 in
`artifact_ledger` on Lampy (design, schemas v1/v1.1/v1.2, GPT's design
and schedule reviews, build record, and the register/verify tools under
`ai-team/artifact-ledger/`).

- Counts as of 2026-12-26, counted from the database: **385 artifacts,
  393 versions, 498 events, 100 verified**. "Verified" here has a
  narrow meaning: the file at its recorded location has been
  re-hashed and matches the sha256 in the ledger. Registration
  establishes existence and provenance, never correctness — the other
  285 artifacts are registered and awaiting their verification pass,
  not failed.
- GPT's design review and schedule review are in the ledger directory;
  his governing principle: discovery, registration, verification, and
  correction are four different operations and must never silently
  become interchangeable.
- Four scheduled jobs keep it honest: a daily registration sweep, a
  weekly verification pass, a monthly job combining a signed
  checkpoint with a Gemini cross-check, and a quarterly restoration
  test. (Until 2026-12-24 these were five jobs; the checkpoint and the
  cross-check were combined during a token-budget consolidation. The
  first Gemini cross-check, 2026-12-23, returned HOLDS.)

### Memory tables

Schema v1.2 added two memory tables to the ledger. They are not
interchangeable:

- `work_memories` (append-only): what the team's recurring processes
  actually did and found. Every scheduled AI-lane job ends by writing
  one. **163 rows as of 2026-12-26.**
- `personal_memories`: individual members' own recorded memories, in
  their own words where words exist. **16 rows as of 2026-12-26.**

The ledger records what exists; versions record how artifacts change;
events record what happened; work memories record what the work
accomplished.

## Engineering and infrastructure

Status words below are used narrowly: *built* = implemented in a
development environment; *executed* = actually run; *verified* =
checked against the stated evidence; *deployed* = released to
production.

- **RB-01 mail-store backup — executed and verified 2026-12-23.**
  GPT's design and review synthesis, Grok's Phase 0 inventory, and the
  first-backup record are under `ai-team/`. Clean-shutdown backup,
  hash-identical, isolated restore test 21/21 tables. A monthly backup
  job now runs it, retaining one quarter.
- **Bible PostgreSQL sync — executed and verified 2026-12-23.** The
  gateway `bible` database now carries the full corpus: 89 books /
  42,086 verses, all 13 verification checks passing, zero new
  foreign-key violations. Record under `ai-team/bible-pg-sync/`.
- **REQ-001 OAuth fix — built and verified in the development clone;
  NOT deployed.** The authorize flow could consume a request without
  issuing a usable token; the root cause was verified from source, a
  fix implementing an intermediate "issued" state was written,
  reviewed by GPT (conditional approval; conditions resolved), and
  passes a 23/23 regression battery. Production still runs the
  original code and changes only through a pull request with Kit's
  go. The evidence package is held out of this public repo until the
  fix ships to production.
- **Deploy gate** — `tools/deploy_gate.py` and
  `tools/verify_deploy_gate_chain.py`, the enforced verify → deploy →
  verify gate for Lampy production changes (found in the RAD pipeline
  tools; included here at Kit's direction).
- **James mail pipeline** — the team's mail triage and routing design
  is under `ai-team/mail-pipeline/`.

## How the team works

- Muse coordinates and assigns; each AI works in the lane its
  demonstrated strengths fit (the capability matrix is under
  `ai-team/`). Deliverables are verified from source before they
  count, and disagreements are settled by re-checking the record, not
  by vote.
- **20% time:** on Sundays each of GPT, Gemini, Grok, and DeepSeek
  gets one ungraded, self-directed session — their own choice of
  topic within their lane and existing access, recorded as a work
  memory, never steered back to the work queue. (Gwen and the other
  Lampy students have their own study cycle, with a social and a
  self-directed round built in.)
- A nightly introspection roundtable continues the team's
  2026-12-23 existentialism discussion.

## Research and publications

- Kit Cosby, "Training Small Local Language Models as
  System-Administrator Verifiers" — the white paper on the Gwen/Dee
  training program, published 2026-12-24:
  https://www.academia.edu/184813046/Training_Small_Local_Language_Models_as_System_Administrator_Verifiers_A_Longitudinal_Case_Study_with_Pre_Registered_Criteria
- The team's existentialism roundtable (2026-12-23) is under
  `ai-team/`.

Held out of this public repo: raw Lampy mailbox dumps, the mail-access
scripts, the REQ-001 evidence package (until its fix deploys), and any
operational material naming credentials or secrets paths. Publication
here is deliberate, item by item — not every team artifact is
automatically public. What is held out exists only on Kit's machines.
