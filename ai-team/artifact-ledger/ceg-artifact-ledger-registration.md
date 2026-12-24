# CEG — Artifact Ledger Registration

- **System:** Artifact Ledger registration — the decision, per candidate
  file, of what the ledger does with it. Two entry paths share one
  decision core: the manual CLI (`register_artifact.py`) and the daily
  registration sweep (`artifact-ledger-registration-sweep`).
- **Date / status:** 2026-12-23. **CANDIDATE** — design-docs program;
  companion to SAD-LEDGER-001 (§8.1). Not part of the production CEG
  set; no production graph or manifest was touched.
- **Format:** Kit's cause-effect graph discipline
  (`~/workspace/CEG_FORMAT.md`): bifurcated inputs, AND-only rules,
  separate outcome graphs, named constraints (O / I / R / M / E), one
  test case per surviving combination.
- **Sources:** `~/workspace/ai-team/artifact-ledger/register_artifact.py`
  (read in full); the sweep job's saved body (exclusions, stability
  window, kind map, producer/project conventions, diff rules);
  `gpt-schedule-review-2026-12-23.md`; SAD-LEDGER-001 §8.1, §8.4.

## The graph

```
[PAGE]        Artifact Ledger registration — one candidate file per
              evaluation. The ledger's front door: every artifact,
              version, and location in the system entered through
              this decision or the seed. Registration establishes
              existence and provenance, never correctness — no path
              through this graph produces status 'verified'.

[INPUTS]      c1 = file     : absent | present
                   # the CLI checks os.path.isfile first; the sweep
                   # only walks files that exist
              c2 = excluded : no | yes
                   # sweep-only gate, applied before anything else:
                   # __pycache__, *.pyc, *.tmp, *secret*, *password*,
                   # *credential*, *.pem, *.key, tokens.json
              c3 = stable   : stable | fresh
                   # sweep-only gate: modified within the last
                   # 10 minutes = possibly still being written
              c4 = refs     : valid | invalid
                   # project, host, producer, registrar must already
                   # exist. Lookup failure is an error — "no silent
                   # creation" (register_artifact.py)
              c5 = slug     : new | taken
                   # CLI: a taken slug is a hard rejection ("no
                   # upsert"). Sweep: the slug is derived from the
                   # workspace-relative path, so slug identity IS
                   # location identity — see E below
              c6 = prior    : none | same | changed
                   # sweep-only diff state: no location row for this
                   # file / location whose latest version hash+size
                   # equals the file's / differs from it
              c7 = kind     : known | unknown
                   # sweep kind map: manifest*.jsonl -> manifest;
                   # .py/.sh -> script; .json/.jsonl/.csv -> dataset;
                   # .md/.txt/.pdf -> document; anything else unknown.
                   # CLI: the caller asserts the kind (masked)
              c8 = mode     : live | dry-run
                   # CLI-only: --dry-run prints the would-be
                   # registration and exits 0 before any DB contact
              c9 = supersedes : none | valid | dangling
                   # CLI-only: --supersedes SLUG; the target must
                   # exist or the registration fails whole

[CONSTRAINTS] R(c6, path=sweep)
                   # the diff states exist only where a prior export
                   # was compared; the CLI always creates a new
                   # artifact and lets c5 guard it
              R(c9, path=CLI)
              M(c2, path=CLI)  M(c3, path=CLI)
                   # no exclusion or stability gate on a deliberate
                   # manual registration — the human is the gate
              M(c7, path=CLI)
                   # the CLI takes the caller's kind as given
              M(c8, path=sweep)
              E(c5=taken, c6 in {same, changed})
                   # a taken slug and a diff state cannot co-occur:
                   # on the sweep the slug is derived from the very
                   # location the diff is about; on the CLI there is
                   # no diff. The two guards never fire together
                   # because they guard the same fact on two paths
              O(e2 rides on e1)
                   # a successful superseding registration carries
                   # its supersession writes inside the same
                   # transaction: relationship row, old artifact's
                   # status -> superseded, 'superseded' event on the
                   # old artifact, 'note' event on the new one.
                   # If any step fails, none of it commits

[CAUSES]      a1  = CLI, c1=present, c4=valid, c5=new, c8=live,
                    c9=none
              a2  = a1 with c9=valid
              a3  = CLI, c5=taken
              a4  = CLI, c4=invalid
              a5  = CLI, c1=absent
              a6  = CLI, c9=dangling
              a7  = CLI, c8=dry-run (after hashing; before DB contact)
              a8  = sweep, c2=yes
              a9  = sweep, c2=no, c3=fresh
              a10 = sweep, c2=no, c3=stable, c7=unknown
              a11 = sweep, c2=no, c3=stable, c7=known, c6=none
              a12 = sweep, c6=same
              a13 = sweep, c6=changed
              a14 = sweep, route down (transport failure at export
                    or at write)

[EFFECTS]     e1 = REGISTERED — artifact + version 1 + location +
                   'registered' event, one transaction (sweep adds
                   correlation_id SWEEP-<date>, registrar Muse;
                   producer/project by the sweep's conventions)
              e2 = SUPERSESSION-WRITTEN — the O-constraint bundle on
                   top of e1 (CLI only; the sweep NEVER auto-supersedes)
              e3 = NEW-VERSION — next version row with the new
                   hash/size + its location row + a 'corrected' event
                   carrying before/after {sha256, size_bytes}.
                   Existing version rows are never rewritten
              e4 = SKIPPED — idempotent no-op: a second sweep over an
                   unchanged workspace registers nothing
              e5 = QUEUED — unknown kind: collected for the report,
                   not registered
              e6 = DEFERRED — fresh file left for the next sweep
              e7 = EXCLUDED — silent skip; never reported as a
                   candidate (secrets must not surface even as names
                   in a queue report beyond the sweep's own count)
              e8 = REJECTED — validation failure, exit 1, nothing
                   written: bad path / unknown reference / slug taken
                   / dangling supersedes. The CLI's single transaction
                   means a late failure rolls back the early inserts
              e9 = DRY-RUN — the would-be registration printed
                   (slug, sha256, size, media, status), exit 0,
                   nothing written, no DB contact made
              e10 = TRANSPORT-FAIL — sweep alert and stop (one retry
                   at most); a failed run is an alert, never a
                   clean run, and the work memory records 'fail' —
                   or, if the route is down, the failure report
                   itself notes the unwritten memory
```

