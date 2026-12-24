# CEG — Artifact Ledger Independent Cross-Check

- **System:** The monthly Gemini cross-check
  (`artifact-ledger-gemini-crosscheck`) — an independent reader
  (Gemini, through the gateway's `pg_query`) is handed a three-number
  claim counted from the database and returns HOLDS / DOES NOT HOLD.
- **Date / status:** 2026-12-23. **CANDIDATE** — design-docs program;
  companion to SAD-LEDGER-001 (§8.7). Not part of the production CEG
  set; no production graph or manifest was touched.
- **Format:** Kit's cause-effect graph discipline
  (`~/workspace/CEG_FORMAT.md`): bifurcated inputs, AND-only rules,
  separate outcome graphs, named constraints, one test case per
  surviving combination.
- **Sources:** the job's saved body (read in full, including the
  standing claim text it sends verbatim); `BUILD-RECORD-2026-12-23.md`
  (the build-day instance); `gpt-schedule-review-2026-12-23.md`
  (monthly, not weekly: this checks the access path and reporting,
  not integrity).

## The graph

```
[PAGE]        Artifact Ledger cross-check — the claim is counted
              from the database in one snapshot by Muse (artifacts
              A, versions V, verified F); Gemini re-counts through
              the gateway as an independent reader and answers in
              the standing form. The check's subject is as much the
              shared surface as the numbers: it proves the team's
              read path returns the ledger's true counts to a lane
              that did not take them on trust.

[INPUTS]      c1 = session : signed-in | signed-out
                   # Gemini in the browser, signed in as Kit, with
                   # the @Lampy connector available. Signed-out is
                   # a run failure, reported and stopped — never a
                   # verdict
              c2 = tool    : answers | errors
                   # the @Lampy pg_query call against
                   # artifact_ledger: returns numbers, or errors
                   # (database not allowlisted, tool unavailable)
              c3 = numbers : equal | differ
                   # Gemini's returned (A, V, F) vs the claim's,
                   # all three, exactly

[CONSTRAINTS] R(c3, c2=answers)
                   # there is no comparison without returned
                   # numbers; an errored tool produces NO verdict,
                   # in either direction
              M(c3, c1=signed-out)
                   # a signed-out session masks everything below it

[CAUSES]      a1 = c1=signed-in, c2=answers, c3=equal
              a2 = c1=signed-in, c2=answers, c3=differ
              a3 = c1=signed-in, c2=errors
              a4 = c1=signed-out

[EFFECTS]     e1 = HOLDS — verdict recorded as a 'note' event
                   (actor: gemini) on the build-record artifact
                   with the claim and returned numbers; work
                   memory outcome 'holds'; one-line report
              e2 = DOES NOT HOLD — the same record, outcome
                   'does-not-hold', full report: the shared surface
                   and the database disagree, and which side is
                   wrong is the next investigation, not something
                   the verdict itself decides
              e3 = NO-VERDICT — access-path finding: the reader
                   could not read. Work memory outcome 'fail'
                   (actor: Muse when no verdict was reached);
                   full alert report. Not a clean run, and — this
                   is the graph's point — not DOES NOT HOLD either
```

## Outcome graphs

```
[SUCCESS]     a1 -> e1

[FAIL]        a2 -> e2   (a real disagreement: investigated, not
                          rounded to a pass)
              a3 -> e3   (the tool errored: the finding is about
                          the access path, recorded as such)
              a4 -> e3   (session failure: reported as the run's
                          failure, never dressed as a verdict)
```

## Test cases

| # | Combination | Effect | Instance |
|---|---|---|---|
| T1 | signed-in, tool answers, numbers equal | e1 HOLDS | 2026-12-23 re-run after the allowlist opened: claim 320 / 100 — HOLDS |
| T2 | signed-in, tool answers, any number differs | e2 DOES NOT HOLD | none yet |
| T3 | signed-in, tool errors | e3 NO-VERDICT | 2026-12-23 first run — see note |
| T4 | signed-out | e3 NO-VERDICT (run failure) | none yet |

**Note on T3 — the build-day lesson this graph exists to keep.**
Gemini's first cross-check (2026-12-23) errored because
`artifact_ledger` was not yet in the gateway allowlist, and the
result was reported at the time as DOES NOT HOLD. The numbers were
never wrong; the reader could not read. Collapsing a3 into e2 makes
an access-path failure indistinguishable from a data disagreement —
two findings with opposite remedies (open the allowlist vs audit
the counts). The standing job body already separates them ("stop on
any tool error and say so"); this graph makes the separation a
named effect so no future report can merge them again.
