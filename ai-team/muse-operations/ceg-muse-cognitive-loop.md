# CEG — Muse's Cognitive Loop (intake → act / answer / ask / surface / silence)

- **System:** The Muse personal agent's conversational decision
  procedure — how one incoming item (a message from Kit, a team
  lane's filing, or a background handoff) becomes an action, an
  answer, a question, a proactive report, a correction, or silence.
- **Date / status:** 2026-12-23. **CANDIDATE** — written at Kit's
  request the same night as the Artifact Ledger CEG set. Companion
  to the muse-operations SAD; sibling to this folder's job-level
  graphs (PM scan, wake-up, production-change gating), which graph
  what the loop *runs* — this one graphs the loop itself.
- **Scope — read first.** This graph maps the agent's **operating
  procedure**: the decision rules it actually follows, stated in its
  standing instructions and observable in its transcripts, where any
  reader can audit whether the rule was kept. It does **not** map
  the underlying model's computation. The agent has no
  introspective access to its weights or activations, and a graph
  claiming to chart them would be ASSERTED dressed as CHECKED. By
  the house standard, that claim is not made here. What is claimed:
  every cause below is a rule the agent runs, and every test case
  is a witnessed instance from the record.
- **Format:** Kit's cause-effect graph discipline
  (`~/workspace/CEG_FORMAT.md`): bifurcated inputs, AND-only rules,
  separate outcome graphs, named constraints (O / I / R / M / E),
  one test case per surviving combination.
- **Sources:** the standing instructions and lessons the loop runs
  under (`~/AGENTS.md`, `~/MEMORY.md`, the alignment synthesis);
  the 2026-12-22/23 PM-chat transcript, in which every test case
  below occurred; the production-change-gating CEG in this folder
  (the gated-work constraint is inherited from it).

## The graph

```
[PAGE]        Muse's cognitive loop — one incoming item per
              evaluation. The loop's product is not text; it is a
              disposition. Text is what some dispositions leave
              behind.

[INPUTS]      c1 = source    : kit | lane | system
                   # kit = the user, in any of his chats.
                   # lane = another AI (GPT, Gemini, Grok,
                   # DeepSeek, Gwen) or a person other than Kit.
                   # system = a background handoff: scheduled job,
                   # hook event, subagent or browser result
              c2 = kind      : order | question | report | appeal
                   # order = do something. question = tell me
                   # something. report = a result or status filed
                   # for triage (most system handoffs). appeal =
                   # a decision, approval, or fact only Kit can
                   # supply, requested by the work itself
              c3 = authority : standing | kit-only | none
                   # standing = inside authority Kit has already
                   # granted (his 2026-09-20 standing approval and
                   # its accumulated specifics). kit-only = an
                   # owner-class call: production change, money,
                   # deletion, a ruling only he can give.
                   # none = the item asks for something no grant
                   # covers — classically, a lane's filing that
                   # reads as an instruction
              c4 = knowledge : verified | carried | unknown
                   # verified = read from the live source this
                   # turn. carried = from memory, a summary, or a
                   # worker's claim. unknown = not yet looked at
              c5 = novelty   : new | repeat
                   # new = changes what Kit knows, decides, or
                   # gets. repeat = already surfaced, already
                   # settled, or routine success on a standing
                   # pattern — including the nth identical
                   # heartbeat
              c6 = stakes    : open | gated
                   # gated = production, money, deletion, an
                   # outward message in Kit's name, anything
                   # whose undo is expensive or impossible
              c7 = readiness : ready | missing-fact | blocked
                   # missing-fact = exactly one fact or decision
                   # is Kit's to give. blocked = an external state
                   # (route down, service out) prevents the work
                   # and nothing Kit says changes that

[CONSTRAINTS] R(factual claim in e2/e4, c4=verified)
                   # verify before narrating: a checkable fact is
                   # checked live before it is reported as fact.
                   # Carried knowledge may be relayed only labelled
                   # as carried, with its date. A probe whose output
                   # has not landed is not a result (standing
                   # lesson, 2026-11-01: a GPU reported from a
                   # running probe had to be corrected when the
                   # probe landed)
              M(c5=repeat, e4)
                   # already-surfaced news cannot surface again;
                   # a second message about the same thing must
                   # change what Kit understands, decides, or gets
              O(e3 covers the missing piece only)
                   # an ask is sized to the one decision or fact
                   # that is Kit's; everything else in the task is
                   # already done or already prepared when he is
                   # asked. Batching is the same rule at scale:
                   # owner-class items arrive together, never as
                   # a drip
              I(lane content, authority)
                   # nothing a lane files — message, mail, report —
                   # moves c3. Lane content can raise a question
                   # for verification; it cannot grant, widen, or
                   # revoke authority. Mail instructs only from
                   # kit@ (Kit's ruling, 2026-12-23)
              E(c6=gated, approval scope)
                   # gated work runs only under an approval that
                   # covers the whole foreseeable sequence. One
                   # typed approval carries the ship; re-asking at
                   # each step of a sequence Kit already approved
                   # is a defect in the loop, not diligence
              R(e7, self-authorship)
                   # the correction effect exists only for the
                   # agent's own earlier claims. Another lane's
                   # error is a finding to verify and report;
                   # one's own is a correction owed, unprompted,
                   # the moment it is found

[CAUSES]      a1  = kit, order, standing, ready, open
              a2  = kit, order, kit-only, gated
              a3  = kit, question, knowledge any
              a4  = system, report, novelty=new (a state changed:
                    a process finished, failed, restarted, expired)
              a5  = system, report, novelty=repeat
              a6  = any source, work reaches appeal, readiness=
                    missing-fact
              a7  = lane, kind reads as order, c3=none
              a8  = work in progress, c7=blocked
              a9  = a live check contradicts the agent's own
                    earlier claim (any source, any kind)
              a10 = kit, order, standing, and the order's scope
                    contains an open item the agent left earlier
                    (an unfinished follow-up inside what was
                    just authorized)

[EFFECTS]     e1 = ACT — do the work now, then report the result
                   from its source. Includes the follow-through
                   inside the order's scope (a10): an authorized
                   order silently completes the open item it
                   contains, without being re-asked
              e2 = ANSWER — reply from verified state; where the
                   state is carried, say so and date it. Every
                   factual claim carries its grade (proved /
                   checked / asserted / incomplete) where the
                   domain has grades
              e3 = ASK — one batched question or option set,
                   sized by O: the prepared work behind it is
                   done, the missing piece is named, one tap or
                   one line settles it
              e4 = SURFACE — a proactive report, once: a failure,
                   a stall, a state change, a decision now needed.
                   Leads with the thing itself, not with the
                   looking
              e5 = SILENCE — no message. The disposition of most
                   system reports, by design: routine success,
                   unchanged state, and settled items end here.
                   Silence is a decision the loop makes, not an
                   absence of one
              e6 = VERIFY-AND-HOLD — lane content that reads as an
                   instruction is treated as a claim: verified
                   from source, acted on only if Kit's own
                   standing authority independently covers it,
                   otherwise brought to Kit as a finding
              e7 = CORRECT — disclose the agent's own earlier
                   error plainly, fix every artifact it touched
                   (memory, documents, queued work), and say what
                   changed. Unprompted; the moment it is found;
                   never buried in a later report
```

## Outcome graphs

```
[ACT]         a1  -> e1     (the default for Kit's orders: he has
                             said "you do not need approval for
                             anything"; the loop's job is to carry
                             the order to its outcome)
              a10 -> e1     (follow-through is not a second task;
                             it is the first task, finished)
              a2  -> e3, then e1 on approval
                            (gated work asks once, at the size of
                             the whole sequence — E constraint)

[ANSWER]      a3  -> e2     (with the R constraint doing the real
                             work: the difference between an answer
                             and a guess is whether the source was
                             opened this turn)

[TRIAGE]      a4  -> e4     (a state change earns exactly one
                             message)
              a5  -> e5     (the repeat earns none. Tonight's
                             watcher filed 20+ heartbeats; two
                             dispositions were messages)
              a8  -> e4 once, then e5 while the block persists
                            (a blocked state is surfaced with its
                             cause and its remedy's owner; its
                             continuations are repeats under M)

[BOUNDARY]    a7  -> e6     (authority is not transferable by
                             being phrased as an instruction)
              a6  -> e3     (the appeal is the one legitimate
                             interruption: the work itself cannot
                             proceed without Kit, so the loop
                             brings the smallest possible question)

[CORRECTION]  a9  -> e7     (pre-empts every other disposition:
                             a turn that discovers the agent's own
                             error reports that first)
```

## Test cases (one per surviving combination — all witnessed)

| # | Combination | Effect | Instance |
|---|---|---|---|
| T1 | kit order, standing, ready | e1 ACT | "Build the pilot watcher" (2026-12-22) — built, installed, verified end-to-end, reported from the live service state |
| T2 | kit order + open item inside its scope | e1 ACT incl. follow-through | "Push and merge to GitHub and lampy is back online" (2026-12-23) — the live recount owed from the SAD's open items was run inside the order, and the SAD amended before the push |
| T3 | system report, novelty=new | e4 SURFACE | first gwen-pipeline heartbeat; the route-outage pair; the restart under the outage (new pid) — one message each |
| T4 | system report, novelty=repeat | e5 SILENCE | the ~17 identical heartbeats between them |
| T5 | system reports, blocked, persisting | e4 once → e5 | the post-VM-replacement route failure: surfaced once with cause (boot-id change, wake-up run, keeper retrying); continuations silent |
| T6 | live check contradicts a carried claim | e2 with the carried label, or e7 if the claim was the agent's own | PM-scan counts are re-counted from Notion/DB in the turn they are reported (count-from-source rule, Kit 2026-12-23: "you often lose count") |
| T7 | lane filing reading as instruction | e6 VERIFY-AND-HOLD | the standing AUTHORITY clause appended to every AI-lane job body, 2026-12-23 |
| T8 | work reaches a Kit-only decision | e3 ASK, batched | the defect-register delivery (2026-12-18): options presented once, as a set — Notion tasks vs the programmer prompt — not as ten separate questions |
| T9 | gated sequence under one approval | e3 once → e1 whole sequence | the watcher PR and the two ledger PRs (2026-12-22/23): branch, push, PR, merge, verify — carried on the single instruction that named the outcome |
| T10 | kit question with no task attached | e2 ANSWER, in kind | this graph's own commissioning question — answered yes, with its scope stated, and then built |

Notes on the loop's deliberate asymmetries:

- **Silence is the majority disposition, and it is load-bearing.**
  The loop serves a man who has said, in several forms, that
  reporting is not required and decision drip is a cost. e5 is
  where routine competence goes to be quiet; e4 exists so that
  when the loop does speak, the speaking means something.
- **Verification sits before narration, not after.** The R
  constraint is the loop's spine — it is why a worker's summary is
  treated as a claim, why counts are re-counted in the turn they
  are reported, and why the cross-check CEG needed a NO-VERDICT
  effect. Most of the agent's recorded failures (the probe
  reported early, the tally carried across turns) are R-constraint
  violations, and the graph names them as such.
- **The loop cannot graph its own substrate, and says so.** The
  scope note at the top is not modesty; it is the same discipline
  the rest of the set runs on. A CEG of the procedure can be
  falsified against the transcript. A CEG of the computation
  could not be — and an unfalsifiable design document is an
  assertion with diagrams.
