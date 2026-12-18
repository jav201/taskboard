# E4 mutant battery — batch 2026-12-18-batch-01, P2 (the Plan view) and P3 (keep)

Worktree `e4/mut-p23` (= `feat/ux-a-batch8-plan` 2ed129f, GREEN). Runner `e4_mutants_p2p3.py` (`validate`, then `run --workers 6`), raw `e4-mutants-p2p3.json`. One mutant at a time on a scratch copy of the tree under `/tmp/e4mut-p23/w*` (6 copies in parallel, the perf mutant LLR-5842.8 alone), throwaway `HOME`, project interpreter, only the requirement's own tests (`-k tc_NNNN`, `-x`, 300 s timeout), the mutated file compiled first (a syntax error is never a kill). `git diff --stat -- taskboard tests` is empty.

**Anchors:** all 92 edit anchors (87 mutants, 2 of them n-a) matched exactly once on GREEN before the run; none failed.

**GREEN baseline of the five test files** (run alongside the battery, same machine): test_plan_view_app 195 passed 1 skipped (the `windows-latest` perf arm), test_plan_view_units 43, test_plan_keep_app 50, test_plan_keep_units 9, test_plan_quit_app 17 — all pass.

**Totals:** 87 rows = 78 KILLED, 7 SURVIVED, 2 NOT-APPLICABLE. No timeout, no compile error, no runner error. The rows LLR-5844.5b and LLR-5845.6b are strengthened variants of two survivors, not extra requirements.

## Survivors (findings)

