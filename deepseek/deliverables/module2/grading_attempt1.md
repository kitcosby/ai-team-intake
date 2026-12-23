# Module 2 — grading, attempt 1 (2026-11-27, Muse)

Chat: https://chat.deepseek.com/a/chat/s/6aa42b5c-42b9-48f2-bacb-6d99894db55c
Deliverable saved: deliverables/module2/qa_report_attempt1.json
Ground truth: ~/workspace/deepseek/module2/ground_truth_local.json (computed excerpt-locally from bible_v2.db, Psalm 117 verses 16022/16023; never sent to DeepSeek)

VERDICT: GRADED-FAIL — 27/34 per-verse fields exact (17 fields × 2 verses, ylt_renderings_unreferenced compared as a set).

Field failures (7):
- 117:1 dangling_ylt_refs: reported 3, truth 8 (missed the seq 13–17 rows whose ylt_rendering_ids are also absent from the verse's ylt_renderings)
- 117:1 null_hebrew: reported 11, truth 12
- 117:1 null_ylt: reported 11, truth 9
- 117:1 kjv_words_unaligned: reported [414124], truth [] (414124 does appear, at seq 4)
- 117:2 dangling_ylt_refs: reported 0, truth 3
- 117:2 null_kjv: reported 4, truth 2
- 117:2 null_ylt: reported 19, truth 20

Findings prose repeats the same errors (e.g. "117:2: no dangling … YLT references" is false).
Correct on: all counts, seq contiguity, dangling Hebrew/KJV (0/0 both verses), duplicates, ylt_renderings_in_verse, and ylt_renderings_unreferenced_by_alignment (all verse YLT renderings unreferenced — the real anomaly — correctly identified in both verses).

Per lane rules: ONE correction prompt naming the failing fields (not the correct values), second attempt. A second consecutive failure marks Module 2 BLOCKED and is reported to the main chat.
