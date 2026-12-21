# E4 mutant battery — batch 2026-12-18-batch-02, increments R0a, R0b, R1

Tree: `feat/ux-a-batch9-postmortem` 3783606 (GREEN). Runner: `e4_mutants_b9.py`; raw: `e4-mutants-b9.json`. One minimal edit per NC on a scratch copy, only that requirement's tests (`-k tc_<n>` over the test files naming the TC), `-x`, 300 s timeout, `HOME` a temp dir. Anchors validated before the run: all 137 match exactly once (0 failed). Pristine tree on the same selection: 315 passed, 0 failed.

## Totals

| increment | mutants | killed | survived | timeout | n-a |
|---|---|---|---|---|---|
| R0a | 35 | 33 | 1 | 0 | 1 |
| R0b | 29 | 27 | 2 | 0 | 0 |
| R1 | 74 | 69 | 5 | 0 | 0 |
| total | 138 | 129 | 8 | 0 | 1 |

## Survivors (each a finding)

- **LLR-5902.6#q3** — match the spaces as text (query not trimmed, matched as one substring). Reading: Textual's CommandPalette strips the input (`event.value.strip()`, textual/command.py:1187) before the provider sees it, so a whitespace-only query never reaches `SeatCommands.search`; TC-7011 types through the palette and cannot show the mutant. Add a direct `search('   ')` unit call to kill it.
- **LLR-5909.5** — an Example line does not count in the need. Reading: equivalent on today's data: the widest fixed Legend line already forces the stack at 80 columns in every view, so dropping the Example line from `_need` changes nothing; the NC is guarded by TC-7042's data check (every Example <= 69 cells), not by the layout code.
- **LLR-5960.8** — key the held stamp by the roadblocks alone, not board.writes. Also survives the whole test_tray_app.py + test_roadblock_workdays.py + test_tray_model.py (285 passed, 2 skipped). Reading: TC-7067 reopens the panel with `y`, and `action_tray` always reads `full=True`, which recounts every lane regardless of `_held_stamp`; the stamp (which carries `board.writes`) is only consulted on the non-full repaint with the panel open, so no test reaches the NC. Real gap in the test, not an equivalent mutant.
- **LLR-5914.2** — entries compared by count, not id. Also survives all history test files plus test_entries_app.py (271 passed). Reading: the only case (TC-7123) removes one entry (count 1 -> 0), so a count comparison sees the change; no case has one entry leave and another arrive in the same write. Real gap.
- **LLR-5915.2** — project = the source project (a task move). Also survives test_history_moves.py + test_history_app_project.py (50 passed). Reading: the one task-move fixture moves an Inbox task (`project` null) into the target's Inbox (null), so source project == target project == null and the NC cannot show. Real gap (fixture), not equivalent.
- **LLR-5920.5** — RecursionError not caught on a deep line. Reading: inner guard only; the outer `except Exception` in `read` returns ([], 1) which equals the single-line fixture's expected [0, 1]. Observable only with valid neighbour lines.
- **LLR-5920.5#b** — RecursionError raised (neither the line's nor the reader's guard). Both guards removed (the NC's `RecursionError` raised) still survives test_history_log.py + test_history.py (71 passed). Reading: the `deep` fixture is 100,000 bytes, over LINE_MAX (65,536), so the line bound skips it before `json.loads` runs; the RecursionError guard is dead code for every fixture. Real gap: no deep line under 64 KiB.
- **LLR-5922.2** — return unknown kinds. Also survives test_history_log.py (65 passed). Reading: with the kind check removed an unknown kind falls into the last `else` branch of `_norm_kind`, whose field checks reject the fixture's record; only an unknown kind shaped like an entry record would pass and then raise on `KIND_KEYS[kind]`. Weak fixture.

## Not applicable

- **LLR-5903.8** — run the highlighted row on close: no product seam: closing the palette with esc / a click outside is Textual's own CommandPalette (it dismisses with no command); the NC would be an edit to the library

## Approximations (the NC could not be applied literally; the edit and why)

- LLR-5902.7: NC is a Textual-side behaviour (run the last highlighted row); approximated by listing every row on a no-match query
- LLR-5902.8: timing test: run serially so the machine load does not decide it
- LLR-5904.1: the NC (re-open the shipped modals.CommandPalette) cannot be restored from the tree; approximated by an action_palette that opens nothing
- LLR-5905.5: README edit: the law guard reads the README table
- LLR-5908.2: same product edit as LLR-5908.1 (the one tier line is the only seat of both)
- LLR-5960.4: the NC reads the OPEN board's calendar; tray.live_groups has no open board in scope, so the default calendar stands for 'a calendar that is not this lane's'
- LLR-5960.5: timing test: run serially
- LLR-5911.3: approximated: the NC moves `b` to its handler; here the blocked difference is not recorded
- LLR-5925.1: timing test: run serially
- LLR-5925.2: timing test: run serially
- LLR-5925.3: timing test: run serially

