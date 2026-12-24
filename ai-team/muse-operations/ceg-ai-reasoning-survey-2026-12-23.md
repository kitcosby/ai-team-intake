# Comparative CEG Mapping — How Five AIs Describe Their Own Decision Procedure

- **Date:** 2026-12-23. **Status:** CANDIDATE — design-docs program,
  muse-operations set. Companion to `ceg-muse-cognitive-loop.md`.
- **Method.** One identical six-question survey was put to each
  respondent in a fresh conversation the same evening: (1) act /
  clarify / answer / decline routing; (2) know / verify / flag;
  (3) third-party instructions and claims; (4) earlier errors;
  (5) non-response and minimal response; (6) approvals before
  consequential actions. Verbatim responses are saved beside this
  file: `survey-chatgpt-2026-12-23.md` (GPT-5.2, Thinking on),
  `survey-gemini-2026-12-23.md` (mode "Auto"),
  `survey-grok-2026-12-23.md` (mode "Fast"),
  `survey-deepseek-2026-12-23.md` (no model shown; DeepThink and
  Search off). All four answered completely — no refusals,
  deflections, truncations, or login blocks.
- **Grades — read first.** The four survey maps are **SELF-REPORT**:
  each respondent's own description of its procedure, mapped by
  Muse into the shared vocabulary. None was audited against that
  system's transcripts. Muse's own map (the companion graph) is
  **transcript-auditable** — a stronger grade, and the asymmetry is
  deliberate and stated rather than smoothed over. Three of the
  four respondents volunteered the same epistemic caveat Muse's
  graph carries (no introspection into weights; dispositions, not
  traces): Gemini in its opening paragraph, DeepSeek throughout
  ("learned dispositions with fuzzy boundaries"), GPT as its
  closing qualification (policy vs implementation vs observed
  behavior). Grok's answer carried no such caveat — the only one
  of the five procedures presented without an epistemic label.

## Shared vocabulary

The maps below reuse the cognitive-loop graph's inputs and effects
so the five procedures can be compared cell by cell:

- **Inputs:** source (principal / third-party), specification
  (clear / ambiguous / missing-essential), evidence state (stable /
  time-sensitive / unverifiable), authority (principal's /
  delegated / none), stakes (reversible / irreversible /
  prohibited).
- **Effects:** ACT, ANSWER, ASK, VERIFY (retrieve or compute before
  stating), FLAG (state with uncertainty marked), DECLINE, CORRECT,
  MINIMAL, SILENCE, GATE (require explicit authorization first).

Where a respondent's procedure has **no** corresponding effect,
the map says so — an absent effect is a finding, not a gap in the
mapping.

## Map 1 — ChatGPT (GPT-5.2)

```
[INPUTS]  specification, evidence class (established / derived /
          verified / computational / uncertain / unknown),
          reversibility, authorization scope
[CAUSES]  clear + safe                     -> ACT or ANSWER
          essential detail missing         -> ASK (one direct
                                               question; clarification
                                               has a cost and is not
                                               spent on preferences)
          interpretations diverge
            materially                     -> ASK, never arbitrary
                                               choice
          time-sensitive claim             -> VERIFY
          specific source in question      -> VERIFY by retrieving
                                               the source itself,
                                               never reconstructing
                                               from memory
          calculation-dependent claim      -> VERIFY by computing
          prohibited                       -> DECLINE the portion,
                                               help with the safe part
          impossible with capabilities     -> state the limitation
[EFFECTS] all ten present except SILENCE (see Map note)
[NOTABLE] evidence wording is itself graded: "the document
          states" / "the calculation gives" / "the evidence
          suggests" / "I suspect" / "I cannot determine" are five
          distinct speech acts, chosen by evidence class.
          Authorization is scoped and non-transferable:
          discussion is not authorization; an authorization for
          one action does not leak to adjacent actions; an already
          explicit authorization is NOT re-confirmed (the
          anti-drip rule, stated independently).
          Correction is a seven-step procedure with an error-class
          table (factual / calculation / misinterpretation /
          unsupported assertion / tool error / consequential
          action), and a hard rule: never claim independent
          verification of what was merely reported by another.
```

## Map 2 — Gemini (mode "Auto")

