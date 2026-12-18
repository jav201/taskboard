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
| K | `tests/test_plan_keep_app.py` | pilot: `ctrl+s`, the refusals, `u`, `Q`; the board file's bytes, write spies, `save_atomic` raising `PermissionError` |
| L | `tests/test_plan_view_units.py` | layer 0: `plan_widths`, `size_line`, `solo_line`, the glyph table, Textual 8.2.8's `XTermParser` on the legacy and kitty forms (after `taskboard.modals` is imported), the stage gantt and shipped gantt frames against the base, the seat rows, the help's pinned line, the README rows |
| F | `tests/plan_fixture.py` | shared seams: the examples loader, TODAY frozen at 2026-12-18, the fixture boards (Desarrollo, Operación, `Stage.solo` set through P1's field), a registry with an unreadable board, the 500-task perf board, file read/write spies, pilot helpers |

Seams are lazy (`need()` = `importlib.import_module` + `getattr` inside the test body), so the
files collect on base and every node fails RED on its own; P1's `taskboard.plan` is imported
the same way. No real clipboard, no network, `Path.home()` faked by `tests/conftest.py`, boards
under `tmp_path`. The RED-on-base rule: `p` opening the new-project form today makes
TC-6800/6801/6860 RED on base; `taskboard/plan_view.py` does not exist on base, so its nodes skip
RED (an import error proves nothing).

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
| HLR-5847/1 | `draft_cursor`, `scenarios.typed.text` | V::test_at_5847_the_draft_waits | full |
| HLR-5848/1 | `scenarios.deadline.*` | K::test_at_5848_keep | full |
| HLR-5849/1 | `copy.keep_*`, `copy_examples.*` | K::test_at_5849_refusals | full |
| HLR-5850/1 | `scenarios.deadline.undo` | K::test_at_5850_one_undo | full |
| HLR-5851/1 | `seat`, `help_global` | K::test_at_5851_q_is_new_project | full |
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
| LLR-5841.6/2 | the main screen's ribbon text | V::test_tc_6810_the_bottom_rows_and_the_clock[ticks] | full |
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
| LLR-5842.5/1 | `copy_examples.keep_problem` | V::test_tc_6816_problem_line[by-banana] | full |
| LLR-5842.5/2 | a 400-character problem text | V::test_tc_6816_problem_line[long-cut] | full |
| LLR-5842.6/1 | `scenarios.typed.project_row` | V::test_tc_6817_project_row[typed] | full |
| LLR-5842.6/2 | the empty text | V::test_tc_6817_project_row[empty] | full |
| LLR-5842.7/1 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[1] | full |
| LLR-5842.7/2 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[2] | full |
| LLR-5842.7/3 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[3] | full |
| LLR-5842.7/4 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[4] | full |
| LLR-5842.7/5 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[5] | full |
| LLR-5842.7/6 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[6] | full |
| LLR-5842.7/7 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[7] | full |
| LLR-5842.7/8 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[8] | full |
| LLR-5842.7/9 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[9] | full |
| LLR-5842.7/10 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[10] | full |
| LLR-5842.7/11 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[11] | full |
| LLR-5842.7/12 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[12] | full |
| LLR-5842.7/13 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[13] | full |
| LLR-5842.7/14 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[14] | full |
| LLR-5842.7/15 | `scenarios.live` | V::test_tc_6818_every_keystroke_redraws[15] | full |
| LLR-5842.8/1 | `perf` | V::test_tc_6819_live_cost_on_a_500_task_board | full |
| LLR-5842.9/1 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[stage-196x62] | full |
| LLR-5842.9/2 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[stage-80x24] | full |
| LLR-5842.9/3 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[shipped-196x62] | full |
| LLR-5842.9/4 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts[shipped-80x24] | full |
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
| LLR-5843.5/1 | `scenarios.typed.waits` | V::test_tc_6825_wait_rows[one] | full |
| LLR-5843.5/2 | `scenarios.deadline.waits` | V::test_tc_6825_wait_rows[none] | full |
| LLR-5844.1/1 | `scenarios.typed.where` | V::test_tc_6826_where_rows[typed] | full |
| LLR-5844.1/2 | `scenarios.default.where` | V::test_tc_6826_where_rows[default] | full |
| LLR-5844.1/3 | `scenarios.sizekey.where` | V::test_tc_6826_where_rows[sizekey] | full |
| LLR-5844.1/4 | `scenarios.typed.where` at 80×24 | V::test_tc_6826_where_rows[80x24] | full |
| LLR-5844.2/1 | the file spy | V::test_tc_6827_no_file_read_or_written_while_open[open-reads-once] | full |
| LLR-5844.2/2 | the file spy | V::test_tc_6827_no_file_read_or_written_while_open[typing-reads-0-writes-0] | full |
| LLR-5844.3/1 | `copy.unreadable_one` | V::test_tc_6828_unreadable_boards[one] | full |
| LLR-5844.3/2 | `copy_examples.unreadable_two` | V::test_tc_6828_unreadable_boards[two] | full |
| LLR-5844.4/1 | `scenarios.typed.busy_rows` | V::test_tc_6829_solo_slot_rows[Desarrollo] | full |
| LLR-5844.4/2 | Operación | V::test_tc_6829_solo_slot_rows[Operación] | full |
| LLR-5844.5/1 | `scenarios.typed.board_rows` | V::test_tc_6830_board_rows[rows] | full |
| LLR-5844.5/2 | `scenarios.typed.rule_board` | V::test_tc_6830_board_rows[rule] | full |
| LLR-5844.6/1 | 196x62 | V::test_tc_6831_foot_order_and_overflow[196x62] | full |
| LLR-5844.6/2 | `layout.194x29.foot_rows_9_lines` | V::test_tc_6831_foot_order_and_overflow[194x29] | full |
| LLR-5844.6/3 | `layout.80x24.foot_rows_9_lines` | V::test_tc_6831_foot_order_and_overflow[80x24] | full |
| LLR-5844.7/1 | `copy.hint`, `copy.cues` | V::test_tc_6832_the_empty_plan[196x62] | full |
| LLR-5844.7/2 | `copy.hint`, `copy.cues` | V::test_tc_6832_the_empty_plan[194x29] | full |
| LLR-5845.1/1 | `key_line.196x62` | V::test_tc_6833_the_key_line[196x62] | full |
| LLR-5845.1/2 | `key_line.194x29` | V::test_tc_6833_the_key_line[194x29] | full |
| LLR-5845.1/3 | `key_line.80x24` | V::test_tc_6833_the_key_line[80x24] | full |
| LLR-5845.2/1 | `keys_on_line.alt5_on_capacitacion` | V::test_tc_6834_alt_digit_sizes_the_line[alt5] | full |
| LLR-5845.2/2 | `keys_on_line.alt3_replaces_3w` | V::test_tc_6834_alt_digit_sizes_the_line[alt3-replaces] | full |
| LLR-5845.2/3 | `scenarios.sizekey` | V::test_tc_6834_alt_digit_sizes_the_line[reading-typed] | full |
| LLR-5845.2/4 | `keys_on_line` | L::test_tc_6834_size_line | partial |
| LLR-5845.3/1 | `keys_on_line.alt0_drops_size` | V::test_tc_6835_alt0_drops_the_size[drops] | full |
| LLR-5845.3/2 | `keys_on_line.alt0_no_size` | V::test_tc_6835_alt0_drops_the_size[none] | full |
| LLR-5845.4/1 | `keys_on_line.alts_adds_solo` | V::test_tc_6836_alt_s_toggles_solo[adds] | full |
| LLR-5845.4/2 | `keys_on_line.alts_drops_solo` | V::test_tc_6836_alt_s_toggles_solo[drops] | full |
| LLR-5845.4/3 | `keys_on_line.alts_keeps_alongside` | V::test_tc_6836_alt_s_toggles_solo[alongside] | full |
| LLR-5845.4/4 | `keys_on_line.alts_keeps_indent` | V::test_tc_6836_alt_s_toggles_solo[indent] | full |
| LLR-5845.4/5 | `keys_on_line` | L::test_tc_6836_solo_line | partial |
| LLR-5845.5/1 | `keys_on_line.alt5_on_task` | V::test_tc_6837_alt_keys_leave_other_lines[task] | full |
| LLR-5845.5/2 | `keys_on_line.alt5_on_deadline` | V::test_tc_6837_alt_keys_leave_other_lines[deadline] | full |
| LLR-5845.5/3 | `keys_on_line.alt5_on_blank` | V::test_tc_6837_alt_keys_leave_other_lines[blank] | full |
| LLR-5845.5/4 | alt+s on a task line | V::test_tc_6837_alt_keys_leave_other_lines[alt-s-task] | full |
| LLR-5845.6/1 | typed `qayu4?;BjkhlE` | V::test_tc_6838_the_seat_is_held[letters] | full |
| LLR-5845.6/2 | `tab` | V::test_tc_6838_the_seat_is_held[tab] | full |
| LLR-5845.7/1 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[p-legacy] | full |
| LLR-5845.7/2 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[p-kitty] | full |
| LLR-5845.7/3 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[Q-legacy] | full |
| LLR-5845.7/4 | `key_delivery` | L::test_tc_6839_each_key_reaches_the_app[Q-kitty] | full |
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
| LLR-5846.4/1 | `by 9999-12-30` | V::test_tc_6843_dates_at_the_calendar_ends[max] | full |
| LLR-5846.4/2 | `by 0001-01-02` | V::test_tc_6843_dates_at_the_calendar_ends[min] | full |
| LLR-5847.1/1 | `scenarios.typed.text` | V::test_tc_6844_closing_keeps_the_draft[esc] | full |
| LLR-5847.1/2 | `scenarios.deadline.text` | V::test_tc_6844_closing_keeps_the_draft[after-keep-undo] | full |
| LLR-5847.2/1 | `draft_cursor` | V::test_tc_6845_p_restores_the_draft[same-project] | full |
| LLR-5847.2/2 | another project | V::test_tc_6845_p_restores_the_draft[other-project] | full |
| LLR-5847.3/1 | two boards, id `p-globex` | V::test_tc_6846_drafts_per_board_never_written[per-board] | full |
| LLR-5847.3/2 | home folder bytes | V::test_tc_6846_drafts_per_board_never_written[never-written] | full |
| LLR-5848.1/1 | `scenarios.deadline.rows` | K::test_tc_6847_keep_adds_the_records[stages] | full |
| LLR-5848.1/2 | `scenarios.deadline.rows` | K::test_tc_6847_keep_adds_the_records[tasks] | full |
| LLR-5848.1/3 | `scenarios.deadline.rows` | K::test_tc_6847_keep_adds_the_records[originals-unchanged] | full |
| LLR-5848.2/1 | one `created` | K::test_tc_6848_one_stamp | full |
| LLR-5848.3/1 | the write spy | K::test_tc_6849_one_atomic_write[one-save-atomic-no-history] | full |
| LLR-5848.3/2 | the write spy | K::test_tc_6849_one_atomic_write[other-boards-untouched] | full |
| LLR-5848.4/1 | `scenarios.deadline.outcome` | K::test_tc_6850_the_outcome_line[deadline] | full |
| LLR-5848.4/2 | `scenarios.default.outcome` | K::test_tc_6850_the_outcome_line[default] | full |
| LLR-5848.5/1 | shot `kept` | K::test_tc_6851_the_gantt_focused[state] | full |
| LLR-5848.5/2 | shot `kept` | K::test_tc_6851_the_gantt_focused[head] | full |
| LLR-5848.6/1 | a project `Externo` written meanwhile | K::test_tc_6852_the_last_save_wins | full |
| LLR-5849.1/1 | `copy_examples.keep_problem` | K::test_tc_6853_problems_refuse[one] | full |
| LLR-5849.1/2 | `copy.keep_problem_more` | K::test_tc_6853_problems_refuse[three] | full |
| LLR-5849.2/1 | `copy.keep_empty` | K::test_tc_6854_no_stage_refuses[empty] | full |
| LLR-5849.2/2 | `copy.keep_empty` | K::test_tc_6854_no_stage_refuses[by-only] | full |
| LLR-5849.3/1 | `copy_examples.keep_too_many_33` | K::test_tc_6855_more_than_32_refuses[33] | full |
| LLR-5849.3/2 | `copy_examples.keep_too_many_33` | K::test_tc_6855_more_than_32_refuses[32-kept] | full |
| LLR-5849.4/1 | `copy_examples.save_failed` | K::test_tc_6856_a_failed_write_rolls_back | full |
| LLR-5850.1/1 | the undo stack | K::test_tc_6857_one_entry_per_keep | full |
| LLR-5850.2/1 | the file bytes before the keep | K::test_tc_6858_undo_removes_exactly_what_keep_added[plain] | full |
| LLR-5850.2/2 | a form edit adding `Extra` | K::test_tc_6858_undo_removes_exactly_what_keep_added[form-edit] | full |
| LLR-5850.3/1 | a deleted project | K::test_tc_6859_a_missing_project_skips | full |
| LLR-5850.4/1 | `scenarios.deadline.undo` | K::test_tc_6866_the_undo_outcome[plain] | full |
| LLR-5850.4/2 | 6 stages removed | K::test_tc_6866_the_undo_outcome[stage-deleted-by-form] | full |
| LLR-5851.1/1 | the new-project form | K::test_tc_6860_q_opens_the_new_project_form[Q-opens] | full |
| LLR-5851.1/2 | the new-project form | K::test_tc_6860_q_opens_the_new_project_form[p-never] | full |
| LLR-5851.2/1 | `seat.p`, `seat.Q` | L::test_tc_6861_the_seat_rows_and_the_help[seat] | full |
| LLR-5851.2/2 | `help_global.after_76` | L::test_tc_6861_the_seat_rows_and_the_help[help-76] | full |
| LLR-5851.2/3 | HLR-1603 at 80×24 and 118×30 | L::test_tc_6861_the_seat_rows_and_the_help[help-visible] | full |
| LLR-5851.3/1 | `seat.readme_rows` | L::test_tc_6862_the_readme_rows[rows] | full |
| LLR-5851.3/2 | `seat.readme_rows` | L::test_tc_6862_the_readme_rows[shipped-law] | full |
| LLR-5851.4/1 | `copy.refuse_lens_new` | K::test_tc_6863_q_in_a_lens_refuses | full |
| LLR-5852.1/1 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[typed] | full |
| LLR-5852.1/2 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[deadline] | full |
| LLR-5852.1/3 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[late] | full |
| LLR-5852.1/4 | `accent_roles` | V::test_tc_6864_accent_only_on_focus_roles[empty] | full |
| LLR-5852.2/1 | `tones`, `cursor_line_bg` | V::test_tc_6865_each_mark_in_its_tone[typed] | full |
| LLR-5852.2/2 | `tones`, `cursor_line_bg` | V::test_tc_6865_each_mark_in_its_tone[late] | full |

## Amended canon requirements (E4 edits the shipped tests: `p` → `Q`)

| case | example id | test | full / partial |
|---|---|---|---|
| LLR-5604.1/1 | the new form on `Q` | `tests/test_project_tags_app.py` (the `p` press at line 157 → `Q`) | full |
| LLR-5607.1/1 | the new form on `Q` | `tests/test_project_tags_app.py` + K::test_tc_6860_q_opens_the_new_project_form | full |
| LLR-5607.3/1 | `seat.Q`, `seat.p` | `tests/test_project_tags.py` (lines 329-334: `Q` → `add_project`, `p` → `plan`) + L::test_tc_6861_the_seat_rows_and_the_help[seat] | full |
| LLR-5624.5/1 | `copy.refuse_lens_plan` | V::test_tc_6804_p_in_a_lens_refuses[open-board-row] + `tests/test_lens_app.py` (the board-wide key list gains `Q`) | full |
| LLR-5624.5/2 | `copy.refuse_lens_new` | K::test_tc_6863_q_in_a_lens_refuses | full |
| LLR-5704.1/1 | the stage editor on `Q` | `tests/test_stage_editor_app.py` via `tests/stages_fixture.py:232` (`p` → `Q`) | full |
| LLR-5704.8/1 | the stage editor on `Q` | `tests/test_stage_editor_app.py` | full |
| LLR-5708.2/1 | `Q` opens the new form | `tests/test_stage_editor_app.py` (AT-5708's key list) | full |
| LLR-5722.2/1 | base frames | L::test_tc_6820_shared_drawing_keeps_the_gantts + `tests/test_stage_gantt_frame.py` (unchanged, GREEN) | full |

## Coverage

- 13 HLR rows (one AT each), 229 LLR alternative rows over 67 LLR, 4 of them partial beside a
  full row. Every LLR has at least one full row; every TC id of the requirements (TC-6800..6866)
  names one test.
- RED on base (behaviour that exists there): TC-6800 (`p` opens `ProjectModal`), TC-6801 (`p`
  in other views opens `ProjectModal`), TC-6860 (`Q` unbound), TC-6861 (seat rows), TC-6862
  (README row), TC-6820 (the frames — GREEN on base by design: it is a no-change guard, its
  mutant is the RED control). Every other node imports `taskboard.plan_view` or P1's
  `taskboard.plan` and skips RED.
- Negative controls: the *NC* of each LLR in `01-requirements.md`, run by E4 as a mutant on the
  implementation (one per TC).
