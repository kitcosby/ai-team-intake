# CEG — Artifact Ledger Verification Verdict

- **System:** Artifact Ledger verification (`verify_ledger.py` and the
  weekly `artifact-ledger-verification` job) — the per-artifact verdict
  when a physical copy is re-hashed against the ledger.
- **Date / status:** 2026-12-23. **CANDIDATE** — design-docs program;
  companion to SAD-LEDGER-001 (§8.2). Not part of the production CEG
  set; no production graph or manifest was touched.
- **Format:** Kit's cause-effect graph discipline
  (`~/workspace/CEG_FORMAT.md`): bifurcated inputs, AND-only rules,
  separate outcome graphs, named constraints (O / I / R / M), one test
  case per surviving combination.
- **Sources:** `~/workspace/ai-team/artifact-ledger/verify_ledger.py`;
  `gpt-schedule-review-2026-12-23.md` (the previously-explained
  labelling rule, adopted 2026-12-23); `BUILD-RECORD-2026-12-23.md`
  (the seed audit: 316 match / 0 missing / 2 mismatch-explained);
  SAD-LEDGER-001 §8.2, §8.4.

## The graph

```
[PAGE]        Artifact Ledger verification — one artifact location per
              evaluation. Inputs are read from the ledger export and
              the filesystem; the output is a verdict only.
              Verification never writes a correction (SAD §8.4).

[INPUTS]      c1 = location : recorded | unrecorded
                   # the ledger holds an artifact_locations row for
                   # this artifact version on this host
              c2 = file     : present | absent
                   # the physical file at the recorded (or candidate)
                   # location
              c3 = content  : match | mismatch
                   # sha256 + size of the file vs the version row.
                   # Only observable when c1=recorded AND c2=present.
              c4 = prior    : none | covered
                   # a corrected or note event already on the artifact
                   # explaining this mismatch (e.g. the seed-audit
                   # corrections, events 424/425)

[CONSTRAINTS] R(c3, c1=recorded AND c2=present)
                   # no content comparison exists without both a
                   # recorded claim and a file to measure
              M(c4=covered, c3=mismatch)
                   # an explanation only has effect against a
                   # mismatch; against a match it is masked (moot)
              I(c1=unrecorded, verification verdict)
                   # an unrecorded file is discovery's input, not a
                   # verification verdict (four-operations rule)

[CAUSES]      a1 = c1=recorded AND c2=present AND c3=match
              a2 = c1=recorded AND c2=absent
              a3 = c1=recorded AND c2=present AND c3=mismatch
                   AND c4=none
              a4 = c1=recorded AND c2=present AND c3=mismatch
                   AND c4=covered
              a5 = c1=unrecorded AND c2=present

[EFFECTS]     e1 = OK — silent, nothing written
              e2 = MISSING — alert (a recorded copy is gone)
              e3 = MISMATCH-EXPLAINED — labelled previously-explained,
                   no alarm, no re-alert on later runs
              e4 = MISMATCH-UNEXPLAINED — alert; response is a human /
                   team-lead decision, never an automatic correction
              e5 = REFER-TO-DISCOVERY — reported to the sweep as an
                   unregistered candidate; verification takes no
                   position on it
```

## Outcome graphs

```
[SUCCESS]     a1 -> e1        (the steady state; 316 of 318 at the
                               2026-12-23 seed audit)
              a4 -> e3        (a mismatch the ledger already explains
                               is information, not an alarm)

[FAIL]        a2 -> e2        (recorded copy absent: the ledger's
                               claim about the world is false)
              a3 -> e4        (content differs and nothing on record
                               explains why: the only verdict that
                               pages a human)

[OUT-OF-SCOPE] a5 -> e5       (verification's honesty boundary: it
                               measures recorded claims; it does not
                               mint new ones)
```

## Test cases (one per surviving combination)

| # | c1 | c2 | c3 | c4 | Verdict | Seed-audit instance |
|---|---|---|---|---|---|---|
| T1 | recorded | present | match | — (masked) | e1 OK | 316 of 318 locations, 2026-12-23 |
| T2 | recorded | present | mismatch | none | e4 MISMATCH-UNEXPLAINED | none at seed audit |
| T3 | recorded | present | mismatch | covered | e3 MISMATCH-EXPLAINED | artifacts 30, 32 after corrected events 424/425 |
| T4 | recorded | absent | — (R) | — | e2 MISSING | none at seed audit (0 missing) |
| T5 | unrecorded | present | — (I) | — | e5 REFER-TO-DISCOVERY | the daily sweep's normal input |
| T6 | unrecorded | absent | — | — | no evaluation | outside the export's scope |

Notes on the graph's two deliberate asymmetries:

- **e3 exists so the system can remember.** Without the covered
  input, artifacts 30 and 32 would re-alarm every weekly run forever
  despite being fully explained on the record. The explanation is
  itself an event, so the label is auditable, not a suppression list.
- **No combination produces a write.** Every verdict is a report or
  an alert. The strongest verification outcome (e4) buys a human
  decision, not an edit — that is the four-operations rule expressed
  as a graph property: there is no path from any input combination
  to a correction.
