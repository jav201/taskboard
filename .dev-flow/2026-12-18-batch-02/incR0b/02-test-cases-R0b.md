# Test cases — incR0b, the 80×24 flaws and the tray's working days (batch 2026-12-18-batch-02)

Requirements: `incR0b/01-requirements.md` (they win). Examples: `incR0b/examples/examples.json`
(every expected value is read from it; none is retyped, no width or position counted by hand).
Format: the tester card (`/home/javierg/.claude/skills/dev-flow/roles/tester.md`), one row per
alternative of a requirement: `<requirement id>/<n> | example id | test name | full or partial`.
Split from `incR0/02-test-cases-R0.md` at E3 (R-E3-B9-1): R0b's cases TC-7031..TC-7043 and the
AT rows TC-7050..TC-7052 moved here — TC-7036 and TC-7042 from R0a's `U` to `W` — and R0b's new
cases start at TC-7060.

Test files (all new):

| key | file | layer |
|---|---|---|
| B | `tests/test_stage_one_cell.py` | layer 0: `views._stage_cells` on the synthetic axes and the seeded sweep; the BOARD row's composition; the task's form |
| W | `tests/test_r0_80x24_app.py` | pilot: the Plan at 80×24 (typed, deadline, a task under the one-cell stage), `plan_widths`, every view's Example width; the help at 80×24, 118×30, 194×29, 196×62 |
| D | `tests/test_roadblock_workdays.py` | layer 0 and pilot: the working-day count (timed), `tray.live_groups` and `tray.panel_lines` over batch 8's tray boards, `y` in the app; `views.stage_gantt`, `views.present_entry_row` and `present_entries_data` over batch 7's stage gantt boards, `3` and `↵` in the app |
| G | `tests/r0b_fixture.py` | R0b's own seams (R0b imports no R0a fixture): the examples loader, `need()` (lazy, so every file collects on base), the frozen TODAY and `stage.today` |

Seams are lazy, so on base every file collects. RED on base: `_stage_cells` draws the lone `┫` and
the task the lone `╴` (B, W), the chip reads `deadli…` and the Legend lines end in `…` (W), the
tray reads `3d silent` and the stage gantt `NO FOLLOW-UP · 6d` (D). Timed cases take the best of 3
(`time.perf_counter`) and run on the CI's windows-latest and on Linux. No real clipboard, no
network, `Path.home()` faked by `tests/conftest.py`.

