# Module 37 reconciliation — duplicate run across lanes (2026-12-23)

Two lanes produced a Module 37 manifest for Book 1 §1.V.E (source lines 2867–2938) at nearly the same time:

- **Loop lane**: 15 rows (vol1-b1-1VE-c1–c15), ASSERTED 8 / null 7, saved from a browser transcription, GRADED-PASS by the loop. Grading preserved here as grading_loop.md. Chat https://chat.deepseek.com/a/chat/s/14af5278-6232-403a-aad0-e45cedb6acdb
- **Team-lead lane**: 12 rows (vol1-b1-1VE-c1–c12), ASSERTED 5 / STANDARD 2 / null 5, downloaded artifact (mojibake repaired), GRADED-PASS. Grading: grading.md. Chat https://chat.deepseek.com/a/chat/s/b1efc4bf-49ab-4ddb-a38b-78c02cc8f0f7

## What happened to the loop lane's file
The team-lead lane copied its download over deliverables/module37/manifest.jsonl at 04:10 PST, overwriting the loop lane's 15-row manifest before the duplication was noticed. The loop's manifest file does not survive anywhere in the workspace (searched 2026-12-23); only its grading, the QUEUE entry, and state.json describe it. This mirrors the Module 24 collision (see deliverables/module24/RECONCILIATION-2026-12-23.md), except there the loop's attempts were preserved as separate files and here they were not. Disclosed plainly: the loss is the team-lead lane's overwrite, not a loop-lane failure.

## Record
The record copy for §1.V.E is the team-lead lane's 12-row manifest.jsonl (downloaded artifact, verified from source after transport repair). The two manifests segment the section differently (the loop split heading/Proof rows the team-lead run folded, and labelled two background rows STANDARD where the loop used ASSERTED) — a segmentation difference, not a content conflict; both passed verbatim checks against the same source. Cumulative Volume I intake on the record copies: 1,115 rows at Module 37.
