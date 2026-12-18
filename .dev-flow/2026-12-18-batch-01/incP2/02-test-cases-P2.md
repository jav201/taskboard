# Test cases — incP2, the Plan view (batch 2026-12-18-batch-01)

Requirements: `incP2/01-requirements.md` (they win). Examples: `incP2/examples/examples.json`
(every expected value is read from it or computed in the test from P1's real reading through
the formats the requirements pin; none is retyped, no position or width is counted by hand).
Format: `roles/tester.md` — one row per alternative of a requirement: `<requirement id>/<n> |
example id | test name | full or partial`.

Test files (all new; the shipped tests that press `p` for the new-project form move to `Q`, see
`e1-notes.md` §4):

| key | file | layer |
|---|---|---|
| V | `tests/test_plan_view_app.py` | pilot: `p` and its refusals, the frame at 196×62 / 194×29 / 80×24 read off the painted screen (`render_strips`), the bars live, the words, the foot, the keys posted as the terminals send them (`Key("alt+5", "5")`), hostile text, the draft, the colour census |
| L | `tests/test_plan_view_units.py` | layer 0: `plan_widths`, the glyph table, Textual 8.2.8's `XTermParser` on the legacy and kitty forms (after `taskboard.modals` is imported), the stage gantt and shipped gantt frames against the base, the seat's `p` row, the help's pinned line, `read_board_quiet` keeping the settings |
| F | `tests/plan_fixture.py` | shared seams: the examples loader, TODAY frozen at 2026-12-18, P1's round fixture (Desarrollo, Comercial, Operación, Mexico's holidays, `Stage.solo` stored through P1's field), a registry with an unreadable board and a FIFO, the 500-task perf board, file read/write spies, pilot helpers (`press` + `pause(0.2)` to pass the 120 ms idle), a frozen clock for `_tick` |

E3 split (R-E3-B8-1): the keep, its refusals, the undo and `Q` moved to
`incP3/02-test-cases-P3.md` with their rows (file `tests/test_plan_keep_app.py`, key K).

