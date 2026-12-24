# CEG — Artifact Ledger Checkpoint & Restoration Test

- **System:** The Artifact Ledger's recovery story: the monthly
  signed checkpoint (`artifact-ledger-checkpoint`) and the quarterly
  restoration test (`artifact-ledger-restore-test`).
- **Date / status:** 2026-12-23. **CANDIDATE** — design-docs program;
  companion to SAD-LEDGER-001 (§7.4, §8.6). Not part of the
  production CEG set; no production graph or manifest was touched.
- **Format:** Kit's cause-effect graph discipline
  (`~/workspace/CEG_FORMAT.md`): bifurcated inputs, AND-only rules,
  separate outcome graphs, named constraints, one test case per
  surviving combination.
- **Sources:** the two jobs' saved bodies (read in full);
  `gpt-schedule-review-2026-12-23.md` (the watermark design and the
  restoration test were GPT's strengthening additions, adopted
  2026-12-23); SAD-LEDGER-001 §7.4.

## Page 1 — the monthly checkpoint

```
[PAGE]        Monthly signed checkpoint — a consistent snapshot of
              artifact_ledger, bound to an event watermark, signed
              with a key that lives outside the system it protects.

[INPUTS]      c1 = route    : up | down
              c2 = snapshot : stable | moved
                   # whether the event watermark (max
                   # artifact_events.id) moved while pg_dump ran.
                   # Counts are read in the same snapshot; if the
                   # watermark moved, the post-dump watermark is
                   # used and the manifest says so
              c3 = dump     : ok | failed
              c4 = sigcheck : verifies | fails
                   # the signature is verified ON LAMPY, with the
                   # public key, after the copy arrives — the copy
                   # is what is being trusted, so the copy is what
                   # gets verified

[CONSTRAINTS] O(registration after watermark)
                   # the checkpoint's own registration event is
                   # written AFTER the watermark it records, so it
                   # belongs to next month's checkpoint. The
                   # checkpoint never has to describe itself —
                   # no circularity
              I(key, database)
                   # the private key (~/.ssh/ledger_checkpoint_key,
                   # ed25519, fingerprint SHA256:fnpTCxt+…) is never
                   # in the database, the export, or any
                   # gateway-reachable store; it is never registered
                   # as an artifact

[CAUSES]      a1 = c1=up, c3=ok, c4=verifies (c2 either)
              a2 = c1=down
              a3 = c1=up, c3=failed
              a4 = c1=up, c3=ok, c4=fails

[EFFECTS]     e1 = CHECKPOINT-REGISTERED — dump + manifest.json +
                   manifest.json.sig copied to
                   /root/ledger-checkpoints/<checkpoint_id>/ on
                   Lampy; checkpoint registered as an artifact
                   (slug ai-team/artifact-ledger/checkpoints/<id>,
                   producer/registrar 'system') after the watermark;
                   work memory written; one-line report
              e2 = ALERT — full failure report; a failed checkpoint
                   is never a clean run. One retry at most
```

```
[SUCCESS]     a1 -> e1   (c2=moved is still success: the manifest
                          carries the post-dump watermark and says
                          so — the honesty is in the manifest, not
                          in pretending the ledger stood still)

[FAIL]        a2, a3, a4 -> e2
                         (a4 is the grave one: a signed manifest
                         that does not verify on the far side means
                         the evidence chain itself is broken)
```

## Page 2 — the quarterly restoration test

```
[PAGE]        Quarterly restoration test — the checkpoint is only a
              backup once it has been restored. The job fires
              monthly and self-gates: it works only in January,
              April, July, and October.

[INPUTS]      c1 = month    : quarter | other
              c2 = sigcheck : verifies | fails
                   # verified on this VM against the checkpoint
                   # key's public half before anything is restored
              c3 = dumphash : match | mismatch
                   # the dump's sha256 vs the manifest's
                   # export_sha256
              c4 = counts   : match | mismatch
                   # restored artifact count, version count, event
                   # count, and max event id vs the manifest's
                   # counts and watermark

[CONSTRAINTS] R(c2..c4, c1=quarter)
                   # outside a quarter month there is nothing to
                   # evaluate — the job ends silently at once
              I(restore target, live database)
                   # the restore goes into a scratch database
                   # (artifact_ledger_restore_test), dropped after.
                   # The live artifact_ledger is never a restore
                   # target; the only live write is the result
                   # 'note' event on the checkpoint's artifact

[CAUSES]      a1 = c1=other
              a2 = c1=quarter, c2=fails
              a3 = c1=quarter, c2=verifies, c3=mismatch
              a4 = c1=quarter, c2=verifies, c3=match, c4=mismatch
              a5 = c1=quarter, c2=verifies, c3=match, c4=match

[EFFECTS]     e1 = SILENT-END — no work, no report, no memory row
                   beyond the run's own standing obligations
              e2 = PASS — 'note' event on the checkpoint artifact
                   with the restored counts, work memory 'pass',
                   one-line report, scratch database dropped
              e3 = FAIL-ALERT — full report; the result is recorded
                   the same way (a failed restore test is a finding
                   about the recovery story, and findings are
                   recorded, not softened). Signature failure stops
                   the run before any restore is attempted
```

```
[SUCCESS]     a5 -> e2
              a1 -> e1   (the gate working is a success state:
                          eleven months a year this job's correct
                          output is silence)

[FAIL]        a2 -> e3   (stop before restore: unverifiable
                          evidence is not restored, it is reported)
              a3 -> e3   (the dump on disk is not the dump that
                          was signed)
              a4 -> e3   (the restore succeeded mechanically and
                          still is not the ledger that was
                          checkpointed — the subtlest failure, and
                          the one this test exists to catch)
```

## Test cases

| # | Page | Combination | Effect |
|---|---|---|---|
| T1 | checkpoint | route up, dump ok, watermark stable, sig verifies on Lampy | e1 |
| T2 | checkpoint | watermark moved during dump, rest ok | e1, manifest states post-dump watermark |
| T3 | checkpoint | route down | e2, one retry at most |
| T4 | checkpoint | dump failed | e2 |
| T5 | checkpoint | signature fails verification on Lampy | e2 |
| T6 | restore | February (non-quarter month) | e1 silent-end |
| T7 | restore | quarter month, signature fails | e3, stop before restore |
| T8 | restore | signature ok, dump hash mismatch | e3 |
| T9 | restore | hash ok, restored counts ≠ manifest | e3 |
| T10 | restore | all match | e2 PASS, note event + memory + scratch dropped |

No run of either job has executed yet — the first checkpoint fires
2027-01-01. Every test case above is therefore a design case, stated
from the job bodies, not a run record; the first January runs turn
T1 and T6/T10 into instances or findings.
