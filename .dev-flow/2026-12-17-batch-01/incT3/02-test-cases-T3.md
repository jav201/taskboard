# Test cases — incT3, group T3 (the lens across boards)

Requirements: `.dev-flow/2026-12-17-batch-01/incT3/01-requirements.md`.
Rulings: `.dev-flow/2026-12-17-batch-01/00-e1-rulings.md`, `00-e3-rulings.md`,
`incT3/e3-corrections.md` (including its E4 addenda E3-T3-16 unlisted `--open`
board, E3-T3-17 the `_read_board_path` safe-reader seam, and E3-T3-19 the
foreign-row jump failure).
Id patterns for trace_check: `US-5603`, `HLR-562*`, `LLR-562*`, `AT-562*`,
`TC-59[89]*`, `TC-60[0-2]*`. E5 rulings R-E5-1/R-E5-2 add TC-6026–TC-6028.

Every expected value is read from
`.dev-flow/2026-12-17-batch-01/incT3/examples/examples.json` (regenerated with
the E4 addenda: `unlisted`, `jump_failure`) — never retyped, never
hand-counted. `full` = the product itself (the real `TaskboardApp` through
keys, `lens.py`, the real keymap/palette/help or the raw file bytes) produces
what is asserted.

## Case table

| requirement / alternative | example id | test name | full or partial |
|---|---|---|---|
| US-5603/1 | AT-5621, AT-5622, AT-5626 | test_AT_5621_the_tag_picker; test_AT_5622_the_composed_lens; test_AT_5626_jump_and_leave | full |
| HLR-5621/1 | picker.head, picker.keys_line | test_TC_5982_picker_head_and_key_line_are_painted | full |
| HLR-5621/2 | picker.rows_open_dev, picker.lines_open_dev | test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile; test_TC_5983_painted_picker_lines_dev_ops_and_no_tags | full |
| HLR-5621/3 | picker.initial_cursor | test_TC_5981_hash_opens_picker_in_kanban_and_gantt_and_guards; test_TC_5981_initial_cursor_follows_the_lens_and_rows | full |
| HLR-5621/4 | picker.width_cases, picker.many_rows_count | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| HLR-5621/5 | AT-5621 | test_AT_5621_the_tag_picker | full |
| LLR-5621.1/1 | picker.initial_cursor.no_lens | test_TC_5981_initial_cursor_follows_the_lens_and_rows | full |
| LLR-5621.1/2 | picker.initial_cursor.current_acme | test_TC_5981_initial_cursor_follows_the_lens_and_rows | full |
| LLR-5621.1/3 | picker.initial_cursor.current_every | test_TC_5981_initial_cursor_follows_the_lens_and_rows | full |
| LLR-5621.1/4 | picker.initial_cursor.current_globex | test_TC_5981_initial_cursor_follows_the_lens_and_rows | full |
| LLR-5621.1/5 | picker.initial_cursor.no_tags | test_TC_5981_initial_cursor_follows_the_lens_and_rows | full |
| LLR-5621.1/6 | picker.initial_cursor | test_TC_5981_hash_opens_picker_in_kanban_and_gantt_and_guards | full |
| LLR-5621.2/1 | picker.head | test_TC_5982_picker_head_and_key_line_are_painted | full |
| LLR-5621.2/2 | picker.keys_line | test_TC_5982_picker_head_and_key_line_are_painted | full |
| LLR-5621.3/1 | picker.rows_open_dev | test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile | full |
| LLR-5621.3/2 | picker.lines_open_dev | test_TC_5983_painted_picker_lines_dev_ops_and_no_tags | full |
| LLR-5621.3/3 | picker.rows_open_ops | test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile | full |
| LLR-5621.3/4 | picker.lines_open_ops | test_TC_5983_painted_picker_lines_dev_ops_and_no_tags | full |
| LLR-5621.3/5 | tag_rows_archived | test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile | full |
| LLR-5621.3/6 | picker.no_tag_rows, picker.no_tag_lines | test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile; test_TC_5983_painted_picker_lines_dev_ops_and_no_tags | full |
| LLR-5621.4/1 | picker.lines_open_dev | test_TC_5984_cursor_moves_clamps_and_marks_only_the_cursor_row | full |
| LLR-5621.5/1 | lenses.acme | test_TC_5985_enter_returns_choice_and_composes_the_two_lenses | full |
| LLR-5621.5/2 | lenses.every | test_TC_5985_enter_returns_choice_and_composes_the_two_lenses | full |
| LLR-5621.6/1 | lenses.acme.label | test_TC_5986_esc_cancels_and_writes_nothing | full |
| LLR-5621.6/2 | lenses.acme.label | test_TC_5986_esc_cancels_and_writes_nothing | full |
| LLR-5621.7/1 | picker.width_cases.rows_194 | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| LLR-5621.7/2 | picker.width_cases.rows_118 | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| LLR-5621.7/3 | picker.width_cases.rows_80 | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| LLR-5621.7/4 | picker.many_rows_count | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| LLR-5621.7/5 | picker.width_cases.tag | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| HLR-5622/1 | lenses.acme, lenses.every | test_AT_5622_the_composed_lens | full |
| LLR-5622.1/1 | lenses.acme.project_ids | test_TC_5987_compose_puts_the_open_board_first_and_keeps_orders | full |
| LLR-5622.1/2 | lenses.every.project_ids | test_TC_5987_compose_puts_the_open_board_first_and_keeps_orders | full |
| LLR-5622.1/3 | lenses.acme_open_ops.project_ids | test_TC_5987_compose_puts_the_open_board_first_and_keeps_orders | full |
| LLR-5622.2/1 | lenses.acme | test_TC_5988_open_objects_are_real_foreign_objects_are_copies | full |
| LLR-5622.2/2 | lenses.acme | test_TC_5988_open_objects_are_real_foreign_objects_are_copies | full |
| LLR-5622.2/3 | lenses.acme | test_TC_5988_open_objects_are_real_foreign_objects_are_copies | full |
| LLR-5622.2/4 | lenses.acme | test_TC_5988_open_objects_are_real_foreign_objects_are_copies | full |
| LLR-5622.3/1 | lenses.acme.project_ids, lenses.acme.task_ids | test_TC_5989_prefixed_ids_project_id_and_dependency_remap | full |
| LLR-5622.3/2 | remapped_dep.depends_on | test_TC_5989_prefixed_ids_project_id_and_dependency_remap | full |
| LLR-5622.3/3 | lenses.acme.task_ids | test_TC_5989_prefixed_ids_project_id_and_dependency_remap | full |
| LLR-5622.4/1 | lenses.every.task_count, lenses.every.task_ids | test_TC_5990_tasks_follow_projects_and_archived_state | full |
| LLR-5622.4/2 | lenses.acme.task_ids | test_TC_5990_tasks_follow_projects_and_archived_state | full |
| LLR-5622.4/3 | lenses.lanzamiento.task_ids | test_TC_5990_tasks_follow_projects_and_archived_state | full |
| LLR-5622.4/4 | phase_merge.task_phases | test_TC_5990_tasks_follow_projects_and_archived_state | full |
| LLR-5622.5/1 | recompose.before_task_ids | test_TC_5991_edit_saved_in_lens_recomposes_and_moves_selection | full |
| LLR-5622.5/2 | recompose.after_task_ids, recompose.removed | test_TC_5991_edit_saved_in_lens_recomposes_and_moves_selection | full |
| LLR-5622.5/3 | recompose.selection, recompose.label | test_TC_5991_edit_saved_in_lens_recomposes_and_moves_selection | full |
| LLR-5622.6/1 | unlisted.project_ids, unlisted.task_ids | test_TC_6024_unlisted_open_board_is_prepended_and_unprefixed; test_TC_6024_unlisted_open_board_enters_lens_and_foreign_row_jumps | full |
| LLR-5622.6/2 | unlisted.label | test_TC_6024_unlisted_open_board_is_prepended_and_unprefixed; test_TC_6024_unlisted_open_board_enters_lens_and_foreign_row_jumps | full |
| LLR-5622.6/3 | unlisted.origins.open, unlisted.origins.foreign | test_TC_6024_unlisted_open_board_is_prepended_and_unprefixed | full |
| LLR-5622.6/4 | unlisted.jump | test_TC_6024_unlisted_open_board_enters_lens_and_foreign_row_jumps | full |
| HLR-5623/1 | lenses.acme.label, phase_merge.merged | test_TC_5992_merged_phases_and_last_phase_mapping; test_AT_5623_the_label_and_the_phases | full |
| LLR-5623.1/1 | phase_merge.merged, phase_merge.task_phases | test_TC_5992_merged_phases_and_last_phase_mapping | full |
| LLR-5623.1/2 | lenses.acme.phases | test_TC_5992_merged_phases_and_last_phase_mapping | full |
| LLR-5623.2/1 | lenses.acme.label | test_TC_5993_lens_label_text_colour_and_singulars | full |
| LLR-5623.2/2 | lenses.every.label | test_TC_5993_lens_label_text_colour_and_singulars | full |
| LLR-5623.2/3 | lenses.solo.label | test_TC_5993_lens_label_text_colour_and_singulars | full |
| LLR-5623.2/4 | lenses.archived.label | test_TC_5993_lens_label_text_colour_and_singulars | full |
| LLR-5623.2/5 | lenses.acme.label | test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag | full |
| LLR-5623.3/1 | lenses.acme.label | test_TC_6019_label_board_keeps_lens_label_and_directories | full |
| LLR-5623.3/2 | lenses.acme.label | test_TC_6019_label_board_keeps_lens_label_and_directories | full |
| LLR-5623.3/3 | lenses.acme.label | test_TC_6019_label_board_keeps_lens_label_and_directories | full |
| HLR-5624/1 | refusal.text, board_wide_refusal.messages | test_AT_5624_editing_in_a_lens | full |
| LLR-5624.1/1 | refusal.text | test_TC_5994_foreign_row_refuses_all_thirteen_keys_and_clips_title | full |
| LLR-5624.1/2 | refusal.clipped_text | test_TC_5994_foreign_row_refuses_all_thirteen_keys_and_clips_title | full |
| LLR-5624.2/1 | lens_undo.after_move, recompose | test_TC_5995_own_row_edit_keys_apply_to_dev_only | full |
| LLR-5624.3/1 | lenses.every.project_ids | test_TC_5996_editor_reads_open_board_projects_phases_people_marks | full |
| LLR-5624.3/2 | phases, lens phases | test_TC_5996_editor_reads_open_board_projects_phases_people_marks | full |
| LLR-5624.3/3 | recompose.after_task_ids, recompose.selection | test_TC_5996_editor_reads_open_board_projects_phases_people_marks | full |
| LLR-5624.4/1 | board_wide_refusal.messages.L | test_TC_5997_link_refused_in_kanban_and_gantt | full |
| LLR-5624.4/2 | board_wide_refusal.messages.L | test_TC_5997_link_refused_in_kanban_and_gantt | full |
| LLR-5624.4/3 | board_wide_refusal.messages.L | test_TC_6026_details_modal_L_refused_in_a_lens | full |
| LLR-5624.5/1 | board_wide_refusal.messages | test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows | full |
| LLR-5624.5/2 | board_wide_refusal.every_title | test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows | full |
| LLR-5624.6/1 | lens_undo.after_undo | test_TC_6021_undo_restores_only_open_board_entry_in_lens | full |
| LLR-5624.6/2 | lens_undo.after_undo | test_TC_6021_undo_restores_only_open_board_entry_in_lens | full |
| LLR-5624.7/1 | board_wide_refusal.messages.I | test_TC_6028_I_templates_refused_in_a_lens; test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows | full |
| LLR-5624.8/1 | board_wide_refusal.messages.L | test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens | full |
| HLR-5625/1 | origins, lenses.acme | test_AT_5625_origin_and_no_foreign_writes | full |
| LLR-5625.1/1 | origins.open_project | test_TC_5998_origin_for_open_foreign_and_outside | full |
| LLR-5625.1/2 | origins.foreign_project | test_TC_5998_origin_for_open_foreign_and_outside | full |
| LLR-5625.1/3 | origins.foreign_task | test_TC_5998_origin_for_open_foreign_and_outside | full |
| LLR-5625.1/4 | origins.open_task | test_TC_5998_origin_for_open_foreign_and_outside | full |
| LLR-5625.1/5 | origins.outside | test_TC_5998_origin_for_open_foreign_and_outside | full |
| LLR-5625.2/1 | lenses.acme | test_TC_5999_nothing_writes_another_boards_file_in_a_session | full |
| LLR-5625.2/2 | lenses.acme | test_TC_5999_nothing_writes_another_boards_file_in_a_session | full |
| LLR-5625.3/1 | lenses.acme | test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic | full |
| LLR-5625.3/2 | lenses.acme | test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic | full |
| LLR-5625.3/3 | lenses.acme | test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic | full |
| HLR-5626/1 | jump, lenses.acme.label | test_AT_5626_jump_and_leave | full |
| LLR-5626.1/1 | jump.board_id, jump.task_id | test_TC_6000_enter_on_a_foreign_row_opens_it_on_its_board | full |
| LLR-5626.1/2 | jump.board_id, jump.task_id | test_TC_6000_enter_on_a_foreign_row_opens_it_on_its_board | full |
| LLR-5626.2/1 | lenses.acme.label | test_TC_6001_esc_clears_search_then_focus_then_the_lens | full |
| LLR-5626.3/1 | lenses.acme.label | test_TC_6002_leaving_restores_open_board_and_previous_selection | full |
| LLR-5626.3/2 | lenses.acme.label | test_TC_6002_leaving_restores_open_board_and_previous_selection | full |
| LLR-5626.4/1 | lenses.acme.label | test_TC_6022_reentry_keeps_home_and_prev_selection_empty_lens_none | full |
| LLR-5626.4/2 | lenses.acme.label | test_TC_6022_reentry_keeps_home_and_prev_selection_empty_lens_none | full |
| LLR-5626.5/1 | jump_failure.missing | test_TC_6025_jump_failure_keeps_lens_and_names_the_target | full |
| LLR-5626.5/2 | jump_failure.unreadable | test_TC_6025_jump_failure_keeps_lens_and_names_the_target | full |
| LLR-5626.5/3 | lenses.acme.label | test_TC_6025_jump_failure_keeps_lens_and_names_the_target | full |
| HLR-5627/1 | palette.tag_lens, palette.marks_manager | test_AT_5627_the_keys | full |
| LLR-5627.1/1 | palette.tag_lens, palette.marks_manager | test_TC_6003_keymap_seats_palette_strings_and_bars | full |
| LLR-5627.1/2 | palette.tag_lens | test_TC_6003_keymap_seats_palette_strings_and_bars | full |
| LLR-5627.1/3 | palette.marks_manager | test_TC_6003_keymap_seats_palette_strings_and_bars | full |
| LLR-5627.1/4 | palette.help_global, palette.help_view_keys | test_TC_6003_keymap_seats_palette_strings_and_bars | full |
| LLR-5627.2/1 | palette.marks_manager | test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert | full |
| LLR-5627.2/2 | palette.marks_manager | test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert | full |
| LLR-5627.2/3 | palette.marks_manager | test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert | full |
| LLR-5627.2/4 | palette.marks_manager | test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert | full |
| LLR-5627.3/1 | picker.head | test_TC_6005_tag_picker_binds_only_the_four_priority_keys_and_no_input | full |
| LLR-5627.3/2 | picker.lines_open_dev | test_TC_6005_other_keys_in_the_picker_change_nothing | full |
| LLR-5627.4/1 | palette.tag_lens, palette.marks_manager | test_TC_6006_layer0_palette_commands_list_both_for_kanban_and_gantt | full |
| LLR-5627.4/2 | palette.tag_lens, palette.marks_manager | test_TC_6006_palette_opens_each_screen_and_help_lists_both | full |
| LLR-5627.4/3 | palette.help_global, palette.help_view_keys | test_TC_6006_palette_opens_each_screen_and_help_lists_both | full |
| HLR-5628/1 | freshness.before, freshness.after_tag_acme | test_AT_5628_freshness_and_switching | full |
| LLR-5628.1/1 | freshness.before, freshness.after_tag_acme | test_TC_6007_hash_reads_other_boards_again | full |
| LLR-5628.2/1 | freshness.after_tag_acme | test_TC_6008_enter_rereads_and_lens_is_a_snapshot | full |
| LLR-5628.2/2 | freshness.after_tag_acme.lens_projects | test_TC_6008_enter_rereads_and_lens_is_a_snapshot | full |
| LLR-5628.2/3 | freshness.after_second_change | test_TC_6008_enter_rereads_and_lens_is_a_snapshot | full |
| LLR-5628.3/1 | lenses.acme.label | test_TC_6009_switch_views_leaves_lens_setup_stages_open_board | full |
| LLR-5628.3/2 | lenses.acme.label | test_TC_6009_switch_views_leaves_lens_setup_stages_open_board | full |
| LLR-5628.3/3 | lenses.acme.label | test_TC_6009_switch_views_leaves_lens_setup_stages_open_board | full |
| LLR-5628.4/1 | lenses.acme | test_TC_6010_home_open_card_reads_the_open_board_not_the_lens | full |
| LLR-5628.5/1 | lenses.acme.label | test_TC_6011_home_open_drops_lens_and_rollback_restores_it | full |
| LLR-5628.5/2 | lenses.acme.label | test_TC_6011_home_open_drops_lens_and_rollback_restores_it | full |
| LLR-5628.5/3 | lenses.acme.label | test_TC_6011_home_open_drops_lens_and_rollback_restores_it | full |
| LLR-5628.6/1 | lenses.acme | test_TC_6023_team_sync_and_report_use_the_real_open_board | full |
| LLR-5628.6/2 | lenses.acme | test_TC_6023_team_sync_and_report_use_the_real_open_board | full |
| HLR-5629/1 | missing, unreadable, notice_list | test_AT_5629_hostile_and_windows_reads | full |
| LLR-5629.1/1 | missing, notice_list | test_TC_6012_missing_board_state_rows_notice_and_lens | full |
| LLR-5629.1/2 | notice_list | test_TC_6012_missing_board_state_rows_notice_and_lens | full |
| LLR-5629.1/3 | missing | test_TC_6012_picker_paints_missing_notice_and_lens_skips_it | full |
| LLR-5629.2/1 | unreadable | test_TC_6013_unreadable_forms_skip_name_and_add_no_file | full |
| LLR-5629.2/2 | unreadable | test_TC_6013_unreadable_forms_skip_name_and_add_no_file | full |
| LLR-5629.2/3 | unreadable | test_TC_6013_unreadable_forms_skip_name_and_add_no_file | full |
| LLR-5629.2/4 | unreadable | test_TC_6013_permission_error_from_injected_reader_is_unreadable | full |
| LLR-5629.2/5 | unreadable | test_TC_6013_picker_paints_unreadable_and_enter_warns_when_it_changes | full |
| LLR-5629.2/6 | unreadable | test_TC_6013_unreadable_forms_skip_name_and_add_no_file | full |
| LLR-5629.3/1 | hostile_tags[0] | test_TC_6014_hostile_stored_tags_read_as_no_tags_and_never_raise | full |
| LLR-5629.3/2 | hostile_tags[1] | test_TC_6014_hostile_stored_tags_read_as_no_tags_and_never_raise | full |
| LLR-5629.3/3 | hostile_tags[2] | test_TC_6014_hostile_stored_tags_read_as_no_tags_and_never_raise | full |
| LLR-5629.3/4 | hostile_tags[3] | test_TC_6014_hostile_stored_tags_read_as_no_tags_and_never_raise | full |
| LLR-5629.4/1 | G:\boards\ops\board.json | test_TC_6015_reader_seam_receives_the_registry_path_verbatim | full |
| LLR-5629.4/2 | g:\Boards\ops\..\ops\board.json | test_TC_6015_reader_seam_receives_the_registry_path_verbatim | full |
| LLR-5629.5/1 | refusal.brackets_text | test_TC_6016_brackets_are_painted_and_notified_literally | full |
| LLR-5629.5/2 | refusal.brackets_text | test_TC_6016_brackets_are_painted_and_notified_literally | full |
| AT-5621/1 | picker.head, picker.lines_open_dev | test_AT_5621_the_tag_picker | full |
| AT-5621/2 | picker.width_cases | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| AT-5621/3 | picker.initial_cursor | test_AT_5621_the_tag_picker | full |
| AT-5621/4 | lenses.acme, lenses.every | test_AT_5621_the_tag_picker | full |
| AT-5622/1 | lenses.acme | test_AT_5622_the_composed_lens | full |
| AT-5622/2 | lenses.every | test_AT_5622_the_composed_lens | full |
| AT-5622/3 | lenses.acme_open_ops | test_AT_5622_the_composed_lens | full |
| AT-5622/4 | unlisted | test_TC_6024_unlisted_open_board_enters_lens_and_foreign_row_jumps | full |
| AT-5623/1 | lenses.acme.label | test_AT_5623_the_label_and_the_phases | full |
| AT-5623/2 | lenses.every.label, lenses.solo.label | test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag | full |
| AT-5623/3 | lenses.acme.label | test_AT_5623_the_label_and_the_phases | full |
| AT-5623/4 | phase_merge.merged | test_AT_5623_the_label_and_the_phases | full |
| AT-5624/1 | refusal.text | test_AT_5624_editing_in_a_lens | full |
| AT-5624/2 | board_wide_refusal.messages | test_AT_5624_editing_in_a_lens | full |
| AT-5624/3 | lens_undo | test_AT_5624_editing_in_a_lens | full |
| AT-5624/4 | recompose | test_AT_5624_editing_in_a_lens | full |
| AT-5625/1 | origins | test_AT_5625_origin_and_no_foreign_writes | full |
| AT-5625/2 | lenses.acme | test_AT_5625_origin_and_no_foreign_writes | full |
| AT-5625/3 | lenses.acme | test_AT_5625_origin_and_no_foreign_writes | full |
| AT-5626/1 | jump | test_AT_5626_jump_and_leave | full |
| AT-5626/2 | lenses.acme.label | test_AT_5626_jump_and_leave | full |
| AT-5626/3 | lenses.acme.label | test_AT_5626_jump_and_leave | full |
| AT-5626/4 | lenses.acme.label | test_AT_5626_jump_and_leave | full |
| AT-5626/5 | jump_failure.missing | test_AT_5626_jump_and_leave | full |
| AT-5627/1 | palette.tag_lens, palette.marks_manager | test_AT_5627_the_keys | full |
| AT-5627/2 | palette.marks_manager | test_AT_5627_the_keys | full |
| AT-5627/3 | picker.lines_open_dev | test_AT_5627_the_keys | full |
| AT-5627/4 | palette.help_global, palette.help_view_keys | test_AT_5627_the_keys | full |
| AT-5628/1 | freshness.before, freshness.after_tag_acme | test_AT_5628_freshness_and_switching | full |
| AT-5628/2 | freshness.after_second_change | test_AT_5628_freshness_and_switching | full |
| AT-5628/3 | lenses.acme.label | test_AT_5628_freshness_and_switching | full |
| AT-5628/4 | lenses.acme | test_AT_5628_freshness_and_switching | full |
| AT-5628/5 | lenses.acme.label | test_AT_5628_freshness_and_switching | full |
| AT-5628/6 | lenses.acme | test_AT_5628_freshness_and_switching | full |
| AT-5629/1 | missing, notice_list | test_AT_5629_hostile_and_windows_reads | full |
| AT-5629/2 | unreadable | test_AT_5629_hostile_and_windows_reads | full |
| AT-5629/3 | hostile_tags | test_AT_5629_hostile_and_windows_reads | full |
| AT-5629/4 | G:\boards\ops\board.json | test_AT_5629_hostile_and_windows_reads | full |
| AT-5629/5 | refusal.brackets_text | test_AT_5629_hostile_and_windows_reads | full |
| TC-5981/1 | picker.initial_cursor | test_TC_5981_hash_opens_picker_in_kanban_and_gantt_and_guards | full |
| TC-5981/2 | picker.initial_cursor | test_TC_5981_initial_cursor_follows_the_lens_and_rows | full |
| TC-5982/1 | picker.head, picker.keys_line | test_TC_5982_picker_head_and_key_line_are_painted | full |
| TC-5983/1 | picker.rows_open_dev, picker.lines_open_dev | test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile; test_TC_5983_painted_picker_lines_dev_ops_and_no_tags | full |
| TC-5984/1 | picker.lines_open_dev | test_TC_5984_cursor_moves_clamps_and_marks_only_the_cursor_row | full |
| TC-5985/1 | lenses.acme, lenses.every | test_TC_5985_enter_returns_choice_and_composes_the_two_lenses | full |
| TC-5986/1 | lenses.acme.label | test_TC_5986_esc_cancels_and_writes_nothing | full |
| TC-5987/1 | lenses.acme, lenses.every | test_TC_5987_compose_puts_the_open_board_first_and_keeps_orders | full |
| TC-5988/1 | lenses.acme | test_TC_5988_open_objects_are_real_foreign_objects_are_copies | full |
| TC-5989/1 | lenses.acme, remapped_dep | test_TC_5989_prefixed_ids_project_id_and_dependency_remap | full |
| TC-5990/1 | lenses.every, phase_merge.task_phases | test_TC_5990_tasks_follow_projects_and_archived_state | full |
| TC-5991/1 | recompose | test_TC_5991_edit_saved_in_lens_recomposes_and_moves_selection | full |
| TC-5992/1 | phase_merge.merged | test_TC_5992_merged_phases_and_last_phase_mapping | full |
| TC-5993/1 | lenses.acme.label | test_TC_5993_lens_label_text_colour_and_singulars; test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag | full |
| TC-5994/1 | refusal.text, refusal.clipped_text | test_TC_5994_foreign_row_refuses_all_thirteen_keys_and_clips_title | full |
| TC-5995/1 | lenses.acme | test_TC_5995_own_row_edit_keys_apply_to_dev_only | full |
| TC-5996/1 | lenses.acme, recompose | test_TC_5996_editor_reads_open_board_projects_phases_people_marks | full |
| TC-5997/1 | board_wide_refusal.messages.L | test_TC_5997_link_refused_in_kanban_and_gantt | full |
| TC-5998/1 | origins | test_TC_5998_origin_for_open_foreign_and_outside | full |
| TC-5999/1 | lenses.acme | test_TC_5999_nothing_writes_another_boards_file_in_a_session | full |
| TC-6000/1 | jump | test_TC_6000_enter_on_a_foreign_row_opens_it_on_its_board | full |
| TC-6001/1 | lenses.acme.label | test_TC_6001_esc_clears_search_then_focus_then_the_lens | full |
| TC-6002/1 | lenses.acme.label | test_TC_6002_leaving_restores_open_board_and_previous_selection | full |
| TC-6003/1 | palette.tag_lens, palette.marks_manager | test_TC_6003_keymap_seats_palette_strings_and_bars | full |
| TC-6004/1 | palette.marks_manager | test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert | full |
| TC-6005/1 | picker.lines_open_dev | test_TC_6005_tag_picker_binds_only_the_four_priority_keys_and_no_input; test_TC_6005_other_keys_in_the_picker_change_nothing | full |
| TC-6006/1 | palette | test_TC_6006_layer0_palette_commands_list_both_for_kanban_and_gantt; test_TC_6006_palette_opens_each_screen_and_help_lists_both | full |
| TC-6007/1 | freshness.before, freshness.after_tag_acme | test_TC_6007_hash_reads_other_boards_again | full |
| TC-6008/1 | freshness.after_tag_acme, freshness.after_second_change | test_TC_6008_enter_rereads_and_lens_is_a_snapshot | full |
| TC-6009/1 | lenses.acme.label | test_TC_6009_switch_views_leaves_lens_setup_stages_open_board | full |
| TC-6010/1 | lenses.acme | test_TC_6010_home_open_card_reads_the_open_board_not_the_lens | full |
| TC-6011/1 | lenses.acme.label | test_TC_6011_home_open_drops_lens_and_rollback_restores_it | full |
| TC-6012/1 | missing, notice_list | test_TC_6012_missing_board_state_rows_notice_and_lens; test_TC_6012_picker_paints_missing_notice_and_lens_skips_it | full |
| TC-6013/1 | unreadable | test_TC_6013_unreadable_forms_skip_name_and_add_no_file; test_TC_6013_permission_error_from_injected_reader_is_unreadable; test_TC_6013_picker_paints_unreadable_and_enter_warns_when_it_changes | full |
| TC-6014/1 | hostile_tags | test_TC_6014_hostile_stored_tags_read_as_no_tags_and_never_raise | full |
| TC-6015/1 | G:\boards\ops\board.json | test_TC_6015_reader_seam_receives_the_registry_path_verbatim | full |
| TC-6016/1 | refusal.brackets_text | test_TC_6016_brackets_are_painted_and_notified_literally | full |
| TC-6017/1 | lenses.acme | test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic | full |
| TC-6018/1 | picker.width_cases, picker.many_rows_count | test_TC_6018_width_cases_clip_many_rows_and_scroll_body | full |
| TC-6019/1 | lenses.acme.label | test_TC_6019_label_board_keeps_lens_label_and_directories | full |
| TC-6020/1 | board_wide_refusal | test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows | full |
| TC-6021/1 | lens_undo | test_TC_6021_undo_restores_only_open_board_entry_in_lens | full |
| TC-6022/1 | lenses.acme.label | test_TC_6022_reentry_keeps_home_and_prev_selection_empty_lens_none | full |
| TC-6023/1 | lenses.acme, lenses.acme.label | test_TC_6023_team_sync_and_report_use_the_real_open_board | full |
| TC-6024/1 | unlisted | test_TC_6024_unlisted_open_board_is_prepended_and_unprefixed; test_TC_6024_unlisted_open_board_enters_lens_and_foreign_row_jumps | full |
| TC-6025/1 | jump_failure | test_TC_6025_jump_failure_keeps_lens_and_names_the_target | full |
| TC-6026/1 | board_wide_refusal.messages.L | test_TC_6026_details_modal_L_refused_in_a_lens | full |
| TC-6027/1 | board_wide_refusal.messages.L | test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens | full |
| TC-6028/1 | board_wide_refusal.messages.I | test_TC_6028_I_templates_refused_in_a_lens | full |