Seams are lazy (`need()` = `importlib.import_module` + `getattr` inside the test body), so the
files collect on base; P1's `taskboard.plan` is imported the same way. No real clipboard, no
network, `Path.home()` faked by `tests/conftest.py`, boards under `tmp_path`. The RED-on-base
rule (E3-P2-19.3, reworded): on base every node FAILS — none is skipped. A node whose
behaviour exists on base fails on it (`p` opening the new-project form today: TC-6800, TC-6801,
TC-6867; the hint naming `p`: TC-6868; `read_board_quiet` dropping the settings: TC-6871; the
Plan's clock not ticking: TC-6810). A node that needs `taskboard.plan_view` fails at its
`need()` seam with an `ImportError` reported as a failure; that RED proves only that the module
is absent, so its real RED control is its mutant (the requirement's *NC*), which E4 runs on the
implementation.

Full / partial (card rule 3): *full* = the product produces what the test asserts through the
route the requirement names (the pilot's painted screen, the board file, the seat, the real
parser on the bytes a terminal sends); *partial* = a layer-0 call of a helper the pilot route
also uses, beside the full pilot test.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5840/1 | `fixture`, `copy.refuse_*`, `copy_examples.refuse_has_stages` | V::test_at_5840_p_opens_the_plan_and_refuses | full |
| HLR-5841/1 | `layout`, `axis`, `ruler_label`, `scroll`, `glyphs` | V::test_at_5841_the_frame_at_three_sizes | full |
| HLR-5842/1 | `scenarios.*.rows`, `scenarios.live`, `axis.196x62.rows`, `perf` | V::test_at_5842_the_bars_live | full |
| HLR-5843/1 | `scenarios.*.header_*`, `*.readback`, `*.verdict`, `*.waits` | V::test_at_5843_the_words | full |
| HLR-5844/1 | `scenarios.typed.where`/`busy_rows`/`board_rows`, `copy.unreadable_*`, `copy.overflow`, `copy.cues` | V::test_at_5844_the_foot | full |
| HLR-5845/1 | `keys_on_line`, `key_line`, `key_delivery` | V::test_at_5845_the_keys_as_the_terminals_send_them | full |
| HLR-5846/1 | `constants.text_max`, `paste`, `copy.text_cap` | V::test_at_5846_hostile_text | full |
| HLR-5847/1 | `draft_cursor`, `draft_key`, `scenarios.typed.text` | V::test_at_5847_the_draft_waits | full |
| HLR-5852/1 | `tones`, `accent_roles`, `cursor_line_bg` | V::test_at_5852_the_colour_census | full |
| LLR-5840.1/1 | `fixture.project_id` | V::test_tc_6800_p_opens_the_plan_for_the_planned_project[selected-card] | full |
| LLR-5840.1/2 | `fixture.project_id` | V::test_tc_6800_p_opens_the_plan_for_the_planned_project[focused-F] | full |
| LLR-5840.2/1 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[1] | full |
| LLR-5840.2/2 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[2] | full |
| LLR-5840.2/3 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[3] | full |
| LLR-5840.2/4 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[5] | full |
| LLR-5840.2/5 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[6] | full |
| LLR-5840.2/6 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[7] | full |
| LLR-5840.2/7 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[8] | full |
| LLR-5840.2/8 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[9] | full |
| LLR-5840.2/9 | `copy.refuse_not_kanban` | V::test_tc_6801_p_outside_the_kanban_refuses[0] | full |
| LLR-5840.3/1 | `copy.refuse_no_project` | V::test_tc_6802_p_with_no_project_refuses[nothing-selected] | full |
| LLR-5840.3/2 | `copy.refuse_no_project` | V::test_tc_6802_p_with_no_project_refuses[inbox-card] | full |
| LLR-5840.4/1 | `copy_examples.refuse_has_stages` | V::test_tc_6803_p_on_a_staged_project_refuses | full |
| LLR-5840.5/1 | `copy.refuse_lens_plan` | V::test_tc_6804_p_in_a_lens_refuses[open-board-row] | full |
| LLR-5840.5/2 | `copy.refuse_lens_plan` | V::test_tc_6804_p_in_a_lens_refuses[other-board-row] | full |
| LLR-5840.6/1 | `seat.p`, `seat.shipped_p` | L::test_tc_6867_the_seat_p_row_and_the_help[seat] | full |
| LLR-5840.6/2 | `help_global.after_p2_76` | L::test_tc_6867_the_seat_p_row_and_the_help[help-76] | full |
| LLR-5840.6/3 | `help_global.rows` | L::test_tc_6867_the_seat_p_row_and_the_help[rows-per-width] | full |
| LLR-5840.7/1 | `views_hints.after` | V::test_tc_6868_the_empty_board_hint_names_q[swimlanes] | full |
| LLR-5840.7/2 | `views_hints.after` | V::test_tc_6868_the_empty_board_hint_names_q[matrix] | full |
| LLR-5840.7/3 | `views_hints.before`, `sites_before` | L::test_tc_6868_no_hint_names_p | full |
| LLR-5841.1/1 | `layout.196x62` | V::test_tc_6805_rows_in_order_each_exactly_the_width[196x62] | full |
| LLR-5841.1/2 | `layout.194x29` | V::test_tc_6805_rows_in_order_each_exactly_the_width[194x29] | full |
| LLR-5841.1/3 | `layout.80x24` | V::test_tc_6805_rows_in_order_each_exactly_the_width[80x24] | full |
| LLR-5841.2/1 | `layout.196x62` | V::test_tc_6806_columns_by_width_tier[196x62] | full |
| LLR-5841.2/2 | `layout.194x29` | V::test_tc_6806_columns_by_width_tier[194x29] | full |
| LLR-5841.2/3 | `layout.80x24` | V::test_tc_6806_columns_by_width_tier[80x24] | full |
| LLR-5841.2/4 | `layout.*` | L::test_tc_6806_plan_widths_tiers | partial |
| LLR-5841.3/1 | `layout.196x62.field_rows_0_lines` | V::test_tc_6807_the_field_height[0-196x62] | full |
| LLR-5841.3/2 | `layout.194x29.field_rows_0_lines` | V::test_tc_6807_the_field_height[0-194x29] | full |
| LLR-5841.3/3 | `layout.80x24.field_rows_0_lines` | V::test_tc_6807_the_field_height[0-80x24] | full |
| LLR-5841.3/4 | `layout.196x62.field_rows_9_lines` | V::test_tc_6807_the_field_height[9-196x62] | full |
| LLR-5841.3/5 | `layout.194x29.field_rows_9_lines` | V::test_tc_6807_the_field_height[9-194x29] | full |
| LLR-5841.3/6 | `layout.80x24.field_rows_9_lines` | V::test_tc_6807_the_field_height[9-80x24] | full |
| LLR-5841.3/7 | `layout.196x62.field_rows_40_lines` | V::test_tc_6807_the_field_height[40-196x62] | full |
| LLR-5841.3/8 | `layout.194x29.field_rows_40_lines` | V::test_tc_6807_the_field_height[40-194x29] | full |
| LLR-5841.3/9 | `layout.80x24.field_rows_40_lines` | V::test_tc_6807_the_field_height[40-80x24] | full |
| LLR-5841.4/1 | `scroll.end_chips` | V::test_tc_6808_bars_follow_the_scroll[cursor-40] | full |
| LLR-5841.4/2 | `scroll.end_chips.1` | V::test_tc_6808_bars_follow_the_scroll[cursor-1] | full |
| LLR-5841.5/1 | `axis.196x62` | V::test_tc_6809_the_axis_and_the_ruler[196x62] | full |
| LLR-5841.5/2 | `axis.194x29` | V::test_tc_6809_the_axis_and_the_ruler[194x29] | full |
| LLR-5841.5/3 | `axis.80x24` | V::test_tc_6809_the_axis_and_the_ruler[80x24] | full |
| LLR-5841.5/4 | `axis.*.empty` | V::test_tc_6809_the_axis_and_the_ruler[empty] | full |
| LLR-5841.5/5 | `scenarios.deadline.deadline` | V::test_tc_6809_the_axis_and_the_ruler[deadline-mark] | full |
| LLR-5841.5/6 | `axis.*.deadline` | V::test_tc_6809_the_axis_and_the_ruler[deadline-axis] | full |
| LLR-5841.6/1 | the main screen's ribbon text | V::test_tc_6810_the_bottom_rows_and_the_clock[same-text] | full |
| LLR-5841.6/2 | one `_tick`, no Plan interval | V::test_tc_6810_the_bottom_rows_and_the_clock[ticks-through-the-shared-clock] | full |
| LLR-5841.6/3 | P0's `StatusRow`, no `y` part | V::test_tc_6810_the_bottom_rows_and_the_clock[status-row] | full |
| LLR-5841.7/1 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[typed-196x62] | full |
| LLR-5841.7/2 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[typed-194x29] | full |
| LLR-5841.7/3 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[typed-80x24] | full |
| LLR-5841.7/4 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[deadline-196x62] | full |
| LLR-5841.7/5 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[deadline-194x29] | full |
| LLR-5841.7/6 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[deadline-80x24] | full |
| LLR-5841.7/7 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[late-196x62] | full |
| LLR-5841.7/8 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[late-194x29] | full |
| LLR-5841.7/9 | `glyphs` | V::test_tc_6811_every_own_glyph_is_one_cell[late-80x24] | full |
| LLR-5841.7/10 | `glyphs` | L::test_tc_6811_the_glyph_table | partial |
| LLR-5841.8/1 | `layout_small.60x16`, `key_line.60x16` | V::test_tc_6869_under_80x24[60x16] | full |
| LLR-5841.8/2 | `layout_small.40x12`, `key_line.40x12` | V::test_tc_6869_under_80x24[40x12] | full |
| LLR-5841.8/3 | (E5, R-E4-B8-26) the axis over `layout_small.<size>.gantt` cells (10 at 40x12), never under `gantt_min_cells` | V::test_tc_6869_under_80x24[60x16, 40x12] (assertion added) | full |
| LLR-5842.1/1 | `scenarios.typed.rows`, `axis.196x62.rows` | V::test_tc_6812_stage_line_bar_and_chips[Descubrimiento] | full |
| LLR-5842.1/2 | `scenarios.typed.rows`, `axis.196x62.rows` | V::test_tc_6812_stage_line_bar_and_chips[Diseño] | full |
| LLR-5842.1/3 | `scenarios.typed.rows`, `axis.196x62.rows` | V::test_tc_6812_stage_line_bar_and_chips[Desarrollo] | full |
| LLR-5842.1/4 | `scenarios.typed.rows`, `axis.196x62.rows` | V::test_tc_6812_stage_line_bar_and_chips[Integración con SAP] | full |
| LLR-5842.1/5 | `scenarios.typed.rows`, `axis.196x62.rows` | V::test_tc_6812_stage_line_bar_and_chips[QA] | full |
| LLR-5842.1/6 | `scenarios.typed.rows`, `axis.196x62.rows` | V::test_tc_6812_stage_line_bar_and_chips[Capacitación] | full |
| LLR-5842.1/7 | `scenarios.typed.rows`, `axis.196x62.rows` | V::test_tc_6812_stage_line_bar_and_chips[Lanzamiento] | full |
| LLR-5842.2/1 | `scenarios.typed.waits` | V::test_tc_6813_solo_chip_and_wait_run[QA-waits] | full |
| LLR-5842.2/2 | `scenarios.default.rows` | V::test_tc_6813_solo_chip_and_wait_run[Mudanza-no-wait] | full |
| LLR-5842.3/1 | `scenarios.typed.rows.Diseño.task_lines` | V::test_tc_6814_task_line_run[line-3] | full |
| LLR-5842.3/2 | `scenarios.typed.rows.Diseño.task_lines` | V::test_tc_6814_task_line_run[line-4] | full |
| LLR-5842.4/1 | `scenarios.deadline.deadline`, `deadline_chip` | V::test_tc_6815_deadline_line_and_guide[deadline-row] | full |
| LLR-5842.4/2 | `scenarios.deadline.deadline`, `deadline_chip` | V::test_tc_6815_deadline_line_and_guide[guide-on-other-rows] | full |
| LLR-5842.5/1 | `scenarios.problem.row` | V::test_tc_6816_problem_line[by-banana] | full |
| LLR-5842.5/2 | a 400-character problem text | V::test_tc_6816_problem_line[long-cut] | full |
| LLR-5842.6/1 | `scenarios.typed.project_row` | V::test_tc_6817_project_row[typed] | full |
| LLR-5842.6/2 | the empty text | V::test_tc_6817_project_row[empty] | full |
| LLR-5842.7/1 | `scenarios.live[0]` | V::test_tc_6818_the_preview_after_each_idle[1] | full |
| LLR-5842.7/2 | `scenarios.live[1]` | V::test_tc_6818_the_preview_after_each_idle[2] | full |
| LLR-5842.7/3 | `scenarios.live[2]` | V::test_tc_6818_the_preview_after_each_idle[3] | full |
| LLR-5842.7/4 | `scenarios.live[3]` | V::test_tc_6818_the_preview_after_each_idle[4] | full |
| LLR-5842.7/5 | `scenarios.live[4]` | V::test_tc_6818_the_preview_after_each_idle[5] | full |
| LLR-5842.7/6 | `scenarios.live[5]` | V::test_tc_6818_the_preview_after_each_idle[6] | full |
| LLR-5842.7/7 | `scenarios.live[6]` | V::test_tc_6818_the_preview_after_each_idle[7] | full |
| LLR-5842.7/8 | `scenarios.live[7]` | V::test_tc_6818_the_preview_after_each_idle[8] | full |
| LLR-5842.7/9 | `scenarios.live[8]` | V::test_tc_6818_the_preview_after_each_idle[9] | full |
| LLR-5842.7/10 | `scenarios.live[9]` | V::test_tc_6818_the_preview_after_each_idle[10] | full |
| LLR-5842.7/11 | `scenarios.burst` | V::test_tc_6818_the_preview_after_each_idle[burst-one-preview] | full |
| LLR-5842.8/1 | `perf` | V::test_tc_6819_the_preview_cost[linux] | full |
| LLR-5842.8/2 | `perf` | V::test_tc_6819_the_preview_cost[windows-latest] | full |
| LLR-5842.9/1 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[stage-196x62] | full |
| LLR-5842.9/2 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[stage-80x24] | full |
| LLR-5842.9/3 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[shipped-196x62] | full |
| LLR-5842.9/4 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[shipped-80x24] | full |
| LLR-5842.10/1 | `date_change` | V::test_tc_6872_the_date_change_re_reads | full |
| LLR-5843.1/1 | `scenarios.typed.header_left` | V::test_tc_6821_header_left[typed] | full |
| LLR-5843.1/2 | `scenarios.default.header_left` | V::test_tc_6821_header_left[default] | full |
| LLR-5843.1/3 | one-task project | V::test_tc_6821_header_left[one-task] | full |
| LLR-5843.2/1 | `scenarios.typed.header_right` | V::test_tc_6822_header_right[no-deadline] | full |
| LLR-5843.2/2 | `scenarios.deadline.header_right` | V::test_tc_6822_header_right[fits] | full |
| LLR-5843.2/3 | `scenarios.late.header_right` | V::test_tc_6822_header_right[short] | full |
| LLR-5843.2/4 | `scenarios.sizekey.header_right` | V::test_tc_6822_header_right[sizekey] | full |
| LLR-5843.2/5 | the empty text | V::test_tc_6822_header_right[empty] | full |
| LLR-5843.2/6 | 80×24 | V::test_tc_6822_header_right[80x24-drop] | full |
| LLR-5843.3/1 | `scenarios.typed.readback` | V::test_tc_6823_readback_by_line_kind[estimated] | full |
| LLR-5843.3/2 | `scenarios.late.readback` | V::test_tc_6823_readback_by_line_kind[waits] | full |
| LLR-5843.3/3 | `scenarios.sizekey.readback` | V::test_tc_6823_readback_by_line_kind[typed] | full |
| LLR-5843.3/4 | `scenarios.deadline.readback` | V::test_tc_6823_readback_by_line_kind[deadline] | full |
| LLR-5843.3/5 | `scenarios.default.readback` | V::test_tc_6823_readback_by_line_kind[default] | full |
| LLR-5843.3/6 | `copy.readback_task` | V::test_tc_6823_readback_by_line_kind[task] | full |
| LLR-5843.3/7 | `copy.readback_none` | V::test_tc_6823_readback_by_line_kind[plain] | full |
| LLR-5843.4/1 | `scenarios.typed.plan_rule`/`verdict` | V::test_tc_6824_plan_verdict[no-deadline] | full |
| LLR-5843.4/2 | `scenarios.deadline.verdict` | V::test_tc_6824_plan_verdict[fits] | full |
| LLR-5843.4/3 | `scenarios.late.verdict` | V::test_tc_6824_plan_verdict[short] | full |
| LLR-5843.4/4 | `scenarios.no_clear.verdict` | V::test_tc_6824_plan_verdict[no-clear] | full |
| LLR-5843.5/1 | `scenarios.typed.waits` | V::test_tc_6825_wait_rows[one] | full |
| LLR-5843.5/2 | `scenarios.deadline.waits` | V::test_tc_6825_wait_rows[none] | full |
| LLR-5843.5/3 | `scenarios.no_clear.waits` | V::test_tc_6825_wait_rows[behind-a-long-slot] | full |
| LLR-5843.5/4 | (E5, R-E4-B8-26) two solo slots, the first not `Row.behind` → `scenarios.typed.waits` | V::test_tc_6825_the_wait_names_row_behind_among_two_slots | full |
| LLR-5843.6/1 | `copy_examples.preview_failed_zero` | V::test_tc_6870_a_failed_preview_loses_nothing[raises] | full |
| LLR-5843.6/2 | `copy_examples.preview_failed_bare` | V::test_tc_6870_a_failed_preview_loses_nothing[no-text] | full |
| LLR-5843.6/3 | the next good preview | V::test_tc_6870_a_failed_preview_loses_nothing[recovers] | full |
| LLR-5844.1/1 | `scenarios.typed.where` | V::test_tc_6826_where_rows[typed] | full |
| LLR-5844.1/2 | `scenarios.default.where` | V::test_tc_6826_where_rows[default] | full |
| LLR-5844.1/3 | `scenarios.sizekey.where` | V::test_tc_6826_where_rows[sizekey] | full |
| LLR-5844.1/4 | `scenarios.typed.where` at 80×24 | V::test_tc_6826_where_rows[80x24] | full |
| LLR-5844.2/1 | the file spy | V::test_tc_6827_no_file_read_or_written_while_open[open-reads-once] | full |
| LLR-5844.2/2 | the file spy | V::test_tc_6827_no_file_read_or_written_while_open[typing-reads-0-writes-0] | full |
| LLR-5844.3/1 | `copy.unreadable_one` | V::test_tc_6828_unreadable_boards[one] | full |
| LLR-5844.3/2 | `copy_examples.unreadable_two` | V::test_tc_6828_unreadable_boards[two] | full |
| LLR-5844.3/3 | a FIFO in the registry (Linux) | V::test_tc_6828_unreadable_boards[fifo] | full |
| LLR-5844.4/1 | `scenarios.typed.busy_rows` | V::test_tc_6829_solo_slot_rows[Desarrollo] | full |
| LLR-5844.4/2 | Operación | V::test_tc_6829_solo_slot_rows[Operación] | full |
| LLR-5844.4/3 | P1's `busy_solo.overdue_active` | V::test_tc_6829_solo_slot_rows[overdue-active] | full |
| LLR-5844.5/1 | `scenarios.typed.board_rows` | V::test_tc_6830_board_rows[rows] | full |
| LLR-5844.5/2 | `scenarios.typed.rule_board` | V::test_tc_6830_board_rows[rule] | full |
| LLR-5844.6/1 | 196x62 | V::test_tc_6831_foot_order_and_overflow[196x62] | full |
| LLR-5844.6/2 | `layout.194x29.foot_rows_9_lines` | V::test_tc_6831_foot_order_and_overflow[194x29] | full |
| LLR-5844.6/3 | `layout.80x24.foot_rows_9_lines` | V::test_tc_6831_foot_order_and_overflow[80x24] | full |
| LLR-5844.7/1 | `copy.hint`, `copy.cues` | V::test_tc_6832_the_empty_plan[196x62] | full |
| LLR-5844.7/2 | `copy.hint`, `copy.cues` | V::test_tc_6832_the_empty_plan[194x29] | full |
| LLR-5844.7/3 | `cue_readings` | V::test_tc_6832_the_empty_plan[cues-read-as-written] | full |
| LLR-5844.8/1 | `fixture.index` | V::test_tc_6871_the_index_per_board[quads] | full |
| LLR-5844.8/2 | `quiet_calendar` | L::test_tc_6871_read_board_quiet_keeps_the_settings | full |
| LLR-5844.8/3 | `scenarios.typed.where` (Capacitación, key `desarrollo`) | V::test_tc_6871_the_index_per_board[board-key] | full |
| LLR-5844.8/4 | (E5, R-E4-B8-26) a US-only Comercial: its quad keeps its own calendar | V::test_tc_6871_each_board_on_its_own_calendar | full |
| LLR-5845.1/1 | `key_line.196x62` | V::test_tc_6833_the_key_line[196x62] | full |
| LLR-5845.1/2 | `key_line.194x29` | V::test_tc_6833_the_key_line[194x29] | full |
| LLR-5845.1/3 | `key_line.80x24` | V::test_tc_6833_the_key_line[80x24] | full |
| LLR-5845.2/1 | `keys_on_line.alt5_on_capacitacion` | V::test_tc_6834_alt_digit_sizes_the_line[alt5] | full |
| LLR-5845.2/2 | `keys_on_line.alt3_replaces_3w` | V::test_tc_6834_alt_digit_sizes_the_line[alt3-replaces] | full |
| LLR-5845.2/3 | `keys_on_line.alt3_replaces_upper_W` | V::test_tc_6834_alt_digit_sizes_the_line[alt3-upper-W] | full |
| LLR-5845.2/4 | `keys_on_line.alt5_on_tilde` | V::test_tc_6834_alt_digit_sizes_the_line[alt5-on-tilde] | full |
| LLR-5845.2/5 | `keys_on_line.alt2_fixes_a_problem` | V::test_tc_6834_alt_digit_sizes_the_line[fixes-a-problem] | full |
| LLR-5845.2/6 | `scenarios.sizekey` | V::test_tc_6834_alt_digit_sizes_the_line[reading-typed] | full |
| LLR-5845.3/1 | `keys_on_line.alt0_drops_size` | V::test_tc_6835_alt0_gives_the_size_back[drops] | full |
| LLR-5845.3/2 | `keys_on_line.alt0_no_size` | V::test_tc_6835_alt0_gives_the_size_back[none] | full |
| LLR-5845.3/3 | `keys_on_line.alt0_keeps_number_in_name` | V::test_tc_6835_alt0_gives_the_size_back[number-in-name] | full |
| LLR-5845.3/4 | `keys_on_line.alt0_on_tilde` | V::test_tc_6835_alt0_gives_the_size_back[tilde-unchanged] | full |
| LLR-5845.4/1 | `keys_on_line.alts_adds_solo` | V::test_tc_6836_alt_s_toggles_solo[adds] | full |
| LLR-5845.4/2 | `keys_on_line.alts_drops_solo` | V::test_tc_6836_alt_s_toggles_solo[drops] | full |
| LLR-5845.4/3 | `keys_on_line.alts_drops_solo_unspaced` | V::test_tc_6836_alt_s_toggles_solo[drops-unspaced] | full |
| LLR-5845.4/4 | `keys_on_line.alts_drops_solo_run` | V::test_tc_6836_alt_s_toggles_solo[drops-run] | full |
| LLR-5845.4/5 | `keys_on_line.alts_drops_solo_keeps_bar` | V::test_tc_6836_alt_s_toggles_solo[drops-keeps-bar] | full |
| LLR-5845.4/6 | `keys_on_line.alts_keeps_alongside` | V::test_tc_6836_alt_s_toggles_solo[alongside] | full |
| LLR-5845.4/7 | `keys_on_line.alts_keeps_indent` | V::test_tc_6836_alt_s_toggles_solo[indent] | full |
| LLR-5845.4/8 | (E5, E5-B8-3) `alt+s` on `! by mar 26` / `! - Mockups 3` → unchanged, still one solo stage | V::test_tc_e5_b8_3_alt_s_keeps_the_stage_kind[by, dash] | full |
| LLR-5845.5/1 | `keys_on_line.alt5_on_task` | V::test_tc_6837_alt_keys_leave_other_lines[task] | full |
| LLR-5845.5/2 | `keys_on_line.alt5_on_deadline` | V::test_tc_6837_alt_keys_leave_other_lines[deadline] | full |
| LLR-5845.5/3 | `keys_on_line.alt5_on_blank` | V::test_tc_6837_alt_keys_leave_other_lines[blank] | full |
| LLR-5845.5/4 | `keys_on_line.alts_on_task` | V::test_tc_6837_alt_keys_leave_other_lines[alt-s-task] | full |
| LLR-5845.6/1 | typed `qayu4?;BjkhlE` | V::test_tc_6838_the_seat_is_held[letters] | full |
| LLR-5845.6/2 | `tab` | V::test_tc_6838_the_seat_is_held[tab] | full |
| LLR-5845.7/1 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[p-legacy] | full |
| LLR-5845.7/2 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[p-kitty] | full |
| LLR-5845.7/3 | `key_delivery.tilde` | L::test_tc_6839_each_key_reaches_the_app[tilde-legacy] | full |
| LLR-5845.7/4 | `key_delivery.tilde` | L::test_tc_6839_each_key_reaches_the_app[tilde-kitty] | full |
| LLR-5845.7/5 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[ctrl+s-legacy] | full |
| LLR-5845.7/6 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[ctrl+s-kitty] | full |
| LLR-5845.7/7 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[escape-legacy] | full |
| LLR-5845.7/8 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[escape-kitty] | full |
| LLR-5845.7/9 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+0-legacy] | full |
| LLR-5845.7/10 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+0-kitty] | full |
| LLR-5845.7/11 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+1-legacy] | full |
| LLR-5845.7/12 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+1-kitty] | full |
| LLR-5845.7/13 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+2-legacy] | full |
| LLR-5845.7/14 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+2-kitty] | full |
| LLR-5845.7/15 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+3-legacy] | full |
| LLR-5845.7/16 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+3-kitty] | full |
| LLR-5845.7/17 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+4-legacy] | full |
| LLR-5845.7/18 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+4-kitty] | full |
| LLR-5845.7/19 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+5-legacy] | full |
| LLR-5845.7/20 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+5-kitty] | full |
| LLR-5845.7/21 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+6-legacy] | full |
| LLR-5845.7/22 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+6-kitty] | full |
| LLR-5845.7/23 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+s-legacy] | full |
| LLR-5845.7/24 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[alt+s-kitty] | full |
| LLR-5845.7/25 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[enter-legacy] | full |
| LLR-5845.7/26 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[enter-kitty] | full |
| LLR-5845.7/27 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[no-alt7-9] | full |
| LLR-5846.1/1 | `constants.text_max` | V::test_tc_6840_the_text_cap[at-cap] | full |
| LLR-5846.1/2 | `copy_examples.text_cap` | V::test_tc_6840_the_text_cap[past-cap-typed] | full |
| LLR-5846.1/3 | a 25000-character paste | V::test_tc_6840_the_text_cap[paste-past-cap] | full |
| LLR-5846.2/1 | `paste.mixed` | V::test_tc_6841_paste_is_cleaned[mixed] | full |
| LLR-5846.2/2 | `paste.only_controls` | V::test_tc_6841_paste_is_cleaned[only-controls] | full |
| LLR-5846.2/3 | `paste.tab_kept` | V::test_tc_6841_paste_is_cleaned[tab] | full |
| LLR-5846.3/1 | markup payloads | V::test_tc_6842_text_is_painted_literally[markup] | full |
| LLR-5846.3/2 | `glyphs_wide_probe` | V::test_tc_6842_text_is_painted_literally[wide] | full |
| LLR-5846.3/3 | the markup census | V::test_tc_6842_text_is_painted_literally[census] | full |
| LLR-5846.3/4 | `plain_line` | V::test_tc_6842_text_is_painted_literally[newline-and-tab] | full |
| LLR-5846.4/1 | `by 9999-12-30` | V::test_tc_6843_dates_at_the_calendar_ends[max] | full |
| LLR-5846.4/2 | `by 0001-01-02` | V::test_tc_6843_dates_at_the_calendar_ends[min] | full |
| LLR-5846.4/3 | (E5, R-E4-B8-26) a solo slot to `date.max` (P1's `busy_solo` stood in) | V::test_tc_6843_a_solo_slot_at_the_calendar_ends[max] | partial (stand-in) |
| LLR-5846.4/4 | (E5, R-E4-B8-26) a slot from `date.min` given to `plan_axis` with the Plan's reading | V::test_tc_6843_a_solo_slot_at_the_calendar_ends[min] | partial (layer 0) |
| LLR-5847.1/1 | `scenarios.typed.text` | V::test_tc_6844_the_draft_is_held[each-key-before-the-idle] | full |
| LLR-5847.1/2 | TC-6870's patch | V::test_tc_6844_the_draft_is_held[a-failed-preview] | full |
| LLR-5847.1/3 | `scenarios.typed.text` | V::test_tc_6844_the_draft_is_held[esc-then-p] | full |
| LLR-5847.2/1 | `draft_cursor` | V::test_tc_6845_p_restores_the_draft[same-project] | full |
| LLR-5847.2/2 | another project | V::test_tc_6845_p_restores_the_draft[other-project] | full |
| LLR-5847.3/1 | two boards, id `p-globex` | V::test_tc_6846_drafts_per_board_never_written[per-board] | full |
| LLR-5847.3/2 | home folder bytes | V::test_tc_6846_drafts_per_board_never_written[never-written] | full |
| LLR-5847.3/3 | `draft_key` | V::test_tc_6846_drafts_per_board_never_written[project-name] | full |
| LLR-5847.3/4 | (E5, E5-B8-4) `--open` with a relative path, a switch away and back → the draft reached, one entry under `_key` | V::test_tc_e5_b8_4_the_draft_by_the_board_key[relative] | full |
| LLR-5847.3/5 | (E5, E5-B8-4) the same with a case-changed path | V::test_tc_e5_b8_4_the_draft_by_the_board_key[case] | partial (runs on windows-latest) |
| E5-B8-6/2 | (E5) `plan_view.py` defines no unread name (`LEGEND_*` removed) | L::test_tc_e5_b8_6_no_unread_name_in_the_plan_view | full (static) |
| LLR-5852.1/1 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[typed] | full |
| LLR-5852.1/2 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[deadline] | full |
| LLR-5852.1/3 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[late] | full |
| LLR-5852.1/4 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[empty] | full |
| LLR-5852.2/1 | `tones`, `cursor_line_bg` | V::test_tc_6865_each_mark_in_its_tone[typed] | full |
| LLR-5852.2/2 | `tones`, `cursor_line_bg` | V::test_tc_6865_each_mark_in_its_tone[late] | full |

## Amended canon requirements

| case | example id | test | full / partial |
|---|---|---|---|
| LLR-5624.5/1 | `copy.refuse_lens_plan` | V::test_tc_6804_p_in_a_lens_refuses[open-board-row] + `tests/test_lens_app.py` (the board-wide key list gains `p` with the verb `Plan`; `Q` is P3's row LLR-5624.5/2) | full |
| LLR-5722.2/1 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts + `tests/test_stage_gantt_frame.py` (unchanged, GREEN) | full |

## Coverage

- After the E3 split: 9 HLR rows (one AT each), 224 LLR alternative rows over 55 LLR, 2 of them
  partial beside a full row (`plan_widths`, the glyph table). Every LLR has at least one full
  row; every TC id of the requirements (TC-6800..6846, TC-6864, TC-6865, TC-6867..6872) names
  one test. The 43 rows of the keep, the refusals, the undo, `Q` and the `p` → `Q` canon
  amendments moved to `incP3/02-test-cases-P3.md`.
- RED on base: see the reworded rule above (E3-P2-19.3). TC-6820 is GREEN on base by design (a
  no-change guard); its mutant is the RED control.
- The `alt` keys' layer-0 partials (`size_line`, `solo_line`) were withdrawn with those
  functions: the helpers are P1's and P1's TC-6767/TC-6768 test them; P2's rows are the pilot's.
- Negative controls: the *NC* of each LLR in `01-requirements.md`, run by E4 as a mutant on the
  implementation (one per TC).