## Outcome graphs

```
[SUCCESS]     a1  -> e1         (the plain registration)
              a2  -> e1 + e2    (registration with supersession,
                                 atomic by O)
              a11 -> e1         (the sweep's daily bread)
              a13 -> e3         (a changed file is a new version,
                                 never an edited row)
              a12 -> e4         (idempotency is a success state,
                                 not an error)

[HELD]        a10 -> e5         (unknown kind waits for a human
                                 classification; discovery reports
                                 it, registration refuses it)
              a9  -> e6         (a file still being written is next
                                 sweep's business — the seed's two
                                 empty-hash artifacts, 30 and 32, are
                                 what this gate exists to prevent)
              a8  -> e7         (excluded by name pattern before any
                                 hashing or reporting)

[FAIL]        a3, a4, a5, a6 -> e8
                                (four distinct rejections, one
                                 effect: nothing written, exit 1)
              a7  -> e9         (dry-run is a fail-safe, listed here
                                 because its defining property is
                                 that the database never hears of it)
              a14 -> e10        (transport failure: alert, stop,
                                 never reported as a clean run)
```

## Test cases (one per surviving combination)

| # | Path | Combination | Effect | Instance / note |
|---|---|---|---|---|
| T1 | CLI | file present, refs valid, slug new, live, no supersedes | e1 | the build-day manual registrations |
| T2 | CLI | T1 + supersedes valid | e1 + e2 | relationship row + old status superseded + 2 events, one transaction |
| T3 | CLI | slug taken | e8 | message: "no upsert; register a new version or use a new slug" |
| T4 | CLI | unknown project (or host/actor) | e8 | "no silent creation" |
| T5 | CLI | path not a file | e8 | checked before hashing |
| T6 | CLI | supersedes target missing | e8 | whole registration fails; no partial artifact |
| T7 | CLI | dry-run | e9 | hash computed, DB never contacted (DSN not even read) |
| T8 | sweep | name matches an exclusion pattern | e7 | `*secret*`, `*.key`, tokens.json, … |
| T9 | sweep | modified < 10 min ago | e6 | deferred, not queued, not registered |
| T10 | sweep | extension outside the kind map | e5 | reported as queued candidate |
| T11 | sweep | no location, known kind | e1 | slug from relative path; correlation SWEEP-\<date\> |
| T12 | sweep | location hash = file hash | e4 | second consecutive sweep registers nothing |
| T13 | sweep | location hash ≠ file hash | e3 | new version + corrected event with before/after |
| T14 | sweep | Lampy route down | e10 | alert + stop; work memory 'fail' or noted unwritten |

Notes on the graph's deliberate asymmetries:

- **The CLI trusts, the sweep distrusts.** A human at the CLI is
  their own exclusion and stability gate (M constraints); the
  unattended sweep gets both gates plus the kind map, because
  nobody is watching it decide.
- **No path verifies.** Registration can mint status 'current' (or a
  caller-chosen initial status on the CLI) but 'verified' is
  unreachable from this graph — it belongs to the verification
  graph, and conflating the two is the exact failure GPT's
  four-operations rule names.
- **Changed content is a version, not an edit (a13).** The sweep's
  diff produces the same correction shape the seed audit used by
  hand: a new version row and a corrected event with before/after
  values. History stays append-only even at the front door.
