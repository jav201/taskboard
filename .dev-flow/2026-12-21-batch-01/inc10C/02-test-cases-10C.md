# Test cases — inc10C (batch 2026-12-21-batch-01)

Requirements: `inc10C/01-requirements.md` (they win). Examples: `inc10C/examples/examples.json`
(computed by `inc10C/examples/compute_examples.py`; every timing bound, equivalence count,
symbol list, and SHA-256 digest is read from it).

Test file: `C` = `tests/test_batch10_inc10c.py`.

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-6020/1 | `migrate_links.stress, migrate_links.random_graphs_checked` | C::test_at_6020_migrate_links_exact_and_fast | full |
| HLR-6021/1 | `simplicity.screen_keys, simplicity.milestone_class_suffix, simplicity.fold_samples` | C::test_at_6021_single_source_constants_and_public_fold_text | full |
| HLR-6022/1 | `simplicity.retired_symbols, simplicity.note_failure_try_nodes` | C::test_at_6022_history_dead_code_removed | full |
| HLR-6023/1 | `ci_cross_platform.tc_2409_*` | C::test_at_6023_tc_7707_tc_2409_cross_platform_markers | full |
| HLR-6024/1 | `ci_cross_platform.at_4656_deck_hashes` | C::test_at_6024_tc_7708_at_4656_cross_platform_deck_hashes | full |
| LLR-6020.1/1 | `migrate_links.stress, migrate_links.random_graphs_checked` | C::test_tc_7700_migrate_links_exact_equivalence_and_linear_open_checks | full |
| LLR-6020.2/1 | `migrate_links.stress, migrate_links.rotating_target_max_s` | C::test_tc_7701_migrate_links_rotating_and_stress_bounds | full |
| LLR-6021.1/1 | `simplicity.screen_keys, simplicity.palette_screen_keys` | C::test_tc_7702_screen_keys_single_source_of_truth | full |
| LLR-6021.2/1 | `simplicity.milestone_class_suffix` | C::test_tc_7703_modals_shares_milestone_class_suffix | full |
| LLR-6021.3/1 | `simplicity.fold_samples` | C::test_tc_7704_models_fold_text_and_no_private_keymap_fold | full |
| LLR-6022.1/1 | `simplicity.retired_symbols` | C::test_tc_7705_history_unused_kinds_removed | full |
| LLR-6022.2/1 | `simplicity.note_failure_try_nodes` | C::test_tc_7706_history_note_failure_no_dead_try | full |
| LLR-6023.1/1 | `ci_cross_platform.tc_2409_*` | C::test_at_6023_tc_7707_tc_2409_cross_platform_markers | full |
| LLR-6024.1/1 | `ci_cross_platform.at_4656_deck_hashes` | C::test_at_6024_tc_7708_at_4656_cross_platform_deck_hashes | full |

Rows: 14 (5 HLR, 9 LLR) covering all 14 active requirements of `inc10C/01-requirements.md`.
