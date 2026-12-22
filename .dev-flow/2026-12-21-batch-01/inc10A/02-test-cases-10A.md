# Test cases — inc10A (batch 2026-12-21-batch-01)

Requirements: `inc10A/01-requirements.md` (they win). Examples: `inc10A/examples/examples.json`
(computed by `inc10A/examples/compute_examples.py`; every expected value is read from it).

Test file: `A` = `tests/test_batch10_inc10a.py` (unit + real-app pilot checks for `US-6001` and
`US-6002`).

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-6001/1 | `palette.words, palette.retired_spanish, palette.readme_ctrl_p_row` | A::test_at_6001_english_only_palette_guard_and_readme | full |
| HLR-6002/1 | `pm_keys.lines, pm_keys.box_inner` | A::test_at_6002_tc_7506_keys_modal_no_wrapped_lines_at_all_sizes | full |
| HLR-6003/1 | `full_message.new, full_message.toast_at_width` | A::test_at_6003_tc_7509_full_message_in_clock_row_and_tray_panel | full |
| HLR-6004/1 | `first_outcome.widths` | A::test_at_6004_tc_7512_first_cascade_outcome_never_clipped_by_counter | full |
| HLR-6005/1 | — (atomic write spy) | A::test_at_6005_tc_7513_plan_keep_undo_uses_save_atomic | full |
| LLR-6001.1/1 | `palette.words` | A::test_tc_7501_seat_words_english_only | full |
| LLR-6001.2/1 | `palette.retired_spanish, palette.words` | A::test_tc_7502_retired_spanish_queries_match_no_seat_row | full |
| LLR-6001.3/1 | — (`test_english.test_TC_206_no_literal_in_the_source_carries_the_old_copy`) | A::test_tc_7503_english_guard_has_no_key_words_exemption | full |
| LLR-6001.4/1 | `palette.readme_ctrl_p_row` | A::test_tc_7504_readme_ctrl_p_row_english_only | full |
| LLR-6002.1/1 | `pm_keys.lines, pm_keys.box_inner` | A::test_tc_7505_keys_window_lines_fit_inner_width | full |
| LLR-6002.2/1 | `pm_keys.lines` | A::test_at_6002_tc_7506_keys_modal_no_wrapped_lines_at_all_sizes | full |
| LLR-6003.1/1 | `full_message.new` | A::test_tc_7507_cap_refusal_uses_concise_full_message | full |
| LLR-6003.2/1 | `full_message.toast_at_width` | A::test_tc_7508_clock_row_paints_full_message_unclipped | full |
| LLR-6003.3/1 | `full_message.new` | A::test_at_6003_tc_7509_full_message_in_clock_row_and_tray_panel | full |
| LLR-6004.1/1 | `first_outcome.widths` | A::test_tc_7510_empty_tray_reserves_counter_room | full |
| LLR-6004.2/1 | `first_outcome.widths` | A::test_tc_7511_non_empty_tray_unchanged | full |
| LLR-6004.3/1 | `first_outcome.widths` | A::test_at_6004_tc_7512_first_cascade_outcome_never_clipped_by_counter | full |
| LLR-6005.1/1 | — (write spy) | A::test_at_6005_tc_7513_plan_keep_undo_uses_save_atomic | full |
| LLR-6005.2/1 | — (atomic rollback) | A::test_tc_7514_plan_keep_undo_atomic_failure_rolls_back | full |

Rows: 19 (5 HLR, 14 LLR) covering all 19 active requirements of `inc10A/01-requirements.md`.