| id | NC | tests run | reading |
|---|---|---|---|
| P2:LLR-5841.8 | gantt field unclamped | test_plan_view_app.py -k 'tc_6869' | TEST GAP + NC arithmetic. At 40 columns the unclamped value is 40-24-7-6-3 = **0**, not negative, and `gantt_axis` takes `max(1, w)`, so nothing raises. TC-6869 asserts only the field's region width, the key line and `return_code`; it never asserts `layout_small.40x12.gantt` (10) or `clipped_cells`. Fix: assert the gantt field >= `constants.gantt_min_cells` at 40x12 (or add a 30x10 arm). |
| P2:LLR-5843.5 | name the first solo slot whatever Row.behind says | test_plan_view_app.py -k 'tc_6825' | TEST GAP. TC-6825's three arms (typed, deadline, no_clear) each have exactly one solo slot, so the first slot of the board is always `Row.behind`. The NC itself says "on a fixture with two slots"; no arm has two. |
| P2:LLR-5844.5 | include the planned project in THE BOARD rows | test_plan_view_app.py -k 'tc_6830' | EQUIVALENT in practice. The planned project has no stage (LLR-5840.4), so the loop's `not any(st.state != "done" ...)` already skips it. The strengthened mutant LLR-5844.5b (both filters dropped) is KILLED by TC-6830, so the test does see a planned-project row. |
| P2:LLR-5844.8 | every board on the open board's calendar | test_plan_view_app.py test_plan_view_units.py -k 'tc_6871' | TEST GAP. TC-6871 compares each quad's `cal.holidays` with `models.board_calendar(board).holidays`, but the P2 round's three boards share Mexico's holidays; the NC's "US-only board with 2027-02-01 a holiday" is not in the fixture, so a shared calendar is indistinguishable. Fix: give one board a US-only calendar, as the NC states. |
| P2:LLR-5845.6 | leave the Plan out of check_action's holders | test_plan_view_app.py -k 'tc_6838' | EQUIVALENT on Textual 8.2.8. Probe on the mutant: `check_action` returns True for `cursor` and the field still receives `j`/`k` (text `jk`); the app's priority seat keys do not reach past a pushed full Screen, and the older `len(screen_stack) > 1` guard covers the only priority seat keys anyway. The `PlanView` entry in the holders is defence in depth that no pilot input can observe. |
| P2:LLR-5845.6b | Plan out of check_action's holders AND the screen_stack>1 guard off | test_plan_view_app.py -k 'tc_6838' | Same as LLR-5845.6 with the `len(screen_stack) > 1` guard also off: still survives, so the probe's reading holds (priority seat keys never reach a pushed Plan). |
| P2:LLR-5846.4 | axis margin unclamped | test_plan_view_app.py -k 'tc_6843' | TEST GAP. TC-6843 uses `by 9999-12-30` / `by 0001-01-02`, which P1 reads as a problem line (`Not a date`), so no deadline ever reaches `plan_axis` and its `clamp` is never exercised. Probe: a solo slot ending at `date.max` (the LLR's other date source) makes the unclamped mutant raise `OverflowError` while the shipped code paints. Fix: an arm with another board's solo stage dated at the calendar's ends. |

No survivor is a product bug. Four are test gaps (LLR-5841.8, 5843.5, 5844.8, 5846.4); two are equivalent on this Textual (LLR-5844.5, LLR-5845.6).

## Not applicable

- **P3:LLR-5849.3** ((withdrawn at E3, E3-P2-7: a 33rd stage is a P1 problem line)): requirement withdrawn; no NC
- **P3:LLR-5860.2** (ask only on `q`, not `ctrl+q`): no minimal edit: `q` (seat row) and `ctrl+q` (Textual's own binding) both end in the single `App.action_quit`; no code path distinguishes them. Covered indirectly by TC-6904/6905 pressing both keys.

## Notes on mutants

- LLR-5844.4: the first attempt (a plain `end >= TODAY` filter over P1's `busy_solo`) survived because P1 already clamps an overdue active stage's end to TODAY; replaced by a real re-implementation of P2's own rule, KILLED by TC-6829[overdue-active]. Only the second is in the table.
- LLR-5844.2 is mutated as a double `read_board_quiet` per other board (the NC's `board_lanes`/`peek_board` route is a larger edit); LLR-5848.6 as reloading the file and re-adding projects found only on disk; LLR-5845.2/.3 as inline re-implementations of the NC's own rules.
- LLR-5842.8 kill confirmed by the deterministic read-spy test TC-6827 alone (2 failed), not only by the timing test TC-6819.

## Table

| id | negative control (mutant) | anchor | tests (`-k`) | result | first failing test |
|---|---|---|---|---|---|
| P2:LLR-5840.1 | resolve by the selected card only | app.py:7522 | test_plan_view_app.py -k 'tc_6800' | **KILLED** | test_tc_6800_p_opens_the_plan_for_the_planned_project[focused-F] |
| P2:LLR-5840.2 | open the Plan from the gantt too | app.py:7520 | test_plan_view_app.py -k 'tc_6801' | **KILLED** | test_tc_6801_p_outside_the_kanban_refuses[1] |
| P2:LLR-5840.3 | fall back to the first project | app.py:7526 | test_plan_view_app.py -k 'tc_6802' | **KILLED** | test_tc_6802_p_with_no_project_refuses[nothing-selected] |
| P2:LLR-5840.4 | open the Plan on a staged project | app.py:7528 | test_plan_view_app.py -k 'tc_6803' | **KILLED** | test_tc_6803_p_on_a_staged_project_refuses |
| P2:LLR-5840.5 | skip the lens check | app.py:7514 | test_plan_view_app.py -k 'tc_6804' | **KILLED** | test_tc_6804_p_in_a_lens_refuses[open-board-row] |
| P2:LLR-5840.6 | keep p on add_project beside the Plan | keymap.py:181 | test_plan_view_units.py -k 'tc_6867' | **KILLED** | test_tc_6867_the_seat_p_row_and_the_help[seat] |
| P2:LLR-5840.7 | change one hint site only (swimlanes still says p) | views.py:2015 | test_plan_view_app.py test_plan_view_units.py -k 'tc_6868' | **KILLED** | test_tc_6868_the_empty_board_hint_names_q[swimlanes] |
| P2:LLR-5841.1 | drop the ruler's day row | plan_view.py:957 | test_plan_view_app.py -k 'tc_6805' | **KILLED** | test_tc_6805_rows_in_order_each_exactly_the_width[196x62] |
| P2:LLR-5841.2 | one width tier for every width | plan_view.py:111 | test_plan_view_app.py test_plan_view_units.py -k 'tc_6806' | **KILLED** | test_tc_6806_columns_by_width_tier[80x24] |
| P2:LLR-5841.3 | the field grows with the text | plan_view.py:124 | test_plan_view_app.py -k 'tc_6807' | **KILLED** | test_tc_6807_the_field_height[40-194x29] |
| P2:LLR-5841.4 | bars from line 1 whatever the scroll | plan_view.py:960 | test_plan_view_app.py -k 'tc_6808' | **KILLED** | test_tc_6808_bars_follow_the_scroll[cursor-40] |
| P2:LLR-5841.5 | axis without TODAY | plan_view.py:264 | test_plan_view_app.py -k 'tc_6809' | **KILLED** | test_tc_6809_the_axis_and_the_ruler[empty] |
| P2:LLR-5841.6 | _tick updates the default ribbon only | app.py:4250 | test_plan_view_app.py -k 'tc_6810' | **KILLED** | test_tc_6810_the_bottom_rows_and_the_clock[ticks-through-the-shared-clock] |
| P2:LLR-5841.7 | solo mark as the two-cell flag | plan_view.py:398 | test_plan_view_app.py test_plan_view_units.py -k 'tc_6811' | **KILLED** | test_tc_6811_every_own_glyph_is_one_cell[typed-196x62] |
| P2:LLR-5841.8 | gantt field unclamped | plan_view.py:118 | test_plan_view_app.py -k 'tc_6869' | **SURVIVED** |  |
| P2:LLR-5842.1 | every bar drawn with the typed fill | plan_view.py:422 | test_plan_view_app.py -k 'tc_6812' | **KILLED** | test_tc_6812_stage_line_bar_and_chips[Descubrimiento] |
| P2:LLR-5842.2 | wait run drawn after the bar | plan_view.py:428 | test_plan_view_app.py -k 'tc_6813' | **KILLED** | test_tc_6813_solo_chip_and_wait_run[QA-waits] |
| P2:LLR-5842.3 | task run on no dates (none drawn) | plan_view.py:434 | test_plan_view_app.py -k 'tc_6814' | **KILLED** | test_tc_6814_task_line_run[line-3] |
| P2:LLR-5842.4 | no deadline guide on other rows | plan_view.py:469 | test_plan_view_app.py -k 'tc_6815' | **KILLED** | test_tc_6815_deadline_line_and_guide[guide-on-other-rows] |
| P2:LLR-5842.5 | nothing drawn on a problem line | plan_view.py:418 | test_plan_view_app.py -k 'tc_6816' | **KILLED** | test_tc_6816_problem_line[by-banana] |
| P2:LLR-5842.6 | calendar days in the project chip | plan_view.py:382 | test_plan_view_app.py -k 'tc_6817' | **KILLED** | test_tc_6817_project_row[typed] |
| P2:LLR-5842.7 | preview on every keystroke | plan_view.py:884 | test_plan_view_app.py -k 'tc_6818' | **KILLED** | test_tc_6818_the_preview_after_each_idle[burst-one-preview] |
| P2:LLR-5842.8 | rebuild the finished-stages index on each preview | plan_view.py:899 | test_plan_view_app.py -k 'tc_6819 or tc_6827' | **KILLED** | test_tc_6819_the_preview_cost[linux] |
| P2:LLR-5842.9 | make the Plan fill the default of the shared drawing | views.py:4295 | test_plan_view_units.py -k 'tc_6820' | **KILLED** | test_tc_6820_shared_drawing_keeps_the_gantts[stage-196x62] |
| P2:LLR-5842.10 | recompute only on a key (no preview at the date change) | plan_view.py:921 | test_plan_view_app.py -k 'tc_6872' | **KILLED** | test_tc_6872_the_date_change_re_reads |
| P2:LLR-5843.1 | count archived tasks | plan_view.py:953 | test_plan_view_app.py -k 'tc_6821' | **KILLED** | test_tc_6821_header_left[one-task] |
| P2:LLR-5843.2 | show `plan finish` with a fitting deadline | plan_view.py:296 | test_plan_view_app.py -k 'tc_6822' | **KILLED** | test_tc_6822_header_right[fits] |
| P2:LLR-5843.3 | read back line 1 whatever the cursor | plan_view.py:976 | test_plan_view_app.py -k 'tc_6823' | **KILLED** | test_tc_6823_readback_by_line_kind[estimated] |
| P2:LLR-5843.4 | <k> in calendar days | plan_view.py:591 | test_plan_view_app.py -k 'tc_6824' | **KILLED** | test_tc_6824_plan_verdict[short] |
| P2:LLR-5843.5 | name the first solo slot whatever Row.behind says | plan_view.py:614 | test_plan_view_app.py -k 'tc_6825' | **SURVIVED** |  |
| P2:LLR-5843.6 | let the exception out of the idle callback | plan_view.py:903 | test_plan_view_app.py -k 'tc_6870' | **KILLED** | test_tc_6870_a_failed_preview_loses_nothing[raises] |
| P2:LLR-5844.1 | list every step in WHERE, typed too | plan_view.py:625 | test_plan_view_app.py -k 'tc_6826' | **KILLED** | test_tc_6826_where_rows[typed] |
| P2:LLR-5844.2 | each other board read twice at opening | plan_view.py:184 | test_plan_view_app.py -k 'tc_6827' | **KILLED** | test_tc_6827_no_file_read_or_written_while_open[open-reads-once] |
| P2:LLR-5844.3 | an unreadable board raises | plan_view.py:185 | test_plan_view_app.py -k 'tc_6828' | **KILLED** | test_tc_6828_unreadable_boards[one] |
| P2:LLR-5844.4 | P2's own slot rule (state not done, end on or after TODAY) | plan_view.py:831 | test_plan_view_app.py -k 'tc_6829' | **KILLED** | test_tc_6829_solo_slot_rows[overdue-active] |
| P2:LLR-5844.5 | include the planned project in THE BOARD rows | plan_view.py:667 | test_plan_view_app.py -k 'tc_6830' | **SURVIVED** |  |
| P2:LLR-5844.5b | include the planned project AND drop the not-all-done filter | plan_view.py:667 | test_plan_view_app.py -k 'tc_6830' | **KILLED** | test_tc_6830_board_rows[rows] |
| P2:LLR-5844.6 | no overflow row (foot keeps `rows` rows) | plan_view.py:720 | test_plan_view_app.py -k 'tc_6831' | **KILLED** | test_tc_6831_foot_order_and_overflow[194x29] |
| P2:LLR-5844.7 | draw the PLAN rule with 0 stages | plan_view.py:974 | test_plan_view_app.py -k 'tc_6832' | **KILLED** | test_tc_6832_the_empty_plan[196x62] |
| P2:LLR-5844.8 | every board on the open board's calendar | plan_view.py:188 | test_plan_view_app.py test_plan_view_units.py -k 'tc_6871' | **SURVIVED** |  |
| P2:LLR-5845.1 | key line lists alt+1…9 | plan_view.py:83 | test_plan_view_app.py -k 'tc_6833' | **KILLED** | test_tc_6833_the_key_line[196x62] |
| P2:LLR-5845.2 | P2's own size rule (lower-case d/w last word) | plan_view.py:1078 | test_plan_view_app.py -k 'tc_6834' | **KILLED** | test_tc_6834_alt_digit_sizes_the_line[alt3-upper-W] |
| P2:LLR-5845.3 | alt+0 drops the last word of digits | plan_view.py:1078 | test_plan_view_app.py -k 'tc_6835' | **KILLED** | test_tc_6835_alt0_gives_the_size_back[number-in-name] |
| P2:LLR-5845.4 | alt+s toggles a leading `! ` as text | plan_view.py:1082 | test_plan_view_app.py -k 'tc_6836' | **KILLED** | test_tc_6836_alt_s_toggles_solo[drops-unspaced] |
| P2:LLR-5845.5 | insert the key's character when the helper changes nothing | plan_view.py:1069 | test_plan_view_app.py -k 'tc_6837' | **KILLED** | test_tc_6837_alt_keys_leave_other_lines[task] |
| P2:LLR-5845.6 | leave the Plan out of check_action's holders | app.py:3153 | test_plan_view_app.py -k 'tc_6838' | **SURVIVED** |  |
| P2:LLR-5845.6b | Plan out of check_action's holders AND the screen_stack>1 guard off | app.py:3153 | test_plan_view_app.py -k 'tc_6838' | **SURVIVED** |  |
| P2:LLR-5845.7 | bind alt+7 | plan_view.py:768 | test_plan_view_units.py -k 'tc_6839' | **KILLED** | test_tc_6839_each_key_reaches_the_app[no-alt7-9] |
| P2:LLR-5846.1 | cut the paste at the cap instead of refusing | plan_view.py:736 | test_plan_view_app.py -k 'tc_6840' | **KILLED** | test_tc_6840_the_text_cap[past-cap-typed] |
| P2:LLR-5846.2 | insert the paste raw | plan_view.py:746 | test_plan_view_app.py -k 'tc_6841' | **KILLED** | test_tc_6841_paste_is_cleaned[mixed] |
| P2:LLR-5846.3 | read-back through Text.from_markup | plan_view.py:571 | test_plan_view_app.py -k 'tc_6842' | **KILLED** | test_tc_6842_text_is_painted_literally[markup] |
| P2:LLR-5846.4 | axis margin unclamped | plan_view.py:260 | test_plan_view_app.py -k 'tc_6843' | **SURVIVED** |  |
| P2:LLR-5847.1 | hold the draft only on esc | plan_view.py:876 | test_plan_view_app.py -k 'tc_6844' | **KILLED** | test_tc_6844_the_draft_is_held[each-key-before-the-idle] |
| P2:LLR-5847.2 | load the draft of the last project opened | app.py:7530 | test_plan_view_app.py -k 'tc_6845' | **KILLED** | test_tc_6845_p_restores_the_draft[other-project] |
| P2:LLR-5847.3 | key the draft by project id only | plan_view.py:867 | test_plan_view_app.py -k 'tc_6846' | **KILLED** | test_tc_6846_drafts_per_board_never_written[per-board] |
| P2:LLR-5852.1 | hint row painted in the accent | plan_view.py:966 | test_plan_view_app.py -k 'tc_6864' | **KILLED** | test_tc_6864_accent_only_on_focus_roles[empty] |
| P2:LLR-5852.2 | wait run in the project's hue | plan_view.py:431 | test_plan_view_app.py -k 'tc_6865' | **KILLED** | test_tc_6865_each_mark_in_its_tone[typed] |
| P3:LLR-5848.1 | stages converted to models.Stage (solo dropped) | app.py:7471 | test_plan_keep_app.py -k 'tc_6847' | **KILLED** | test_tc_6847_keep_adds_the_records[stages] |
| P3:LLR-5848.2 | each task stamped with its own clock read | app.py:7468 | test_plan_keep_app.py -k 'tc_6848' | **KILLED** | test_tc_6848_one_stamp |
| P3:LLR-5848.3 | board.add_task per task | app.py:7472 | test_plan_keep_app.py -k 'tc_6849' | **KILLED** | test_tc_6849_one_atomic_write[one-save-atomic-no-history] |
| P3:LLR-5848.4 | outcome toasted through notify | app.py:7508 | test_plan_keep_app.py -k 'tc_6850' | **KILLED** | test_tc_6850_the_outcome_line[deadline-due-set] |
| P3:LLR-5848.5 | leave the view in the kanban | app.py:7493 | test_plan_keep_app.py -k 'tc_6851' | **KILLED** | test_tc_6851_the_gantt_focused[state] |
| P3:LLR-5848.6 | reload the file before writing (disk-only projects survive) | app.py:7475 | test_plan_keep_app.py -k 'tc_6852' | **KILLED** | test_tc_6852_the_last_save_wins |
| P3:LLR-5848.7 | set the due date whatever the project holds | app.py:7465 | test_plan_keep_app.py -k 'tc_6900' | **KILLED** | test_tc_6900_the_deadline_becomes_the_due_date[has-one] |
| P3:LLR-5849.1 | keep the steps that read despite a problem line | plan_view.py:1042 | test_plan_keep_app.py -k 'tc_6853 or tc_6855' | **KILLED** | test_tc_6853_problems_refuse[one] |
| P3:LLR-5849.2 | keep an empty plan | plan_view.py:1049 | test_plan_keep_app.py -k 'tc_6854' | **KILLED** | test_tc_6854_no_stage_refuses[empty] |
| P3:LLR-5849.3 | (withdrawn at E3, E3-P2-7: a 33rd stage is a P1 problem line) | - | - | **NOT-APPLICABLE** |  |
| P3:LLR-5849.4 | keep the due date in memory after a failed write | app.py:7479 | test_plan_keep_app.py -k 'tc_6856' | **KILLED** | test_tc_6856_a_failed_write_rolls_back |
| P3:LLR-5849.5 | append to the project found by id whatever its state | app.py:7457 | test_plan_keep_app.py -k 'tc_6901' | **KILLED** | test_tc_6901_the_project_changed_behind_the_plan[archived] |
| P3:LLR-5850.1 | one undo entry per stage | app.py:7487 | test_plan_keep_app.py -k 'tc_6857' | **KILLED** | test_tc_6857_one_entry_per_keep |
| P3:LLR-5850.2 | undo restores the pre-keep values (no stages, due always) | app.py:5984 | test_plan_keep_app.py -k 'tc_6858' | **KILLED** | test_tc_6858_undo_removes_exactly_what_keep_added[form-edit] |
| P3:LLR-5850.3 | raise on the missing project | app.py:5973 | test_plan_keep_app.py -k 'tc_6859' | **KILLED** | test_tc_6859_a_missing_project_skips |
| P3:LLR-5850.4 | undo outcome says the entry's counts, not the removed ones | app.py:6002 | test_plan_keep_app.py -k 'tc_6866' | **KILLED** | test_tc_6866_the_undo_outcome[stage-deleted-by-form] |
| P3:LLR-5850.5 | write the board for an entry that removes nothing | app.py:5980 | test_plan_keep_app.py -k 'tc_6902' | **KILLED** | test_tc_6902_a_stale_plan_entry_skips |
| P3:LLR-5851.1 | p kept on add_project | keymap.py:180 | test_plan_keep_app.py -k 'tc_6860' | **KILLED** | test_tc_6860_q_opens_the_new_project_form[p-never] |
| P3:LLR-5851.2 | Q on the kanban bar | keymap.py:181 | test_plan_keep_app.py test_plan_keep_units.py -k 'tc_6861' | **KILLED** | test_tc_6861_the_help_pinned_line_is_visible[80x24] |
| P3:LLR-5851.3 | README keeps the old row (p not documented as Plan) | README.md:180 | test_plan_keep_units.py -k 'tc_6862' | **KILLED** | test_tc_6862_the_readme_rows[no-p-for-new-project] |
| P3:LLR-5851.4 | drop the lens check from action_add_project | app.py:7434 | test_plan_keep_app.py -k 'tc_6863' | **KILLED** | test_tc_6863_q_in_a_lens_refuses |
| P3:LLR-5851.5 | modals.py empty-list hint still names p | modals.py:2034 | test_plan_keep_app.py test_plan_keep_units.py -k 'tc_6903' | **KILLED** | test_tc_6903_the_empty_project_list_names_q |
| P3:LLR-5860.1 | count every draft entry as waiting | app.py:3487 | test_plan_keep_units.py test_plan_quit_app.py -k 'tc_6904' | **KILLED** | test_tc_6904_which_drafts_wait[cases] |
| P3:LLR-5860.2 | ask only on `q`, not `ctrl+q` | - | - | **NOT-APPLICABLE** |  |
| P3:LLR-5860.3 | name only the open board's projects | app.py:3485 | test_plan_keep_units.py test_plan_quit_app.py -k 'tc_6906' | **KILLED** | test_tc_6906_the_question_names_the_drafts[other-board] |
| P3:LLR-5860.4 | quit on esc too | app.py:3464 | test_plan_quit_app.py -k 'tc_6907' | **KILLED** | test_tc_6907_the_answer[n-back-to-the-plan] |
| P3:LLR-5860.5 | q re-enters action_quit (no second-question guard) | app.py:3457 | test_plan_quit_app.py -k 'tc_6908' | **KILLED** | test_tc_6908_no_second_question |
| P3:LLR-5860.6 | draft question before the capture view's guard | app.py:3448 | test_plan_quit_app.py -k 'tc_6909' | **KILLED** | test_tc_6909_no_waiting_draft_quits_as_today[capture-guard-first] |
| P3:LLR-5860.7 | clear the draft text on keep | app.py:7489 | test_plan_keep_app.py -k 'tc_6910' | **KILLED** | test_tc_6910_the_kept_text_stays_the_draft[kept] |
| P3:LLR-5860.8 | leave `kept` after the undo | app.py:5999 | test_plan_quit_app.py -k 'tc_6911' | **KILLED** | test_tc_6911_the_undo_makes_the_text_wait[entry] |