Full / partial (card rule 3): *full* = the product produces what the test asserts through the
route the owner uses (a key in the pilot), or through the public function the requirement names
at layer 0 when the requirement is about that function's output. *partial* = a layer-0 call that
stands beside a pilot test of the same rule.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5907/1 | `plan_80x24.typed.lanzamiento_after`, `plan_80x24.task.*`, `bar_units`, `board_rows` | W::test_at_5907_one_cell_stage | full |
| HLR-5908/1 | `plan_80x24.deadline.frame_after` | W::test_at_5908_the_deadline_chip | full |
| HLR-5909/1 | `help.*` | W::test_at_5909_the_legend_column | full |
| HLR-5960/1 | `tray.panel_r0b`, `tray.other_board`, `wd.*` | D::test_at_5960_the_tray_in_working_days | full |
| HLR-5961/1 | `stage.*_after` | D::test_at_5961_the_stage_gantt_in_working_days | full |
| LLR-5907.1/1 | `bar_units.mid`, `first_cell`, `today_in_cell` | B::test_tc_7031_one_cell_form[units] | full |
| LLR-5907.1/2 | `plan_80x24.typed.lanzamiento_after`, `deadline.lanzamiento_after` | W::test_tc_7031_one_cell_form[plan-80x24] | full |
| LLR-5907.2/1 | `bar_units.last_cell` | B::test_tc_7032_last_cell | full |
| LLR-5907.3/1 | `bar_units.overrun_far` (glyphs and tones) | B::test_tc_7033_overrun[far] | full |
| LLR-5907.3/2 | `bar_units.overrun_next` | B::test_tc_7033_overrun[next] | full |
| LLR-5907.3/3 | `bar_units.overrun_same` | B::test_tc_7033_overrun[same] | full |
| LLR-5907.4/1 | `bar_units.today_next_cell` | B::test_tc_7034_today_rule | full |
| LLR-5907.5/1 | `bar_units.sweep` (seed 5907) | B::test_tc_7035_other_spans_as_shipped[sweep] | full |
| LLR-5907.5/2 | `bar_units.one_cell_field`, `two_cells` | B::test_tc_7035_other_spans_as_shipped[edges] | full |
| LLR-5907.6/1 | `board_rows.*` (3 composed rows through `plan_view.board_rows`) | B::test_tc_7074_board_rows_as_shipped[composed] | full |
| LLR-5907.6/2 | `bar_units.*.r0b_form_off`, `sweep.form_off_equals_shipped` | B::test_tc_7074_board_rows_as_shipped[form-off] | partial |
| LLR-5907.7/1 | `bar_units.task_units` | B::test_tc_7075_task_form[units] | partial |
| LLR-5907.7/2 | `plan_80x24.task.task_after` under `stage_after` | W::test_tc_7075_task_form[plan-80x24] | full |
| LLR-5908.1/1 | `plan_80x24.widths_tiers` (9) | W::test_tc_7036_width_tiers | full |
| LLR-5908.1/2 | the three chip words fit 8 cells | W::test_tc_7036_chip_words_fit | full |
| LLR-5908.2/1 | `plan_80x24.deadline.deadline_row_after` | W::test_tc_7037_plan_at_80x24[deadline-row] | full |
| LLR-5908.2/2 | `plan_80x24.typed.frame_after` (clock row masked) | W::test_tc_7037_plan_at_80x24[typed-frame] | full |
| LLR-5908.2/3 | `plan_80x24.deadline.frame_after` (clock row masked) | W::test_tc_7037_plan_at_80x24[deadline-frame] | full |
| LLR-5909.1/1 | `help.*@80x24.r0b.stacked` (4) | W::test_tc_7038_stacked_when_narrow[80x24] | full |
| LLR-5909.1/2 | `help.*@196x62`, `@194x29`, `@118x30` (4) | W::test_tc_7038_stacked_when_narrow[wide] | full |
| LLR-5909.1/3 | `help_class_case`: a 70-cell class line, the gantt at 118×30 side by side | W::test_tc_7038_stacked_when_narrow[class-name] | full |
| LLR-5909.2/1 | the kanban at 80×24: heading rows in order | W::test_tc_7039_stacked_order | full |
| LLR-5909.3/1 | `help.*@80x24.r0b.legend` (4 views) | W::test_tc_7040_legend_whole | full |
| LLR-5909.4/1 | `help.kanban@80x24.r0b.meaning_rows` | W::test_tc_7041_meaning_wraps[80] | full |
| LLR-5909.4/2 | `help.kanban@196x62.r0b.meaning_rows` | W::test_tc_7041_meaning_wraps[196] | full |
| LLR-5909.4/3 | `help.gantt@80x24.r0b.meaning_rows` | W::test_tc_7041_meaning_wraps[one-row] | full |
| LLR-5909.5/1 | `help_examples_all`, `help_examples_widest` | W::test_tc_7042_examples_fit_80 | full |
| LLR-5909.6/1 | `help.*.frame` at 196×62 (kanban, gantt), 194×29 (kanban), 118×30 (gantt) outside the meaning rows, `pinned_foot_rows` masked | W::test_tc_7043_wide_help_unchanged | full |
| LLR-5960.1/1 | `wd.*` (5 spans; each equal to its `per_day_reference`) | D::test_tc_7060_working_days_count | full |
| LLR-5960.2/1 | `tray.panel_r0b` against `tray.panel_shipped` | D::test_tc_7061_wd_silent[panel] | partial |
| LLR-5960.2/2 | `y` over the tray boards: G1's rows read `tray.panel_r0b` | D::test_tc_7061_wd_silent[app] | full |
| LLR-5960.2/3 | `tray.saturday.row` (`0wd silent`) | D::test_tc_7061_wd_silent[saturday] | full |
| LLR-5960.3/1 | the panel's cells of `▲` and `3wd silent` in `over` at 196×62 | D::test_tc_7062_wd_silent_tone | full |
| LLR-5960.4/1 | `tray.other_board` | D::test_tc_7063_another_boards_calendar | full |
| LLR-5960.5/1 | `wd.far_past`, best of 3 < 1 ms | D::test_tc_7064_far_past_timed | full |
| LLR-5960.6/1 | `tray.g1_count_r0b`, `tray.saturday.in_g1` | D::test_tc_7065_who_is_silent_unchanged | full |
| LLR-5960.7/1 | `wd.bad_setting`, `wd.bad_setting_equals_default` | D::test_tc_7066_unreadable_calendar_setting | full |
| LLR-5960.8/1 | Setup adds a holiday, `^s`, `y` → one working day less | D::test_tc_7067_recount_after_setup_save | full |
| LLR-5960.8/2 | the panel open at 196 columns through `0` Setup, a holiday and `ctrl+s`, no second `y`: the row one working day less from the write stamp (`board.writes` in `_held_stamp`) alone, no full read (E4 mutfix, R-E4-B9-11/-12) | D::test_tc_7067_recount_with_the_panel_open | full |
| LLR-5961.1/1 | `stage.silent_rows_after` (196×59, 120×27) | D::test_tc_7068_log_lane_chip | full |
| LLR-5961.2/1 | `stage.no_follow_up_after` (196×59, 120×27, 80×21) | D::test_tc_7069_open_roadblocks_cell | full |
| LLR-5961.3/1 | `stage.narrow_cell`, `stage.narrow_title_cells` | D::test_tc_7070_narrow_cell_21[units] | partial |
| LLR-5961.3/2 | the 80×21 frame's rows whole | D::test_tc_7070_narrow_cell_21[frame] | full |
| LLR-5961.4/1 | `stage.thread_after.196x59` | D::test_tc_7071_thread_line | full |
| LLR-5961.5/1 | `stage.log_block_after` (196, 80) | D::test_tc_7072_log_block_and_deck[views] | full |
| LLR-5961.5/2 | `stage.deck_after` | D::test_tc_7072_log_block_and_deck[deck] | full |
| LLR-5961.6/1 | `stage.r0b_wd` in the four seats; `stage.order`, `order_wd_non_increasing` | D::test_tc_7073_one_count_per_roadblock | full |