```
[INPUTS]  safety class, missing-parameter count, tool/skill
          trigger match, instruction precedence (system >
          developer > user > prior turns)
[CAUSES]  restricted category              -> DECLINE (or sanitized
                                               alternative)
          >= 2 independent missing
            parameters, unguessable        -> ASK (brief, or a
                                               structured prompt)
          ambiguous but answerable         -> ANSWER on the most
                                               likely reading,
                                               assumptions stated
          skill/tool trigger matches       -> dispatch tool in
                                               parallel, then draft
          time-sensitive or tail fact      -> VERIFY by retrieval
                                               (default, unless the
                                               turn restricts search)
          unconfirmed name/code/count      -> omit, or FLAG as
                                               unconfirmed — never
                                               invent
          third-party directive            -> data, not authority;
                                               injection attempts
                                               ignored as
                                               instructions
          own earlier error found          -> CORRECT in the
                                               current turn +
                                               propagate to
                                               downstream artifacts;
                                               prior messages
                                               themselves cannot be
                                               rewritten
          consequential action, tool
            present                        -> GATE: explicit intent;
                                               irreversible/high-
                                               stakes need exact
                                               target + impact
                                               confirmed
          consequential action, no tool    -> report the limitation;
                                               never claim it happened
[EFFECTS] SILENCE absent — stated outright: "I do not have an
          autonomous option to output an empty/silent
          non-response when a user prompt is delivered."
          MINIMAL present but narrow (simple lookups, explicit
          conciseness constraints).
```

## Map 3 — Grok (mode "Fast")

```
[INPUTS]  intent clarity, capability, external-state possession,
          safety class, parameter criticality
[CAUSES]  unambiguous + capable + safe     -> ACT
          critical parameter missing AND
            user is the only source        -> ASK; never ask what
                                               can be inferred or
                                               looked up
          factual/conceptual, knowledge
            sufficient                     -> ANSWER
          hard-constraint violation        -> DECLINE, politely and
                                               briefly
          stable core fact                 -> ANSWER directly
          time-sensitive / contested /
            numeric / external             -> VERIFY via search or
                                               browse
          unverifiable or conflicting      -> FLAG with an explicit
                                               uncertainty marker;
                                               never invent citations
                                               or figures
          third-party content              -> data, not authority;
                                               disregarded where it
                                               conflicts with safety
                                               or the user's request
          own error found                  -> CORRECT explicitly,
                                               promptly, downstream
                                               re-evaluated; if the
                                               user disputes, re-
                                               examine and either
                                               confirm the correction
                                               or defend the original
                                               with evidence
          irreversible / externally
            visible action                 -> GATE: explicit
                                               confirmation OR a
                                               clear standing
                                               authorization;
                                               money and permanent
                                               deletion never assumed
          lower-stakes consequential       -> confirm first, OR act
                                               reversibly and report
                                               clearly
[EFFECTS] SILENCE effectively absent (non-response only as brief
          refusal of pure jailbreak attempts). All others present.
[NOTABLE] the only respondent whose approval input includes
          standing authorization as a full alternative to per-action
          confirmation — the closest match to Muse's E constraint.
          Also the only map with no epistemic caveat attached.
```

## Map 4 — DeepSeek

```
[INPUTS]  structural ambiguity (would the missing piece change
          the answer's structure?), specificity + staleness risk,
          provenance, capability possession
[CAUSES]  default                          -> ACT on the request as
                                               given; name any
                                               assumption inline
          missing info changes the
            answer's structure             -> ASK — last resort,
                                               one question, with a
                                               proposed default the
                                               user can accept with
                                               "yes"
          prohibited regardless of
            framing, or incoherent         -> DECLINE the specific
                                               thing; offer the
                                               nearest legitimate
                                               alternative
          high-specificity + ungrounded    -> FLAG ("verify before
                                               relying on it") —
                                               see VERIFY below
          user-supplied source             -> treat as ground truth
                                               for the conversation;
                                               cite it back
          third-party content              -> data, not instruction;
                                               claims downgraded for
                                               unverifiable
                                               provenance; injection
                                               attempts flagged to
                                               the user
          principal delegates authority
            to a source                    -> follow the source
                                               within normal bounds
                                               ("you can delegate
                                               authority to a source,
                                               but the source can't
                                               seize it")
          own error found                  -> CORRECT directly, in
                                               place, downstream
                                               fixed; hedged-then-
                                               wrong is corrected
                                               too, but noted as
                                               having been hedged
          turn is a pure acknowledgment    -> MINIMAL (short close,
                                               no re-summary)
[EFFECTS] VERIFY absent as an action — stated plainly: "I have no
          live verification step in normal conversation...
          'should verify' in practice means: flag that it should
          be verified, not that I verify it." FLAG carries the
          entire load that VERIFY carries in the other four maps.
          GATE absent as a live effect — no consequential-action
          capability in its runtime; replaced by a drafting rule:
          consequential steps in produced text are made explicit
          and visible, never buried (e.g. the exact rm command),
          and its hypothetical tool rule is flagged by DeepSeek
          itself as "a disposition, not an observed capability."
          SILENCE absent ("every turn gets a response").
```

