# Test cases — incP0 (batch 2026-12-18-batch-01) — the notice tray

Group P0 · E1 author's case table for the E3/E4 tester, corrected at E3 (`e3-corrections.md`) ·
requirements `01-requirements.md` (81: HLR-5801..5813, 68 LLR) · examples
`examples/examples.json` · graph `graph-P0.cw.md` · interfaces `../interfaces.md` (+ I-P0-1..4
in `e1-notes.md`, I-P0-3 amended at E3).

**Test files** (new, proposed): `tests/test_tray_model.py` (layer 0: `tray.one_line`,
`kept_text`, `Tray`, `live_groups`, `toast_room`, `toast_row`, `start_toast_row`, `panel_lines`,
`ribbon.format_counter`), `tests/test_tray_app.py` (the pilot: notices, toast row, counter,
start, panel, jumps), `tests/test_tray_keys.py` (`y`, the keymap, README, the key-delivery
probe); shared seam `tests/tray_fixture.py` (writes the `examples.json` fixture boards into
`tmp_path` — the INPUTS are extracted from `compute_examples.py` with `ast`, never retyped —,
registers them in the conftest HOME, freezes `date`/`ribbon.datetime`/the toast clock, reads
painted rows off `render_strips`).

**Re-baselined** (the requirements' amendments; list for E4): `tests/test_followup_notice.py`
(incG4 TC-6421..6466: the box, title, footer, cap and toast-width cases are superseded; the
no-write read cases stay, re-pointed at the live groups), `tests/test_status_line.py`
(LLR-5671.3/.4/.5 as amended: the counter on the row, its `over` span, the clock row during a
toast), `tests/test_markup_sites.py` (law guard: its toast reads `Toast.render()` of a now
hidden widget — add the painted toast row and the panel row as sites, R-E1-P0-4),
`tests/test_help_keys.py` (the `?` global line gains `y Notices`; re-baselined ONCE by the
integrator on the merged P0+P2 seat, E3-P0-19).

**Not re-baselined** (E3):
- `tests/test_readme.py` / `tests/test_keymap.py`: R-E3-B8-2 — the `y` row goes in the README's
  `## Keys` table restored by PR #12, so the guard
  `test_the_readme_keybinding_table_matches_the_seat` passes as it stands;
  `len(BINDINGS) == len(KEYMAP)` holds at 74.
- The ~66 exact reads of `#statusline.render()` in 17 files: R-E3-B8-3 — the counter is its own
  span, so `#statusline` renders the outcome alone. A literal read longer than the narrowed room
  would change; the corrector's scan found none over 61 cells. A ladder rung read by substring
  (e.g. `test_cascade_app.py`) may drop when a fixture holds start notices (LLR-5804.6): E4 runs
  those files, and each read that changes is listed as a re-baseline with reason E3-P0-5.

**Rules kept.** Every expected value is read from `examples.json` or computed in the test with
the shipped helpers (`views.clip`, `views.vis`); no position or width is counted by hand. TODAY
and the clock frozen to `examples.json` `today`/`now`; the 6 s driven by replacing the product's
toast clock seam `TaskboardApp._tray_clock` (a `time.monotonic` class attribute, as
`_report_clock` is) and running one `_tick`, not by sleeping (E3-P0-12). No real clipboard, no
network; `Path.home()` is the conftest's temporary folder. A *stand-in* is a pushed `Screen`
that yields `Ribbon` and `StatusRow`, P2's Plan seat (I-P0-3), until P2's E5 runs the case on
`PlanView` (E3-P0-7).

Status: **full** = the product produces what is asserted through its own route (a pilot key, a
real `notify` call, the painted screen); **partial** = the pure formatter alone, or a stand-in
named in the row.

## Case table

`<requirement>/<n> | example id | test | full or partial`

### HLR-5801 — every notice is kept

| case | example | test | status |
|---|---|---|---|
| HLR-5801/1 | AT-5801 over the fixture | `test_tray_app.py::test_AT_5801_every_notice_is_kept` | full |
| LLR-5801.1/1 | notify from the main screen → `error`/`T`/`x`/`Desarrollo` | `test_tray_app.py::test_TC_6601_LLR_5801_1_notify_is_recorded[main]` | full |
| LLR-5801.1/2 | notify from `ProjectModal` (a modal's `self.notify`) | `test_tray_app.py::test_TC_6601_LLR_5801_1_notify_is_recorded[modal]` | full |
| LLR-5801.1/3 | notify from the boards home | `test_tray_app.py::test_TC_6601_LLR_5801_1_notify_is_recorded[home]` | full |
| LLR-5801.1/4 | `notify_census` 191 / 154 / 37 / `passing_target` 0 | `test_tray_model.py::test_TC_6601_LLR_5801_1_call_sites_unchanged` | full |
| LLR-5801.2/1 | `>` stage move → `outcome` notice, `undo` true | `test_tray_app.py::test_TC_6602_LLR_5801_2_outcomes_recorded[stage_move]` | full |
| LLR-5801.2/2 | `]` phase move → `outcome`, text = status line minus ` · u undo` | `test_tray_app.py::test_TC_6602_LLR_5801_2_outcomes_recorded[phase_move]` | full |
| LLR-5801.2/3 | `u` → the undo's outcome, `undo` false; toolkit list unchanged | `test_tray_app.py::test_TC_6602_LLR_5801_2_outcomes_recorded[undo]` | full |
| LLR-5801.3/1 | phase move → target `task` `t-carga`, the open board's path | `test_tray_app.py::test_TC_6603_LLR_5801_3_outcome_target[task]` | full |
| LLR-5801.3/2 | stage-gantt entry selection → target `entry` with project | `test_tray_app.py::test_TC_6603_LLR_5801_3_outcome_target[entry]` | full |
| LLR-5801.3/3 | inside a `#` lens → no target | `test_tray_app.py::test_TC_6603_LLR_5801_3_outcome_target[lens]` | full |
| LLR-5801.4/1 | the five values in the toolkit list | `test_tray_app.py::test_TC_6604_LLR_5801_4_toolkit_list_unchanged` | full |
| LLR-5801.4/2 | `Toast.render()` reads `T\nhello world` with notifications on | `test_tray_app.py::test_TC_6604_LLR_5801_4_toast_widget_still_renders` | full |
| LLR-5801.5/1 | 1,001 notices → 1,000, newest `n1000`, oldest `n1` | `test_tray_model.py::test_TC_6605_LLR_5801_5_cap_drops_the_oldest` + pilot arm in `test_tray_app.py::test_TC_6605_cap_through_notify` | full |
| LLR-5801.6/1 | files byte/mtime-identical after 50 notices and the panel | `test_tray_app.py::test_TC_6606_LLR_5801_6_no_file_written` | full |
| LLR-5801.6/2 | a second app on the same HOME → 0 notices | `test_tray_app.py::test_TC_6606_LLR_5801_6_a_new_run_starts_empty` | full |

### HLR-5802 — hostile notice text

| case | example | test | status |
|---|---|---|---|
| HLR-5802/1 | AT-5802 (`hostile.*` through notify) | `test_tray_app.py::test_AT_5802_hostile_text_paints_literally` | full |
| LLR-5802.1/1 | `hostile.markup_off.kept_text` | `test_tray_model.py::test_TC_6607_LLR_5802_1_markup_off_kept_literally` | partial (pure) |
| LLR-5802.1/2 | `hostile.markup_off.toast.<w>` painted at five widths | `test_tray_app.py::test_TC_6607_LLR_5802_1_markup_off_painted[196..80]` | full |
| LLR-5802.1/3 | `hostile.title_hostile` (source and row) | `test_tray_app.py::test_TC_6607_LLR_5802_1_hostile_title` | full |
| LLR-5802.2/1 | `hostile.markup_on_ok` → `ok done` | `test_tray_app.py::test_TC_6608_LLR_5802_2_markup_on_plain` | full |
| LLR-5802.2/2 | `toasts.markup_on_literal.kept_text` | `test_tray_model.py::test_TC_6608_LLR_5802_2_markup_on_literal` | partial (pure) |
| LLR-5802.3/1 | `hostile.markup_on_bad` raw, no raise, row paints | `test_tray_app.py::test_TC_6609_LLR_5802_3_bad_markup_kept_raw` | full |
| LLR-5802.4/1 | `hostile.controls` | `test_tray_model.py::test_TC_6610_LLR_5802_4_one_line_form[controls]` | partial (pure) |
| LLR-5802.4/2 | `hostile.crlf_lines`, `one_line.report` | `test_tray_model.py::test_TC_6610_LLR_5802_4_one_line_form[lines]` | partial (pure) |
| LLR-5802.4/3 | `hostile.only_controls` → empty text, `toast.80` | `test_tray_app.py::test_TC_6610_LLR_5802_4_only_controls` | full |
| LLR-5802.4/4 | no kept text holds C0/C1/DEL or newline (all `hostile.*`) | `test_tray_app.py::test_TC_6610_LLR_5802_4_no_control_byte_kept` | full |
| LLR-5802.5/1 | `hostile.long.kept_cells` 1000, ends `x…` | `test_tray_app.py::test_TC_6611_LLR_5802_5_long_text_cut` | full |
| LLR-5802.5/2 | 5,000-cell title → `hostile.long_title` (source 1,000 cells, ends `t…`; E3-P0-17) | `test_tray_app.py::test_TC_6611_LLR_5802_5_long_title_cut` | full |
| LLR-5802.6/1 | `hostile.wide_cut_by_room` rooms 11–16 | `test_tray_model.py::test_TC_6612_LLR_5802_6_wide_glyph_never_split` | partial (pure) |
| LLR-5802.6/2 | `panel_hostile_roadblock` 53 cells each | `test_tray_model.py::test_TC_6612_LLR_5802_6_hostile_roadblock_rows` | partial (pure) |
| LLR-5802.6/3 | every painted `panel.*` line equals its content width | `test_tray_app.py::test_TC_6612_LLR_5802_6_panel_lines_fit` | full |
| LLR-5802.6/4 | `glyph_widths`: every P0 glyph 1 cell, East Asian Width A/N/Na (E3-P0-13) | `test_tray_model.py::test_TC_6612_LLR_5802_6_glyph_widths` | partial (pure) |

### HLR-5803 — the toast row

| case | example | test | status |
|---|---|---|---|
| HLR-5803/1 | AT-5803 | `test_tray_app.py::test_AT_5803_one_line_on_the_clock_row` | full |
| LLR-5803.1/1 | `toasts.links_warning.painted_clock_row.<w>` at five sizes | `test_tray_app.py::test_TC_6613_LLR_5803_1_toast_on_the_clock_row[196x62..80x24]` | full |
| LLR-5803.1/2 | `toasts.short_info.painted_clock_row` 196, 80 | `test_tray_app.py::test_TC_6613_LLR_5803_1_short_toast[196,80]` | full |
| LLR-5803.1/3 | `ProjectModal`, the home and the `e` task form at 80×24 and 196×62: `rows_off_main.<w>` ends `toast_seat.<size>.last_row`; row `H − 3` and every form field cell as with no notice (R-E3-B8-4, E3-P0-1) | `test_tray_app.py::test_TC_6613_LLR_5803_1_on_the_screen_on_top[modal,home,task_form][80x24,196x62]` | full |
| LLR-5803.1/4 | 5.9 s still, 6.0 s gone (`clock.plain`), on the replaced `_tray_clock` + one `_tick` (E3-P0-12) | `test_tray_app.py::test_TC_6613_LLR_5803_1_six_seconds` | full |
| LLR-5803.1/5 | an outcome paints no toast row | `test_tray_app.py::test_TC_6613_LLR_5803_1_outcome_no_toast` | full |
| LLR-5803.1/6 | a stand-in at 196×62: the row ends its row `toast_seat.196x62.clock_row`, no `· y` (E3-P0-7) | `test_tray_app.py::test_TC_6613_LLR_5803_1_plan_seat_standin` | partial (stand-in, until P2's E5 on `PlanView`) |
| LLR-5803.1/7 | a resize 196×62 → 80×24 while it shows → row `H − 3` plain at 80; the notice still in the tray (E3-P0-9) | `test_tray_app.py::test_TC_6613_LLR_5803_1_resize_ends_the_row` | full |
| LLR-5803.2/1 | `toasts.*.rows.196` five cases | `test_tray_model.py::test_TC_6614_LLR_5803_2_toast_row_text` | partial (pure) |
| LLR-5803.2/2 | `hostile.empty.toast.80` | `test_tray_app.py::test_TC_6614_LLR_5803_2_empty_text_row` | full |
| LLR-5803.2/3 | on `ProjectModal` and the home `toasts.links_warning.rows_off_main.<w>` at 196 and 80; the start toast under a start-up modal `start_toast_fixture.row_196_off_main` (E3-P0-11) | `test_tray_app.py::test_TC_6614_LLR_5803_2_no_y_hint_off_main[modal,home,start]` | full |
| LLR-5803.3/1 | `toast_room` nine widths | `test_tray_model.py::test_TC_6615_LLR_5803_3_toast_room` | partial (pure) |
| LLR-5803.3/2 | `toast_room_longest_cities` with two long cities set by `c` | `test_tray_app.py::test_TC_6615_LLR_5803_3_long_cities` | full |
| LLR-5803.3/3 | `toast_start_column`; `12:34:56` painted at every width | `test_tray_app.py::test_TC_6615_LLR_5803_3_time_never_covered` | full |
| LLR-5803.4/1 | `toasts.links_warning.rows.120` | `test_tray_app.py::test_TC_6616_LLR_5803_4_body_cut[120]` | full |
| LLR-5803.4/2 | `start_toast.2.rows.*` whole | `test_tray_model.py::test_TC_6616_LLR_5803_4_fixed_parts_whole` | partial (pure) |
| LLR-5803.4/3 | `toast_tiny.30`, `toast_tiny.24` | `test_tray_model.py::test_TC_6616_LLR_5803_4_tiny_rooms` | partial (pure) |
| LLR-5803.5/1 | A at 0 s, B at 4 s: B at 4 s | `test_tray_app.py::test_TC_6617_LLR_5803_5_replaced[4s]` | full |
| LLR-5803.5/2 | B still at 9.9 s, gone at 10 s (replaced `_tray_clock`) | `test_tray_app.py::test_TC_6617_LLR_5803_5_replaced[restart]` | full |
| LLR-5803.5/3 | a notice on the main screen, then `ProjectModal` and a refusal on it → exactly one `▌` row in the composited frame; the main clock row under the tint as with no notice (E3-P0-2) | `test_tray_app.py::test_TC_6617_LLR_5803_5_one_row_across_the_stack` | full |
| LLR-5803.6/1 | warning spans: `#fbbf24`, `#c9d4e0`, `#e6edf3`, bold `#e6edf7`, bg `#1b2431` | `test_tray_app.py::test_TC_6618_LLR_5803_6_tones[warning]` | full |
| LLR-5803.6/2 | error `#f43f5e`, information `#8b98a5`, start `#f43f5e` | `test_tray_app.py::test_TC_6618_LLR_5803_6_tones[error,information,start]` | full |
| LLR-5803.6/3 | no `#2dd4bf` span on the row | `test_tray_app.py::test_TC_6618_LLR_5803_6_no_accent` | full |
| LLR-5803.7/1 | 196×62: every other cell as without the toast; board region `H − 3` | `test_tray_app.py::test_TC_6619_LLR_5803_7_nothing_else_moves[196x62]` | full |
| LLR-5803.7/2 | 80×24 the same | `test_tray_app.py::test_TC_6619_LLR_5803_7_nothing_else_moves[80x24]` | full |
| LLR-5803.8/1 | a registry warning raised in `on_mount` is kept, no exception | `test_tray_app.py::test_TC_6620_LLR_5803_8_before_any_screen` | full |
| LLR-5803.9/1 | main screen: no painted box; toolkit toast `visible` false | `test_tray_app.py::test_TC_6621_LLR_5803_9_no_toast_box[main]` | full |
| LLR-5803.9/2 | on a modal and on the home | `test_tray_app.py::test_TC_6622_LLR_5803_9_no_toast_box[modal,home]` | full |

### HLR-5804 — the counter

| case | example | test | status |
|---|---|---|---|
| HLR-5804/1 | AT-5804 | `test_tray_app.py::test_AT_5804_the_counter_on_the_status_line` | full |
| LLR-5804.1/1 | `counter.<w>.forms.*` five widths × seven cases | `test_tray_model.py::test_TC_6623_LLR_5804_1_counter_forms` | partial (pure) |
| LLR-5804.1/2 | the painted counter `status_line.<w>.counter` | `test_tray_app.py::test_TC_6623_LLR_5804_1_painted_counter[196..80]` | full |
| LLR-5804.2/1 | `n2_m0` and `n0_m7` | `test_tray_model.py::test_TC_6624_LLR_5804_2_parts_dropped[n2_m0,n0_m7]` | partial (pure) |
| LLR-5804.2/2 | `n0_m0_rows` (`y` alone) and `n0_m0_empty` (nothing), painted | `test_tray_app.py::test_TC_6624_LLR_5804_2_empty_and_bare` | full |
| LLR-5804.2/3 | a stand-in reads `counter_fixture.196.off_main` (no `y` part, E3-P0-11) | `test_tray_app.py::test_TC_6624_LLR_5804_2_no_y_part_off_main` | partial (stand-in, until P2's E5 on `PlanView`) |
| LLR-5804.3/1 | `status_line.<w>.line`, `outcome_room` | `test_tray_app.py::test_TC_6625_LLR_5804_3_status_line[196..80]` | full |
| LLR-5804.3/2 | `status_line.<w>.line_long` (outcome cut, ` · u undo` whole) | `test_tray_app.py::test_TC_6625_LLR_5804_3_long_outcome[120,80]` | full |
| LLR-5804.3/3 | `no_counter_line` | `test_tray_app.py::test_TC_6625_LLR_5804_3_no_counter` | n/a (R-E4-B8-10: no product route — any outcome is a tray row; the test drives `#statusline.show` directly and is kept) |
| LLR-5804.3/4 | statusbar 3 rows, board `H − 3` | `test_tray_app.py::test_TC_6627_LLR_5804_3_no_new_row` | full |
| LLR-5804.3/5 | `#statusline.render().plain` = `status_line.<w>.statusline_render`; `statusline_width`; `#counter` region `counter_span`; `#statusline` content width `outcome_room` (R-E3-B8-3) | `test_tray_app.py::test_TC_6625_LLR_5804_3_statusline_keeps_its_text[196..80]` | full |
| LLR-5804.3/6 | the shipped exact `#statusline` reads pass unchanged (the 17 files, run whole) | `tests/test_gantt_polish.py`, `test_cascade_app.py`, … (shipped; E4 lists any changed read, E3-P0-5) | full |
| LLR-5804.4/1 | the counter's spans at 196 | `test_tray_app.py::test_TC_6626_LLR_5804_4_counter_tones` | full |
| LLR-5804.5/1 | `counter_fixture.196.under_modal_one_more` under `ProjectModal` | `test_tray_app.py::test_TC_6628_LLR_5804_5_repainted_under_a_modal` | full |
| LLR-5804.5/2 | a stand-in: `counter_fixture.196.off_main` at mount, `off_main_one_more` after a notice while it is on top (E3-P0-7) | `test_tray_app.py::test_TC_6628_LLR_5804_5_plan_seat_standin[mount,notice]` | partial (stand-in, until P2's E5 on `PlanView`) |
| LLR-5804.6/1 | `status_line.<w>.ladder_room`, `no_counter_ladder_room` = `shipped_ladder_room` (E3-P0-5) | `test_tray_model.py::test_TC_6675_LLR_5804_6_ladder_room` | partial (pure) |
| LLR-5804.6/2 | a `+` cascade at 118×30 and 80×24 with a counter showing: `#statusline` = the ladder's rung at `ladder_room` + ` · u undo`, no formatter `…` | `test_tray_app.py::test_TC_6675_LLR_5804_6_cascade_fits_beside_the_counter[118,80]` | full |

### HLR-5805 — what "new" means

| case | example | test | status |
|---|---|---|---|
| HLR-5805/1 | AT-5805 | `test_tray_app.py::test_AT_5805_new_until_the_panel_opens` | full |
| LLR-5805.1/1 | `session.new_count` 7 | `test_tray_app.py::test_TC_6629_LLR_5805_1_new_count` | full |
| LLR-5805.1/2 | a notice under a modal counts | `test_tray_app.py::test_TC_6629_LLR_5805_1_modal_notice_is_new` | full |
| LLR-5805.2/1 | 20 phase moves leave `M` | `test_tray_app.py::test_TC_6630_LLR_5805_2_outcomes_are_seen` | full |
| LLR-5805.3/1 | `counter_fixture.196.after_y` while open | `test_tray_app.py::test_TC_6631_LLR_5805_3_open_marks_seen[open]` | full |
| LLR-5805.3/2 | still `after_y` after closing; at 80 `counter_fixture.80.after_y` | `test_tray_app.py::test_TC_6631_LLR_5805_3_open_marks_seen[closed,80]` | full |
| LLR-5805.4/1 | a notice while open → first G3 row, `M` 0 after closing | `test_tray_app.py::test_TC_6632_LLR_5805_4_seen_while_open` | full |

### HLR-5806 — the live groups

| case | example | test | status |
|---|---|---|---|
| HLR-5806/1 | AT-5806 | `test_tray_app.py::test_AT_5806_live_groups_across_boards` | full |
| LLR-5806.1/1 | `live.silent` from the fixture lanes | `test_tray_model.py::test_TC_6633_LLR_5806_1_g1_rows` | partial (pure) |
| LLR-5806.1/2 | G1 order (`e1` before `o-e2` though 3d < 4d) painted | `test_tray_app.py::test_TC_6634_LLR_5806_1_canon_order` | full |
| LLR-5806.1/3 | behind a `#` lens the real board is read; archived project left out | `test_tray_app.py::test_TC_6633_LLR_5806_1_lens_and_archived` | full |
| LLR-5806.2/1 | `live.due_today` | `test_tray_app.py::test_TC_6635_LLR_5806_2_g2_rows` | full |
| LLR-5806.2/2 | 2026-12-19 tick: `live.day_change_2026_12_19`, `counter_fixture.196.day_change_2026_12_19` | `test_tray_app.py::test_TC_6635_LLR_5806_2_day_change` | full |
| LLR-5806.3/1 | `live.bad` rows painted after G1's roadblocks | `test_tray_app.py::test_TC_6636_LLR_5806_3_bad_boards_named` | full |
| LLR-5806.3/2 | a mode-000 folder → `file unreadable` (POSIX; skipped on Windows with reason) | `test_tray_app.py::test_TC_6636_LLR_5806_3_locked_board` | full |
| LLR-5806.3/4 | a board whose `Path.stat` raises `PermissionError` → `file unreadable`, every OS incl. windows-latest (E3-P0-12) | `test_tray_app.py::test_TC_6636_LLR_5806_3_locked_board_patched_stat` | partial (patched `Path.stat`) |
| LLR-5806.3/3 | a FIFO never opened within 2 s (where the OS has FIFOs) | `test_tray_model.py::test_TC_6636_LLR_5806_3_fifo_never_opened` | full |
| LLR-5806.4/1 | start, `y`, switch, date change: files byte/mtime/name-identical | `test_tray_app.py::test_TC_6637_LLR_5806_4_reads_write_nothing[start,y,switch,day]` | full |
| LLR-5806.4/2 | an on-disk edit between two `y` presses is reflected | `test_tray_app.py::test_TC_6637_LLR_5806_4_second_y_rereads` | full |
| LLR-5806.4/3 | at start, `y`, switch, day change: each other active board read through `read_board_quiet` at most once (a call spy; R-E3-B8-8) | `test_tray_app.py::test_TC_6637_LLR_5806_4_each_board_read_once[start,y,switch,day]` | full |
| LLR-5806.5/1 | `E` follow-up on `e1` → `counter_fixture.196.after_followup_on_e1` | `test_tray_app.py::test_TC_6638_LLR_5806_5_open_board_recount` | full |
| LLR-5806.5/2 | other boards not read again (read count) | `test_tray_app.py::test_TC_6638_LLR_5806_5_others_not_reread` | full |
| LLR-5806.5/3 | (E5, E5-B8-1) a recount spy: 20 cursor keys, a view switch, a typed `E` line → 0; the `E` write → 1; the counter `after_followup_on_e1` | `test_tray_app.py::test_TC_E5_B8_1_LLR_5806_5_no_recount_without_a_change` | full |

### HLR-5807 — the start notice folded

| case | example | test | status |
|---|---|---|---|
| HLR-5807/1 | AT-5807 | `test_tray_app.py::test_AT_5807_start_toast_through_the_home` | full |
| LLR-5807.1/1 | `start_toast_fixture.row_196` after `enter` | `test_tray_app.py::test_TC_6639_LLR_5807_1_start_toast[fixture]` | full |
| LLR-5807.1/2 | one silent roadblock → `start_toast.1.rows.196` | `test_tray_app.py::test_TC_6639_LLR_5807_1_start_toast[one]` | full |
| LLR-5807.1/3 | 80×24 → `start_toast.2.rows.80` whole | `test_tray_app.py::test_TC_6639_LLR_5807_1_start_toast[80]` | full |
| LLR-5807.2/1 | tray empty; counter `counter_fixture.196.start_empty_tray` | `test_tray_app.py::test_TC_6640_LLR_5807_2_start_records_nothing` | full |
| LLR-5807.2/2 | no toolkit notification `… without follow-up`, none with timeout 60 | `test_tray_app.py::test_TC_6641_LLR_5807_2_no_start_box` | full |
| LLR-5807.3/1 | only bad boards → no start toast | `test_tray_app.py::test_TC_6642_LLR_5807_3_bad_boards_alone[toast]` | full |
| LLR-5807.3/2 | counter `counter_fixture.196.only_bad_boards` | `test_tray_app.py::test_TC_6642_LLR_5807_3_bad_boards_alone[counter]` | full |

### HLR-5808 — the key `y`

| case | example | test | status |
|---|---|---|---|
| HLR-5808/1 | AT-5808 | `test_tray_keys.py::test_AT_5808_y_opens_and_closes` | full |
| LLR-5808.1/1 | `y` at 196×62 → panel, cursor 0 | `test_tray_keys.py::test_TC_6643_LLR_5808_1_y_opens[196x62]` | full |
| LLR-5808.1/2 | `y` at 80×24 | `test_tray_keys.py::test_TC_6643_LLR_5808_1_y_opens[80x24]` | full |
| LLR-5808.2/1 | `y` `y` → hidden, board `W` | `test_tray_keys.py::test_TC_6644_LLR_5808_2_closes[y]` | full |
| LLR-5808.2/2 | `y` `esc` → hidden | `test_tray_keys.py::test_TC_6644_LLR_5808_2_closes[esc]` | full |
| LLR-5808.2/3 | `esc` keeps a focused project | `test_tray_keys.py::test_TC_6644_LLR_5808_2_esc_keeps_focus` | full |
| LLR-5808.3/1 | `y` in `MoveConfirm` confirms | `test_tray_keys.py::test_TC_6647_LLR_5808_3_move_confirm_keeps_y` | full |
| LLR-5808.3/2 | `y` typed in a form input and in the `d` strip types `y` | `test_tray_keys.py::test_TC_6645_LLR_5808_3_typed_y[form,strip]` | full |
| LLR-5808.3/3 | `y` under the home, `A`, `N`, `@`, `%`, `n`, `R` | `test_tray_keys.py::test_TC_6645_LLR_5808_3_pushed_screens_keep_y` | full |
| LLR-5808.3/4 | `y` in `ConfirmModal` (Delete task) confirms; the panel stays closed (E3-P0-11) | `test_tray_keys.py::test_TC_6647_LLR_5808_3_confirm_modal_keeps_y` | full |
| LLR-5808.4/1 | `keys.new_row`, `keymap_len_after` 74 | `test_tray_keys.py::test_TC_6646_LLR_5808_4_keymap_row` | full |
| LLR-5808.4/2 | the key bar plain text unchanged at 196, 118, 80, both layers | `test_tray_keys.py::test_TC_6646_LLR_5808_4_key_bar_unchanged` | full |
| LLR-5808.4/3 | `?` pins `y Notices` visible at 80×24 and 196×62 | `test_tray_keys.py::test_TC_6646_LLR_5808_4_help_lists_y` | full |
| LLR-5808.4/4 | the README's `## Keys` table (PR #12) holds `keys.readme_row`; the `H` row reads `keys.readme_h_row_fix.to`; the shipped README guard passes unchanged (R-E3-B8-2) | `test_tray_keys.py::test_TC_6646_LLR_5808_4_readme_row` | full |
| LLR-5808.5/1 | the probe's four `y` forms → key `y` (parser) | `test_tray_keys.py::test_TC_6648_LLR_5808_5_y_delivery` | partial (parser, not a real terminal; Windows manual pass) |
| LLR-5808.5/2 | `Y` (shift) is not bound to `tray` | `test_tray_keys.py::test_TC_6648_LLR_5808_5_shift_y_not_bound` | full |

### HLR-5809 — the panel's place

| case | example | test | status |
|---|---|---|---|
| HLR-5809/1 | AT-5809 | `test_tray_app.py::test_AT_5809_the_panel_places_itself` | full |
| LLR-5809.1/1 | `panel_geometry.196x62`, `194x29`, `120x30` | `test_tray_app.py::test_TC_6649_LLR_5809_1_side_panel[196x62,194x29,120x30]` | full |
| LLR-5809.1/2 | board frame = shipped render at board width; statusbar whole | `test_tray_app.py::test_TC_6649_LLR_5809_1_board_live_and_narrow` | full |
| LLR-5809.1/3 | panel region never reaches row `H − 3` | `test_tray_app.py::test_TC_6650_LLR_5809_1_statusbar_free` | full |
| LLR-5809.1/4 | `?` with the panel open at 196×62 sizes its legend for the board's 140 columns on every view (E3-P0-18) | `test_tray_app.py::test_TC_6649_LLR_5809_1_legend_reads_the_board_width[kanban,gantt,lanes]` | full |
| LLR-5809.2/1 | `panel_geometry.119x30`, `118x30`, `80x24` | `test_tray_app.py::test_TC_6651_LLR_5809_2_full_width[119x30,118x30,80x24]` | full |
| LLR-5809.2/2 | closing shows the board at `W` | `test_tray_app.py::test_TC_6651_LLR_5809_2_close_restores` | full |
| LLR-5809.3/1 | 196×62 → `panel_geometry.100x30` | `test_tray_app.py::test_TC_6652_LLR_5809_3_resize_across_120[narrow]` | full |
| LLR-5809.3/2 | → back to `panel_geometry.196x62` | `test_tray_app.py::test_TC_6652_LLR_5809_3_resize_across_120[wide]` | full |

### HLR-5810 — the panel's content

| case | example | test | status |
|---|---|---|---|
| HLR-5810/1 | AT-5810 (`visible_cursor_0`, `visible_cursor_report`) | `test_tray_app.py::test_AT_5810_painted_panel` | full |
| LLR-5810.1/1 | `panel.196x62.lines_cursor_0[0]` | `test_tray_model.py::test_TC_6653_LLR_5810_1_title_row[53]` | partial (pure) |
| LLR-5810.1/2 | `panel.80x24.lines_cursor_0[0]`, painted | `test_tray_app.py::test_TC_6653_LLR_5810_1_title_row_painted[80x24]` | full |
| LLR-5810.2/1 | rules at lines 1, 11, 14; `panel.196x62.rows` order | `test_tray_app.py::test_TC_6654_LLR_5810_2_groups_in_order` | full |
| LLR-5810.2/2 | a group with no row left out (no G2 when `e3` is resolved) | `test_tray_model.py::test_TC_6654_LLR_5810_2_empty_group_left_out` | partial (pure) |
| LLR-5810.2/3 | `panel_empty.53` painted on a fresh single-board app | `test_tray_app.py::test_TC_6654_LLR_5810_2_empty_panel` | full |
| LLR-5810.3/1 | `lines_cursor_0[2:11]`, `[12:14]` | `test_tray_app.py::test_TC_6655_LLR_5810_3_roadblock_rows` | full |
| LLR-5810.3/2 | `panel_hostile_roadblock` | `test_tray_model.py::test_TC_6655_LLR_5810_3_hostile_roadblock_row` | partial (pure) |
| LLR-5810.4/1 | `lines_cursor_0[15:]` | `test_tray_app.py::test_TC_6656_LLR_5810_4_notice_rows` | full |
| LLR-5810.4/2 | `panel_other_day_row` (a notice from 2026-12-17) | `test_tray_model.py::test_TC_6656_LLR_5810_4_earlier_day` | partial (pure: a pilot cannot age a notice without a stand-in clock) |
| LLR-5810.5/1 | roadblock expansion `lines_cursor_0[2:5]` | `test_tray_app.py::test_TC_6657_LLR_5810_5_expanded[roadblock]` | full |
| LLR-5810.5/2 | `lines_cursor_report` | `test_tray_app.py::test_TC_6657_LLR_5810_5_expanded[report]` | full |
| LLR-5810.5/3 | `panel_long_cursor_row` (fourth line ends `…`) | `test_tray_model.py::test_TC_6657_LLR_5810_5_four_lines_at_most` | partial (pure) |
| LLR-5810.6/1 | line 18 ends ` · u undo` | `test_tray_app.py::test_TC_6658_LLR_5810_6_undo_on_the_current_outcome` | full |
| LLR-5810.6/2 | the `10:05` outcome row does not | `test_tray_app.py::test_TC_6658_LLR_5810_6_older_outcome_plain` | full |
| LLR-5810.6/3 | after `u` no row carries it | `test_tray_app.py::test_TC_6658_LLR_5810_6_after_undo` | full |
| LLR-5810.6/4 | after a board switch clears the status line, no row carries ` · u undo` (E3-P0-10) | `test_tray_app.py::test_TC_6658_LLR_5810_6_after_board_switch` | full |
| LLR-5810.7/1 | spans of the painted panel; no accent | `test_tray_app.py::test_TC_6659_LLR_5810_7_panel_tones` | full |
| LLR-5810.8/1 | (E5, E5-B8-5) content widths 1–40 × every cursor row, a notice from the day before → no raise, every line the width | `test_tray_model.py::test_TC_E5_B8_5_LLR_5810_8_panel_lines_at_any_width` | partial (pure) |

### HLR-5811 — moving in the panel

| case | example | test | status |
|---|---|---|---|
| HLR-5811/1 | AT-5811 | `test_tray_app.py::test_AT_5811_moving_in_the_panel` | full |
| LLR-5811.1/1 | 20 × `↓` stops at `panel.196x62.last_row` | `test_tray_app.py::test_TC_6660_LLR_5811_1_cursor_clamped[down]` | full |
| LLR-5811.1/2 | `↑` from 0 stays; `k`/`j` the same | `test_tray_app.py::test_TC_6660_LLR_5811_1_cursor_clamped[up,jk]` | full |
| LLR-5811.1/3 | the board's selection and `stage_sel` unchanged | `test_tray_app.py::test_TC_6662_LLR_5811_1_board_selection_kept` | full |
| LLR-5811.2/1 | reopen → cursor 0, `visible_cursor_0` | `test_tray_app.py::test_TC_6661_LLR_5811_2_reopen_at_top` | full |
| LLR-5811.3/1 | `panel.80x24.visible_cursor_last` | `test_tray_app.py::test_TC_6663_LLR_5811_3_scroll[80x24]` | full |
| LLR-5811.3/2 | `panel.194x29.visible_cursor_report` | `test_tray_app.py::test_TC_6663_LLR_5811_3_scroll[194x29]` | full |
| LLR-5811.4/1 | a new notice keeps the cursor on `Capture` | `test_tray_app.py::test_TC_6664_LLR_5811_4_cursor_identity[new_notice]` | full |
| LLR-5811.4/2 | a resolved cursor roadblock → the next row | `test_tray_app.py::test_TC_6664_LLR_5811_4_cursor_identity[row_gone]` | full |
| LLR-5811.5/1 | click on the `Falta acceso VPN` row's second line → `jump.support_o_e2` | `test_tray_app.py::test_TC_6665_LLR_5811_5_click_jumps` | full |
| LLR-5811.5/2 | click on the title or a rule → nothing | `test_tray_app.py::test_TC_6665_LLR_5811_5_click_on_chrome` | full |
| LLR-5811.6/1 | at 196×62 `3`, `4`, `]`, `F` act with the panel open, the panel still open | `test_tray_app.py::test_TC_6666_LLR_5811_6_other_keys_act[3,4,],F]` | full |
| LLR-5811.6/2 | at 196×62 `a`/`e` open their screens; the board repaints at its width | `test_tray_app.py::test_TC_6666_LLR_5811_6_other_keys_act[a,e]` | full |
| LLR-5811.6/3 | at 196×62 `E` mounts its strip under the board, 140 wide, the panel open | `test_tray_app.py::test_TC_6666_LLR_5811_6_strip_beside_the_side_panel` | full |
| LLR-5811.7/1 | at 80×24 and 118×30 `E` → the panel hidden, the strip `W` wide, focused, `get_widget_at` its first cell is the strip (E3-P0-3) | `test_tray_app.py::test_TC_6676_LLR_5811_7_board_key_closes_first[E][80x24,118x30]` | full |
| LLR-5811.7/2 | `a` → the panel hidden under the task form | `test_tray_app.py::test_TC_6676_LLR_5811_7_board_key_closes_first[a]` | full |
| LLR-5811.7/3 | `↵` on row 0 → the panel hidden, the gantt with `jump.portal_e1` | `test_tray_app.py::test_TC_6676_LLR_5811_7_enter_closes_after_the_jump` | full |
| LLR-5811.7/4 | `↵` on a row whose target is on the missing Legal board → the refusal, the panel still open | `test_tray_app.py::test_TC_6676_LLR_5811_7_refusal_keeps_it_open` | full |

### HLR-5812 — `↵` goes there

| case | example | test | status |
|---|---|---|---|
| HLR-5812/1 | AT-5812 | `test_tray_app.py::test_AT_5812_enter_goes_there` | full |
| LLR-5812.1/1 | row 0 → `jump.portal_e1` | `test_tray_app.py::test_TC_6667_LLR_5812_1_entry_jump[same_board]` | full |
| LLR-5812.1/2 | row 1 → `jump.support_o_e2` (switch) | `test_tray_app.py::test_TC_6667_LLR_5812_1_entry_jump[other_board]` | full |
| LLR-5812.1/3 | inside a `#` lens → left first | `test_tray_app.py::test_TC_6667_LLR_5812_1_entry_jump[lens]` | full |
| LLR-5812.1/4 | at 196×62 the panel stays open, cursor kept | `test_tray_app.py::test_TC_6668_LLR_5812_1_panel_stays_open` | full |
| LLR-5812.2/1 | the `11:15` outcome → `t-carga` selected | `test_tray_app.py::test_TC_6669_LLR_5812_2_task_jump` | full |
| LLR-5812.2/2 | an archived target → the shipped `… is archived — v shows it` | `test_tray_app.py::test_TC_6669_LLR_5812_2_archived_task` | full |

### HLR-5813 — refusals

| case | example | test | status |
|---|---|---|---|
| HLR-5813/1 | AT-5813 | `test_tray_app.py::test_AT_5813_refusals_never_crash` | full |
| LLR-5813.1/1 | missing Legal → `jump.refusals.missing` | `test_tray_app.py::test_TC_6670_LLR_5813_1_board_refused[missing]` | full |
| LLR-5813.1/2 | mode-000 folder → `unreadable_template` (POSIX; Windows via a patched `Path.exists` raising `PermissionError`, as LLR-2202.2's tests) | `test_tray_app.py::test_TC_6670_LLR_5813_1_board_refused[unreadable]` | full |
| LLR-5813.1/3 | no file created, board/view/panel kept | `test_tray_app.py::test_TC_6670_LLR_5813_1_nothing_written` | full |
| LLR-5813.2/1 | `jump.refusals.unregistered` | `test_tray_app.py::test_TC_6671_LLR_5813_2_unregistered_board` | full |
| LLR-5813.2/2 | an `--open` board left through `B` → `jump.refusals.unlisted_template` with its label (E3-P0-14) | `test_tray_app.py::test_TC_6671_LLR_5813_2_unlisted_open_board` | full |
| LLR-5813.2/3 | a target path differing only in letter case names its registry entry (`Path` equality; E3-P0-14) | `test_tray_app.py::test_TC_6671_LLR_5813_2_windows_path_case` | partial (runs on windows-latest; POSIX compares by case, as its file system does) |
| LLR-5813.2/5 | (E5, E5-B8-4) Desarrollo opened by `--open` with a relative path; `B` to Comercial; `↵` on the `11:15` outcome → Desarrollo, Pruebas de carga selected, no refusal | `test_tray_app.py::test_TC_E5_B8_4_LLR_5813_2_jump_by_the_board_key[relative]` | full |
| LLR-5813.2/6 | (E5, E5-B8-4) the same with a case-changed `--open` path | `test_tray_app.py::test_TC_E5_B8_4_LLR_5813_2_jump_by_the_board_key[case]` | partial (runs on windows-latest; a case-changed path is another file on POSIX) |
| E5-B8-6/1 | (E5) `tray.py` defines no unread name; `app.py` reads every name it imports from it (`_pad`, `PANEL_W` removed) | `test_tray_model.py::test_TC_E5_B8_6_no_unread_name_in_the_tray` | full (static) |
| LLR-5813.3/1 | `gone_roadblock` | `test_tray_app.py::test_TC_6672_LLR_5813_3_gone[roadblock]` | full |
| LLR-5813.3/2 | `gone_notice` | `test_tray_app.py::test_TC_6672_LLR_5813_3_gone[task]` | full |
| LLR-5813.3/3 | `gone_notice_long` (label cut at 40) | `test_tray_app.py::test_TC_6672_LLR_5813_3_gone[long_label]` | full |
| LLR-5813.4/1 | `jump.globex_g_e1_not_drawn` | `test_tray_app.py::test_TC_6673_LLR_5813_4_not_drawn` | full |
| LLR-5813.5/1 | `↵` on `Calidad: file unreadable` → identical frame and tray | `test_tray_app.py::test_TC_6674_LLR_5813_5_no_target[bad_row]` | full |
| LLR-5813.5/2 | `↵` on the `12:20 Capture` notice → identical | `test_tray_app.py::test_TC_6674_LLR_5813_5_no_target[notice]` | full |

## Counts

189 case rows: 13 HLR cases (one AT each) and 176 LLR alternative cases, over the 76 ids
TC-6601..6676 (every id used, every one of the 81 requirements has at least one case; counted by
script at E3, `e3-corrections.md` § Checks). 163 full, 26 partial: the pure formatters whose
painted twin is a full case, the key-delivery parser probe (its real-terminal pass is the owner's
Windows checklist and E5's kitty capture), the three stand-in rows of P2's Plan seat (full once
P2's E5 runs them on `PlanView`), the patched-`Path.stat` arm and the Windows path-case arm.
E3 added 23 rows and the ids TC-6675 (LLR-5804.6) and TC-6676 (LLR-5811.7).
