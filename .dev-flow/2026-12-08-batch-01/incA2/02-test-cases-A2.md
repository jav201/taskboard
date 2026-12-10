# Test cases — incA2, plan finish as a fact (batch 2026-12-08-batch-01)

Requirements: `01-requirements.md` (US-5001 · HLR-5011..5016 · LLR-5011.1–5016.4 · AT-5011..5016).
Tests: `tests/test_project_finish.py` (the independent tester's file; both file groups and the
black-box ATs). One row per alternative of a requirement; the expected value of every row is the
requirement's own example or is computed in the test from the shipped axis/board functions —
never hand-counted, never taken from the product's new code.

Fixture F (requirements §1): TODAY 2026-01-08 — Portal (lime, due 01-15; finish 01-12, gap +3),
Signals (violet, due 01-08; finish 01-11, gap −3), Refresh (sky, no due; finish 01-10),
Empty (pink, due 01-20; no finish). The extra boards (on-the-due, past, early, far, solo, quiet,
bare, dateless) exist only for the arms F does not hold.

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5011/1 | AT-5011 | test_AT_5011_the_fact_over_fixture_F | full |
| HLR-5012/1 | AT-5012 | test_AT_5012_the_gantt_row_through_keys | full |
| HLR-5013/1 | AT-5012 | test_AT_5012_the_gantt_row_through_keys | full |
| HLR-5014/1 | AT-5013 | test_AT_5013_the_bands_through_keys | full |
| HLR-5015/1 | AT-5014 | test_AT_5014_the_toast_through_keys | full |
| HLR-5016/1 | AT-5015 | test_AT_5015_the_legend_through_keys | full |
| HLR-5016/2 | AT-5016 | test_AT_5016_the_name_is_plan_finish | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5011.1/1 | TC-5131 | test_TC_5131_the_latest_open_due_is_the_plan_finish | full |
| LLR-5011.1/2 | TC-5131 | test_TC_5131_the_latest_open_due_is_the_plan_finish | full |
| LLR-5011.1/3 | TC-5131 | test_TC_5131_the_latest_open_due_is_the_plan_finish | full |
| LLR-5011.2/1 | TC-5132 | test_TC_5132_a_milestones_due_counts_as_open_dated_work | full |
| LLR-5011.2/2 | TC-5132 | test_TC_5132_a_milestones_due_counts_as_open_dated_work | full |
| LLR-5011.3/1 | TC-5133 | test_TC_5133_done_and_archived_work_never_become_the_finish | full |
| LLR-5011.3/2 | TC-5133 | test_TC_5133_done_and_archived_work_never_become_the_finish | full |
| LLR-5011.4/1 | TC-5134 | test_TC_5134_no_open_dated_work_means_no_plan_finish | full |
| LLR-5011.4/2 | TC-5134 | test_TC_5134_no_open_dated_work_means_no_plan_finish | full |
| LLR-5011.5/1 | TC-5135 | test_TC_5135_an_unreadable_due_is_undated | full |
| LLR-5011.5/2 | TC-5135 | test_TC_5135_an_unreadable_due_is_undated | full |
| LLR-5011.5/3 | TC-5135 | test_TC_5135_an_unreadable_due_is_undated | full |
| LLR-5011.5/4 | TC-5135 | test_TC_5135_an_unreadable_due_is_undated | full |
| LLR-5011.6/1 | TC-5136 | test_TC_5136_a_start_without_a_due_contributes_no_due | full |
| LLR-5011.7/1 | TC-5137 | test_TC_5137_no_project_id_never_scans_the_inbox | full |
| LLR-5011.7/2 | TC-5137 | test_TC_5137_no_project_id_never_scans_the_inbox | full |
| LLR-5011.8/1 | TC-5138 | test_TC_5138_a_moved_due_of_none_makes_the_task_undated_after | full |
| LLR-5012.1/1 | TC-5141 | test_TC_5141_the_span_field_states_the_finish_and_the_chip_column_stays | full |
| LLR-5012.1/2 | TC-5141 | test_TC_5141_the_span_field_states_the_finish_and_the_chip_column_stays | full |
| LLR-5012.1/3 | TC-5141 | test_TC_5141_the_span_field_states_the_finish_and_the_chip_column_stays | full |
| LLR-5012.1/4 | TC-5141 | test_TC_5141_the_span_field_states_the_finish_and_the_chip_column_stays | full |
| LLR-5012.2/1 | TC-5142 | test_TC_5142_the_date_form_is_ends_mon_d | full |
| LLR-5012.2/2 | TC-5142 | test_TC_5142_the_date_form_is_ends_mon_d | full |
| LLR-5012.2/3 | TC-5142 | test_TC_5142_the_date_form_is_ends_mon_d | full |
| LLR-5012.2/4 | TC-5142 | test_TC_5142_the_date_form_is_ends_mon_d | full |
| LLR-5012.3/1 | TC-5143 | test_TC_5143_no_finish_draws_no_ends_text_on_the_span_field | full |
| LLR-5012.4/1 | TC-5144 | test_TC_5144_the_gap_clause_says_spare_over_or_on_the_due | full |
| LLR-5012.4/2 | TC-5144 | test_TC_5144_the_gap_clause_says_spare_over_or_on_the_due | full |
| LLR-5012.4/3 | TC-5144 | test_TC_5144_the_gap_clause_says_spare_over_or_on_the_due | full |
| LLR-5012.5/1 | TC-5145 | test_TC_5145_no_committed_due_says_no_due | full |
| LLR-5012.6/1 | TC-5146 | test_TC_5146_the_text_starts_two_cells_right_of_the_rightmost_mark | full |
| LLR-5012.6/2 | TC-5146 | test_TC_5146_the_text_starts_two_cells_right_of_the_rightmost_mark | full |
| LLR-5012.6/3 | TC-5146 | test_TC_5146_the_text_starts_two_cells_right_of_the_rightmost_mark | full |
| LLR-5012.6/4 | TC-5146 | test_TC_5146_place_finish_writes_one_glyph_per_cell_and_sheds | full |
| LLR-5012.6/5 | TC-5146 | test_TC_5146_the_text_is_shed_when_it_would_cover_the_today_rule | full |
| LLR-5012.6/6 | TC-5146 | test_TC_5146_place_finish_writes_one_glyph_per_cell_and_sheds | full |
| LLR-5012.6/7 | TC-5146 | test_TC_5146_the_text_must_end_before_the_fields_last_cell | full |
| LLR-5012.7/1 | TC-5147 | test_TC_5147_every_gantt_line_is_exactly_the_view_width | full |
| LLR-5012.7/2 | TC-5147 | test_TC_5147_every_gantt_line_is_exactly_the_view_width | full |
| LLR-5013.1/1 | TC-5151 | test_TC_5151_the_cap_stands_at_the_plan_finish_cell | full |
| LLR-5013.1/2 | TC-5151 | test_TC_5151_the_cap_stands_at_the_plan_finish_cell | full |
| LLR-5013.1/3 | TC-5151 | test_TC_5151_the_cap_stands_at_the_plan_finish_cell | full |
| LLR-5013.2/1 | TC-5152 | test_TC_5152_no_dashed_run_between_the_diamond_and_the_cap | full |
| LLR-5013.2/2 | TC-5152 | test_TC_5152_no_dashed_run_between_the_diamond_and_the_cap | full |
| LLR-5013.3/1 | TC-5153 | test_TC_5153_the_committed_due_diamond_is_painted_at_the_committed_due_cell | partial (R-E5-7) |
| LLR-5013.3/2 | TC-5153 | test_TC_5153_the_committed_due_diamond_is_painted_at_the_committed_due_cell | partial (R-E5-7) |
| LLR-5013.3/3 | TC-5153 | test_TC_5153_the_committed_due_diamond_stays_and_is_distinct | full |
| LLR-5013.4/1 | TC-5154 | test_TC_5154_no_cap_and_no_text_without_a_finish_or_off_window | full |
| LLR-5013.4/2 | TC-5154 | test_TC_5154_no_cap_and_no_text_without_a_finish_or_off_window | full |
| LLR-5014.1/1 | TC-5161 | test_TC_5161_the_kanban_band_states_the_finish_after_the_counts | full |
| LLR-5014.1/2 | TC-5161 | test_TC_5161_the_kanban_band_states_the_finish_after_the_counts | full |
| LLR-5014.1/3 | TC-5161 | test_TC_5161_the_kanban_band_states_the_finish_after_the_counts | full |
| LLR-5014.1/4 | TC-5161 | test_TC_5161_the_kanban_band_states_the_finish_after_the_counts | full |
| LLR-5014.1/5 | TC-5161 | test_TC_5161_the_kanban_band_states_the_finish_after_the_counts | full |
| LLR-5014.1/6 | TC-5161 | test_TC_5161_a_band_without_a_finish_states_no_ends_fact | full |
| LLR-5014.2/1 | TC-5162 | test_TC_5162_the_chainmap_band_states_the_finish_after_the_name | full |
| LLR-5014.2/2 | TC-5162 | test_TC_5162_the_chainmap_band_states_the_finish_after_the_name | full |
| LLR-5014.2/3 | TC-5162 | test_TC_5162_the_chainmap_band_states_the_finish_after_the_name | full |
| LLR-5014.2/4 | TC-5162 | test_TC_5162_the_chainmap_band_states_the_finish_after_the_name | full |
| LLR-5014.3/1 | TC-5163 | test_TC_5163_every_band_line_is_the_view_width_and_the_fact_is_whole_at_118 | full |
| LLR-5014.3/2 | TC-5163 | test_TC_5163_every_band_line_is_the_view_width_and_the_fact_is_whole_at_118 | full |
| LLR-5015.1/1 | TC-5171 | test_TC_5171_plan_move_records_the_finish_before_and_after | full |
| LLR-5015.1/2 | TC-5171 | test_TC_5171_plan_move_records_the_finish_before_and_after | full |
| LLR-5015.2/1 | TC-5172 | test_TC_5172_the_toast_states_ends_before_arrow_after | full |
| LLR-5015.3/1 | TC-5173 | test_TC_5173_the_toast_renders_no_due_for_a_missing_finish | full |
| LLR-5015.3/2 | TC-5173 | test_TC_5173_the_toast_renders_no_due_for_a_missing_finish | partial (R-E5-10) |
| LLR-5015.4/1 | TC-5174 | test_TC_5174_the_inbox_move_states_no_ends | full |
| LLR-5015.5/1 | TC-5175 | test_TC_5175_the_toast_row_never_exceeds_its_width | full |
| LLR-5015.6/1 | TC-5176 | test_TC_5176_an_unchanged_finish_states_no_ends | full |
| LLR-5015.6/2 | TC-5176 | test_TC_5176_an_unchanged_finish_states_no_ends | full |
| LLR-5016.1/1 | TC-5181 | test_TC_5181_the_legend_explains_the_cap | full |
| LLR-5016.1/2 | TC-5181 | test_TC_5181_the_legend_explains_the_cap | full |
| LLR-5016.3/1 | TC-5183 | test_TC_5183_no_legend_entry_names_a_mark_the_frame_does_not_draw | full |
| LLR-5016.3/2 | TC-5183 | test_TC_5183_no_legend_entry_names_a_mark_the_frame_does_not_draw | full |
| LLR-5016.3/3 | TC-5183 | test_TC_5183_no_legend_entry_names_a_mark_the_frame_does_not_draw | full |
| LLR-5016.4/1 | TC-5184 | test_TC_5184_no_forecast_or_predicted_in_the_new_text | full |