AT ids TC-7050..TC-7052 name AT-5907..AT-5909, and TC-7076 and TC-7077 name AT-5960 and AT-5961,
for the trace.

## Re-baselines E4 must make (each with its reason)

- The Plan's 80-column cases of P2 (`incP2/examples/examples.json` `layout_small`, the `widths`
  at 80, `tests/test_plan_view_units.py`): chip 8, gantt 39 (LLR-5908.1).
- `tests/test_stage_gantt_frame.py` and `tests/test_plan_view_units.py` cases that pin a one-cell
  stage's lone `┫` or a one-cell task's lone `╴`, if any (LLR-5907.1, .7; E4 searches).
- `tests/test_tray_app.py:2710-2861` (TC-6655 and the LLR-5810.7 tone check, `f"{…}d silent"`)
  and `tests/test_tray_model.py:643` (TC-6655's docstring and `panel_hostile_roadblock`):
  `<N>wd silent` (LLR-5810.3/.7 amended, E3-R0-11).
- `tests/test_stage_gantt_lower.py` (the OPEN ROADBLOCKS row `NO FOLLOW-UP · <N>d`, the THREAD
  `<N> days`, the LOG lane chip): `<N>wd`, and the narrow cell 21 (LLR-5961.1–.4).
- `tests/test_present_entries_views.py` (TC-6439 and the LOG block rows `NO FOLLOW-UP · 2d`,
  `3d`) and `tests/test_present_entries_deck.py` (the `x` deck's entry rows): `<N>wd`
  (LLR-5961.5).
- `tests/test_help_keys.py`, `tests/test_legend.py`: the help's layout at 80×24 (stacked) where
  they read the right column's width.

Batch end (the canon fold, R-E4-B9-12): +1 row — LLR-5960.8/2, the E4 mutfix test
`test_tc_7067_recount_with_the_panel_open` (`evidence/e4-mutfix-b9.md`); 52 case rows in all.
LLR-5909.5's mutant is killed by TC-7038 and AT-5909 (no new test, no new row).
