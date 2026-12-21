# Test cases — incR1, the action log (batch 2026-12-18-batch-02)

Requirements: `incR1/01-requirements.md` (they win). Examples: `incR1/examples/examples.json`
(every expected value is read from it; none is retyped). Format: the tester card
(`/home/javierg/.claude/skills/dev-flow/roles/tester.md`), one row per alternative of a
requirement: `<requirement id>/<n> | example id | test name | full or partial`.

Test files (all new, plus the five amended rows of the shipped suites below):

| key | file | layer |
|---|---|---|
| H | `tests/test_history_log.py` | layer 0: `history.snapshot`, `changes`, `append_records`, `read` (both views), the bound, the clock seam, timed cases |
| M | `tests/test_history_models.py` | layer 0: the hook in `Board.save`/`save_atomic`, `log_next`, `add_task`, `delete_task`, `rename_phase`/`delete_phase`, failed writes, two board objects on one file |
| A | `tests/test_history_app.py` | pilot (`app.run_test`, `notifications=True`): every route of `examples.json` `routes` driven by its key, the failure notice, the flow view and the added list |
| B | `tests/test_history_moves.py` | layer 0: `boards.move_project`/`move_task` under `tmp_path` (I-R1-1) |
| F | `tests/history_fixture.py` | shared seams: the examples loader, `need()` (lazy `importlib`, so every file collects on base), the script's fixture board built on disk (`Portal Acme`, `Sitio Initech`, the five tasks), the frozen clocks (`history.now` → `now`, `models.datetime` → `created`), a spy on `open` and on file reads |

Seams are lazy (`need("taskboard.history", "append_records")` inside each body), so on base every
file collects and every node fails RED on the missing name, except the base-visible cases: the
shipped reader raises (TC-7146/1, TC-7147/1, TC-7149/2 RED on base with the `…shipped.raises`
values), the shipped `add_task` leaves a birth after a failed save (TC-7115/1 RED), the shipped
reader returns kind lines as phase moves (TC-7153/1–3 RED with `reader_mixed.shipped`), the
shipped flow view changes over the mixed file (TC-7154/1 RED), the shipped `set_task_phase`
writes before the board (TC-7131/1 RED), the shipped `history.append` raises on a lone surrogate
(TC-7139/4 RED with `writer.append_wrapper.shipped_raises`) and the shipped flow paint reads the
history twice (TC-7168/1 RED with `existing_readers.opens_per_paint.shipped_reads_per_paint`). Timed cases take the best of 3 runs
(`time.perf_counter`), as `tests/test_added_list.py:633` does, and run on the CI's windows-latest
as well as on Linux; so does the two-process append (TC-7136/3, E3-R1-9), whose child processes
run the product writer (`history.append_records`) with `sys.executable -I`. No real clipboard, no network, `Path.home()` faked by `tests/conftest.py`,
boards under `tmp_path`; the 32 MiB and 64 MiB files are sparse (`truncate`) where the case
allows and removed by the test. An autouse fixture in F resets `history.HISTORY_ERROR` to None
and empties `history.STOPPED` and `history.MEMO`, and leaves `history.FAILURES` and
`history.LAST_FAILURE` alone (LLR-5923.2 is what makes a stale count harmless). The privacy
check decodes each line (`json.loads`) before it searches (R-E3-B9-7).

Full / partial (card rule 3): *full* = the product function named by the requirement produces
what the test asserts through its public route — a pilot key for a route (A), the module
function R2 and the board move call for the log itself (H, B). *partial* = a model-layer call
of a route whose key the pilot also drives (M rows of HLR-5911 and LLR-5917.1/1–2): they stand
beside the full A row of the same requirement.

Shipped rows amended in E4 (requirement changes, not test failures to hide):