LLR-5016.2 is withdrawn in the requirements (no dashed run is drawn, so no entry describes one);
TC-5182 is retired with it and no row is written.

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5011/1 | LLR-5011.1–.6 | test_AT_5011_the_fact_over_fixture_F | full |
| AT-5012/1 | LLR-5012.1–.7, LLR-5013.1–.4 | test_AT_5012_the_gantt_row_through_keys | partial (R-E5-7) |
| AT-5013/1 | LLR-5014.1–.3 | test_AT_5013_the_bands_through_keys | full |
| AT-5014/1 | LLR-5015.1–.6 | test_AT_5014_the_toast_through_keys | full |
| AT-5015/1 | LLR-5016.1–.3 | test_AT_5015_the_legend_through_keys | full |
| AT-5016/1 | LLR-5016.4 | test_AT_5016_the_name_is_plan_finish | full |

## Notes on how the ATs reach the behaviour

- The gantt is key `3`, the kanban key `4`, the chain map key `6` and the legend key `?` in the
  shipped `keymap.py`. AT-5012's and AT-5013's prose names `1` and `2`; those keys are the lanes
  and the agenda views, so the ATs drive the real keys and read the painted `#board` widget.
- AT-5014's `+7d` example is driven through the app's own date-move seat (`_apply_cascade`) inside
  the running app, because no key moves a date by more than one day; every other arm of that AT
  goes through the `+` key.
- The requirement's own example for LLR-5013.3 (`◆` at Signals' 01-08) is asserted in its own test
  (`test_TC_5153_the_committed_due_diamond_is_painted_at_the_committed_due_cell`) so that the
  conflict with the shipped progress dot stays isolated; see the hand-back's open gaps.
