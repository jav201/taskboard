# Test cases — incS1, the when strip on `d` and the week shift on `w`/`W` (US-5651)

Cases for HLR-5651..5659 and LLR-5651.1..5659.5, one row per alternative of a
requirement. Expected values come from `.dev-flow/2026-12-17-batch-02/incS1/examples/examples.json`
(never retyped). Tests live in `tests/test_when_strip.py`,
`tests/test_when_strip_app.py` and `tests/test_week_shift_app.py`.

| Case | Example id | Test name | Full or partial |
|---|---|---|---|
| HLR-5651/1 | `keymap rows` | `test_TC_6101_LLR_5651_1_delete_row_has_no_d_alias` | partial |
| HLR-5651/2 | `keymap rows` | `test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope` | partial |
| HLR-5651/3 | `task title` | `test_TC_6101_TC_6136_LLR_5659_4_delete_confirms_and_d_opens_strip` | partial |
| HLR-5652/1 | `echo.empty.text` | `test_TC_6103_LLR_5652_1_d_opens_one_docked_focused_strip` | partial |
| HLR-5652/2 | `board bytes` | `test_TC_6105_LLR_5652_3_esc_closes_unchanged` | partial |
| HLR-5653/1 | `echo.refused.text` | `test_TC_6109_LLR_5653_4_parser_refusal_notices` | partial |
| HLR-5653/2 | `echo.milestone_start.text` | `test_TC_6111_LLR_5653_6_milestone_start_refused` | partial |
| HLR-5654/1 | `echo.due_fri.text` | `test_TC_6113_LLR_5654_1_change_echo_texts` | partial |
| HLR-5654/2 | `echo.long_cut_118.cut` | `test_TC_6118_LLR_5654_6_echo_line_cut_and_markup_inert` | partial |
| HLR-5655/1 | `echo.due_fri.moved` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | partial |
| HLR-5655/2 | `echo.direct_due_today.plan` | `test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start` | partial |
| HLR-5655/3 | `toasts.clear_due` | `test_TC_6121_LLR_5655_3_enter_clear_due_and_start` | partial |
| HLR-5656/1 | `week.week_later.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | partial |
| HLR-5656/2 | `week.week_earlier.moved` | `test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade` | partial |
| HLR-5657/1 | `hostile.long` | `test_TC_6127_LLR_5657_1_clean_line_caps_the_long_paste` | partial |
| HLR-5657/2 | `hostile.crlf` | `test_TC_6129_LLR_5657_3_clean_line_reads_line_breaks_as_space` | partial |
| HLR-5658/1 | `fixed7.fixed_expected` | `test_TC_6132_LLR_5658_1_apply_plan_writes_missing_start` | partial |
| HLR-5659/1 | `keymap rows` | `test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action` | partial |
| HLR-5659/2 | `keymap rows` | `test_TC_6137_LLR_5659_5_tab_and_shift_tab_keep_focus_on_strip` | partial |
| LLR-5651.1/1 | `keymap rows` | `test_TC_6101_LLR_5651_1_delete_row_has_no_d_alias` | full |
| LLR-5651.1/2 | `task title` | `test_TC_6101_TC_6136_LLR_5659_4_delete_confirms_and_d_opens_strip` | full |
| LLR-5651.2/1 | `keymap rows` | `test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope` | full |
| LLR-5651.2/2 | `keymap rows` | `test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope` | full |
| LLR-5651.2/3 | `keymap rows` | `test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope` | full |
| LLR-5651.2/4 | `keymap rows` | `test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope` | full |
| LLR-5652.1/1 | `echo.empty.text` | `test_TC_6103_LLR_5652_1_d_opens_one_docked_focused_strip` | full |
| LLR-5652.1/2 | `keymap rows` | `test_TC_6103_LLR_5652_1_d_opens_one_docked_focused_strip` | full |
| LLR-5652.2/1 | `board bytes` | `test_TC_6104_LLR_5652_2_no_selection_opens_nothing` | partial |
| LLR-5652.2/2 | `board bytes` | `test_TC_6104_LLR_5652_2_no_selection_opens_nothing` | partial |
| LLR-5652.3/1 | `ordering.design` | `test_TC_6105_LLR_5652_3_esc_closes_unchanged` | partial |
| LLR-5652.3/2 | `ordering.design` | `test_TC_6105_LLR_5652_3_esc_closes_unchanged` | partial |
| LLR-5652.4/1 | R-BE-2 (16 arms, 194×29 and 80×24) | `test_R_BE_2_LLR_5652_4_the_board_fills_the_strip_rows_on_close` | full |
| LLR-5653.1/1 | `date_words` | `test_TC_6106_LLR_5653_1_one_parser_and_no_none_sent` | full |
| LLR-5653.1/2 | `date_words` | `test_TC_6106_LLR_5653_1_one_parser_and_no_none_sent` | full |
| LLR-5653.2/1 | `echo.due_fri.text` | `test_TC_6107_LLR_5653_2_start_word_and_due_default` | full |
| LLR-5653.2/2 | `echo.start_fri.text` | `test_TC_6107_LLR_5653_2_start_word_and_due_default` | full |
| LLR-5653.2/3 | `echo.start_fri.text` | `test_TC_6107_LLR_5653_2_start_word_and_due_default` | full |
| LLR-5653.2/4 | `date_words.jan 11` | `test_TC_6107_LLR_5653_2_start_word_and_due_default` | full |
| LLR-5653.2/5 | `echo.start_alone.text` | `test_TC_6107_LLR_5653_2_start_word_and_due_default` | full |
| LLR-5653.3/1 | `echo.due_clear.text` | `test_TC_6108_LLR_5653_3_none_clears_and_clear_is_refused` | full |
| LLR-5653.3/2 | `echo.due_clear.text` | `test_TC_6108_LLR_5653_3_none_clears_and_clear_is_refused` | full |
| LLR-5653.3/3 | `echo.start_clear.text` | `test_TC_6108_LLR_5653_3_none_clears_and_clear_is_refused` | full |
| LLR-5653.3/4 | `echo.clear_word_refused.text` | `test_TC_6108_LLR_5653_3_none_clears_and_clear_is_refused` | full |
| LLR-5653.4/1 | `echo.refused.text` | `test_TC_6109_LLR_5653_4_parser_refusal_notices` | full |
| LLR-5653.4/2 | `echo.refused_start.text` | `test_TC_6109_LLR_5653_4_refused_word_in_place_no_outcome` | partial |
| LLR-5653.5/1 | `ordering.due_before_start` | `test_TC_6110_LLR_5653_5_ordering_refusals` | full |
| LLR-5653.5/2 | `ordering.start_after_due` | `test_TC_6110_LLR_5653_5_ordering_refusals` | full |
| LLR-5653.6/1 | `echo.milestone_start.text` | `test_TC_6111_LLR_5653_6_milestone_start_refused` | full |
| LLR-5653.6/2 | `echo.milestone_start_none.text` | `test_TC_6111_LLR_5653_6_milestone_start_refused` | full |
| LLR-5653.7/1 | `echo.empty.text` | `test_TC_6112_LLR_5653_7_empty_unchanged_clear_absent` | full |
| LLR-5653.7/2 | `echo.unchanged.text` | `test_TC_6112_LLR_5653_7_empty_unchanged_clear_absent` | full |
| LLR-5653.7/3 | `echo.clear_absent.text` | `test_TC_6112_LLR_5653_7_empty_unchanged_clear_absent` | full |
| LLR-5654.1/1 | `echo.due_fri.text` | `test_TC_6113_LLR_5654_1_change_echo_texts` | full |
| LLR-5654.1/2 | `echo.due_plus3d.text` | `test_TC_6113_LLR_5654_1_change_echo_texts` | full |
| LLR-5654.1/3 | `echo.start_fri.text` | `test_TC_6113_LLR_5654_1_change_echo_texts` | full |
| LLR-5654.1/4 | `echo.direct_due_today.text` | `test_TC_6113_LLR_5654_1_change_echo_texts` | full |
| LLR-5654.2/1 | `echo.start_fri.text` | `test_TC_6114_LLR_5654_2_push_clause` | full |
| LLR-5654.2/2 | `echo.due_fri.text` | `test_TC_6114_LLR_5654_2_push_clause` | full |
| LLR-5654.2/3 | `echo.four_pushes.text` | `test_TC_6114_LLR_5654_2_push_clause` | full |
| LLR-5654.3/1 | `echo.due_fri.text` | `test_TC_6115_LLR_5654_3_ends_clause` | full |
| LLR-5654.3/2 | `echo.due_clear.text` | `test_TC_6115_LLR_5654_3_ends_clause` | full |
| LLR-5654.3/3 | `echo.start_fri.text` | `test_TC_6115_LLR_5654_3_ends_clause` | full |
| LLR-5654.3/4 | `echo.direct_due_today.text` | `test_TC_6115_LLR_5654_3_ends_clause` | full |
| LLR-5654.4/1 | `echo.due_clear.text` | `test_TC_6116_LLR_5654_4_clear_echo` | full |
| LLR-5654.4/2 | `echo.start_clear.text` | `test_TC_6116_LLR_5654_4_clear_echo` | full |
| LLR-5654.5/1 | `echo.due_fri` | `test_TC_6117_LLR_5654_5_echo_leaves_board_identical` | full |
| LLR-5654.5/2 | `echo.start_fri` | `test_TC_6117_LLR_5654_5_echo_leaves_board_identical` | full |
| LLR-5654.5/3 | `echo.due_clear` | `test_TC_6117_LLR_5654_5_echo_leaves_board_identical` | full |
| LLR-5654.5/4 | `board bytes` | `test_TC_6117_LLR_5654_5_typing_leaves_board_file_bytes` | full |
| LLR-5654.6/1 | `echo.long_cut_118.cut` | `test_TC_6118_LLR_5654_6_echo_line_cut_and_markup_inert` | full |
| LLR-5654.6/2 | `echo.long_cut_80.cut` | `test_TC_6118_LLR_5654_6_echo_line_cut_and_markup_inert` | full |
| LLR-5654.6/3 | `echo.due_fri.text` | `test_TC_6118_LLR_5654_6_echo_line_cut_and_markup_inert` | full |
| LLR-5655.1/1 | `echo.due_fri.moved` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-5655.1/2 | `echo.start_fri.moved` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-5655.1/3 | `echo.due_fri.plan` | `test_TC_6119_LLR_5655_1_preview_plan_cascade` | full |
| LLR-5655.2/1 | `echo.direct_due_today.moved` | `test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start` | full |
| LLR-5655.2/2 | `echo.direct_start_today.moved` | `test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start` | full |
| LLR-5655.2/3 | `echo.direct_due_today.plan` | `test_TC_6120_LLR_5655_2_preview_plan_direct_set` | full |
| LLR-5655.6/1 | `board bytes` | `test_TC_6138_E3_S1_14_direct_set_save_failure_rolls_back` | full |
| LLR-5655.6/2 | `board bytes` | `test_TC_6139_E3_S1_14_clear_save_failure_rolls_back` | full |
| LLR-5655.6/3 | `board bytes` | `test_TC_6140_LLR_5655_6_cascade_save_failure_rolls_back` | full |
| LLR-5655.6/4 | `board bytes` | `test_TC_6140_LLR_5655_6_cascade_save_failure_rolls_back` | full |
| LLR-5655.3/1 | `echo.due_clear.moved` | `test_TC_6121_LLR_5655_3_enter_clear_due_and_start` | full |
| LLR-5655.3/2 | `echo.start_clear.moved` | `test_TC_6121_LLR_5655_3_enter_clear_due_and_start` | full |
| LLR-5655.3/3 | `echo.due_clear.plan` | `test_TC_6121_LLR_5655_3_preview_plan_clear` | full |
| LLR-5655.4/1 | `board bytes` | `test_TC_6122_LLR_5655_4_no_change_enter_closes_unchanged` | full |
| LLR-5655.4/2 | `echo.unchanged.text` | `test_TC_6122_LLR_5655_4_no_change_enter_closes_unchanged` | full |
| LLR-5655.4/3 | `echo.clear_absent.text` | `test_TC_6122_LLR_5655_4_no_change_enter_closes_unchanged` | full |
| LLR-5655.5/1 | `echo.refused.text` | `test_TC_6123_LLR_5655_5_refusal_enter_keeps_strip_and_writes_nothing` | partial |
| LLR-5655.5/2 | `echo.refused_start.text` | `test_TC_6123_LLR_5655_5_refusal_enter_keeps_strip_and_writes_nothing` | partial |
| LLR-5655.5/3 | `ordering.due_before_start` | `test_TC_6123_LLR_5655_5_refusal_enter_keeps_strip_and_writes_nothing` | partial |
| LLR-5655.5/4 | `echo.milestone_start.text` | `test_TC_6123_LLR_5655_5_refusal_enter_keeps_strip_and_writes_nothing` | partial |
| LLR-5656.1/1 | `week.week_later.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| LLR-5656.1/2 | `week.week_later_dueonly.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| LLR-5656.1/3 | `week.week_later_startonly.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| LLR-5656.1/4 | `week.week_later_milestone.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| LLR-5656.2/1 | `week.week_earlier.moved` | `test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade` | full |
| LLR-5656.3/1 | `week.refusal` | `test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing` | full |
| LLR-5656.3/2 | `week.refusal` | `test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing` | full |
| LLR-5656.3/3 | `week.refusal` | `test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing` | full |
| LLR-5656.4/1 | `board bytes` | `test_TC_6177_LLR_5656_4_milestone_start_only_one_date` | full |
| LLR-5656.4/2 | `board bytes` | `test_TC_6177_LLR_5656_4_milestone_start_only_one_date` | full |
| LLR-5656.4/3 | `board bytes` | `test_TC_6177_LLR_5656_4_milestone_start_only_one_date` | full |
| LLR-5656.4/4 | `board bytes` | `test_TC_6177_LLR_5656_4_milestone_start_only_one_date` | full |
| LLR-5657.1/1 | `hostile.long` | `test_TC_6127_LLR_5657_1_clean_line_caps_the_long_paste` | full |
| LLR-5657.1/2 | `hostile.long` | `test_TC_6127_LLR_5657_1_app_paste_keeps_the_cap` | full |
| LLR-5657.2/1 | `hostile.control` | `test_TC_6128_LLR_5657_2_clean_line_removes_controls_and_tab` | full |
| LLR-5657.2/2 | `hostile.control_tab` | `test_TC_6128_LLR_5657_2_clean_line_removes_controls_and_tab` | full |
| LLR-5657.2/3 | `hostile.control_tab` | `test_TC_6128_LLR_5657_2_app_paste_control_cleaned` | full |
| LLR-5657.3/1 | `hostile.crlf` | `test_TC_6129_LLR_5657_3_clean_line_reads_line_breaks_as_space` | full |
| LLR-5657.3/2 | `hostile.lf` | `test_TC_6129_LLR_5657_3_clean_line_reads_line_breaks_as_space` | full |
| LLR-5657.3/3 | `hostile.cr` | `test_TC_6129_LLR_5657_3_clean_line_reads_line_breaks_as_space` | full |
| LLR-5657.3/4 | `hostile.crlf.echo.text` | `test_TC_6129_LLR_5657_3_app_paste_line_breaks` | full |
| LLR-5657.4/1 | `hostile.ime` | `test_TC_6130_LLR_5657_4_ime_composition_refused` | full |
| LLR-5657.4/2 | `hostile.ime.echo.text` | `test_TC_6130_LLR_5657_4_typed_ime_refused_in_place` | full |
| LLR-5657.5/1 | `hostile.out_of_range` | `test_TC_6131_LLR_5657_5_out_of_range_date_refused` | full |
| LLR-5657.5/2 | `hostile.out_of_range.echo.text` | `test_TC_6131_LLR_5657_5_typed_out_of_range_refused_in_place` | full |
| LLR-5658.1/1 | `fixed7.fixed_expected` | `test_TC_6132_LLR_5658_1_apply_plan_writes_missing_start` | full |
| LLR-5658.1/2 | `echo.start_on_empty.moved` | `test_TC_6132_LLR_5658_1_strip_start_fri_on_undated_task` | full |
| LLR-5659.1/1 | `keymap rows` | `test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action` | full |
| LLR-5659.2/1 | `board bytes` | `test_TC_6134_LLR_5659_2_esc_on_gantt_and_kanban_keeps_focus_state` | full |
| LLR-5659.2/2 | `board bytes` | `test_TC_6134_LLR_5659_2_esc_on_gantt_and_kanban_keeps_focus_state` | full |
| LLR-5659.3/1 | `echo.due_fri.moved` | `test_TC_6135_LLR_5659_3_enter_and_ctrl_m_submit_no_details` | full |
| LLR-5659.3/2 | `echo.due_fri.moved` | `test_TC_6135_LLR_5659_3_enter_and_ctrl_m_submit_no_details` | full |
| LLR-5659.4/1 | `task title` | `test_TC_6101_TC_6136_LLR_5659_4_delete_confirms_and_d_opens_strip` | full |
| LLR-5659.4/2 | `task title` | `test_TC_6101_TC_6136_LLR_5659_4_delete_confirms_and_d_opens_strip` | full |
| LLR-5659.5/1 | `board bytes` | `test_TC_6137_LLR_5659_5_tab_and_shift_tab_keep_focus_on_strip` | full |
| LLR-5659.5/2 | `board bytes` | `test_TC_6137_LLR_5659_5_tab_and_shift_tab_keep_focus_on_strip` | full |
| LLR-5659.5/3 | `board bytes` | `test_TC_6137_LLR_5659_5_tab_and_shift_tab_keep_focus_on_strip` | full |
| HLR-1103/1 | `echo.direct_due_today.plan` | `test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start` | partial |
| HLR-1103/2 | `toasts.clear_due` | `test_TC_6121_LLR_5655_3_enter_clear_due_and_start` | partial |
| HLR-1103/3 | `AT-1103` | `test_AT_1103_undo_names_the_single_task` | partial |
| HLR-5015/1 | `echo.due_fri.text` | `test_TC_6115_LLR_5654_3_ends_clause` | partial |
| HLR-5015/2 | `echo.due_clear.text` | `test_TC_6115_LLR_5654_3_ends_clause` | partial |
| HLR-5015/3 | `AT-5014` | `test_AT_5014_the_toast_through_keys` | partial |
| HLR-5122/1 | `week.week_later.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | partial |
| HLR-5122/2 | `AT-5121` | `test_AT_5121_the_keys_move_by_working_days` | partial |
| HLR-604/1 | `echo.due_fri.moved` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | partial |
| HLR-604/2 | `week.week_later.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | partial |
| HLR-604/3 | `week.week_earlier.moved` | `test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade` | partial |
| LLR-604.2/1 | `toasts.due_fri_118` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-604.2/2 | `week.week_later.toast_118` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
