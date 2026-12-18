# Test cases — incS3, one status line (US-5653)

Cases for HLR-5671..5679 and LLR-5671.1..5679.2, one row per alternative of a
requirement. Expected values come from
`.dev-flow/2026-12-17-batch-02/incS3/examples/examples.json` (never retyped).
The new tests live in `tests/test_status_line.py` (fixture
`tests/status_line_fixture.py`); the named re-baselines cover the moved
outcomes in the existing suite. E4 addenda: TC-6219 covers E3-S3-9 (width <= 0
blank and the start-up `Links migrated` paint); TC-6203 also pins E3-S3-8
(`StatusLine` constructor takes no markup string); TC-6211 includes E3-S3-7's
quick-add `Undone — <title> left the board.` through the `_outcome` seat.

| Case | Example id | Test name | Full or partial |
|---|---|---|---|
| HLR-5671/1 | `statusbar.height_after`, `widths.*.content` | `test_TC_6181_LLR_5671_1_status_line_own_row_under_clock` | full |
| HLR-5671/2 | `statusbar.viewport_rows_after` | `test_TC_6183_LLR_5671_3_blank_reserved_row_on_launch` | full |
| HLR-5671/3 | `colors.outcome`, `colors.suffix` | `test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue` | full |
| HLR-5671/4 | `clock.plain`, `keybar.primary` | `test_TC_6185_LLR_5671_5_clock_and_keybar_unchanged_at_118` | full |
| LLR-5671.1/1 | `statusbar.height_after` | `test_TC_6181_LLR_5671_1_status_line_own_row_under_clock` | full |
| LLR-5671.1/2 | `statusbar.height_after` | `test_TC_6181_LLR_5671_1_status_line_own_row_under_clock` | full |
| LLR-5671.2/1 | `widths.196.content` | `test_TC_6182_LLR_5671_2_content_width_and_height_one` | full |
| LLR-5671.2/2 | `widths.194.content` | `test_TC_6182_LLR_5671_2_content_width_and_height_one` | full |
| LLR-5671.2/3 | `widths.118.content` | `test_TC_6182_LLR_5671_2_content_width_and_height_one` | full |
| LLR-5671.2/4 | `widths.80.content` | `test_TC_6182_LLR_5671_2_content_width_and_height_one` | full |
| LLR-5671.3/1 | `statusbar.viewport_rows_after` | `test_TC_6183_LLR_5671_3_blank_reserved_row_on_launch` | full |
| LLR-5671.3/2 | `statusbar.viewport_rows_after` | `test_TC_6183_LLR_5671_3_blank_reserved_row_on_launch` | full |
| LLR-5671.4/1 | `colors.outcome`, `colors.suffix` | `test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue` | full |
| LLR-5671.4/2 | `colors.accent`, `colors.over`, `colors.soon` | `test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue` | full |
| LLR-5671.5/1 | `clock.plain`, `clock.width_cells` | `test_TC_6185_LLR_5671_5_clock_and_keybar_unchanged_at_118` | full |
| LLR-5671.5/2 | `keybar.primary`, `keybar.more` | `test_TC_6185_LLR_5671_5_clock_and_keybar_unchanged_at_118` | full |
| HLR-5672/1 | `short.lines.118` | `test_TC_6186_LLR_5672_1_say_outcome_appends_suffix` | full |
| HLR-5672/2 | `outcomes.undo_single` | `test_TC_6187_LLR_5672_2_say_outcome_no_undo_has_no_suffix` | full |
| HLR-5672/3 | `outcomes.phase_counted` | `test_TC_6188_LLR_5672_3_say_outcome_replaces_previous` | full |
| HLR-5672/4 | `short.lines.118` | `test_TC_6189_LLR_5672_4_say_outcome_never_posts_toast` | full |
| HLR-5672/5 | `suffix`, incS1 `toasts.*`/`week.*` | `test_TC_6216_LLR_5672_5_incS1_outcome_seat_one_suffix_no_toast` | full |
| LLR-5672.1/1 | `short.lines.118` | `test_TC_6186_LLR_5672_1_say_outcome_appends_suffix` | full |
| LLR-5672.2/1 | `outcomes.undo_single` | `test_TC_6187_LLR_5672_2_say_outcome_no_undo_has_no_suffix` | full |
| LLR-5672.3/1 | `outcomes.phase_kept`, `outcomes.phase_counted` | `test_TC_6188_LLR_5672_3_say_outcome_replaces_previous` | full |
| LLR-5672.4/1 | `short.lines.118` | `test_TC_6189_LLR_5672_4_say_outcome_never_posts_toast` | full |
| LLR-5672.5/1 | incS1 `toasts.clear_due` | `test_TC_6216_LLR_5672_5_incS1_outcome_seat_one_suffix_no_toast` | full |
| LLR-5672.5/2 | incS1 `toasts.direct_due_today` | `test_TC_6216_LLR_5672_5_incS1_outcome_seat_one_suffix_no_toast` | full |
| LLR-5672.5/3 | incS1 `week.week_later.toast_118` | `test_TC_6216_LLR_5672_5_incS1_outcome_seat_one_suffix_no_toast` | full |
| HLR-5673/1 | `short.lines.118` | `test_TC_6190_LLR_5673_1_outcome_persists_across_keys_and_ticks` | full |
| HLR-5673/2 | `short.lines.118` | `test_TC_6191_LLR_5673_2_board_switch_clears_outcome` | full |
| HLR-5673/3 | `short.lines.118` | `test_TC_6217_LLR_5673_2_failed_switch_restores_outcome` | full |
| HLR-5673/4 | `outcomes.undo_single`, `outcomes.phase_kept` | `test_TC_6192_LLR_5673_3_u_replaces_or_clears_outcome` | full |
| LLR-5673.1/1 | `short.lines.118` | `test_TC_6190_LLR_5673_1_outcome_persists_across_keys_and_ticks` | full |
| LLR-5673.1/2 | `short.lines.118` | `test_TC_6190_LLR_5673_1_outcome_persists_across_keys_and_ticks` | full |
| LLR-5673.1/3 | `short.lines.118` | `test_TC_6190_LLR_5673_1_outcome_persists_across_keys_and_ticks` | full |
| LLR-5673.2/1 | `short.lines.118` | `test_TC_6191_LLR_5673_2_board_switch_clears_outcome` | full |
| LLR-5673.2/2 | `short.lines.118` | `test_TC_6217_LLR_5673_2_failed_switch_restores_outcome` | full |
| LLR-5673.3/1 | `outcomes.undo_single` | `test_TC_6192_LLR_5673_3_u_replaces_or_clears_outcome` | full |
| LLR-5673.3/2 | `outcomes.cascade.line` | `test_TC_6192_LLR_5673_3_u_replaces_or_clears_outcome` | full |
| LLR-5673.3/3 | `short.lines.118` | `test_TC_6192_LLR_5673_3_u_replaces_or_clears_outcome` | full |
| HLR-5674/1 | `colors.outcome` | `test_TC_6193_LLR_5674_1_warning_and_error_stay_notices` | full |
| HLR-5674/2 | `short.lines.118` | `test_TC_6194_LLR_5674_2_information_refusals_and_links_warning_stay_notices` | full |
| HLR-5674/3 | `colors.outcome` | `test_TC_6195_LLR_5674_3_capture_view_outcomes_stay_notices` | full |
| HLR-5674/4 | `short.lines.118` | `test_TC_6196_LLR_5674_4_notices_leave_outcome_unchanged` | partial |
| LLR-5674.1/1 | `colors.outcome` | `test_TC_6193_LLR_5674_1_warning_and_error_stay_notices` | full |
| LLR-5674.1/2 | `colors.outcome` | `test_TC_6193_LLR_5674_1_warning_and_error_stay_notices` | full |
| LLR-5674.2/1 | `colors.outcome` | `test_TC_6194_LLR_5674_2_information_refusals_and_links_warning_stay_notices` | full |
| LLR-5674.2/2 | `colors.outcome` | `test_TC_6194_LLR_5674_2_information_refusals_and_links_warning_stay_notices` | full |
| LLR-5674.2/3 | `colors.outcome` | `test_TC_6194_LLR_5674_2_information_refusals_and_links_warning_stay_notices` | full |
| LLR-5674.3/1 | `colors.outcome` | `test_TC_6195_LLR_5674_3_capture_view_outcomes_stay_notices` | full |
| LLR-5674.3/2 | `colors.outcome` | `test_TC_6195_LLR_5674_3_capture_view_outcomes_stay_notices` | full |
| LLR-5674.3/3 | `colors.outcome` | `test_TC_6195_LLR_5674_3_capture_view_outcomes_stay_notices` | full |
| LLR-5674.4/1 | `short.lines.118` | `test_TC_6196_LLR_5674_4_notices_leave_outcome_unchanged` | partial |
| LLR-5674.4/2 | `short.lines.118` | `test_TC_6196_LLR_5674_4_notices_leave_outcome_unchanged` | partial |
| HLR-5675/1 | `short.lines.*` | `test_TC_6197_LLR_5675_1_short_outcome_whole_at_each_width` | full |
| HLR-5675/2 | `long.lines.*` | `test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width` | full |
| HLR-5675/3 | `long_no_undo.lines.*` | `test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width` | full |
| HLR-5675/4 | `long.lines.80`, `long.lines.118` | `test_TC_6200_LLR_5675_4_resize_redraws_cut` | full |
| HLR-5675/5 | `outcomes.links_migrated` | `test_TC_6219_E3_S3_9_width_zero_blank_and_startup_outcome_painted` | full |
| HLR-5675/6 | `wide.line_80`, `wide.line_118` | `test_TC_6201_LLR_5675_5_wide_glyph_cells_one_row` | full |
| LLR-5675.1/1 | `short.lines.196` | `test_TC_6197_LLR_5675_1_short_outcome_whole_at_each_width` | full |
| LLR-5675.1/2 | `short.lines.194` | `test_TC_6197_LLR_5675_1_short_outcome_whole_at_each_width` | full |
| LLR-5675.1/3 | `short.lines.118` | `test_TC_6197_LLR_5675_1_short_outcome_whole_at_each_width` | full |
| LLR-5675.1/4 | `short.lines.80` | `test_TC_6197_LLR_5675_1_short_outcome_whole_at_each_width` | full |
| LLR-5675.2/1 | `long.lines.196` | `test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width` | full |
| LLR-5675.2/2 | `long.lines.194` | `test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width` | full |
| LLR-5675.2/3 | `long.lines.118` | `test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width` | full |
| LLR-5675.2/4 | `long.lines.80` | `test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width` | full |
| LLR-5675.3/1 | `long_no_undo.lines.196` | `test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width` | full |
| LLR-5675.3/2 | `long_no_undo.lines.194` | `test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width` | full |
| LLR-5675.3/3 | `long_no_undo.lines.118` | `test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width` | full |
| LLR-5675.3/4 | `long_no_undo.lines.80` | `test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width` | full |
| LLR-5675.4/1 | `long.lines.80` | `test_TC_6200_LLR_5675_4_resize_redraws_cut` | full |
| LLR-5675.4/2 | `long.lines.118` | `test_TC_6200_LLR_5675_4_resize_redraws_cut` | full |
| LLR-5675.4/3 | `outcomes.links_migrated` | `test_TC_6219_E3_S3_9_width_zero_blank_and_startup_outcome_painted` | full |
| LLR-5675.5/1 | `wide.line_80`, `wide.cell_width_80`, `wide.codepoints_80` | `test_TC_6201_LLR_5675_5_wide_glyph_cells_one_row` | full |
| LLR-5675.5/2 | `wide.line_118`, `wide.cell_width_118` | `test_TC_6201_LLR_5675_5_wide_glyph_cells_one_row` | full |
| HLR-5676/1 | `markup.line` | `test_TC_6202_LLR_5676_1_markup_literal_no_action` | full |
| HLR-5676/2 | `markup.line` | `test_TC_6203_LLR_5676_2_census_holds_with_safe_status_sink` | full |
| HLR-5676/3 | `control.cleaned`, `control.line` | `test_TC_6204_LLR_5676_3_controls_and_line_breaks_cleaned` | full |
| LLR-5676.1/1 | `markup.line` | `test_TC_6202_LLR_5676_1_markup_literal_no_action` | full |
| LLR-5676.1/2 | `colors.outcome`, `colors.suffix` | `test_TC_6202_LLR_5676_1_markup_literal_no_action` | full |
| LLR-5676.2/1 | `markup.text` | `test_TC_6203_LLR_5676_2_census_holds_with_safe_status_sink` | full |
| LLR-5676.2/2 | `markup.line` | `test_TC_6203_LLR_5676_2_census_holds_with_safe_status_sink` | full |
| LLR-5676.3/1 | `control.cleaned`, `control.line` | `test_TC_6204_LLR_5676_3_controls_and_line_breaks_cleaned` | full |
| LLR-5676.3/2 | `control.line` | `test_TC_6204_LLR_5676_3_controls_and_line_breaks_cleaned` | full |
| HLR-5677/1 | `outcomes.cascade.text`, `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| HLR-5677/2 | `outcomes.cascade_band.118.line`, `outcomes.cascade_band.80.line` | `test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80` | full |
| HLR-5677/3 | `outcomes.phase_kept`, `outcomes.phase_counted`, `outcomes.phase_reached` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| HLR-5677/4 | `outcomes.milestone_*` | `test_TC_6207_LLR_5677_3_milestone_toggle_outcomes` | full |
| HLR-5677/5 | `outcomes.link_added`, `outcomes.link_removed` | `test_TC_6208_LLR_5677_4_link_add_remove_outcomes` | full |
| HLR-5677/6 | `outcomes.links_migrated*`, `outcomes.milestones_converted` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| HLR-5677/7 | `outcomes.cascade.line`, `outcomes.phase_kept` | `test_TC_6210_LLR_5677_6_no_toast_for_moved_outcomes` | partial |
| LLR-5677.1/1 | `outcomes.cascade.shipped`, `outcomes.cascade.text`, `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| LLR-5677.1/2 | `outcomes.cascade_band.118.line` | `test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80` | full |
| LLR-5677.1/3 | `outcomes.cascade_band.80.line` | `test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80` | full |
| LLR-5677.2/1 | `outcomes.phase_kept` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| LLR-5677.2/2 | `outcomes.phase_reached` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| LLR-5677.2/3 | `outcomes.phase_counted` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| LLR-5677.3/1 | `outcomes.milestone_clear` | `test_TC_6207_LLR_5677_3_milestone_toggle_outcomes` | full |
| LLR-5677.3/2 | `outcomes.milestone_set` | `test_TC_6207_LLR_5677_3_milestone_toggle_outcomes` | full |
| LLR-5677.3/3 | `outcomes.milestone_set_moved` | `test_TC_6207_LLR_5677_3_milestone_toggle_outcomes` | full |
| LLR-5677.3/4 | `outcomes.milestone_set_late` | `test_TC_6207_LLR_5677_3_milestone_toggle_outcomes` | full |
| LLR-5677.4/1 | `outcomes.link_added` | `test_TC_6208_LLR_5677_4_link_add_remove_outcomes` | full |
| LLR-5677.4/2 | `outcomes.link_removed` | `test_TC_6208_LLR_5677_4_link_add_remove_outcomes` | full |
| LLR-5677.5/1 | `outcomes.links_migrated` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| LLR-5677.5/2 | `outcomes.links_migrated_one` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| LLR-5677.5/3 | `outcomes.milestones_converted` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| LLR-5677.6/1 | `outcomes.cascade.line`, `outcomes.phase_kept` | `test_TC_6210_LLR_5677_6_no_toast_for_moved_outcomes` | partial |
| HLR-5678/1 | `outcomes.undo_single` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| HLR-5678/2 | `outcomes.undo_milestones` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| HLR-5678/3 | `outcomes.undo_migration` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| HLR-5678/4 | `outcomes.undo_template` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| HLR-5678/5 | `outcomes.cascade.line` | `test_TC_6212_LLR_5678_2_cascade_undo_clears_silently` | full |
| HLR-5678/6 | `colors.outcome` | `test_TC_6213_LLR_5678_3_nothing_to_undo_refusal_stays_notice` | full |
| LLR-5678.1/1 | `outcomes.undo_single` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-5678.1/2 | `outcomes.undo_milestones` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-5678.1/3 | `outcomes.undo_migration` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-5678.1/4 | `outcomes.undo_template` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-5678.1/5 | `outcomes.undo_single` (quick-add text) | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | partial |
| LLR-5678.2/1 | `outcomes.cascade.line` | `test_TC_6212_LLR_5678_2_cascade_undo_clears_silently` | full |
| LLR-5678.3/1 | `short.lines.118` | `test_TC_6213_LLR_5678_3_nothing_to_undo_refusal_stays_notice` | full |
| LLR-5678.4/1 | `board bytes` | `test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back` | full |
| LLR-5678.4/2 | `board bytes` | `test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back` | full |
| LLR-5678.4/3 | `board bytes` | `test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back` | full |
| LLR-5678.4/4 | `board bytes` | `test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back` | full |
| LLR-5678.4/5 | `board bytes` | `test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back` | full |
| HLR-5679/1 | `keybar.primary`, `keybar.more`, `bindings` | `test_TC_6214_LLR_5679_1_no_key_changes_and_bindings` | full |
| HLR-5679/2 | `wide.line_80`, `control.line` | `test_TC_6215_LLR_5679_2_windows_wide_glyph_and_control_one_row` | full |
| LLR-5679.1/1 | `keybar.primary`, `keybar.more` | `test_TC_6214_LLR_5679_1_no_key_changes_and_bindings` | full |
| LLR-5679.1/2 | `bindings` | `test_TC_6214_LLR_5679_1_no_key_changes_and_bindings` | full |
| LLR-5679.2/1 | `wide.line_80`, `wide.cell_width_80` | `test_TC_6215_LLR_5679_2_windows_wide_glyph_and_control_one_row` | full |
| LLR-5679.2/2 | `control.line` | `test_TC_6215_LLR_5679_2_windows_wide_glyph_and_control_one_row` | full |

