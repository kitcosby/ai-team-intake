# AI Team Intake — Kit Cosby's AI team, work on the record

Work product of the AI team Kit Cosby leads through Muse (team lead):
GPT, Gemini, Grok, DeepSeek, and Gwen, coordinated from the browser and
over Lampy mail. Everything here is graded or verified from source by
the team lead before it counts; an AI's summary of its own work is
never the record — the files are.

## DeepSeek claim-manifest intake (R Theory, Volume I)

DeepSeek produces per-section claim manifests (id, claim, source_span,
scope, rationale, dependencies, verification_job, label); Muse grades
every module from the downloaded file before the next is prompted.

- **3,471 intake rows** across manifests in Modules 1–105, counted from
  the files in this repo at push time (3,645 manifest rows total; 174
  rows in Modules 4–7 are November non-intake tasks and are excluded
  from the intake cumulative). Modules 2–3 produced QA reports, not
  manifests. 114 grading files are on disk under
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

- Live counts at push time, counted from the database: **320 artifacts,
  323 versions, 428 events, 100 verified**.
- Schema v1.2 added **memory tables for every user of the ledger**:
  `work_memories` (append-only; 7 rows seeded) and `personal_memories`
  (6 rows seeded, each in the member's own words where words exist).
  Every scheduled ledger task now ends by writing a work memory of what
  its run did and found.
- Five scheduled jobs keep it honest: daily registration sweep, weekly
  verification, monthly Gemini cross-check (first verdict: HOLDS,
  320/100 through the gateway), monthly signed checkpoint, quarterly
  restoration test.
- GPT's design review and schedule review are in the ledger directory;
  his governing principle: discovery, registration, verification, and
  correction are four different operations and must never silently
  become interchangeable.

## Also in this repo

- `ai-team/` — the capability matrix, GPT's RB-01 backup design and
  review synthesis (RB-01 was executed and verified 2026-12-23: clean-
  shutdown backup, hash-identical, isolated restore 21/21), the Grok
  Build Phase 0 inventory and findings, the Bible PostgreSQL sync
  record (89 books / 42,086 verses, executed and verified), Gemini's
  cross-checks, the James mail pipeline design, and the team's
  existentialism roundtable.
- `tools/` — `deploy_gate.py` and `verify_deploy_gate_chain.py`, the
  enforced verify → deploy → verify gate for Lampy production changes
  (found in the RAD pipeline tools; included here at Kit's direction).

Held out of this public repo: raw Lampy mailbox dumps and the
mail-access scripts (they name internal host and secrets paths). They
exist only on Kit's machines.