## Table

| requirement | control (NC) | anchor | tests | result | s | detail |
|---|---|---|---|---|---|---|
| LLR-5901.1 | list only the rows live in the view | keymap.py:367 | test_palette_seat_app.py -k 'tc_7001' | KILLED | 2.9 | test_tc_7001_rows_in_every_context[views] |
| LLR-5901.2 | one space between key and name | app.py:3004 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7002' | KILLED | 2.8 | test_tc_7002_row_text |
| LLR-5901.3 | keep the views tuple's own order | keymap.py:424 | test_palette_seat_app.py -k 'tc_7003' | KILLED | 2.6 | test_tc_7003_help_lines[scoped] |
| LLR-5901.4 | seat order alone | keymap.py:367 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7004' | KILLED | 2.9 | test_tc_7004_discovery_order[views] |
| LLR-5901.5 | re-list every command Textual offers | app.py:3012 | test_palette_seat_app.py -k 'tc_7005' | KILLED | 2.7 | test_tc_7005_textual_rows_after[kanban] |
| LLR-5901.6 | yield Textual's commands before the seat's | app.py:3028 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7053' | KILLED | 3.1 | test_tc_7053_textual_rows_by_tier[after-seat] |
| LLR-5901.7 | list B Boards over the home | keymap.py:361 | test_palette_seat_app.py -k 'tc_7054' | KILLED | 2.6 | test_tc_7054_no_boards_row_on_the_home |
| LLR-5901.8 | hand the help line to Textual unescaped | app.py:3006 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7055' | KILLED | 3.5 | test_tc_7055_help_line_escaped |
| LLR-5902.1 | match the label and key only (extra words ignored) | keymap.py:395 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7006' | KILLED | 3.5 | test_tc_7006_owner_words |
| LLR-5902.10 | match the whole query as one substring | keymap.py:402 | test_palette_seat_app.py -k 'tc_7057' | KILLED | 3.0 | test_tc_7057_words_in_any_order |
| LLR-5902.2 | compare the key case-folded | keymap.py:396 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7007' | KILLED | 3.0 | test_tc_7007_tiers_in_the_palette |
| LLR-5902.3 | paint the extra words | app.py:3004 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7008' | KILLED | 2.8 | test_tc_7008_names_and_words[painted] |
| LLR-5902.4#q1 | match the raw query (control characters kept) | keymap.py:380 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7009' | KILLED | 2.6 | test_tc_7009_controls[nul] |
| LLR-5902.5#q2 | read the query through Text.from_markup | keymap.py:380 | test_palette_seat_app.py -k 'tc_7010' | KILLED | 2.7 | test_tc_7010_markup_is_literal |
| LLR-5902.6#q3 | match the spaces as text (query not trimmed, matched as one substring) | keymap.py:380, keymap.py:402 | test_palette_seat_app.py -k 'tc_7011' | SURVIVED | 2.1 | 1 passed, 78 deselected in 1.66s |
| LLR-5902.7 | list a row at tier 0 (a command is highlighted on no match) | app.py:3029 | test_palette_seat_app.py -k 'tc_7012' | KILLED | 2.9 | test_tc_7012_no_match_runs_nothing |
| LLR-5902.8 | O(len(query)) extra work per row (Matcher-style scan of every window) | keymap.py:394 | test_palette_seat_units.py -k 'tc_7013' | KILLED | 2.5 | test_tc_7013_long_query_timed |
| LLR-5902.9 | fold by casefold alone (accents kept) | keymap.py:373 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7056' | KILLED | 2.9 | test_tc_7056_accents_ignored |
| LLR-5903.1 | treat a row with no views as not live | app.py:4439 | test_palette_seat_app.py -k 'tc_7014' | KILLED | 3.9 | test_tc_7014_live_rows_act_as_their_key[batch8] |
| LLR-5903.2 | run the action where it is not live (the shipped path) | app.py:4439 | test_palette_seat_app.py -k 'tc_7015' | KILLED | 2.8 | test_tc_7015_refuse_where_not_live[views] |
| LLR-5903.3 | use the shipped check_action alone over other screens | app.py:4448 | test_palette_seat_app.py -k 'tc_7016' | KILLED | 24.3 | test_tc_7016_refuse_over_screens[form] |
| LLR-5903.4 | E1's rule over a text screen (check_action alone) | app.py:4444 | test_palette_seat_app.py -k 'tc_7017' | KILLED | 15.4 | test_tc_7017_screen_keys_run[capture] |
| LLR-5903.5 | decide with the help on top | app.py:4431 | test_palette_seat_app.py -k 'tc_7018' | KILLED | 3.8 | test_tc_7018_help_closes_first[help] |
| LLR-5903.6 | refusal title Commands | app.py:2992 | test_palette_seat_app.py -k 'tc_7019' | KILLED | 3.4 | test_tc_7019_refusal_notice |
| LLR-5903.7 | join with and | keymap.py:418 | test_palette_seat_units.py -k 'tc_7020' | KILLED | 1.7 | test_tc_7020_join |
| LLR-5903.8 | run the highlighted row on close | - | - | NOT-APPLICABLE | 0 |  |
| LLR-5904.1 | the help's ? does not open the palette | modals.py:4161 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7022' | KILLED | 2.6 | test_tc_7022_help_opens_the_same_palette |
| LLR-5905.1 | no seat row for ctrl+p | keymap.py:66 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7023' | KILLED | 1.7 | test_tc_7023_one_palette_binding |
| LLR-5905.2 | the shipped Global line (no ^p, Q New proj) | keymap.py:353, keymap.py:189 | test_palette_seat_app.py -k 'tc_7024' | KILLED | 2.6 | test_tc_7024_global_line[80x24] |
| LLR-5905.3 | list every key in every band | modals.py:4157 | test_palette_seat_app.py -k 'tc_7025' | KILLED | 2.7 | test_tc_7025_keys_band_where_live |
| LLR-5905.4 | bar=True on the ^p row | keymap.py:66 | test_palette_seat_units.py -k 'tc_7026' | KILLED | 1.3 | test_tc_7026_key_bar_unchanged |
| LLR-5905.5 | no README row for ctrl+p | README.md:286 | test_palette_seat_units.py -k 'tc_7027' | KILLED | 1.4 | test_tc_7027_readme_row |
| LLR-5906.1 | bind ctrl+shift+p | keymap.py:66 | test_palette_seat_units.py -k 'tc_7028' | KILLED | 1.4 | test_tc_7028_key_forms[windows] |
| LLR-5906.2 | ctrl+p not allowed over the held screens | app.py:3239 | test_palette_seat_app.py -k 'tc_7029' | KILLED | 12.3 | test_tc_7029_ctrl_p_everywhere[home] |
| LLR-5906.3 | allow command_palette before the strip's check | app.py:3204 | test_palette_seat_app.py -k 'tc_7030' | KILLED | 3.2 | test_tc_7030_strips_hold_ctrl_p[when] |
| LLR-5907.1 | the shipped drawing (no one-cell form) | views.py:4310 | test_r0_80x24_app.py test_stage_one_cell.py -k 'tc_7031' | KILLED | 3.0 | test_tc_7031_one_cell_form[plan-80x24] |
| LLR-5907.2 | always draw into the next cell | views.py:4312 | test_stage_one_cell.py -k 'tc_7032' | KILLED | 1.4 | test_tc_7032_last_cell |
| LLR-5907.3 | start the overrun after the stage's own cell | views.py:4327 | test_stage_one_cell.py -k 'tc_7033' | KILLED | 1.6 | test_tc_7033_overrun[far] |
| LLR-5907.4 | read the form's cells as the span (today rule) | views.py:4336 | test_stage_one_cell.py -k 'tc_7034' | KILLED | 1.6 | test_tc_7034_today_rule |
| LLR-5907.5 | widen every span by one cell | views.py:4309 | test_stage_one_cell.py -k 'tc_7035' | KILLED | 1.6 | test_tc_7035_other_spans_as_shipped[sweep] |
| LLR-5907.6 | the form in every row (Plan board rows) | plan_view.py:681 | test_stage_one_cell.py -k 'tc_7074' | KILLED | 1.5 | test_tc_7074_board_rows_as_shipped[composed] |
| LLR-5907.7 | the shipped task branch (no ╶╴ under a one-cell stage) | plan_view.py:432 | test_r0_80x24_app.py test_stage_one_cell.py -k 'tc_7075' | KILLED | 2.5 | test_tc_7075_task_form[plan-80x24] |
| LLR-5908.1 | the shipped tier (chip 7 at 80) | plan_view.py:111 | test_r0_80x24_app.py -k 'tc_7036' | KILLED | 1.3 | test_tc_7036_width_tiers |
| LLR-5908.2 | the shipped Plan (deadline clipped to `deadli…`) | plan_view.py:111 | test_r0_80x24_app.py -k 'tc_7037' | KILLED | 2.6 | test_tc_7037_plan_at_80x24[deadline-row] |
| LLR-5909.1 | the shipped layout (never stack) | modals.py:4151 | test_r0_80x24_app.py -k 'tc_7038' | KILLED | 2.1 | test_tc_7038_stacked_when_narrow[80x24] |
| LLR-5909.2 | keep the DOM order when stacked | modals.py:4093 | test_r0_80x24_app.py -k 'tc_7039' | KILLED | 2.2 | test_tc_7039_stacked_order |
| LLR-5909.3 | clip at the side-by-side right column (need = 0) | modals.py:4084 | test_r0_80x24_app.py -k 'tc_7040' | KILLED | 2.0 | test_tc_7040_legend_whole |
| LLR-5909.4 | the shipped Label (no #help-meaning) | modals.py:4108 | test_r0_80x24_app.py -k 'tc_7041' | KILLED | 2.2 | test_tc_7041_meaning_wraps[80] |
| LLR-5909.5 | an Example line does not count in the need | modals.py:4086 | test_r0_80x24_app.py -k 'tc_7042' | SURVIVED | 1.2 | 1 passed, 19 deselected in 0.69s |
| LLR-5909.6 | always stack | modals.py:4151 | test_r0_80x24_app.py -k 'tc_7043' | KILLED | 2.3 | test_tc_7043_wide_help_unchanged |
| LLR-5960.1 | calendar days | views.py:4361 | test_roadblock_workdays.py -k 'tc_7060' | KILLED | 1.6 | test_tc_7060_working_days_count |
| LLR-5960.2 | the shipped `<N>d silent` | tray.py:313 | test_roadblock_workdays.py -k 'tc_7061' | KILLED | 1.4 | test_tc_7061_wd_silent[panel] |
| LLR-5960.3 | paint only the digits in over | tray.py:319 | test_roadblock_workdays.py -k 'tc_7062' | KILLED | 2.3 | test_tc_7062_wd_silent_tone |
| LLR-5960.4 | the default calendar, not the roadblock's board's | tray.py:165 | test_roadblock_workdays.py -k 'tc_7063' | KILLED | 1.4 | test_tc_7063_another_boards_calendar |
| LLR-5960.5 | the per-day dates.workdays_between | views.py:4361 | test_roadblock_workdays.py -k 'tc_7064' | KILLED | 2.2 | test_tc_7064_far_past_timed |
| LLR-5960.6 | count a silent row only while its working days are above 0 | tray.py:183 | test_roadblock_workdays.py -k 'tc_7065' | KILLED | 1.3 | test_tc_7065_who_is_silent_unchanged |
| LLR-5960.7 | read the calendar setting strictly | models.py:2710 | test_roadblock_workdays.py -k 'tc_7066' | KILLED | 1.4 | test_tc_7066_unreadable_calendar_setting |
| LLR-5960.8 | key the held stamp by the roadblocks alone, not board.writes | app.py:1105 | test_roadblock_workdays.py -k 'tc_7067' | SURVIVED | 3.6 | 1 passed, 20 deselected in 2.74s |
| LLR-5961.1 | calendar days in the LOG chip | views.py:4652 | test_roadblock_workdays.py -k 'tc_7068' | KILLED | 1.7 | test_tc_7068_log_lane_chip |
| LLR-5961.2 | calendar days in the NO FOLLOW-UP word | views.py:4775 | test_roadblock_workdays.py -k 'tc_7069' | KILLED | 1.6 | test_tc_7069_open_roadblocks_cell |
| LLR-5961.3 | keep 19 cells | views.py:4773 | test_roadblock_workdays.py -k 'tc_7070' | KILLED | 1.6 | test_tc_7070_narrow_cell_21[units] |
| LLR-5961.4 | the shipped words in the THREAD | views.py:4938 | test_roadblock_workdays.py -k 'tc_7071' | KILLED | 1.7 | test_tc_7071_thread_line |
| LLR-5961.5 | calendar days in the LOG block / present rows | views.py:8563, views.py:8591 | test_roadblock_workdays.py -k 'tc_7072' | KILLED | 1.5 | test_tc_7072_log_block_and_deck[views] |
| LLR-5961.6 | the board's counter unit (calendar days when counters = calendar) | views.py:5148, views.py:4356 | test_roadblock_workdays.py -k 'tc_7073' | KILLED | 1.8 | test_tc_7073_one_count_per_roadblock |
| LLR-5910.1 | at first in the record | history.py:324 | test_history_log.py -k 'tc_7100' | KILLED | 1.4 | test_tc_7100_kind_lines_start_with_kind_and_end_with_at |
| LLR-5910.2 | write undo: false on ordinary records | history.py:327 | test_history_log.py test_history_moves.py -k 'tc_7101' | KILLED | 1.5 | test_tc_7101_each_kind_has_exactly_its_keys |
| LLR-5910.3 | add project to the legacy line | history.py:322 | test_history_app.py test_history_models.py test_task_created.py -k 'tc_7102 or tc_4305' | KILLED | 2.2 | test_tc_7102_a_phase_move_is_a_legacy_line |
| LLR-5910.4 | projects before tasks | history.py:278 | test_history_app.py test_history_app_project.py test_history_log.py test_history_models.py -k 'tc_7103' | KILLED | 8.1 | test_tc_7103_order_tasks_before_stages_removed_added_changed |
| LLR-5910.5 | track archived (xor into blocked) | history.py:142 | test_history_app.py -k 'tc_7104' | KILLED | 3.2 | test_tc_7104_priority_title_archive_pin_write_nothing |
| LLR-5911.1#sp | the shipped set_task_phase append kept as well | models.py:1871 | test_history_app.py -k 'tc_7105' | KILLED | 1.9 | test_tc_7105_bracket_writes_one_phase_line_after_the_board |
| LLR-5911.2 | record the moved task only (not the cascade's dependents) | history.py:233 | test_history_app.py -k 'tc_7106' | KILLED | 2.2 | test_tc_7106_when_strip_due |
| LLR-5911.3 | no blocked record (a handler-level seat misses the capture filing) | history.py:224 | test_history_app.py -k 'tc_7107' | KILLED | 2.0 | test_tc_7107_b_on |
| LLR-5911.4 | project = the old project on a project record | history.py:228 | test_history_app.py test_history_app_project.py -k 'tc_7108' | KILLED | 2.9 | test_tc_7108_editor_inbox_to_project |
| LLR-5911.5 | skip the tasks the form changed (stage moves not recorded) | history.py:230 | test_history_app.py test_history_app_project.py -k 'tc_7109' | KILLED | 2.0 | test_tc_7109_greater_moves_the_stage |
| LLR-5911.6 | compare raw date strings | history.py:220 | test_history_models.py -k 'tc_7110' | KILLED | 1.4 | test_tc_7110_a_word_due_from_none_writes_no_date |
| LLR-5911.7 | key by id, last holder wins | history.py:140 | test_history_models.py -k 'tc_7111' | KILLED | 1.4 | test_tc_7111_a_second_holder_is_not_logged |
| LLR-5911.8 | write the stored project list | history.py:167 | test_history_models.py -k 'tc_7112' | KILLED | 1.3 | test_tc_7112_a_list_project_reads_null |
| LLR-5911.9 | baseline not moved with a phase rename | models.py:1933 | test_history_app.py -k 'tc_7113' | KILLED | 2.4 | test_tc_7113_a_phase_rename_moves_nothing |
| LLR-5912.1 | stamp the birth with the log's clock | models.py:1885 | test_history_app.py -k 'tc_7114' | KILLED | 2.1 | test_tc_7114_add_strip_birth_after_the_write |
| LLR-5912.2 | the shipped order (append before the save) | models.py:1884 | test_history_app.py -k 'tc_7115' | KILLED | 2.7 | test_tc_7115_add_strip_failed_save_writes_no_birth |
| LLR-5912.3 | no deletion record | models.py:1895 | test_history_app.py -k 'tc_7116' | KILLED | 2.0 | test_tc_7116_del_writes_deleted |
| LLR-5912.4 | queue births in _on_template_picked | app.py:4599 | test_history_app.py test_history_app_project.py test_task_created.py -k 'tc_7117 or tc_4303' | KILLED | 2.6 | test_tc_7117_template_insert_no_birth |
| LLR-5913.1 | `to` without solo | history.py:257 | test_history_app_project.py -k 'tc_7118' | KILLED | 3.7 | test_tc_7118_form_adds_uat |
| LLR-5913.2 | from read from the board now (gone): null | history.py:253 | test_history_app_project.py -k 'tc_7119' | KILLED | 3.6 | test_tc_7119_form_removes_qa_with_its_values |
| LLR-5913.3 | track closed | history.py:44, history.py:180 | test_history_app_project.py -k 'tc_7120' | KILLED | 8.6 | test_tc_7120_state_done_and_closed_not_logged |
| LLR-5913.4 | compare the raw stage lists (not normalised) | history.py:178 | test_history_models.py -k 'tc_7121' | KILLED | 1.2 | test_tc_7121_a_stage_without_id |
| LLR-5913.5 | status not tracked | history.py:244 | test_history_app_project.py test_history_models.py -k 'tc_7166' | KILLED | 3.1 | test_tc_7166_the_form_changes_the_status |
| LLR-5913.6 | a project's date as a `date` record with task null | history.py:242 | test_history_app_project.py test_history_models.py -k 'tc_7167' | KILLED | 3.2 | test_tc_7167_the_form_slips_the_projects_due |
| LLR-5914.1 | no parent on an entry record | history.py:271 | test_history_app.py -k 'tc_7122' | KILLED | 3.8 | test_tc_7122_a_followup_with_its_parent |
| LLR-5914.2 | entries compared by count, not id | history.py:266 | test_history_app.py -k 'tc_7123' | SURVIVED | 2.8 | 1 passed, 71 deselected in 2.08s |
| LLR-5915.1 | the record in the source's file | boards.py:879, boards.py:1053 | test_history_moves.py -k 'tc_7124' | KILLED | 1.2 | test_tc_7124_project_move_board_record_last |
| LLR-5915.2 | project = the source project (a task move) | boards.py:1054 | test_history_moves.py -k 'tc_7125' | SURVIVED | 1.2 | 1 passed, 6 deselected in 0.69s |
| LLR-5915.3 | the shipped history-line matcher (the moved task's lines only) | boards.py:863 | test_history_moves.py -k 'tc_7126' | KILLED | 1.3 | test_tc_7126_the_source_keeps_other_lines |
| LLR-5916.1#um | the undo mark left out | history.py:327 | test_history_app.py test_history_app_project.py -k 'tc_7127' | KILLED | 2.8 | test_tc_7127_cascade_undo_marked |
| LLR-5916.2 | a legacy line with undo | history.py:321 | test_history_app.py test_history_log.py -k 'tc_7128' | KILLED | 2.4 | test_tc_7128_phase_undo_is_a_kind_line |
| LLR-5916.3 | a birth line instead of the deleted-back record | app.py:6166 | test_history_app.py -k 'tc_7129' | KILLED | 2.6 | test_tc_7129_put_back_writes_deleted_null_to_phase |
| LLR-5916.4 | rely on the difference (no queued deletions on the undo) | app.py:6068, app.py:6102 | test_history_app.py test_history_app_project.py -k 'tc_7130' | KILLED | 2.8 | test_tc_7130_template_undo_deletes_three |
| LLR-5917.1#sp | history first (the shipped append at set_task_phase / add_task) | models.py:1871 | test_history_app_project.py test_history_models.py -k 'tc_7131' | KILLED | 3.8 | test_tc_7131_board_before_history_when |
| LLR-5917.2 | take the baseline on a failed write | models.py:1648 | test_history_app_project.py test_history_models.py -k 'tc_7132' | KILLED | 4.4 | test_tc_7132_the_forms_failed_save_and_rollback_log_nothing |
| LLR-5917.3#g1 | catch OSError only in the writer's guard | models.py:1654 | test_history_models.py -k 'tc_7133' | KILLED | 1.3 | test_tc_7133_a_value_error_in_building_never_raises |
| LLR-5917.3#g2 | the baseline unguarded (OSError only) | models.py:1629 | test_history_models.py -k 'tc_7133' | KILLED | 1.4 | test_tc_7133_a_failed_baseline_never_stops_the_load |
| LLR-5917.4 | keep the old baseline after a failed append | models.py:1652 | test_history_models.py -k 'tc_7134' | KILLED | 1.4 | test_tc_7134_a_failed_append_is_not_retried |
| LLR-5917.5 | open the file even with nothing to write | history.py:341 | test_history_models.py -k 'tc_7135' | KILLED | 1.4 | test_tc_7135_no_record_no_file |
| LLR-5918.1 | one append per record | models.py:1653 | test_history_log.py -k 'tc_7136' | KILLED | 1.5 | test_tc_7136_one_open_one_write_week_shift |
| LLR-5918.2 | read the file to check its last line | history.py:356 | test_history_log.py -k 'tc_7137' | KILLED | 1.5 | test_tc_7137_at_most_one_byte_read |
| LLR-5918.3 | no newline guard | history.py:358 | test_history_log.py -k 'tc_7138' | KILLED | 1.7 | test_tc_7138_the_newline_guard |
| LLR-5918.4 | ensure_ascii=False | history.py:346 | test_history_app_project.py test_history_log.py -k 'tc_7139' | KILLED | 3.8 | test_tc_7139_a_surrogate_stage_name_from_the_form |
| LLR-5918.5 | escape the markup in text | history.py:108 | test_history_app_project.py test_history_log.py -k 'tc_7140' | KILLED | 4.0 | test_tc_7140_markup_kept_controls_removed |
| LLR-5918.6 | one clock read per record | history.py:322, history.py:329 | test_history_log.py test_history_models.py -k 'tc_7141' | KILLED | 2.0 | test_tc_7141_one_clock_read_per_write |
| LLR-5918.7 | diff against the file on disk (the baseline read before each write) | models.py:1603, models.py:1615 | test_history_models.py -k 'tc_7142' | KILLED | 1.8 | test_tc_7142_two_board_objects_log_their_own |
| LLR-5919.1#a | >= for > at the cap | history.py:359 | test_history_log.py -k 'tc_7143' | KILLED | 1.6 | test_tc_7143_the_last_record_that_fits |
| LLR-5919.1#b | no stop after a refusal | history.py:360 | test_history_log.py -k 'tc_7143' | KILLED | 1.8 | test_tc_7143_the_log_stops_after_a_refusal |
| LLR-5919.1#c | the refusal not counted | history.py:362 | test_history_log.py -k 'tc_7143' | KILLED | 1.7 | test_tc_7143_the_full_message_counted |
| LLR-5919.2 | rotate at the cap | history.py:361 | test_history_log.py -k 'tc_7144' | KILLED | 1.6 | test_tc_7144_never_rotated_or_cut |
| LLR-5920.1 | count a missing file as one skipped | history.py:542 | test_history_log.py -k 'tc_7145' | KILLED | 1.8 | test_tc_7145_missing_legacy_view |
| LLR-5920.2 | the shipped reader (IsADirectoryError raised) | history.py:487, history.py:554 | test_history_log.py -k 'tc_7146' | KILLED | 1.7 | test_tc_7146_a_directory_at_the_path |
| LLR-5920.3 | the shipped text-mode read (UnicodeDecodeError not caught per line) | history.py:501 | test_history_log.py -k 'tc_7147' | KILLED | 1.6 | test_tc_7147_the_lines_after_it_are_read |
| LLR-5920.4 | no line bound | history.py:496 | test_history_log.py -k 'tc_7148' | KILLED | 1.8 | test_tc_7148_a_line_over_64_kib |
| LLR-5920.5 | RecursionError not caught on a deep line | history.py:508 | test_history_log.py -k 'tc_7149' | SURVIVED | 1.7 | 3 passed, 62 deselected in 0.97s |
| LLR-5920.5#b | RecursionError raised (neither the line's nor the reader's guard) | history.py:508, history.py:554 | test_history_log.py -k 'tc_7149' | SURVIVED | 1.2 | 3 passed, 62 deselected in 0.71s |
| LLR-5920.6 | read the file whole (no 64 MiB bound) | history.py:486, history.py:489 | test_history_log.py -k 'tc_7150' | KILLED | 4.5 | test_tc_7150_over_64_mib |
| LLR-5920.7 | count blank lines | history.py:494 | test_history_log.py -k 'tc_7151' | KILLED | 1.9 | test_tc_7151_blank_not_counted |
| LLR-5921.1 | normalise the legacy records (add kind) | history.py:520 | test_history_log.py -k 'tc_7152' | KILLED | 2.0 | test_tc_7152_the_legacy_view_of_the_mixed_file |
| LLR-5921.2 | parse and judge kind lines by today's shape | history.py:504 | test_history_log.py -k 'tc_7153' | KILLED | 1.9 | test_tc_7153_unknown_kind_passed_over |
| LLR-5921.3 | the shipped reader (kind lines not passed over) | history.py:41 | test_history_app_project.py -k 'tc_7154' | KILLED | 3.8 | test_tc_7154_the_flow_view_unchanged |
| LLR-5922.1 | return legacy lines without kind | history.py:400 | test_history_log.py -k 'tc_7155' | KILLED | 1.6 | test_tc_7155_every_kind_of_the_mixed_file |
| LLR-5922.2 | return unknown kinds | history.py:403 | test_history_log.py -k 'tc_7156' | SURVIVED | 1.8 | 1 passed, 64 deselected in 1.13s |
| LLR-5922.3 | check types only for ids | history.py:411 | test_history_log.py -k 'tc_7157' | KILLED | 1.9 | test_tc_7157_long_id |
| LLR-5922.4 | accept a zone | history.py:394 | test_history_log.py -k 'tc_7158' | KILLED | 1.9 | test_tc_7158_a_zone_aware_time |
| LLR-5923.1#a | the shipped seats (no warn at the repaint) | app.py:6212 | test_history_app_project.py -k 'tc_7159' | KILLED | 4.3 | test_tc_7159_the_project_forms_failure_is_said |
| LLR-5923.1#b | the shipped HISTORY_ERROR as the text | app.py:4963 | test_history_app_project.py -k 'tc_7159' | KILLED | 5.9 | test_tc_7159_a_failure_then_a_success_is_still_said |
| LLR-5923.2 | gate on the text alone | app.py:4960 | test_history_app_project.py -k 'tc_7160' | KILLED | 2.8 | test_tc_7160_a_failure_before_the_app_is_never_said |
| LLR-5924.1 | import urllib.request | history.py:24 | test_history_app_project.py test_history_log.py -k 'tc_7161' | KILLED | 7.8 | test_tc_7161_history_imports_no_network_module |
| LLR-5924.2 | entry_added carries the entry's text | history.py:123, history.py:193, history.py:198 | test_history_app_project.py -k 'tc_7162' | KILLED | 7.7 | test_tc_7162_no_planted_text_in_any_decoded_line |
| LLR-5925.1 | re-read every project through its readers at each write | history.py:147, history.py:135 | test_history_log.py -k 'tc_7163' | KILLED | 24.4 | test_tc_7163_a_due_change_on_the_large_board |
| LLR-5925.2 | normalise every stage and entry in the baseline | history.py:147 | test_history_log.py -k 'tc_7164' | KILLED | 11.6 | test_tc_7164_the_large_boards_baseline |
| LLR-5925.3 | open the file again for each line (reader) | history.py:493 | test_history_log.py -k 'tc_7165' | KILLED | 2.0 | test_tc_7165_the_one_year_file_legacy |
| LLR-5925.4 | no reuse of an unchanged file | history.py:547 | test_history_app_project.py test_history_log.py -k 'tc_7168' | KILLED | 2.3 | test_tc_7168_one_open_per_flow_paint |

## Re-run (mutfix pass, R-E4-B9-11) — survivors only

The first pass above is kept as it ran. Re-run on the mutfix tree (the five test files changed, no product file touched) with the same runner and the same exact anchors (`e4_mutants_b9.py`, imported unchanged; the raw results in `e4-mutants-b9-rerun.json`, the first pass's `e4-mutants-b9.json` untouched). Anchors validated again: 139 (the 138 plus one 5909.5 selection clone), 0 failed. Each mutant is run against the test files that name its TC, as before, so a new test named by its TC id joins that selection. LLR-5909.5 is run twice with the same edit: its own selection (`-k tc_7042`) and `-k tc_7038`, the layout test of LLR-5909.1 that its edit breaks.

| requirement | control (NC) | anchor | tests | result | s | detail |
|---|---|---|---|---|---|---|
| LLR-5902.6#q3 | match the spaces as text (query not trimmed, matched as one substring) | keymap.py:380, keymap.py:402 | test_palette_seat_app.py test_palette_seat_units.py -k 'tc_7011' | KILLED | 2.5 | test_tc_7011_spaces_search_direct |
| LLR-5909.5 | an Example line does not count in the need | modals.py:4086 | test_r0_80x24_app.py -k 'tc_7042' | SURVIVED | 1.0 | 1 passed, 19 deselected in 0.59s |
| LLR-5909.5#sel7038 | an Example line does not count in the need (same edit) | modals.py:4086 | test_r0_80x24_app.py -k 'tc_7038' | KILLED | 3.7 | test_tc_7038_stacked_when_narrow[80x24] |
| LLR-5960.8 | key the held stamp by the roadblocks alone, not board.writes | app.py:1105 | test_roadblock_workdays.py -k 'tc_7067' | KILLED | 4.1 | test_tc_7067_recount_with_the_panel_open |
| LLR-5914.2 | entries compared by count, not id | history.py:266 | test_history_app.py test_history_models.py -k 'tc_7123' | KILLED | 2.2 | test_tc_7123_one_entry_leaves_one_arrives |
| LLR-5915.2 | project = the source project (a task move) | boards.py:1054 | test_history_moves.py -k 'tc_7125' | KILLED | 0.9 | test_tc_7125_task_move_between_two_projects |
| LLR-5920.5 | RecursionError not caught on a deep line | history.py:508 | test_history_log.py -k 'tc_7149' | KILLED | 1.1 | test_tc_7149_too_deep_under_the_line_bound |
| LLR-5920.5#b | RecursionError raised (neither the line's nor the reader's guard) | history.py:508, history.py:554 | test_history_log.py -k 'tc_7149' | KILLED | 1.1 | test_tc_7149_too_deep_under_the_line_bound |
| LLR-5922.2 | return unknown kinds | history.py:403 | test_history_log.py -k 'tc_7156' | KILLED | 1.1 | test_tc_7156_unknown_kind_whose_fields_pass |

### Totals after the re-run

| increment | mutants | killed | survived | timeout | n-a |
|---|---|---|---|---|---|
| R0a | 35 | 34 | 0 | 0 | 1 |
| R0b | 29 | 28 (+5909.5 under `-k tc_7038`) | 1 (5909.5 under `-k tc_7042`) | 0 | 0 |
| R1 | 74 | 74 | 0 | 0 | 0 |
| total | 138 | 136 (+1) | 1 | 0 | 1 |

**LLR-5909.5 is not equivalent.** The first pass read it as equivalent: "the widest fixed Legend line already forces the stack at 80 columns in every view". That reading is wrong for the chainmap. At 80×24 the chainmap's Legend lines alone do not force the stack. Its Example line does. With the edit applied, the chainmap stays side by side, and two tests fail: `test_tc_7038_stacked_when_narrow[80x24]` (`('chainmap', (80, 24), {'Legend': 5, 'Example': 14, ...})`, `assert 5 < 5`) and `test_at_5909_the_legend_column` (`chainmap`, `assert 14 < 5`). The same file passes 20/20 without the edit. The mutant survived the first pass only because the runner gave it TC-7042's selection, and TC-7042 is LLR-5909.5's data guard: every Example is at most 69 cells. The edit is to the layout code of LLR-5909.1. It is caught, by TC-7038. TC-7042 is unchanged. See `e4-mutfix-b9.md`.