## Amended canon requirements — rows for the amended clause

The canon requirements this increment amends (its "Amended or superseded canon
requirements" table): HLR-2606, LLR-2606.1, HLR-2706, HLR-2203, LLR-2203.1 and
LLR-2607.2. Each row maps an amended clause to the existing test(s) that verify
it. R-E3-3: the `%` head/help text of HLR-2606/LLR-2606.1 stays `#` in incT3 and
moves to incT4; the pin below is the one that stays green here.

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-2606/1 | `%` opens the manager on the main screen and the home | test_TC_2606_hash_opens_from_the_main_screen_and_the_home_and_hash_esc_close; test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert | full |
| HLR-2606/2 | `%` and `esc` close it; `#` leaves it open | test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert | full |
| HLR-2606/3 | every other clause stands (list, hide, edit, form, empty) | test_TC_2606_the_manager_lists_every_class_with_counts_and_the_key_row; test_TC_2606_space_hides_a_class_persisted_and_the_frame_redraws; test_TC_2606_e_edits_the_class_and_keeps_its_id; test_AT_2601_a_class_is_created_and_survives | full |
| LLR-2606.1/1 | key seat `percent_sign` `%` `marks_manager` global off the bar and listed | test_TC_2606_keymap_percent_is_global_off_the_bar_and_listed | full |
| LLR-2606.1/2 | `MarksManager.BINDINGS` `escape,percent_sign`; `#` not bound | test_TC_6004_percent_opens_and_closes_marks_manager_and_hash_is_inert; test_AT_2604_the_marks_manager_and_its_form_obey_the_modal_key_law | full |
| LLR-2606.1/3 | head `# Milestone classes` and `?` help `#` stay in incT3 (R-E3-3) | test_TC_2607_help_names_the_classes_the_manager_and_the_class_filter | full |
| HLR-2706/1 | the manager opens on `%` and re-reads the directory | test_AT_2706_the_directories_stay_fresh | full |
| HLR-2203/1 | `Board.label` carries the lens tuple while a lens is on | test_TC_5993_lens_label_text_colour_and_singulars | full |
| HLR-2203/2 | the head of a view in a lens opens with that label | test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag | full |
| HLR-2203/3 | ordinary board chips are unchanged | test_TC_2203_board_chip | full |
| LLR-2203.1/1 | `(<word> · <B> board(s) · <P> project(s)`, `"lens"`) pair; `"lens"` is never a board colour | test_TC_5993_lens_label_text_colour_and_singulars; test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag | full |
| LLR-2203.1/2 | shipped `board_chip` paints the label text (unknown colour `lens` → violet, cut to 24 cells) | test_TC_5993_lens_label_and_kanban_gantt_heads_name_the_tag; test_TC_2203_board_chip | full |
| LLR-2607.2/1 | README names `%` for milestone classes and `#` for the tag picker | test_TC_120_every_key_the_readme_documents_is_bound; test_TC_2607_readme_documents_the_classes_end_to_end; test_the_readme_keybinding_table_matches_the_seat | full |
