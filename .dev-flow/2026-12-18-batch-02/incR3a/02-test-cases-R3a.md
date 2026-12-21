# Test cases — incR3a, the postmortem view (batch 2026-12-18-batch-02)

Requirements: `incR3a/01-requirements.md` (they win). Examples: `incR3a/examples/examples.json`
(every expected value is read from it or computed in the test from R2's real compilation through
the formats the requirements pin; none is retyped, no position or width is counted by hand).
Format: `roles/tester.md` — one row per alternative of a requirement: `<requirement id>/<n> |
example id | test name | full or partial`.

Test files (all new; R3a's by the split R-E1-B9-7 — R3b's H and P files are in
`incR3b/02-test-cases-R3b.md`):

| key | file | layer |
|---|---|---|
| V | `tests/test_postmortem_view_app.py` | pilot: `r` and its refusals, `P`'s list, the palette and `?`, the frame at 196×62 / 194×29 / 80×24 / 60×16 / 40×12 read off the painted screen (`render_strips`), every section, the keys posted as the terminals send them, every seat key over the postmortem, `H` and `o` with the opener patched, the `?` window, the timed open and repaint, the colour census |
| U | `tests/test_postmortem_view_units.py` | layer 0: the seat row, the README row, the glyph table, the axis, the cell and chip rules on `formats` and `variants` (partial: the pilot route paints them too) |
| F | `tests/postmortem_fixture.py` | shared seams (R3b imports it): the examples loader; TODAY frozen at 2026-12-18; R2's fixture board written to `tmp_path` with its `history.jsonl` written through R1's own writer and read back through `history.read(every_kind=True)` (R-E3-B9-11); the hostile board (its history written by R1's writer too, R-E3-B9-21) and the big board; the variant boards of `variants`; read, compile and write spies; a frozen clock for `_tick`; pilot helpers |

Shipped tests re-baselined by name (R-E1-R3-6; a comment naming the ruling at each):
`tests/test_tray_keys.py` TC-6646 (`len(KEYMAP)` 76 → 77), `tests/test_quick_add.py:1620`
(76 → 77), `tests/test_stage_gantt_keys.py:485` (one more row). A test that compares `Key`
tuples by position or `Key._fields` gains the field `also` (LLR-5972.1); the R3a implementer lists
each one so changed, with a comment naming LLR-5972.1, or states that none exists.

Seams are lazy (`need()` = `importlib.import_module` + `getattr` inside the test body), so the
files collect on base. RED on base: every node fails — `r` opens nothing on base (TC-7400…), the
`P` list has no `r` (TC-7408), the seat has no row (TC-7413). A node that needs
`taskboard.postmortem_view` or R2's `taskboard.postmortem` fails at its `need()` seam; that RED
proves only that the module is absent, so its real RED control is its mutant (the requirement's
*NC*), which E4 runs on the implementation. A node that reads R2's `StageRow.size_end` fails at
its seam until R2's addendum (R-E3-B9-19) is integrated. Timing nodes use
`tests/plan_fixture.timed` / `assert_within` (warm-up, best of 5, GC paused, a `TIMING` line) and
run on windows-latest too; their TIMING lines are read on the Windows CI at E4 (E3-R3-18).

Full / partial (card rule 3): *full* = the product produces what the test asserts through the
route the requirement names (the pilot's painted screen, the written file, the seat); *partial* =
a layer-0 call of a painter the pilot route also uses, beside a full row, or a static scan.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5970/1 | AT-5970 | V::test_at_5970_r_opens_and_refuses | full |
| LLR-5970.1/1 | frames.p-acme (F, kanban) | V::test_tc_7400_r_opens_the_focused_project | full |
| LLR-5970.1/2 | Maquetar home (card, gantt) | V::test_tc_7400_r_opens_the_selected_cards_project_in_the_gantt | full |
| LLR-5970.1/3 | p-initech (open) | V::test_tc_7400_r_opens_an_open_project | full |
| LLR-5970.1/4 | p-globex (cancelled) | V::test_tc_7400_r_opens_a_cancelled_project | full |
| LLR-5970.2/1 | copy.refuse_view, view 1 | V::test_tc_7401_r_refuses_in_view_1 | full |
| LLR-5970.2/2 | copy.refuse_view, view 2 | V::test_tc_7401_r_refuses_in_view_2 | full |
| LLR-5970.2/3 | copy.refuse_view, view 5 | V::test_tc_7401_r_refuses_in_view_5 | full |
| LLR-5970.2/4 | copy.refuse_view, view 6 | V::test_tc_7401_r_refuses_in_view_6 | full |
| LLR-5970.2/5 | copy.refuse_view, view 7 | V::test_tc_7401_r_refuses_in_view_7 | full |
| LLR-5970.2/6 | copy.refuse_view, view 8 | V::test_tc_7401_r_refuses_in_view_8 | full |
| LLR-5970.2/7 | copy.refuse_view, view 9 | V::test_tc_7401_r_refuses_in_view_9 | full |
| LLR-5970.2/8 | copy.refuse_view, view 0 | V::test_tc_7401_r_refuses_in_view_0 | full |
| LLR-5970.3/1 | copy.refuse_no_project, nothing selected | V::test_tc_7402_no_project_nothing_selected | full |
| LLR-5970.3/2 | copy.refuse_no_project, Inbox card | V::test_tc_7402_no_project_inbox_card | full |
| LLR-5970.4/1 | copy_examples.refuse_no_stages_globex | V::test_tc_7403_no_stages_refusal | full |
| LLR-5970.4/2 | hostile.name_plain in the notice | V::test_tc_7403_no_stages_refusal_paints_markup_literally | full |
| LLR-5970.5/1 | copy.lens, open-board row | V::test_tc_7404_lens_refusal_open_board_row | full |
| LLR-5970.5/2 | copy.lens, other board's row | V::test_tc_7404_lens_refusal_other_board_row | full |
| LLR-5970.6/1 | one read, one compile | V::test_tc_7405_one_read_one_compile_per_opening | full |
| LLR-5970.6/2 | unreadable history → [] and variants.foot.unreadable | V::test_tc_7405_unreadable_history_passes_an_empty_list | full |
| LLR-5970.6/3 | no write while open | V::test_tc_7405_no_file_written_while_open | full |
| LLR-5970.7/1 | copy_examples.refuse_failed_value | V::test_tc_7406_a_raising_compilation_opens_nothing | full |
| LLR-5970.7/2 | copy_examples.refuse_failed_none | V::test_tc_7406_no_compilation_opens_nothing | full |
| LLR-5970.8/1 | completed, cancelled, open, archived | V::test_tc_7407_opens_whatever_the_status | full |
| HLR-5971/1 | AT-5971 | V::test_at_5971_the_p_list_opens_the_postmortem | full |
| LLR-5971.1/1 | P → r → stack | V::test_tc_7408_r_on_the_list_pushes_over_it | full |
| LLR-5971.1/2 | esc → the list, highlight kept | V::test_tc_7408_esc_returns_to_the_list | full |
| LLR-5971.2/1 | copy_examples.refuse_no_stages_list_globex over the list | V::test_tc_7409_stageless_row_refuses_and_keeps_the_list | full |
| LLR-5971.3/1 | No projects yet row | V::test_tc_7410_empty_list_r_does_nothing | full |
| LLR-5971.4/1 | picker.title at 196×62 | V::test_tc_7411_two_title_rows_196x62 | full |
| LLR-5971.4/2 | picker.title at 80×24 | V::test_tc_7411_two_title_rows_80x24 | full |
| LLR-5971.5/1 | picker.lines.p-acme | V::test_tc_7412_line_p_acme | full |
| LLR-5971.5/2 | picker.lines.p-app | V::test_tc_7412_line_p_app | full |
| LLR-5971.5/3 | picker.lines.p-globex | V::test_tc_7412_line_p_globex | full |
| LLR-5971.5/4 | picker.lines.p-initech | V::test_tc_7412_line_p_initech | full |
| LLR-5971.5/5 | picker.lines.p-hostil | V::test_tc_7412_line_p_hostil | full |
| LLR-5971.5/6 | picker.stageless_completed_line (no `✓ r`) | V::test_tc_7412_stageless_completed_has_no_chip | full |
| HLR-5972/1 | AT-5972 | V::test_at_5972_palette_legend_readme | full |
| LLR-5972.1/1 | seat.row, seat.also, seat.index_in_seat | U::test_tc_7413_one_seat_row_after_p | full |
| LLR-5972.1/2 | seat.free_before | U::test_tc_7413_r_was_free | full |
| LLR-5972.1/3 | BINDINGS r → postmortem | U::test_tc_7413_generated_binding | full |
| LLR-5972.1/4 | entry strip types r | V::test_tc_7413_the_entry_strip_types_r | full |
| LLR-5972.1/5 | seat.keymap_len_after; every other row's `also` "" | U::test_tc_7413_also_only_on_the_r_row | full |
| LLR-5972.2/1 | seat.palette_tiers['r'] | V::test_tc_7414_palette_finds_r | full |
| LLR-5972.2/2 | seat.palette_tiers['post'] | V::test_tc_7414_palette_finds_post | full |
| LLR-5972.2/3 | seat.palette_tiers['retro'] | V::test_tc_7414_palette_finds_retro | full |
| LLR-5972.2/4 | seat.palette_tiers['metricas'] | V::test_tc_7414_palette_finds_metricas | full |
| LLR-5972.2/5 | seat.palette_tiers['MÉTRICAS'] | V::test_tc_7414_palette_finds_métricas | full |
| LLR-5972.2/6 | seat.palette_tiers['cierre'] | V::test_tc_7414_palette_finds_cierre | full |
| LLR-5972.2/7 | seat.palette_tiers['lecciones'] | V::test_tc_7414_palette_finds_lecciones | full |
| LLR-5972.2/8 | seat.palette_tiers['retrospectiva'] | V::test_tc_7414_palette_finds_retrospectiva | full |
| LLR-5972.2/9 | seat.palette_tiers['plan'] (0) | V::test_tc_7414_plan_does_not_find_postmortem | full |
| LLR-5972.2/10 | seat.palette_display, palette_kanban_position | V::test_tc_7414_row_text_and_position | full |
| LLR-5972.2/11 | seat.palette_help («… or the P list») | V::test_tc_7414_help_names_the_p_list | full |
| LLR-5972.3/1 | kanban, Acme focused, post ↵ | V::test_tc_7415_palette_row_opens | full |
| LLR-5972.3/2 | kanban, stageless project | V::test_tc_7415_palette_row_refuses_like_the_key | full |
| LLR-5972.3/3 | over `P`'s list, Acme highlighted | V::test_tc_7415_palette_row_runs_the_lists_r | full |
| LLR-5972.4/1 | seat.palette_refuse_view, agenda | V::test_tc_7416_palette_refuses_in_the_agenda | full |
| LLR-5972.4/2 | seat.palette_refuse_view, chain map | V::test_tc_7416_palette_refuses_in_the_chain_map | full |
| LLR-5972.5/1 | seat.global_lines.kanban.103 | V::test_tc_7417_help_global_kanban_196x62 | full |
| LLR-5972.5/2 | seat.global_lines.kanban.69 | V::test_tc_7417_help_global_kanban_80x24 | full |
| LLR-5972.5/3 | seat.global_lines.gantt.103 | V::test_tc_7417_help_global_gantt_196x62 | full |
| LLR-5972.5/4 | seat.global_lines.gantt.69 | V::test_tc_7417_help_global_gantt_80x24 | full |
| LLR-5972.5/5 | seat.global_lines.agenda.* | V::test_tc_7417_no_r_in_the_agenda_help | full |
| LLR-5972.5/6 | seat.global_lines.swimlanes.* | V::test_tc_7417_no_r_in_the_lanes_help | full |
| LLR-5972.5/7 | seat.global_lines.focus.* | V::test_tc_7417_no_r_in_the_focus_help | full |
| LLR-5972.6/1 | seat.readme_row after seat.readme_after | U::test_tc_7418_readme_row | full |
| LLR-5972.6/2 | tests/test_keymap.py README law | test_the_readme_keybinding_table_matches_the_seat (shipped) | full |
| HLR-5973/1 | AT-5973 | V::test_at_5973_the_frame_at_three_sizes | full |
| LLR-5973.1/1 | frames.p-acme.196x62 | V::test_tc_7419_frame_rows_196x62 | full |
| LLR-5973.1/2 | frames.p-acme.194x29 | V::test_tc_7419_frame_rows_194x29 | full |
| LLR-5973.1/3 | frames.p-acme.80x24 | V::test_tc_7419_frame_rows_80x24 | full |
| LLR-5973.2/1 | frames.p-acme.196x62.cols | V::test_tc_7420_columns_p_acme_196x62 | full |
| LLR-5973.2/2 | frames.p-acme.194x29.cols | V::test_tc_7420_columns_p_acme_194x29 | full |
| LLR-5973.2/3 | frames.p-acme.80x24.cols | V::test_tc_7420_columns_p_acme_80x24 | full |
| LLR-5973.2/4 | frames.p-initech.196x62.cols | V::test_tc_7420_columns_p_initech_196x62 | full |
| LLR-5973.2/5 | frames.p-initech.194x29.cols | V::test_tc_7420_columns_p_initech_194x29 | full |
| LLR-5973.2/6 | frames.p-initech.80x24.cols | V::test_tc_7420_columns_p_initech_80x24 | full |
| LLR-5973.2/7 | variants.long_80x24.axis (cut, ends on hi) | V::test_tc_7420_a_two_year_span_ends_on_its_last_day | full |
| LLR-5973.3/1 | frames.p-acme.196x62.axis | U::test_tc_7421_axis_p_acme_196x62 | partial |
| LLR-5973.3/2 | frames.p-acme.194x29.axis | U::test_tc_7421_axis_p_acme_194x29 | partial |
| LLR-5973.3/3 | frames.p-acme.80x24.axis | U::test_tc_7421_axis_p_acme_80x24 | partial |
| LLR-5973.3/4 | frames.p-initech.196x62.axis | U::test_tc_7421_axis_p_initech_196x62 | partial |
| LLR-5973.3/5 | frames.p-initech.194x29.axis | U::test_tc_7421_axis_p_initech_194x29 | partial |
| LLR-5973.3/6 | frames.p-initech.80x24.axis | U::test_tc_7421_axis_p_initech_80x24 | partial |
| LLR-5973.3/7 | frames.p-app.196x62.axis | U::test_tc_7421_axis_p_app_196x62 | partial |
| LLR-5973.3/8 | frames.p-app.194x29.axis | U::test_tc_7421_axis_p_app_194x29 | partial |
| LLR-5973.3/9 | frames.p-app.80x24.axis | U::test_tc_7421_axis_p_app_80x24 | partial |
| LLR-5973.3/10 | frames.p-initech.194x29.axis.hi (slip value) | V::test_tc_7421_axis_holds_the_moved_stage_end | full |
| LLR-5973.3/11 | variants.slip_far_196x62.axis / .clipped | V::test_tc_7421_a_far_slip_value_leaves_the_span | full |
| LLR-5973.4/1 | frames.p-acme.196x62.ruler | V::test_tc_7422_ruler_p_acme_196x62 | full |
| LLR-5973.4/2 | frames.p-acme.194x29.ruler | V::test_tc_7422_ruler_p_acme_194x29 | full |
| LLR-5973.4/3 | frames.p-acme.80x24.ruler | V::test_tc_7422_ruler_p_acme_80x24 | full |
| LLR-5973.4/4 | frames.p-initech.196x62.ruler | V::test_tc_7422_ruler_p_initech_196x62 | full |
| LLR-5973.4/5 | frames.p-initech.194x29.ruler | V::test_tc_7422_ruler_p_initech_194x29 | full |
| LLR-5973.4/6 | frames.p-initech.80x24.ruler | V::test_tc_7422_ruler_p_initech_80x24 | full |
| LLR-5973.4/7 | variants.basis_today_196x62.ruler (no ▼) | V::test_tc_7422_ruler_no_end_mark_for_basis_today | full |
| LLR-5973.4/8 | variants.long_80x24.ruler (◂) | V::test_tc_7422_ruler_marks_the_cut_start | full |
| LLR-5973.5/1 | frames.p-acme.196x62.key_line | V::test_tc_7423_key_line_196x62 | full |
| LLR-5973.5/2 | frames.p-acme.194x29.key_line | V::test_tc_7423_key_line_194x29 | full |
| LLR-5973.5/3 | frames.p-acme.80x24.key_line | V::test_tc_7423_key_line_80x24 | full |
| LLR-5973.5/4 | key_line_80_keeps (H, o keep their words) | V::test_tc_7423_h_and_o_keep_their_words_at_80x24 | full |
| LLR-5973.5/5 | one _tick, a second later | V::test_tc_7423_the_clock_row_ticks_with_the_app | full |
| LLR-5973.6/1 | frames.p-acme.60x16 | V::test_tc_7424_60x16_paints | full |
| LLR-5973.6/2 | frames.p-acme.40x12 | V::test_tc_7424_40x12_paints | full |
| LLR-5973.6/3 | 30×12 after 40×12 (R-E4-B9-17): the narrow tier of frames.p-acme.40x12.cols, field ≥ 10 = the axis width | V::test_tc_7424_30x12_paints | full |
| LLR-5973.7/1 | glyphs (table) | U::test_tc_7425_glyph_table_one_cell | full |
| LLR-5973.7/2 | glyphs ⊇ painted, 9 frames + variants.long_80x24 | V::test_tc_7425_painted_glyphs_are_in_the_table | full |
| HLR-5974/1 | AT-5974 | V::test_at_5974_head_and_legend | full |
| LLR-5974.1/1 | frames.p-acme.196x62.head | V::test_tc_7426_head_closed_acme | full |
| LLR-5974.1/2 | frames.p-app.196x62.head | V::test_tc_7426_head_closed_app | full |
| LLR-5974.2/1 | frames.p-initech.196x62.head | V::test_tc_7427_head_open_initech | full |
| LLR-5974.3/1 | frames.p-acme.80x24.head | V::test_tc_7428_head_80x24 | full |
| LLR-5974.3/2 | frames.p-acme.60x16.head | V::test_tc_7428_head_60x16 | full |
| LLR-5974.3/3 | hostile.frames.80x24.head | V::test_tc_7428_head_hostile_80x24 | full |
| LLR-5974.4/1 | variants.head_unknown_plan_196x62 | U::test_tc_7429_head_unknown_plan | partial |
| LLR-5974.4/2 | variants.unstarted.initech_start_kept.frames.196x62 | V::test_tc_7429_not_started_start_kept_196x62 | full |
| LLR-5974.4/3 | variants.unstarted.initech_no_start.frames.196x62 | V::test_tc_7429_not_started_no_start_196x62 | full |
| LLR-5974.4/4 | variants.unstarted.initech_no_start.frames.194x29 | V::test_tc_7429_not_started_no_start_194x29 | full |
| LLR-5974.4/5 | variants.unstarted.initech_no_start.frames.80x24 (chip `—`) | V::test_tc_7429_not_started_no_start_80x24 | full |
| LLR-5974.4/6 | variants.unstarted.*.holds_none (false) | V::test_tc_7429_no_painted_row_holds_none | full |
| LLR-5974.4/7 | formats.chips.actual_only | U::test_tc_7429_chip_with_no_planned_size | partial |
| LLR-5974.5/1 | frames.p-acme.196x62.legend | V::test_tc_7430_legend_kept | full |
| LLR-5974.5/2 | frames.p-app.196x62.legend | V::test_tc_7430_legend_stored | full |
| LLR-5974.5/3 | variants.legend_mixed_196x62 | U::test_tc_7430_legend_mixed | partial |
| LLR-5974.6/1 | frames.p-acme.196x62.legend (▼ closed) | V::test_tc_7431_legend_key_196x62 | full |
| LLR-5974.6/2 | frames.p-acme.80x24.legend | V::test_tc_7431_legend_key_80x24 | full |
| LLR-5974.6/3 | frames.p-acme.60x16.legend | V::test_tc_7431_legend_key_60x16 | full |
| LLR-5974.6/4 | frames.p-app.196x62.legend (▼ last activity) | V::test_tc_7431_legend_key_last_activity | full |
| LLR-5974.6/5 | frames.p-initech.196x62.legend (no ▼) | V::test_tc_7431_legend_key_open_project | full |
| LLR-5974.6/6 | variants.basis_today_196x62.legend (no ▼) | U::test_tc_7431_legend_key_basis_today | partial |
| LLR-5974.7/1 | frames.p-app.196x62.head (last activity) | V::test_tc_7491_head_last_activity | full |
| LLR-5974.7/2 | frames.p-app.196x62.ruler (▼ at the last activity) | V::test_tc_7491_end_mark_at_the_last_activity | full |
| LLR-5974.7/3 | variants.basis_today_196x62.head | V::test_tc_7491_head_closing_day_unknown | full |
| LLR-5974.7/4 | variants.basis_today_196x62.project_row (end `—`, «to today») | V::test_tc_7491_project_row_to_today | full |
| HLR-5975/1 | AT-5975 | V::test_at_5975_plan_vs_actual | full |
| LLR-5975.1/1 | frames.p-acme.196x62.body[0] | V::test_tc_7432_project_row_p_acme_196x62 | full |
| LLR-5975.1/2 | frames.p-acme.194x29.body[0] | V::test_tc_7432_project_row_p_acme_194x29 | full |
| LLR-5975.1/3 | frames.p-acme.80x24.body[0] | V::test_tc_7432_project_row_p_acme_80x24 | full |
| LLR-5975.1/4 | frames.p-initech.196x62.body[0] | V::test_tc_7432_project_row_p_initech_196x62 | full |
| LLR-5975.1/5 | frames.p-initech.194x29.body[0] | V::test_tc_7432_project_row_p_initech_194x29 | full |
| LLR-5975.1/6 | frames.p-initech.80x24.body[0] | V::test_tc_7432_project_row_p_initech_80x24 | full |
| LLR-5975.2/1 | formats.chips.over | U::test_tc_7433_chip_over | partial |
| LLR-5975.2/2 | formats.chips.within | U::test_tc_7433_chip_within | partial |
| LLR-5975.2/3 | formats.chips.under | U::test_tc_7433_chip_under | partial |
| LLR-5975.2/4 | formats.chips.narrow_over | U::test_tc_7433_chip_narrow_over | partial |
| LLR-5975.2/5 | formats.chips.planned_only | U::test_tc_7433_chip_planned_only | partial |
| LLR-5975.2/6 | frames.p-initech.194x29.body[2] (so far) | V::test_tc_7433_active_stage_chip | full |
| LLR-5975.2/7 | formats.chips.actual_only | U::test_tc_7433_chip_actual_only | partial |
| LLR-5975.3/1 | formats.stage_past (R2's size_end as input) | U::test_tc_7434_stage_cells_past_size | partial |
| LLR-5975.3/2 | formats.stage_active | U::test_tc_7434_stage_cells_active | partial |
| LLR-5975.3/3 | formats.stage_past_no_size_end | U::test_tc_7434_stage_cells_without_size_end | partial |
| LLR-5975.3/4 | frames.p-acme.196x62.body[1] | V::test_tc_7434_stage_row_1 | full |
| LLR-5975.3/5 | frames.p-acme.196x62.body[2] | V::test_tc_7434_stage_row_2 | full |
| LLR-5975.3/6 | frames.p-acme.196x62.body[3] | V::test_tc_7434_stage_row_3 | full |
| LLR-5975.3/7 | frames.p-acme.196x62.body[4] | V::test_tc_7434_stage_row_4 | full |
| LLR-5975.3/8 | frames.p-acme.196x62.body[5] | V::test_tc_7434_stage_row_5 | full |
| LLR-5975.3/9 | r2_seam.size_end_check (R2's compilation: wd in (size_end, closed] = delta) | U::test_tc_7434_size_end_agrees_with_r2s_delta | full |
| LLR-5975.4/1 | frames.p-acme.196x62.body[1] right | V::test_tc_7435_stage_right_1 | full |
| LLR-5975.4/2 | frames.p-acme.196x62.body[2] right | V::test_tc_7435_stage_right_2 | full |
| LLR-5975.4/3 | frames.p-acme.196x62.body[3] right (`2 slips`) | V::test_tc_7435_stage_right_3 | full |
| LLR-5975.4/4 | frames.p-acme.196x62.body[4] right | V::test_tc_7435_stage_right_4 | full |
| LLR-5975.4/5 | frames.p-acme.196x62.body[5] right | V::test_tc_7435_stage_right_5 | full |
| LLR-5975.4/6 | formats.start_shift_right | U::test_tc_7435_stage_right_all_bits | partial |
| LLR-5975.4/7 | variants.tally_today.a03_s2_a09_s3 | V::test_tc_7435_tallies_by_the_tasks_stage_today | full |
| LLR-5975.4/8 | variants.tally_today.a09_left_its_stage (drops out) | V::test_tc_7435_a_task_that_left_its_stage_drops_out | full |
| HLR-5976/1 | AT-5976 | V::test_at_5976_roadblocks_and_owners | full |
| LLR-5976.1/1 | frames.p-acme.196x62.body[anchors.roadblocks] | V::test_tc_7436_roadblocks_rule_196x62 | full |
| LLR-5976.1/2 | frames.p-acme.80x24.body[anchors.roadblocks] | V::test_tc_7436_roadblocks_rule_80x24 | full |
| LLR-5976.2/1 | frames.p-acme.196x62.body[8] | V::test_tc_7437_roadblock_row_8 | full |
| LLR-5976.2/2 | frames.p-acme.196x62.body[9] | V::test_tc_7437_roadblock_row_9 | full |
| LLR-5976.2/3 | frames.p-acme.196x62.body[10] | V::test_tc_7437_roadblock_row_10 | full |
| LLR-5976.2/4 | frames.p-acme.196x62.body[11] | V::test_tc_7437_roadblock_row_11 | full |
| LLR-5976.3/1 | formats.roadblock | U::test_tc_7438_roadblock_cells | partial |
| LLR-5976.3/2 | a follow-up inside a silent span | U::test_tc_7438_followup_drawn_over_a_span | partial |
| LLR-5976.3/3 | frames.p-acme.196x62.body[8] field | V::test_tc_7438_roadblock_field_8 | full |
| LLR-5976.3/4 | frames.p-acme.196x62.body[9] field | V::test_tc_7438_roadblock_field_9 | full |
| LLR-5976.3/5 | frames.p-acme.196x62.body[10] field | V::test_tc_7438_roadblock_field_10 | full |
| LLR-5976.4/1 | frames.p-acme.196x62.body[14..16] | V::test_tc_7439_owner_rows_196x62 | full |
| LLR-5976.4/2 | frames.p-acme.80x24 owner rows | V::test_tc_7439_owner_rows_80x24 | full |
| LLR-5976.4/3 | formats.owner_bars.open14_silent3_per2_w40 | U::test_tc_7439_owner_bar | partial |
| LLR-5976.4/4 | formats.owner_bars.over_field_open90_per1_w40 | U::test_tc_7439_owner_bar_clipped | partial |
| LLR-5976.5/1 | copy.rb_empty under ROADBLOCKS (Globex) | V::test_tc_7440_no_roadblock_line | full |
| LLR-5976.5/2 | copy.rb_empty under BY OWNER (Globex) | V::test_tc_7440_no_owner_line | full |
| HLR-5977/1 | AT-5977 | V::test_at_5977_entries_by_kind | full |
| LLR-5977.1/1 | Acme rule (15 in 14 weeks) | V::test_tc_7441_entries_rule_acme | full |
| LLR-5977.1/2 | Initech rule (1 in 1 week) | V::test_tc_7441_entries_rule_one_week | full |
| LLR-5977.2/1 | frames.p-acme.196x62 kind rows | V::test_tc_7442_kind_rows_196x62 | full |
| LLR-5977.2/2 | frames.p-acme.80x24 kind rows | V::test_tc_7442_kind_rows_80x24 | full |
| LLR-5977.2/3 | variants.entries_two_heights | U::test_tc_7442_one_scale_for_every_kind | partial |
| HLR-5978/1 | AT-5978 | V::test_at_5978_added_after_the_start | full |
| LLR-5978.1/1 | Acme added rule (Summary.unforeseen / tasks) | V::test_tc_7443_added_rule_acme | full |
| LLR-5978.1/2 | App móvil added rule | V::test_tc_7443_added_rule_app | full |
| LLR-5978.2/1 | Acme added row 1 | V::test_tc_7444_added_row_1 | full |
| LLR-5978.2/2 | Acme added row 2 | V::test_tc_7444_added_row_2 | full |
| LLR-5978.2/3 | Acme added row 3 | V::test_tc_7444_added_row_3 | full |
| LLR-5978.2/4 | Acme added row 4 | V::test_tc_7444_added_row_4 | full |
| LLR-5978.3/1 | copy.added_empty (Globex) | V::test_tc_7445_no_task_added_after_the_start | full |
| HLR-5979/1 | AT-5979 | V::test_at_5979_date_slips | full |
| LLR-5979.1/1 | Acme slips rule | V::test_tc_7446_slips_rule_acme | full |
| LLR-5979.1/2 | App móvil no data + note | V::test_tc_7446_slips_no_data | full |
| LLR-5979.2/1 | formats.slip | U::test_tc_7447_slip_cells_and_right | partial |
| LLR-5979.2/2 | Acme's eleven slip rows | V::test_tc_7447_slip_rows_acme | full |
| LLR-5979.2/3 | formats.slip_far (▸ on the last cell) | U::test_tc_7447_a_far_value_is_clipped | partial |
| LLR-5979.2/4 | variants.slip_far_196x62.row | V::test_tc_7447_far_value_row | full |
| LLR-5979.2/5 | a stage-end row with no title → copy.removed_stage | V::test_tc_7447_removed_stage_words | full |
| HLR-5980/1 | AT-5980 | V::test_at_5980_phase_lead_times | full |
| LLR-5980.1/1 | frames.p-acme.196x62.body[anchors.phases] | V::test_tc_7448_phases_rule | full |
| LLR-5980.2/1 | Acme phase rows | V::test_tc_7449_phase_rows_acme | full |
| LLR-5980.2/2 | formats.phase_bars.median2_p90_3_top10_w100 | U::test_tc_7449_phase_bar | partial |
| LLR-5980.2/3 | formats.phase_bars.clipped_median20_p90_61_top10_w40 | U::test_tc_7449_phase_bar_clipped | partial |
| LLR-5980.3/1 | lead time  Doing → Done | V::test_tc_7450_lead_row_names_the_boards_phases | full |
| LLR-5980.3/2 | variants.lead_count_0_rows | U::test_tc_7450_no_lead_row_when_empty | partial |
| HLR-5981/1 | AT-5981 | V::test_at_5981_gaps_caps_foot_and_hostile_text | full |
| LLR-5981.1/1 | App móvil slips note | V::test_tc_7451_slips_note_app | full |
| LLR-5981.1/2 | Acme added note | V::test_tc_7451_added_note_acme | full |
| LLR-5981.1/3 | variants.stages_note_rows | U::test_tc_7451_stages_note_first | partial |
| LLR-5981.2/1 | hostile.frames.*.roadblock_rows / copy_examples.more_roadblocks_950 | V::test_tc_7452_roadblocks_cut_at_50 | full |
| LLR-5981.2/2 | hostile.frames.*.owner_rows / owner_last | V::test_tc_7452_owners_cut_at_50 | full |
| LLR-5981.3/1 | variants.foot.acme | V::test_tc_7453_foot_r2_records | full |
| LLR-5981.3/2 | skipped_foot (reader's 3 beside R2's 2) | V::test_tc_7453_foot_names_each_count | full |
| LLR-5981.3/3 | variants.foot.unreadable | V::test_tc_7453_foot_unreadable_history | full |
| LLR-5981.3/4 | variants.foot.hostil.line | V::test_tc_7453_foot_entries_and_left_out | full |
| LLR-5981.4/1 | hostile payload markup | V::test_tc_7454_hostile_literal_markup | full |
| LLR-5981.4/2 | hostile payload click_action | V::test_tc_7454_hostile_literal_click_action | full |
| LLR-5981.4/3 | hostile payload emoji_code | V::test_tc_7454_hostile_literal_emoji_code | full |
| LLR-5981.4/4 | hostile payload control_bytes | V::test_tc_7454_hostile_literal_control_bytes | full |
| LLR-5981.4/5 | hostile.html_payload_fields painted literally | V::test_tc_7454_hostile_html_text_literal | full |
| LLR-5981.4/6 | tests/test_markup_census.py (no new exemption; a static scan) | test_TC_404 census (shipped) | partial |
| LLR-5981.5/1 | hostile.name_head_cut | V::test_tc_7455_head_name_cut | full |
| LLR-5981.5/2 | hostile.frames.196x62.first | V::test_tc_7455_label_cut_196x62 | full |
| LLR-5981.5/3 | hostile.frames.80x24.first | V::test_tc_7455_label_cut_80x24 | full |
| HLR-5982/1 | AT-5982 | V::test_at_5982_the_keys | full |
| LLR-5982.1/1 | from the kanban | V::test_tc_7456_esc_back_to_the_kanban | full |
| LLR-5982.1/2 | from the P list | V::test_tc_7456_esc_back_to_the_list | full |
| LLR-5982.2/1 | tab ×4 → anchors.added (194x29) | V::test_tc_7457_tab_reaches_added | full |
| LLR-5982.2/2 | tab ×5 → min(anchors.slips, max_scroll) (194x29) | V::test_tc_7457_tab_reaches_date_slips_clamped | full |
| LLR-5982.2/3 | ⇧tab → max_scroll (Initech 194x29) | V::test_tc_7457_shift_tab_wraps_to_the_end | full |
| LLR-5982.2/4 | tab ×7 → 0 | V::test_tc_7457_tab_wraps_to_the_top | full |
| LLR-5982.3/1 | j → 1 | V::test_tc_7458_j_scrolls_one | full |
| LLR-5982.3/2 | k → 0 | V::test_tc_7458_k_scrolls_back | full |
| LLR-5982.3/3 | pgdn → body_rows − 2 | V::test_tc_7458_pgdn | full |
| LLR-5982.3/4 | pgup → 0 | V::test_tc_7458_pgup | full |
| LLR-5982.3/5 | j at the end keeps max_scroll | V::test_tc_7458_j_at_the_end | full |
| LLR-5982.4/1 | one wheel step | V::test_tc_7459_wheel_scrolls_the_body_only | full |
| LLR-5982.5/1 | exactly one workspace file, its name | V::test_tc_7490_h_writes_the_project_report | full |
| LLR-5982.5/2 | the toast names it, o opens it (10 s) | V::test_tc_7490_h_toast | full |
| LLR-5982.5/3 | _report_offer set | V::test_tc_7490_h_sets_the_offer | full |
| LLR-5982.6/1 | o within 10 s | V::test_tc_7461_o_opens_the_report | full |
| LLR-5982.6/2 | o after 10 s | V::test_tc_7461_o_after_the_offer_does_nothing | full |
| LLR-5982.7/1 | PermissionError | V::test_tc_7462_write_failure_notice_no_offer | full |
| LLR-5982.7/2 | E5-B9-10: a lone surrogate in an Acme task note, the real write | V::test_tc_7462_a_lone_surrogate_notice_no_offer_no_file | full |
| LLR-5982.8/1 | every key of seat.held_keys (68, parametrized) does nothing | V::test_tc_7463_every_held_seat_key_does_nothing | full |
| LLR-5982.8/2 | A (agenda) does nothing | V::test_tc_7463_seat_held_A | full |
| LLR-5982.8/3 | @ (people) does nothing | V::test_tc_7463_seat_held_at | full |
| LLR-5982.8/4 | % (classes) does nothing | V::test_tc_7463_seat_held_percent | full |
| LLR-5982.8/5 | N (added list) does nothing | V::test_tc_7463_seat_held_N | full |
| LLR-5982.8/6 | n (capture) does nothing | V::test_tc_7463_seat_held_n | full |
| LLR-5982.8/7 | q quits | V::test_tc_7463_q_quits | full |
| LLR-5982.8/8 | palette rows A, n, r → refuse_screen (seat.palette_refuse_screen) | V::test_tc_7463_palette_refuses_over_the_postmortem | full |
| LLR-5982.8/9 | palette rows H, o, ? → seat.palette_own | V::test_tc_7463_palette_names_the_postmortems_own_keys | full |
| LLR-5982.9/1 | `?` at 196×62 → keys_window | V::test_tc_7492_question_mark_shows_the_keys_196x62 | full |
| LLR-5982.9/2 | `?` at 80×24 → keys_window | V::test_tc_7492_question_mark_shows_the_keys_80x24 | full |
| LLR-5982.9/3 | `?` again → back, scroll kept | V::test_tc_7492_question_mark_closes_the_window | full |
| LLR-5982.9/4 | `esc`, `q` close it the same way | V::test_tc_7492_esc_and_q_close_the_window | full |
| HLR-5983/1 | AT-5983 | V::test_at_5983_cost_date_colour | full |
| LLR-5983.1/1 | perf.open_seconds, Linux | V::test_tc_7464_open_within_bound | full |
| LLR-5983.1/2 | perf.open_seconds, windows-latest | test_tc_7464_open_within_bound (CI windows-latest) | full |
| LLR-5983.2/1 | resize repaint within perf.paint_seconds | V::test_tc_7465_resize_repaint_within_bound | full |
| LLR-5983.2/2 | no read, no compile on repaint | V::test_tc_7465_repaint_reads_and_compiles_nothing | full |
| LLR-5983.3/1 | Sat Dec 19 | V::test_tc_7466_date_change_compiles_again | full |
| LLR-5983.4/1 | accent_roles, p-acme 196x62 | V::test_tc_7467_accent_only_today_p_acme_196x62 | full |
| LLR-5983.4/2 | accent_roles, p-acme 194x29 | V::test_tc_7467_accent_only_today_p_acme_194x29 | full |
| LLR-5983.4/3 | accent_roles, p-acme 80x24 | V::test_tc_7467_accent_only_today_p_acme_80x24 | full |
| LLR-5983.4/4 | accent_roles, p-initech 196x62 | V::test_tc_7467_accent_only_today_p_initech_196x62 | full |
| LLR-5983.4/5 | accent_roles, p-initech 194x29 | V::test_tc_7467_accent_only_today_p_initech_194x29 | full |
| LLR-5983.4/6 | accent_roles, p-initech 80x24 | V::test_tc_7467_accent_only_today_p_initech_80x24 | full |
| LLR-5983.5/1 | tones.actual | V::test_tc_7468_tone_actual | full |
| LLR-5983.5/2 | tones.past | V::test_tc_7468_tone_past | full |
| LLR-5983.5/3 | tones.rb_opened | V::test_tc_7468_tone_rb_opened | full |
| LLR-5983.5/4 | tones.rb_resolved | V::test_tc_7468_tone_rb_resolved | full |
| LLR-5983.5/5 | tones.slip_first | V::test_tc_7468_tone_slip_first | full |
| LLR-5983.5/6 | tones.slip_last | V::test_tc_7468_tone_slip_last | full |
| LLR-5983.5/7 | tones.legend_plan_stored | V::test_tc_7468_tone_legend_plan_stored | full |
| LLR-5983.5/8 | tones.picker_chip | V::test_tc_7468_tone_picker_chip | full |
| LLR-5983.6/1 | E5-B9-7: copy_examples.refuse_failed_value; Sat Dec 19 | V::test_tc_e5_b9_7_a_raising_recompile_keeps_the_postmortem | full |

## Counts

Case rows for 85 requirements (14 HLR, 71 LLR); every requirement has at least one row.
TC-7400..TC-7468 (less TC-7460, moved to R3b) and TC-7490..TC-7492 are the LLRs' test ids,
AT-5970..AT-5983 the HLRs'.

E5 fix pass (`00-e5-rulings.md`): +4 rows — LLR-5973.6/3 (R-E4-B9-17), LLR-5982.7/2 (E5-B9-10),
LLR-5983.6/1 (E5-B9-7, the new LLR: 86 requirements, 72 LLR), and the inspection row
`E5-B9-11/1 | — | U::test_tc_e5_b9_11_one_cut_helper_and_no_dead_ctx_field | inspection`
(no behaviour change).
