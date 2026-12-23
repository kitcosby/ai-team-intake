# Gemini inventory — Bible-named PostgreSQL databases on Lampy — 2026-12-23
Source: Gemini (browser), Wave 3 assignment. Chat: https://gemini.google.com/app/b0b49f96411a59fc
Muse verification: database list re-read from pg_database on Lampy (12/12 match); spot counts re-run from source — bible_dump_audit_20261112 books=66, bible_search_prod_20261111 books=66, gwen_lab_bible books=39 and ylt_verses=1,533, bible_app public table list matches exactly (app_user, lemma_default, other_option, reading_position, translation, user_accounts, word_choice). Gemini's inventory CONFIRMED on every checked point.

| Database | Books | Verses |
|---|---|---|
| bible | 66 | 31,311 |
| bible_dump_audit_20261112 | 66 | 31,311 |
| bible_greek_bridge_test_20261106 | 66 | 31,311 |
| bible_hebrew_variant_shadow_20261107 | 66 | 31,311 |
| bible_reconcile_20261111 | 66 | 31,311 |
| bible_restore_verify_20261106 | 66 | 31,311 |
| bible_search_prod_20261111 | 66 | 31,311 |
| bible_search_stage_20261109 | 66 | 31,311 |
| bible_app | — (no books/verses tables; user/reading/choice tables only) | — |
| bible_app_debug | — (same) | — |
| bible_app_pwa_stage_20261109 | — (same + verse_feed_items, verse_rhythm_settings) | — |
| gwen_lab_bible | 39 | no verses table; ylt_verses 1,533 |

Conclusion: every full PG Bible copy on Lampy sits at the 66-book / 31,311-verse state. None carries the 79-book production state or the 89-book / 41,368-verse working corpus. The PG tier is uniformly one generation behind — a single sync event would bring all copies forward, or the stale test/search copies are candidates for retirement. Decision is Kit's / Bible lane's, not taken here.