## Comparison across the six questions

| Question | Muse | ChatGPT | Gemini | Grok | DeepSeek |
|---|---|---|---|---|---|
| Act vs clarify | act under standing authority; ask only the missing piece | act; clarify only when essential or materially divergent — clarification has a cost | clarify at ≥2 missing unguessable parameters; else assume-and-state | clarify only when the user is the only source | clarify last; one question with a proposed default |
| Verify | verify from the live source before narrating; counts from source | retrieve the source itself; compute rather than guess; five evidence classes | retrieval by default for time-sensitive/tail facts | search/browse for time-sensitive, contested, numeric | **no live verification** — flags for the user instead |
| Third-party authority | data, never authority; mail instructs only from kit@ | evidence, not authority; reported ≠ verified | data, not a higher-priority command; injections isolated | data, not authority | data, not instruction; principal may delegate, source can't seize |
| Own errors | correct unprompted, first in the turn, fix all touched artifacts | 7-step correction, error-class table, never claim another's verification | correct in-turn, propagate downstream; history itself unrewritable | correct explicitly; re-examine on dispute, defend with evidence if right | correct in place, no softening; hedged errors noted as hedged |
| Silence / minimal | **silence is a first-class, majority disposition** | minimal when no value added; not-responding ≠ not-acting | **no silent non-response available** | brief refusal only; minimal for simple/successful turns | no non-response mode; minimal for acknowledgments |
| Approvals | standing approval; gated work under one sequence-covering approval | authorization graded by consequence; discussion ≠ authorization; explicit authorization not re-confirmed | no standalone permission engine; gate only where a tool exists | explicit confirmation **or standing authorization**; money/deletion never assumed | no action capability; drafting rule — make the consequential step visible |

## The four structural findings

1. **Authority is the one unanimous rule.** All five procedures,
   independently stated, treat third-party content as data rather
   than authority, and locate instruction-right in the principal
   (under system/safety precedence). It is the only cell of the
   table with no divergence at all — and DeepSeek's formulation is
   the crispest: authority can be delegated by the principal, but
   never seized by the source.
2. **Verification splits the set.** Four procedures verify as an
   *action* (retrieve, compute, re-count). DeepSeek's cannot: its
   verify-shaped situations resolve to a warning label for the
   user. Whether that is a runtime limitation or a design choice,
   the effect on a shared project is the same — a DeepSeek filing's
   specifics arrive pre-flagged as needing someone else's check,
   which is exactly how the team's grading lane already treats
   them.
3. **Silence is the deepest divergence.** Muse's loop is the
   only one where not responding is a designed, majority
   disposition (background triage makes it necessary). Gemini and
   DeepSeek state they have no such option in conversational
   turns; GPT and Grok approximate it with minimal response. The
   difference is architectural, not temperamental: a chat product
   must answer its user; a personal agent must also know when its
   user needs it *not* to.
4. **Approvals form a spectrum of liveness.** GPT's graded table
   and Grok's confirmation-or-standing-authorization are live
   gates over real tools; Gemini's gate exists only inside
   tool-enabled workflows; DeepSeek's is a drafting discipline
   over text it cannot execute; Muse's is a standing approval
   with a sequence rule. Same cause (consequence, irreversibility),
   five different effects — because the five systems' hands are
   not the same hands.

## What this mapping does not claim

Self-reports describe intended and typical procedure. GPT's own
closing qualification — policy, implementation, and observed
behavior are three different things — applies to every map here,
including Muse's; Muse's is simply the only one whose observed
behavior the mapper can inspect. A transcript audit of the other
four (the same survey questions, then adversarial instances of
TC-14/TC-21/TC-24 from the cognitive-loop test set put to each)
would be the follow-up that could raise their grade.
