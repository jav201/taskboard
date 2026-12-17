Hand-back — incD2 integration (batch 2026-12-11-batch-02)

No `taskboard/` change, no git state change (only the four test files are modified). No class (C) product defect was found; every failure was a test-side re-baseline or a test defect.

Shared edits behind several rows:
- `tests/test_capture_append.py`: `hits_in()` now calls `suggest_all()` (R-E3-8 split); `docs_of()` also yields the `task_docs` half.
- `tests/test_capture_view.py`: added project-first note constants (`HARNESS`, `P_EVAL`, `P_MODULE`, `P_MODULE_IMG`, `P_PILOT`); `VOLUME_NOTE` = `P_MODULE`; `RV_PAD4` and the store note use the project-first variants.

Failing test | Class | What changed
---|---|---
TC_5741_only_open_tasks_are_offered | B | `hits_in`→`suggest_all`; standalone/orphan docs keep `project_name""`, so compare the rendered `no project` (R-E1-27).
TC_5742_the_weights_title_notes_people | B | `suggest_all`; `docs_of` now reads `task_docs` so the Coche task document is found.
TC_5743_one_list_ties_project_first | D | Wrong fixture: examples `tie_case` was computed on `tie_board()`, not `two_boards()`; switched. (`hits_in` also now `suggest_all`.)
TC_5744_at_most_three_hits | B | `suggest_all`.
TC_5745_an_unreadable_board_is_left_out | B | `suggest_all`.
TC_5746_a_task_hit_reads_add_to | B | `suggest_all`; `rail_note` gets the note's title line, not the whole multi-line note.
TC_5749_the_separator_and_the_lines_are_appended | D | `AppendOutcome.block` is the joined text; compare `"\n".join(example block)`.
TC_5751_images_go_to_the_task | D | `task.images` holds the two copies (`api (2)`, `api (3)`); the pre-existing `api.png` is checked on disk, not in the list.
TC_5752_urls_go_to_the_links | D | block is a string: `block.split("\n")[1:]`.
TC_5753_at_most_fifty_urls | D | join the example block for the equality.
TC_5756_control_characters_leave_the_lines | D | join the block; iterate its lines for the control-char check.
TC_5767_undo_moves_the_images_back | D | Removed the `unlink()` of the pad copy: the append already moved it away.
TC_5770_a_missing_image_is_reported | D | join the block; substring test on the string.
TC_5769_a_hostile_task_id_is_no_target | B | `suggest_all`; `docs_of` now sees `task_docs`.
TC_4408_narrow_the_rail... | A | Expectation now the task hit `→ add to: Volume oracle script · Module 4 · Volumes ▰▰▰`, why `script · oracle · volume`.
TC_4475_the_rail_shows_each_note_its_option_and_why | A | `RAIL_123` re-baselined to the mixed list (`add to: Question bank`, `add to: Volume oracle script`).
TC_4476c_the_rail_paints_the_hues | A | Note swapped to `HARNESS` (project-only) so the project/bord hues stay the subject; assertions unchanged.
TC_4477_only_the_cursors_note_shows_its_other_options | A | First four lines now the task hit and the mixed `or` row.
TC_4479_a_weak_note_names_its_weak_words | A | Weak `or` row now carries the extra weak task option (`… · add to…`).
TC_4481_a_notes_hits_are_computed_once_per_distinct_text | D | Spy retargeted from `app.suggest` to `app.suggest_all` (R-E3-8; the view no longer calls `suggest`).
TC_4483b_the_view_reads_every_board | A | Note swapped to `HARNESS` + `P_MODULE` so both boards' project rows remain the subject.
TC_4484b_a_dump_rebuilds_the_suggestions | A | After the dump the rebuilt rail now names the new task: assert `add to: Rotation plan · Eval harness`.
TC_4488b_the_view_scores_a_note_without_its_image_lines | D | Same spy retarget to `app.suggest_all`.
TC_4501b_alt_d_files_the_note_on_the_suggested_board | A | `VOLUME_NOTE` = `P_MODULE` (project stays the chosen option); dump assertions unchanged.
TC_4507_a_dump_says_where_the_task_went | A | Same note swap; `DUMP_COURSE` unchanged.
TC_4508_an_open_board_dump_goes_through_the_live_board | A | Pad `P_EVAL` (Eval harness first, title kept); dump assertions unchanged.
TC_4509b_a_task_written_after_the_view_opened_survives_the_dump | A | `VOLUME_NOTE`→`P_MODULE`.
TC_4510b_the_note_stays_when_the_board_file_went_missing | A | `VOLUME_NOTE`→`P_MODULE`; missing-file notice unchanged.
TC_4512b_the_view_words_a_vanished_project_by_name | A | `VOLUME_NOTE`→`P_MODULE`; vanished-project notice unchanged.
TC_4514b_the_note_stays_when_the_save_fails | A | `VOLUME_NOTE`→`P_MODULE`; save-failure notice unchanged.
TC_4516_alt_o_cycles_the_options_and_wraps | A | Expectation re-baselined to the mixed options (`Judge rubric`, `Pilot store list`, `Pilot rollout`) and the wrap.
TC_4517_the_choice_is_the_options_identity_shared_with_the_review | A | Pads/options re-baselined to the mixed list (N1's second option is the Question bank task); the rubric arm keeps project targets with project-weighted notes.
TC_4517b_a_choice_that_left_the_options_falls_back_to_the_top | A | Pad uses project-only `harness…rollout` + `P_MODULE`; `o` selects Pilot rollout and the archive→Eval fallback is unchanged.
TC_4533b_the_note_stays_when_the_board_changed_mid_dump | A | `VOLUME_NOTE`→`P_MODULE`; changed-while-dumping notice unchanged.
TC_4541_alt_u_undoes_the_newest_dump_first | A | `P_EVAL`/`P_MODULE`; newest-first undo assertions unchanged.
TC_4549_a_task_deleted_since_gives_the_note_back | A | `P_MODULE`; gone-task undo notice updated to R-E3-5 `<title> is gone — the note is back in the pad.`
TC_4550b_an_edited_task_is_never_undone[edit0–4] ×5 | A | `P_MODULE`; changed-since notice unchanged (five parametrized failures).
TC_4554_a_dump_and_its_undo_leave_the_boards_undo_stack_alone | A | `P_EVAL`; undo-stack/task assertions unchanged.
TC_4555_a_successful_undo_says_so | A | `P_MODULE`; success notice unchanged.
TC_4557b_an_entry_undone_in_another_window_is_not_undone_twice | A | `P_EVAL`/`P_MODULE`; second-window assertions unchanged.
TC_4559b_a_task_another_depends_on_is_not_undone | A | `P_MODULE`; dependency notice unchanged.
AT_4402_a_note_with_an_image_becomes_a_task_on_another_board | A | `P_MODULE_IMG`; rail gains the task `or` row, dumped notes include the project-weighted line.
AT_4403_a_weak_note_goes_to_a_new_project_on_another_board | A | Weak pad `rollout` (project-only, no task hit); task title/weak words updated.
AT_4404_undo_the_dumps_newest_first | A | `P_EVAL`/`P_MODULE`; pad-restore strings updated to the same notes.
TC_4562_each_row_draws_cursor_box_title_option_and_a_why_line | A | `RV_PAD4` uses `P_EVAL`/`P_MODULE_IMG`/`P_PILOT`; options stay projects, `why` lines updated.
TC_4567_o_picks_the_next_option_shared_with_the_rail | A | Row 1's `o` now selects the mixed list's next option (`Question bank` task); rail shows the same.
TC_4568_d_dumps_every_checked_row_and_only_those | A | `RV_PAD4` project-first keeps the dump targets; task-count/project assertions unchanged.
TC_4570_a_failed_row_stays_in_the_pad_and_the_batch_goes_on | A | `RV_PAD4` project-first; notices and dump counts unchanged.
TC_4571_u_undoes_the_newest_dump_and_rebuilds_the_rows | A | Pad uses `P_MODULE_IMG`; undo/row assertions unchanged.
TC_4577_every_checked_rows_target_is_fixed_before_the_first_dump | A | RUBRIC_PAD defaults to task hits now: checks `[T,T,T,T]`, expected rows updated, and the script selects each row's project option before `d`.
TC_4484c_a_review_batch_rebuilds_the_documents_once_after_its_dumps | A | Pad project-first so the batch still dumps three notes; corpus-once assertion unchanged.
AT_4405_review_four_notes_refuse_one_switch_one_dump_three | A | `RV_PAD4` project-first; N1's `o` now selects the Question bank task so N1 appends (exact appended tail asserted) while N2/N4 dump; counts/notices exact.
AT_4406_the_store_survives_corruption_a_busy_lock_and_a_failed_write | A | `_ST_NOTE_B` = `P_MODULE`; retry/undo assertions unchanged.
AT_4408_two_windows_on_one_store_lose_no_note_and_dump_none_twice | A | `_ST_NOTE_B` = `P_MODULE`; union/undo assertions unchanged.
TC_4583_a_dumped_entry_has_eight_fields_in_order | D | Shipped expectation superseded by R-E3-3: keys are the eight plus `kind` (`[at, kind, text, task, title, board, project, new_project, images]`).
TC_4679_a_failed_store_write_after_a_dump_keeps_a_pending_record | A | `_pilot_store` uses `N2_DUMP = fx.N2 + "\nmodule volumes"` so N2 still dumps to Module 4 · Volumes.
TC_4680_the_failed_store_write_after_a_dump_is_said | A | Same note swap; the pending-record notice and its wording are unchanged.
TC_4489_idf_vectors_and_norms_are_built_once_per_corpus | D | Two corpora per R-E3-8: `_idf` runs once for the project docs and once for the task docs (`[3, len(task_docs)]`, 2 calls), not once total.

Final run tail (HOME pointed at a scratch folder):
```
........................................................................ [ 19%]
........................................................................ [ 38%]
........................................................................ [ 57%]
........................................................................ [ 76%]
............................................s........................... [ 96%]
...............                                                          [100%]
374 passed, 1 skipped in 284.55s (0:04:44)
```

`git diff --stat`:
```
 tests/test_capture_append.py |  42 +++++++-----
 tests/test_capture_view.py   | 153 ++++++++++++++++++++++++-------------------
 tests/test_inbox_store.py    |  16 +++--
 tests/test_suggest.py        |   8 ++-
 4 files changed, 124 insertions(+), 95 deletions(-)
```

Note on (A) strength: every (A) row still compares exact strings/notes/project ids; the note swaps change only the fixture note (so the project destination the shipped case was written for remains the chosen option) and keep the original equality assertions, except TC_4577 and AT_4405 where the mixed list changes the default option and the scripted keys/expected target had to follow it — those still assert exact options, exact dumped/append text, counts and project ids.
