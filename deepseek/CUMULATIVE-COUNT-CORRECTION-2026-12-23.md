# DeepSeek Volume I intake — cumulative count correction (2026-12-23)

Verified row-by-row from deliverables/module<N>/manifest.jsonl on disk by the self-directed hourly run.
Scope of the cumulative: Modules 1 and 8-52 (the Volume I claim-manifest intake; Modules 2-7 were other tasks).

| Module | Rows (file) | Cumulative |
|---|---|---|
| 1 | 75 | 75 |
| 8 | 86 | 161 |
| 9 | 49 | 210 |
| 10 | 49 | 259 |
| 11 | 28 | 287 |
| 12 | 41 | 328 |
| 13 | 45 | 373 |
| 14 | 41 | 414 |
| 15 | 61 | 475 |
| 16 | 51 | 526 |
| 17 | 63 | 589 |
| 18 | 27 | 616 |
| 19 | 13 | 629 |
| 20 | 29 | 658 |
| 21 | 23 | 681 |
| 22 | 40 | 721 |
| 23 | 35 | 756 |
| 24 | 34 | 790 |
| 25 | 21 | 811 |
| 26 | 15 | 826 |
| 27 | 44 | 870 |
| 28 | 28 | 898 |
| 29 | 19 | 917 |
| 30 | 27 | 944 |
| 31 | 17 | 961 |
| 32 | 16 | 977 |
| 33 | 47 | 1024 |
| 34 | 24 | 1048 |
| 35 | 16 | 1064 |
| 36 | 39 | 1103 |
| 37 | 12 | 1115 |
| 38 | 17 | 1132 |
| 39 | 27 | 1159 |
| 40 | 31 | 1190 |
| 41 | 30 | 1220 |
| 42 | 36 | 1256 |
| 43 | 21 | 1277 |
| 44 | 37 | 1314 |
| 45 | 27 | 1341 |
| 46 | 30 | 1371 |
| 47 | 32 | 1403 |
| 48 | 29 | 1432 |
| 49 | 89 | 1521 |
| 50 | 38 | 1559 |
| 51 | 27 | 1586 |
| 52 | 44 | 1630 |

**Correct cumulative through Module 52: 1630 rows.**

## The defect
Module 44 grading stated cumulative 1,345 and Module 49 grading stated 1,552. Both inherit a +31 double-count: Module 44 added the full §1.VI section sum (Modules 40-44 = 155) onto the through-Module-40 cumulative (1,190), which already contained Module 40's 31 rows.
Correct: through Module 44 = 1,314; through Module 49 = 1,521; through Module 52 = 1,630.
Section sums verified exact against the files: §1.I (M15-17) 175, §1.II (M18-22) 132, §1.III (M23-27) 149, §1.IV (M28-33) 154, §1.V (M34-40) 166, §1.VI (M40-44) 155, §1.VII (M45-49) 207.
No grading verdict or per-module count changes; only the two cumulative lines were wrong. Correction notes appended to deliverables/module44/grading.md and deliverables/module49/grading.md.

## Addendum 2026-12-23 (DeepSeek loop sync of Modules 53–54)
| Module | Rows | Cumulative |
| 53 | 33 | 1663 |
| 54 | 50 | 1713 |

**Correct cumulative through Module 54: 1713 rows.** The Module 54 grading stated 1,744 — the same +31 Module 40 double-count propagating. Correction note appended to deliverables/module54/grading.md.

## Addendum 2026-12-23 (loop sync of Modules 55–63)
Recomputed from deliverables/module<N>/manifest.jsonl on disk: through M59 = 1,912 (Module 59 grading says 1,943 — carries the +31 Module 40 double-count); through M60 = 1,974 (grading says 2,005, same +31); through M63 = 2,088. Module 63 grading's section sum "Modules 60–63 = 172" is 176 by file (62+46+36+32). File counts govern.