| shipped test | amended by | change |
|---|---|---|
| `tests/test_entries_app.py::test_tc_6375_a_failed_save_on_commit_rolls_back` (`task` arm) | F-1, LLR-5912.2 | "exactly one birth line" → no birth line |
| `tests/test_plan_keep_app.py::test_tc_6849_one_atomic_write` (`one-save-atomic-no-history`) and `tests/plan_keep_fixture.py`'s spy | F-2, LLR-5913.1, LLR-5918.1 | the spy also counts `history.append_records`; the keep makes 1 `save_atomic` and 1 append |
| `tests/test_boards_move.py::test_TC_2206_the_move` | F-3, LLR-5915.1 | the target's lines end with the `board` record |
| `tests/test_boards_move.py::test_TC_2206_a_bad_history_line_never_stops_the_handover` | F-3, LLR-5915.1 | the target's lines end with the `board` record |
| `tests/test_history.py` AT-A1..A4 | — | unchanged and green (one line per `]`, one birth per `add_task`, one notice, 2 records / 2 skipped) |
| `tests/test_history.py::test_append_sets_and_clears_history_error` | — | unchanged and green: the wrapper keeps `history.append`'s return value and `HISTORY_ERROR`'s shipped meaning (LLR-5918.4) |

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5910/1 | routes, moves, constants.kinds | A::test_at_5910_every_route_writes_its_lines | full |
| HLR-5911/1 | routes.phase_move, when_strip, due_bump_cascade, week_shift, milestone, blocked_on, blocked_off, editor_three_fields, stage_move, capture_waiting_append, project_deleted, project_form | A::test_at_5911_every_task_change_reaches_the_log | full |
| HLR-5912/1 | routes.add_strip, entry_task, capture_dump, delete, template_insert, plan_keep | A::test_at_5912_births_and_deletions_after_the_write | full |
| HLR-5913/1 | routes.project_form, stage_done, plan_keep, plan_keep_undo, project_form_status_due, plan_keep_deadline, plan_keep_deadline_undo | A::test_at_5913_stage_and_project_changes_from_the_form_and_the_keep | full |
| HLR-5914/1 | routes.entry_roadblock, entry_followup, entry_resolve, entry_task, entry_task_undo | A::test_at_5914_the_entry_log_in_the_history | full |
| HLR-5915/1 | moves | B::test_at_5915_a_project_and_its_history_change_board | full |
| HLR-5916/1 | routes.*_undo | A::test_at_5916_each_undo_writes_its_own_records | full |
| HLR-5917/1 | routes.failed_write, shipped | M::test_at_5917_the_board_always_wins | full |
| HLR-5918/1 | routes.week_shift, writer.newline_guard, writer.ascii_only, routes.two_writers | H::test_at_5918_one_append_one_line_per_record | full |
| HLR-5919/1 | writer.cap, bound | H::test_at_5919_the_32_mib_bound | full |
| HLR-5920/1 | reader_hostile | H::test_at_5920_a_damaged_history_reads_to_the_end | full |
| HLR-5921/1 | reader_mixed, existing_readers | A::test_at_5921_the_flow_view_and_the_added_list_see_todays_records | full |
| HLR-5922/1 | reader_shapes, reader_mixed.every_kind, reader_hostile | H::test_at_5922_every_kind_validated_for_r2 | full |
| HLR-5923/1 | constants.full_message, constants.notice_title, notice | A::test_at_5923_the_failure_is_said_once | full |
| HLR-5924/1 | privacy | A::test_at_5924_nothing_of_the_owners_text_in_the_log | full |
| HLR-5925/1 | performance, existing_readers.opens_per_paint | H::test_at_5925_the_log_costs_little | full |
| LLR-5910.1/1 | `routes, moves` | H::test_tc_7100_kind_lines_start_with_kind_and_end_with_at | full |
| LLR-5910.2/1 | `constants.kinds, routes, moves, reader_shapes.kinds_seen` | H::test_tc_7101_each_kind_has_exactly_its_keys (14/14 kinds) | full |
| LLR-5910.2/2 | `routes.due_undo` | H::test_tc_7101_undo_sits_before_at_only_on_an_undo | full |
| LLR-5910.2/3 | `moves.project_move, moves.task_move` | B::test_tc_7101_board_record_has_task_only_for_a_task_move | full |
| LLR-5910.3/1 | `routes.phase_move` | A::test_tc_7102_a_phase_move_is_a_legacy_line | full |
| LLR-5910.3/2 | `routes.add_strip, routes.capture_dump, routes.entry_task` | M::test_tc_7102_a_birth_is_a_legacy_line | full |
| LLR-5910.3/3 | — | test_task_created::test_TC_4305 exact birth dict stays green | full |
| LLR-5910.4/1 | `routes.week_shift` | H::test_tc_7103_order_tasks_then_fields | full |
| LLR-5910.4/2 | `routes.editor_three_fields` | A::test_tc_7103_order_phase_date_project | full |
| LLR-5910.4/3 | `routes.project_form` | A::test_tc_7103_order_tasks_before_stages_removed_added_changed | full |
| LLR-5910.4/4 | `routes.plan_keep_undo` | A::test_tc_7103_order_queued_first | full |
| LLR-5910.4/5 | `routes.entry_task` | A::test_tc_7103_order_birth_then_entry | full |
| LLR-5910.4/6 | `routes.entry_task_undo` | A::test_tc_7103_order_deletion_then_entry_removed | full |
| LLR-5910.4/7 | `routes.project_form_status_due` | A::test_tc_7103_order_project_due_then_status | full |
| LLR-5910.4/8 | `routes.plan_keep_deadline_undo` | A::test_tc_7103_order_queued_then_project_date_then_stages | full |
| LLR-5910.4/9 | `routes.team_config_next_write` | M::test_tc_7103_order_task_records_then_project_records | partial |
| LLR-5910.5/1 | `routes.untracked_fields` | A::test_tc_7104_priority_title_archive_pin_write_nothing | full |
| LLR-5910.5/2 | `routes.template_insert` | A::test_tc_7104_template_insert_writes_nothing | full |
| LLR-5911.1/1 | `routes.phase_move` | A::test_tc_7105_bracket_writes_one_phase_line_after_the_board | full |
| LLR-5911.1/2 | `routes.editor_three_fields` | A::test_tc_7105_the_editor_phase_change | full |
| LLR-5911.2/1 | `routes.when_strip` | A::test_tc_7106_when_strip_due | full |
| LLR-5911.2/2 | `routes.due_bump_cascade` | A::test_tc_7106_plus_and_its_cascade | full |
| LLR-5911.2/3 | `routes.week_shift` | A::test_tc_7106_week_shift_together | full |
| LLR-5911.2/4 | `routes.milestone` | A::test_tc_7106_milestone_start_follows_due | full |
| LLR-5911.2/5 | `routes.editor_three_fields` | A::test_tc_7106_the_editor_due | full |
| LLR-5911.3/1 | `routes.blocked_on` | A::test_tc_7107_b_on | full |
| LLR-5911.3/2 | `routes.blocked_off` | A::test_tc_7107_b_off | full |
| LLR-5911.3/3 | `routes.capture_waiting_append` | A::test_tc_7107_capture_filing_of_a_waiting_note | full |
| LLR-5911.4/1 | `routes.editor_three_fields` | A::test_tc_7108_editor_inbox_to_project | full |
| LLR-5911.4/2 | `routes.project_deleted` | A::test_tc_7108_project_deleted_tasks_to_inbox | full |
| LLR-5911.5/1 | `routes.stage_move` | A::test_tc_7109_greater_moves_the_stage | full |
| LLR-5911.5/2 | `routes.project_form` | A::test_tc_7109_the_form_clears_a_removed_stage | full |
| LLR-5911.6/1 | `writer.hostile_ids_dates.list_project_and_word_due` | M::test_tc_7110_a_word_due_from_none_writes_no_date | partial |
| LLR-5911.6/2 | `writer.hostile_ids_dates.word_to_word_due` | M::test_tc_7110_word_to_word_writes_nothing | partial |
| LLR-5911.7/1 | `writer.hostile_ids_dates.long_id_task_due_change` | M::test_tc_7111_a_65_char_id_is_not_logged | partial |
| LLR-5911.7/2 | `writer.duplicate_id_second_holder` | M::test_tc_7111_a_second_holder_is_not_logged | partial |
| LLR-5911.7/3 | `writer.duplicate_id_first_holder` | M::test_tc_7111_the_first_holder_is_logged | partial |
| LLR-5911.7/4 | E5-B9-1: a list id beside `t-api` (no example key: the oracle is the same write without the odd task) | M::test_tc_e5_b9_1_an_unhashable_id_never_empties_the_log | partial |
| LLR-5911.7/5 | E5-B9-1: `constants.id_max` + 1 birth, the hostile 65-character deletion | M::test_tc_e5_b9_1_no_birth_or_deletion_of_an_unrecordable_id | partial |
| LLR-5911.7/6 | E5-B9-1: a `board` record of a 70,000-character task | H::test_tc_e5_b9_1_the_writer_skips_an_unrecordable_task_and_nulls_its_project | full |
| LLR-5911.8/1 | `writer.hostile_ids_dates.list_project_and_word_due` | M::test_tc_7112_a_list_project_reads_null | partial |
| LLR-5911.8/2 | E5-B9-1: a `board` record whose project is a dict holding text | H::test_tc_e5_b9_1_the_writer_skips_an_unrecordable_task_and_nulls_its_project | full |
| LLR-5911.9/1 | `routes.phase_rename` | A::test_tc_7113_a_phase_rename_moves_nothing | full |
| LLR-5911.9/2 | `routes.phase_delete` | A::test_tc_7113_a_phase_delete_moves_nothing | full |
| LLR-5912.1/1 | `routes.add_strip` | A::test_tc_7114_add_strip_birth_after_the_write | full |
| LLR-5912.1/2 | `routes.entry_task, created` | A::test_tc_7114_t_entry_birth_keeps_created | full |
| LLR-5912.1/3 | `routes.capture_dump` | A::test_tc_7114_capture_dump_birth | full |
| LLR-5912.2/1 | — | A::test_tc_7115_add_strip_failed_save_writes_no_birth | full |
| LLR-5912.2/2 | — | A::test_tc_7115_t_entry_failed_save_writes_no_birth (TC-6375 task arm, amended) | full |
| LLR-5912.3/1 | `routes.delete` | A::test_tc_7116_del_writes_deleted | full |
| LLR-5912.3/2 | `routes.add_strip_undo` | A::test_tc_7116_undo_of_an_add_writes_deleted | full |
| LLR-5912.3/3 | `routes.entry_task_undo` | A::test_tc_7116_undo_of_a_t_entry_writes_deleted | full |
| LLR-5912.4/1 | `routes.template_insert` | A::test_tc_7117_template_insert_no_birth | full |
| LLR-5912.4/2 | `routes.plan_keep` | A::test_tc_7117_keep_no_birth | full |
| LLR-5912.4/3 | — | test_task_created::test_TC_4303 stays green | full |
| LLR-5913.1/1 | `routes.plan_keep` | A::test_tc_7118_keep_adds_two_stages | full |
| LLR-5913.1/2 | `routes.project_form` | A::test_tc_7118_form_adds_uat | full |
| LLR-5913.2/1 | `routes.project_form` | A::test_tc_7119_form_removes_qa_with_its_values | full |
| LLR-5913.2/2 | `routes.plan_keep_undo` | A::test_tc_7119_keep_undo_removes_the_stages | full |
| LLR-5913.3/1 | `routes.project_form` | A::test_tc_7120_form_renames | full |
| LLR-5913.3/2 | `routes.project_form` | A::test_tc_7120_form_slips_the_end | full |
| LLR-5913.3/3 | `routes.stage_done` | A::test_tc_7120_state_done_and_closed_not_logged | full |
| LLR-5913.4/1 | `writer.readers_decide.stages_not_a_list` | M::test_tc_7121_stages_not_a_list | full |
| LLR-5913.4/2 | `writer.readers_decide.stage_without_usable_id` | M::test_tc_7121_a_stage_without_id | full |
| LLR-5913.4/3 | `writer.readers_decide.entry_unknown_kind` | M::test_tc_7121_an_entry_of_unknown_kind | full |
| LLR-5913.4/4 | `writer.readers_decide.entries_over_max` | M::test_tc_7121_entries_over_1000 | full |
| LLR-5913.5/1 | `routes.project_form_status_due` | A::test_tc_7166_the_form_changes_the_status | full |
| LLR-5913.5/2 | `routes.team_config_next_write, team_config_next_write_is_undo` | A::test_tc_7166_two_sync_ticks_then_a_write_one_status_record (two `_run_team_sync` with one `team.json`, then `b`: one `status`, no `undo`; then the accepted undo case) | full |
| LLR-5913.5/3 | `routes.project_hostile` | M::test_tc_7166_a_status_outside_the_statuses_writes_nothing | partial |
| LLR-5913.6/1 | `routes.project_form_status_due` | A::test_tc_7167_the_form_slips_the_projects_due | full |
| LLR-5913.6/2 | `routes.plan_keep_deadline` | A::test_tc_7167_the_keep_sets_the_empty_due | full |
| LLR-5913.6/3 | `routes.plan_keep_deadline_undo` | A::test_tc_7167_the_plan_undo_gives_the_due_back | full |
| LLR-5913.6/4 | `routes.project_hostile` | M::test_tc_7167_a_due_that_does_not_read_is_null | partial |
| LLR-5914.1/1 | `routes.entry_roadblock` | A::test_tc_7122_a_roadblock | full |
| LLR-5914.1/2 | `routes.entry_followup` | A::test_tc_7122_a_followup_with_its_parent | full |
| LLR-5914.1/3 | `routes.entry_resolve` | A::test_tc_7122_a_resolve | full |
| LLR-5914.1/4 | `routes.entry_task` | A::test_tc_7122_a_task_entry_with_its_birth | full |
| LLR-5914.2/1 | `routes.entry_task_undo` | A::test_tc_7123_undo_removes_the_entry | full |
| LLR-5914.2/2 | `routes.entry_task.lines[1]`, `writer.readers_decide.entries_over_max.lines[0]` (one entry leaves and another arrives in one write; the list keeps its length) | M::test_tc_7123_one_entry_leaves_one_arrives (E4 mutfix, R-E4-B9-11/-12) | full |
| LLR-5915.1/1 | `moves.project_move.target_after` | B::test_tc_7124_project_move_board_record_last | full |
| LLR-5915.2/1 | `moves.task_move.record_line` | B::test_tc_7125_task_move_board_record | full |
| LLR-5915.2/2 | `moves.task_move.record_line` (a task of Portal Acme moved into Sitio Initech on the target: `project` the target project, never the source's) | B::test_tc_7125_task_move_between_two_projects (E4 mutfix, R-E4-B9-11/-12) | full |
| LLR-5915.3/1 | `moves.project_move.source_after` | B::test_tc_7126_the_source_keeps_other_lines | full |
| LLR-5915.3/2 | `moves.project_move.target_after` | B::test_tc_7126_the_projects_lines_follow_it | full |
| LLR-5915.3/3 | `moves.project_move.deleted_task_lines_follow, nc_taskless_only_target` | B::test_tc_7126_a_deleted_tasks_slip_follows_the_project | full |
| LLR-5916.1/1 | `routes.due_undo` | A::test_tc_7127_cascade_undo_marked | full |
| LLR-5916.1/2 | `routes.phase_undo` | A::test_tc_7127_plain_undo_marked | full |
| LLR-5916.1/3 | `routes.plan_keep_undo` | A::test_tc_7127_plan_undo_marked | full |
| LLR-5916.1/4 | `routes.entry_task_undo` | A::test_tc_7127_entry_undo_marked | full |
| LLR-5916.1/5 | `routes.add_strip_undo` | A::test_tc_7127_created_undo_marked | full |
| LLR-5916.1/6 | `routes.delete_undo` | A::test_tc_7127_deleted_undo_marked | full |
| LLR-5916.1/7 | `routes.undo_stale_then_phase_move` | A::test_tc_7127_a_stale_undo_marks_nothing (`u` over only stale entries, then `]`: the legacy line, no `undo` anywhere) | full |
| LLR-5916.2/1 | `routes.phase_undo` | A::test_tc_7128_phase_undo_is_a_kind_line | full |
| LLR-5916.2/2 | `reader_mixed.legacy` | H::test_tc_7128_the_legacy_view_skips_the_undo | full |
| LLR-5916.3/1 | `routes.delete_undo` | A::test_tc_7129_put_back_writes_deleted_null_to_phase | full |
| LLR-5916.4/1 | `routes.plan_keep_undo` | A::test_tc_7130_keep_undo_deletes_its_task | full |
| LLR-5916.4/2 | `routes.template_insert_undo` | A::test_tc_7130_template_undo_deletes_three | full |
| LLR-5917.1/1 | `routes.when_strip` | M::test_tc_7131_board_before_history_when | partial |
| LLR-5917.1/2 | `routes.add_strip` | M::test_tc_7131_board_before_history_add | partial |
| LLR-5917.1/3 | `routes.plan_keep` | A::test_tc_7131_board_before_history_keep | full |
| LLR-5917.2/1 | `routes.failed_write` | M::test_tc_7132_a_failed_write_writes_nothing | full |
| LLR-5917.2/2 | `routes.failed_write.after_rollback_next_write` | M::test_tc_7132_after_the_rollback_nothing | partial |
| LLR-5917.2/3 | `routes.failed_write.no_rollback_next_write` | M::test_tc_7132_the_next_write_carries_the_change | full |
| LLR-5917.2/4 | `routes.form_failed_save_rollback` | A::test_tc_7132_the_forms_failed_save_and_rollback_log_nothing (`P` → `e` with `Board.save` raising `PermissionError`, the form's rollback, then a write: `[]`) | full |
| LLR-5917.3/1 | — | M::test_tc_7133_a_directory_at_the_path_never_raises | full |
| LLR-5917.3/2 | — | M::test_tc_7133_a_value_error_in_building_never_raises | full |
| LLR-5917.3/3 | `routes.baseline_failed` | M::test_tc_7133_a_failed_baseline_never_stops_the_load (`history.snapshot` monkeypatched to raise: `Board.load` returns the board, the count +1) | full |
| LLR-5917.4/1 | — | M::test_tc_7134_a_failed_append_is_not_retried | full |
| LLR-5917.5/1 | `routes.untracked_fields` | M::test_tc_7135_no_record_no_file | full |
| LLR-5917.5/2 | `routes.template_insert` | M::test_tc_7135_no_record_bytes_and_mtime_kept | full |
| LLR-5918.1/1 | `routes.week_shift` | H::test_tc_7136_one_open_one_write_week_shift | full |
| LLR-5918.1/2 | `routes.plan_keep_undo` | H::test_tc_7136_one_open_one_write_keep_undo | full |
| LLR-5918.1/3 | `writer.two_processes` | H::test_tc_7136_two_processes_append_to_one_file (2 × 500 one-record appends in two subprocesses, then the every-kind read: 1,000 records, 0 skipped; windows-latest and Linux; if Windows loses lines, the measured rate goes to the owner with R-E1-R1-9) | full |
| LLR-5918.1/4 | `writer.two_processes` (R-CI-B9-1, CI run 50834369625) | H::test_tc_7136_windows_lock_protocol_retries_flushes_and_unlocks (`_LOCKER` seam: retry, `_LOCK_OFFSET`, flush before unlock, cap refusal unlock, timeout failure) | partial |
| LLR-5918.2/1 | — | H::test_tc_7137_at_most_one_byte_read | full |
| LLR-5918.2/2 | — | H::test_tc_7137_read_never_called_while_writing | full |
| LLR-5918.3/1 | `writer.newline_guard` | H::test_tc_7138_the_newline_guard | full |
| LLR-5918.4/1 | `writer.ascii_only.task_id_surrogate` | H::test_tc_7139_a_surrogate_id_is_one_ascii_line | full |
| LLR-5918.4/2 | `writer.ascii_only.stage_name_surrogate` | A::test_tc_7139_a_surrogate_stage_name_from_the_form | full |
| LLR-5918.4/3 | `writer.ascii_only.phase_breaker` | H::test_tc_7139_a_line_separator_in_a_phase_is_one_line | full |
| LLR-5918.4/4 | `writer.append_wrapper` | H::test_tc_7139_history_append_writes_ascii_and_never_raises | full |
| LLR-5918.4/5 | `routes, moves` | H::test_tc_7139_every_line_is_ascii | full |
| LLR-5918.5/1 | `writer.stage_name_markup_controls` | A::test_tc_7140_markup_kept_controls_removed | full |
| LLR-5918.5/2 | `writer.board_name_cut` | H::test_tc_7140_a_board_name_cut_to_200 | full |
| LLR-5918.6/1 | `routes.week_shift, now` | H::test_tc_7141_one_clock_read_per_write | full |
| LLR-5918.6/2 | `routes.entry_task, created` | M::test_tc_7141_a_birth_keeps_created | full |
| LLR-5918.7/1 | `routes.two_writers` | M::test_tc_7142_two_board_objects_log_their_own | full |
| LLR-5919.1/1 | `writer.cap.fits_at` | H::test_tc_7143_the_last_record_that_fits | full |
| LLR-5919.1/2 | `writer.cap.one_more, refusal_counted` | H::test_tc_7143_the_full_message_counted | full |
| LLR-5919.1/3 | `writer.cap.stop` | H::test_tc_7143_the_log_stops_after_a_refusal | full |
| LLR-5919.1/4 | `writer.cap.stop.after_rename_lines` | H::test_tc_7143_a_renamed_log_starts_again | full |
| LLR-5919.2/1 | `writer.cap` | H::test_tc_7144_never_rotated_or_cut | full |
| LLR-5920.1/1 | `reader_hostile.missing` | H::test_tc_7145_missing_legacy_view | full |
| LLR-5920.1/2 | `reader_hostile.missing` | H::test_tc_7145_missing_every_kind | full |
| LLR-5920.2/1 | `reader_hostile.directory_at_path` | H::test_tc_7146_a_directory_at_the_path | full |
| LLR-5920.3/1 | `reader_hostile.per_line.non_utf8` | H::test_tc_7147_a_non_utf8_line | full |
| LLR-5920.3/2 | `reader_hostile.all` | H::test_tc_7147_the_lines_after_it_are_read | full |
| LLR-5920.4/1 | `reader_hostile.per_line.long_line` | H::test_tc_7148_a_line_over_64_kib | full |
| LLR-5920.5/1 | `reader_hostile.per_line.not_json` | H::test_tc_7149_not_json | full |
| LLR-5920.5/2 | `reader_hostile.per_line.deep` | H::test_tc_7149_too_deep | full |
| LLR-5920.5/3 | `reader_hostile.per_line.not_object` | H::test_tc_7149_not_an_object | full |
| LLR-5920.5/4 | `constants.line_max` bytes of `[` (under the line bound, `RecursionError` in the parser) between two `per_line.valid_legacy` lines, on a fixed 4 MiB thread stack | H::test_tc_7149_too_deep_under_the_line_bound (E4 mutfix, R-E4-B9-11/-12; its Python 3.12 behaviour is the CI's) | full |
| LLR-5920.6/1 | `reader_hostile.over_read_max` | H::test_tc_7150_over_64_mib | full |
| LLR-5920.7/1 | `reader_hostile.per_line.blank` | H::test_tc_7151_blank_not_counted | full |
| LLR-5920.7/2 | `reader_hostile.per_line.crlf_legacy` | H::test_tc_7151_crlf_read | full |
| LLR-5921.1/1 | `reader_mixed.legacy` | H::test_tc_7152_the_legacy_view_of_the_mixed_file | full |
| LLR-5921.1/2 | — | test_history::test_read_skips_malformed_lines_and_counts_them stays green | full |
| LLR-5921.2/1 | `reader_hostile.per_line.unknown_kind` | H::test_tc_7153_unknown_kind_passed_over | full |
| LLR-5921.2/2 | `reader_hostile.per_line.kind_bad_type` | H::test_tc_7153_bad_type_passed_over | full |
| LLR-5921.2/3 | `reader_hostile.per_line.kind_torn` | H::test_tc_7153_torn_kind_line_passed_over | full |
| LLR-5921.3/1 | `existing_readers.flow_identical` | A::test_tc_7154_the_flow_view_unchanged | full |
| LLR-5921.3/2 | `reader_mixed.lines` | A::test_tc_7154_the_flow_legend_unchanged | full |
| LLR-5921.3/3 | `reader_mixed.lines` | A::test_tc_7154_the_added_list_unchanged | full |
| LLR-5921.3/4 | — (a line with a UTC offset among naive ones; E5-B9-9, R-E5-B9-1, composed at the batch end) | test_flow_view::test_TC_E5_B9_9_flow_reads_lines_with_and_without_a_utc_offset, test_flow_view::test_TC_E5_B9_9_key_7_opens_the_flow_over_an_offset_line | full |
| LLR-5921.3/5 | — (a line at `0001-01-01` / `9999-12-31`; R-E4-B9-16 F2, composed at the batch end) | test_flow_view::test_R_E4_B9_16_F2_flow_never_raises_on_an_edge_history_day, test_flow_view::test_R_E4_B9_16_F2_edge_days_keep_the_in_window_counts, test_flow_view::test_R_E4_B9_16_F2_key_7_opens_the_flow_over_an_edge_history_day | full |
| LLR-5922.1/1 | `reader_mixed.every_kind.kinds` | H::test_tc_7155_every_kind_of_the_mixed_file | full |
| LLR-5922.1/2 | `reader_mixed.every_kind.first` | H::test_tc_7155_a_legacy_line_as_phase | full |
| LLR-5922.1/3 | `reader_mixed.every_kind.undo_phase` | H::test_tc_7155_an_undo_phase_record | full |
| LLR-5922.1/4 | `reader_hostile.markup_kept` | H::test_tc_7155_markup_returned_as_stored | full |
| LLR-5922.1/5 | `reader_shapes.by_name` | H::test_tc_7155_each_shape_r2_reads (23 lines, 14 kinds: each record equal, keys and order) | full |
| LLR-5922.1/6 | `reader_hostile.stage_extra_key_returned_keys` | H::test_tc_7155_a_stage_value_has_its_five_keys | full |
| LLR-5922.2/1 | `reader_hostile.per_line.unknown_kind` | H::test_tc_7156_unknown_kind_skipped | full |
| LLR-5922.2/2 | `writer.readers_decide.entries_over_max.lines[0]` with `per_line.unknown_kind`'s kind (every field passes the entry checks) between two valid legacy lines | H::test_tc_7156_unknown_kind_whose_fields_pass (E4 mutfix, R-E4-B9-11/-12) | full |
| LLR-5922.3/1 | `reader_hostile.per_line.kind_bad_type` | H::test_tc_7157_bad_type | full |
| LLR-5922.3/2 | `reader_hostile.per_line.kind_long_id` | H::test_tc_7157_long_id | full |
| LLR-5922.3/3 | `reader_hostile.per_line.kind_undo_false` | H::test_tc_7157_undo_false | full |
| LLR-5922.3/4 | `reader_hostile.per_line.kind_torn` | H::test_tc_7157_torn | full |
| LLR-5922.3/5 | `reader_hostile.per_line.kind_status_unknown` | H::test_tc_7157_status_outside_the_statuses | full |
| LLR-5922.3/6 | `reader_hostile.per_line.kind_project_date_word` | H::test_tc_7157_project_date_not_a_day | full |
| LLR-5922.3/7 | `reader_hostile.per_line.kind_phase_without_undo` | H::test_tc_7157_phase_kind_without_undo | full |
| LLR-5922.4/1 | `reader_hostile.per_line.kind_aware_at` | H::test_tc_7158_a_zone_aware_time | full |
| LLR-5923.1/1 | — | A::test_tc_7159_at_a3_one_notice (test_history AT-A3 kept) | full |
| LLR-5923.1/2 | — | A::test_tc_7159_the_project_forms_failure_is_said | full |
| LLR-5923.1/3 | `notice.eleven_refusals_one_session, constants.full_message` | A::test_tc_7159_ten_refusals_at_the_cap_one_notice | full |
| LLR-5923.1/4 | `notice.failure_then_success` | A::test_tc_7159_a_failure_then_a_success_is_still_said (board A's history a directory, a write on A, a write on B, one repaint: 1 notice with A's text) | full |
| LLR-5923.1/5 | `notice.next_session` | A::test_tc_7159_a_new_launch_says_the_stop_again | full |
| LLR-5923.2/1 | `notice.before_the_app` | A::test_tc_7160_a_failure_before_the_app_is_never_said | full |
| LLR-5924.1/1 | — | H::test_tc_7161_history_imports_no_network_module | full |
| LLR-5924.1/2 | — | A::test_tc_7161_only_history_jsonl_and_board_files_written | full |
| LLR-5924.2/1 | `privacy` | A::test_tc_7162_no_planted_text_in_any_decoded_line | full |
| LLR-5925.1/1 | `performance.threshold_record_ms` | H::test_tc_7163_a_due_change_on_the_large_board | full |
| LLR-5925.1/2 | `performance.threshold_record_ms` | H::test_tc_7163_an_entry_added_on_the_large_board | full |
| LLR-5925.2/1 | `performance.threshold_baseline_ms` | H::test_tc_7164_the_large_boards_baseline | full |
| LLR-5925.3/1 | `performance.threshold_legacy_read_ms` | H::test_tc_7165_the_one_year_file_legacy | full |
| LLR-5925.3/2 | `performance.threshold_every_kind_read_ms` | H::test_tc_7165_the_one_year_file_every_kind | full |
| LLR-5925.4/1 | `existing_readers.opens_per_paint.first_paint, shipped_reads_per_paint` | A::test_tc_7168_one_open_per_flow_paint | full |
| LLR-5925.4/2 | `existing_readers.opens_per_paint.unchanged_repaint` | A::test_tc_7168_an_unchanged_file_is_not_opened_again | full |
| LLR-5925.4/3 | `existing_readers.opens_per_paint.after_an_append, records_equal_a_fresh_read` | H::test_tc_7168_an_append_is_read_again | full |

Rows: 193 (16 HLR, 177 LLR alternatives) over 16 HLR and 69 LLR. E3 (`e3-corrections.md`):
+30 rows for LLR-5913.5/.6, LLR-5925.4 and the corrected thresholds; LLR-5917.2/2 re-marked
partial (it simulates the form's rollback at the model layer; LLR-5917.2/4 drives it in the app,
E3-R1-12).

E5 fix pass (`00-e5-rulings.md`, E5-B9-1): +4 rows — LLR-5911.7/4–/6 and LLR-5911.8/2 above
(TC-E5-B9-1, three nodes); 197 rows in all.

Batch end (the canon fold, R-E4-B9-12): +4 rows — LLR-5914.2/2, LLR-5915.2/2, LLR-5920.5/4 and
LLR-5922.2/2 above, the E4 mutfix tests (`evidence/e4-mutfix-b9.md`; 5920.5 and 5920.5#b share
one test); 201 rows in all.

CI fix pass (`evidence/ci-b9-fixes.md`, R-CI-B9-1): +1 row — LLR-5918.1/4 above; 202 rows in
all.