## Amended canon case rows

Cases for the amended canon ids the requirement file names (trace_check CASE rows).

| Case | Example id | Test name | Full or partial |
|---|---|---|---|
| HLR-202/1 | `colors.outcome`, `colors.suffix` | `test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue` | full |
| HLR-206/1 | `outcomes.phase_kept` | `test_AT_206_a_finished_task_says_it_keeps_its_row` | full |
| HLR-310/1 | `outcomes.phase_counted` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| HLR-604/1 | `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| HLR-1103/1 | `outcomes.undo_single` | `test_AT_1103_undo_names_the_single_task` | full |
| LLR-2202.1/1 | `short.lines.118` | `test_TC_6217_LLR_5673_2_failed_switch_restores_outcome` | full |
| LLR-401.1/1 | `markup.text` | `test_TC_6203_LLR_5676_2_census_holds_with_safe_status_sink` | full |
| LLR-4404.7/1 | `colors.outcome` | `test_TC_6195_LLR_5674_3_capture_view_outcomes_stay_notices` | full |
| LLR-5015.2/1 | `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| LLR-502.1/1 | `outcomes.link_added`, `outcomes.link_removed` | `test_TC_6208_LLR_5677_4_link_add_remove_outcomes` | full |
| LLR-505.3/1 | `outcomes.links_migrated` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| LLR-505.3/2 | `outcomes.undo_migration` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-601.2/1 | `outcomes.milestone_set` | `test_TC_6207_LLR_5677_3_milestone_toggle_outcomes` | full |
| LLR-602.1/1 | `outcomes.phase_kept`, `outcomes.phase_reached` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| LLR-604.3/1 | `outcomes.cascade.line` | `test_AT_609_the_editor_date_save_routes_through_the_cascade` | full |
| LLR-604.4/1 | `outcomes.cascade.line` | `test_AT_608_m_reapplies_the_last_move_under_the_next_mode` | full |
| LLR-605.3/1 | `outcomes.milestones_converted` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| LLR-605.3/2 | `outcomes.undo_milestones` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-701.3/1 | `outcomes.cascade_band.118.line`, `outcomes.cascade_band.80.line` | `test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80` | full |
| LLR-202.2/1 | `colors.outcome`, `colors.suffix` | `test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue` | full |
| LLR-206.1/1 | `outcomes.phase_kept` | `test_AT_206_a_finished_task_says_it_keeps_its_row` | full |
| LLR-206.1/2 | `outcomes.phase_kept` | `test_TC_208_only_the_move_that_finishes_notifies` | full |
| LLR-310.1/1 | `outcomes.phase_counted` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| HLR-602/1 | `outcomes.phase_kept`, `outcomes.phase_reached` | `test_TC_6206_LLR_5677_2_phase_done_outcomes` | full |
| LLR-604.2/1 | `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| LLR-604.2/2 | `outcomes.cascade_band.118.line`, `outcomes.cascade_band.80.line` | `test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80` | full |
| HLR-605/1 | `outcomes.milestones_converted` | `test_TC_6209_LLR_5677_5_migration_and_offer_outcomes` | full |
| HLR-605/2 | `outcomes.undo_milestones` | `test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line` | full |
| LLR-1103.1/1 | `outcomes.undo_single` | `test_AT_1103_undo_names_the_single_task` | full |
| LLR-5015.3/1 | `outcomes.cascade.line` | `test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line` | full |
| LLR-5015.5/1 | `long.lines.80` | `test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width` | full |
| LLR-5015.5/2 | `long_no_undo.lines.80` | `test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width` | full |
| HLR-2202/1 | `short.lines.118` | `test_TC_6191_LLR_5673_2_board_switch_clears_outcome` | full |
| HLR-2202/2 | `short.lines.118` | `test_TC_6217_LLR_5673_2_failed_switch_restores_outcome` | full |
| LLR-5655.1/1 | incS1 `toasts.due_fri_118` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-5655.1/2 | incS1 `toasts.start_fri_118` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-5655.2/1 | incS1 `toasts.direct_due_today` | `test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start` | full |
| LLR-5655.3/1 | incS1 `toasts.clear_due` | `test_TC_6121_LLR_5655_3_enter_clear_due_and_start` | full |
| LLR-5656.1/1 | incS1 `week.week_later.toast_118` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| LLR-5656.2/1 | incS1 `week.week_earlier.toast_118` | `test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade` | full |
| LLR-5656.3/1 | incS1 `week.refusal` | `test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing` | full |
| LLR-202.1/1 | `keybar.primary`, `keybar.more` | `test_TC_6214_LLR_5679_1_no_key_changes_and_bindings` | full |
| LLR-5651.1/1 | incS1 `keymap.delete_row` | `test_TC_6101_LLR_5651_1_delete_row_has_no_d_alias` | full |
| LLR-5651.2/1 | incS1 `keymap.d_w_W_rows` | `test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope` | full |
| LLR-401.2/1 | `markup.text` | `test_TC_405_a_markup_off_notify_shows_the_raw_text` | full |
| LLR-5513.7/1 | `TC_5755` | `test_TC_5755_the_toast_text` | full |
| LLR-4405.7/1 | `TC_4547` | `test_TC_4547_nothing_to_undo` | full |
| LLR-4405.15/1 | `TC_4555` | `test_TC_4555_a_successful_undo_says_so` | full |
| LLR-5514.8/1 | `TC_5768` | `test_TC_5768_undo_when_the_task_is_gone` | full |
