# E4 test hand-back — incG4 (batch 2026-12-17-batch-03)

Tester (E4) · worktree `taskboard-wt/g4-test` on the BASE tree `597412a` (incG1 + incG2
merged, no incG4 code) · cases `02-test-cases-G4.md` · no git state changed, no other
worktree touched, every `taskboard` import under a throwaway `HOME`.

## What was written

- New: `tests/followup_present_fixture.py` (shared seams; Fixture G / P and every other input
  extracted with `ast` from the committed examples script; frozen TODAY; `no_clipboard`;
  `expected_hint` = the shipped first-fits rule over the committed amended wordings),
  `tests/present_entries_shipped.json` (shipped frames + key pairs, written ONCE on base by
  `python tests/followup_present_fixture.py --write-shipped`, which refuses a tree whose
  `render_present` takes `entries`), `tests/test_followup_notice.py` (20 tests, 21 nodes),
  `tests/test_present_entries_views.py` (16, 32), `tests/test_present_entries_keys.py` (10, 14),
  `tests/test_present_entries_deck.py` (9, 9) — 55 tests, 76 nodes.
- Re-baselined (the requirements' list only; values computed from `examples.json`, never
  retyped): `test_present_views_app.py` TC-1808, `test_present_polish.py` TC-2002 + AT-2002,
  `test_present_hide.py` TC-1604, `test_present_all.py` AT-2104 + TC-2104 ×2,
  `test_present_html_export.py` TC-4763 + TC-4764, `test_present_narrow.py` TC-1904
  (WORDINGS/THRESHOLDS = `hints.narrow_rebaseline`), `test_present_milestone_row.py` TC-4926 with
  `tests/milestone_row_present_base.json` (`bindings` + `keys_lines`, the row after `u`).
  `test_present_backlog_round.py` needed no change (it reads the seat).

## trace_check (run from the repository root)

```
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --tests tests --ids "US-5704" "HLR-573*" "LLR-573*" "AT-573*" "TC-642*" "TC-643*" "TC-644*" "TC-645*" "TC-646*"
trace_check: 45 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

## RED on base — the new test files

```
$ HOME=$(mktemp -d) python -c 'import taskboard; print(taskboard.__file__)'  # cwd: /home/javierg/github/taskboard-wt/g4-test (BASE tree, 597412a)
/home/javierg/github/taskboard-wt/g4-test/taskboard/__init__.py
$ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider -rA tests/test_followup_notice.py tests/test_present_entries_views.py tests/test_present_entries_keys.py tests/test_present_entries_deck.py
PASSED test_present_entries_deck.py::test_LLR_5737_3_the_H_deck_dict_carries_no_entries
FAILED test_followup_notice.py::test_TC_6424_LLR_5732_1_plural_title_and_footer
FAILED test_followup_notice.py::test_TC_6425_LLR_5732_2_line_format_and_owner_text
FAILED test_followup_notice.py::test_TC_6426_LLR_5732_3_order_is_lanes_then_projects_then_entries
FAILED test_followup_notice.py::test_TC_6428_TC_6429_LLR_5733_2_3_bad_boards_named_before_the_footer
FAILED test_followup_notice.py::test_TC_6464_LLR_5733_2_only_bad_boards_give_no_notice
FAILED test_followup_notice.py::test_TC_6430_LLR_5733_4_eight_rows_then_the_elision
FAILED test_followup_notice.py::test_TC_6431_LLR_5733_5_lines_cut_to_the_toast_content_width
FAILED test_followup_notice.py::test_TC_6450_LLR_5738_3_control_characters_flattened_in_a_notice_line
FAILED test_followup_notice.py::test_TC_6452_LLR_5738_5_hostile_stored_entries_never_raise
FAILED test_followup_notice.py::test_TC_6460_TC_6427_TC_6429_LLR_5733_1_the_quiet_read_writes_nothing
FAILED test_followup_notice.py::test_TC_6465_LLR_5733_3_a_locked_board_is_unreadable_not_missing
FAILED test_followup_notice.py::test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount
FAILED test_followup_notice.py::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home
FAILED test_followup_notice.py::test_TC_6423_AT_5731_LLR_5731_3_once_per_application_start
FAILED test_followup_notice.py::test_TC_6455_LLR_5739_3_no_silent_roadblock_no_notice
FAILED test_followup_notice.py::test_AT_5732_the_notice_at_start_equals_the_examples[196]
FAILED test_followup_notice.py::test_AT_5732_the_notice_at_start_equals_the_examples[80]
FAILED test_followup_notice.py::test_TC_6464_AT_5732_only_bad_boards_show_no_toast_and_write_nothing
FAILED test_followup_notice.py::test_TC_6427_AT_5733_the_start_reads_every_board_without_a_write
FAILED test_followup_notice.py::test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched
FAILED test_followup_notice.py::test_TC_6452_AT_5733_a_hostile_board_does_not_stop_the_start
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[196-gantt]
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[196-split]
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[194-gantt]
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[194-split]
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[118-gantt]
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[118-split]
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[80-gantt]
FAILED test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[80-split]
FAILED test_present_entries_views.py::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline[196]
FAILED test_present_entries_views.py::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline[194]
FAILED test_present_entries_views.py::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline[118]
FAILED test_present_entries_views.py::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline[80]
FAILED test_present_entries_views.py::test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails
FAILED test_present_entries_views.py::test_TC_6439_LLR_5735_3_the_no_follow_up_token_is_reverse_over_only_when_whole
FAILED test_present_entries_views.py::test_TC_6440_LLR_5735_4_order_and_scope
FAILED test_present_entries_views.py::test_TC_6441_TC_6451_LLR_5735_5_LLR_5738_4_wide_rows_cut_on_a_glyph_boundary[80]
FAILED test_present_entries_views.py::test_TC_6441_TC_6451_LLR_5735_5_LLR_5738_4_wide_rows_cut_on_a_glyph_boundary[118]
FAILED test_present_entries_views.py::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width[196]
FAILED test_present_entries_views.py::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width[194]
FAILED test_present_entries_views.py::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width[118]
FAILED test_present_entries_views.py::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width[80]
FAILED test_present_entries_views.py::test_LLR_5735_2_view_3_at_a_small_height_keeps_a_whole_frame[10-80]
FAILED test_present_entries_views.py::test_LLR_5735_2_view_3_at_a_small_height_keeps_a_whole_frame[8-118]
FAILED test_present_entries_views.py::test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame[118-29]
FAILED test_present_entries_views.py::test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame[80-23]
FAILED test_present_entries_views.py::test_TC_6443_LLR_5736_2_entries_are_no_cursor_stops
FAILED test_present_entries_views.py::test_TC_6443_AT_5736_the_toggle_keeps_the_cursor_and_the_board
FAILED test_present_entries_views.py::test_AT_5735_AT_5736_the_frames_through_the_pilot
FAILED test_present_entries_views.py::test_TC_6449_LLR_5738_2_markup_in_board_text_is_painted_literally
FAILED test_present_entries_views.py::test_TC_6462_LLR_5738_2_backslashes_paint_exactly_at_every_width
FAILED test_present_entries_views.py::test_TC_6450_LLR_5738_3_controls_flattened_in_a_row
FAILED test_present_entries_views.py::test_TC_6452_LLR_5738_5_hostile_entries_draw_only_the_valid_ones_clipped
FAILED test_present_entries_keys.py::test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E
FAILED test_present_entries_keys.py::test_TC_6453_LLR_5739_1_every_shipped_key_kept_and_no_app_key_added
FAILED test_present_entries_keys.py::test_TC_6434_LLR_5734_3_the_keys_window_lists_the_row_live_in_every_view[gantt]
FAILED test_present_entries_keys.py::test_TC_6434_LLR_5734_3_the_keys_window_lists_the_row_live_in_every_view[split]
FAILED test_present_entries_keys.py::test_TC_6434_LLR_5734_3_the_keys_window_lists_the_row_live_in_every_view[all]
FAILED test_present_entries_keys.py::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key[gantt]
FAILED test_present_entries_keys.py::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key[split]
FAILED test_present_entries_keys.py::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key[all]
FAILED test_present_entries_keys.py::test_TC_6432_AT_5734_LLR_5734_1_e_and_E_toggle_without_a_write
FAILED test_present_entries_keys.py::test_TC_6432_LLR_5734_1_e_resets_the_split_scroll
FAILED test_present_entries_keys.py::test_TC_6433_LLR_5734_2_the_state_lives_for_one_presentation
FAILED test_present_entries_keys.py::test_AT_5734_the_keys_window_and_the_hints_through_the_pilot
FAILED test_present_entries_keys.py::test_TC_6454_LLR_5739_2_the_parser_keeps_e_and_E_as_printable_letters
FAILED test_present_entries_keys.py::test_TC_6459_AT_5739_LLR_5739_2_parsed_letters_toggle_in_the_app
FAILED test_present_entries_deck.py::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows
FAILED test_present_entries_deck.py::test_TC_6448_TC_6458_LLR_5738_1_a_hostile_row_is_escaped
FAILED test_present_entries_deck.py::test_TC_6450_LLR_5738_3_a_control_row_in_the_deck_is_one_line
FAILED test_present_entries_deck.py::test_TC_6444_AT_5737_LLR_5737_1_x_with_entries_shown
FAILED test_present_entries_deck.py::test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden
FAILED test_present_entries_deck.py::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope
FAILED test_present_entries_deck.py::test_TC_6447_AT_5737_LLR_5737_4_empty_slides_and_the_write_error
FAILED test_present_entries_deck.py::test_TC_6448_AT_5738_the_hostile_deck_holds_no_raw_markup
75 failed, 1 passed in 8.60s
```

RED reasons (on base, counted): `render_present takes no `entries`` 21 · `render_present_all
takes no `entries`` 7 · `taskboard.app.followup_notice_lines does not exist` 9 ·
`taskboard.views.present_entries_data does not exist` 3 · `taskboard.app.notice_lanes does
not exist` 3 · `taskboard.app.read_board_quiet does not exist` 2 · `present_entry_row` /
`present_entries_block` missing 2 · no follow-up Toast (`[] == [(title, message)]`, `0 == 1`) 8 ·
no `e E` row in `?` / hint without `e entries` 6 · no LOG block (`None is not None`) 4 ·
deck without `Entries` 3 · binding set without `e`/`E` 2. Where a seam is new the RED is a
missing seam (rule 5: an import error proves nothing alone); every pilot case is RED on the
missing behaviour itself (no Toast, no block, no row, no heading).
GREEN on base by nature (a no-change guard): `test_LLR_5737_3_the_H_deck_dict_carries_no_entries`.

## RED on base — the re-baselined tests

```
$ HOME=$(mktemp -d) python -c 'import taskboard; print(taskboard.__file__)'  # cwd: /home/javierg/github/taskboard-wt/g4-test (BASE tree)
/home/javierg/github/taskboard-wt/g4-test/taskboard/__init__.py
$ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider -rA <the re-baselined tests>
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-36-0]
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-36-2]
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-60-2]
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-36-0]
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-36-2]
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-60-2]
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-36-0]
PASSED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-36-2]
FAILED test_present_views_app.py::test_TC_1808_the_hint_row_per_view[118]
FAILED test_present_views_app.py::test_TC_1808_the_hint_row_per_view[100]
FAILED test_present_views_app.py::test_TC_1808_the_hint_row_per_view[99]
FAILED test_present_views_app.py::test_TC_1808_the_hint_row_per_view[96]
FAILED test_present_views_app.py::test_TC_1808_the_hint_row_per_view[80]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[gantt-0]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[gantt-1]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[gantt-3]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[gantt-10]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[split-0]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[split-1]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[split-3]
FAILED test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short[split-10]
FAILED test_present_polish.py::test_AT_2002_the_80_column_hint_names_next_and_show_all
FAILED test_present_hide.py::test_TC_1604_the_hint_row_carries_the_keys_and_the_count[size0]
FAILED test_present_hide.py::test_TC_1604_the_hint_row_carries_the_keys_and_the_count[size1]
FAILED test_present_all.py::test_AT_2104_three_views_one_cursor
FAILED test_present_all.py::test_TC_2104_view_3s_hint_takes_the_first_wording_that_fits
FAILED test_present_all.py::test_TC_2104_the_view_names_and_the_u_tail_in_views_1_2
FAILED test_present_html_export.py::test_TC_4763_LLR_4506_3_present_bindings_are_base_plus_only_o
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-130-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-130-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-118-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-118-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-100-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-100-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-80-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-80-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-60-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[0-60-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-130-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-130-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-118-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-118-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-100-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-100-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-80-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-80-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[1-60-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-130-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-130-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-118-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-118-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-100-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-100-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-80-0]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-80-2]
FAILED test_present_html_export.py::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base[2-60-0]
FAILED test_present_narrow.py::test_TC_1904_the_hint_takes_the_first_wording_that_fits
FAILED test_present_milestone_row.py::test_TC_4926_LLR_4653_6_the_keys_and_the_window_are_base
50 failed, 8 passed in 12.22s
```

The 8 passing on base are the rows where the amended wording equals the shipped one (`esc`
at 36, and the `esc` row at 60 with 2 hidden).

## Law guards on base (with the new files present)

```
$ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
73 passed in 111.88s (0:01:51)
```

## Oracle check (scratch, NOT evidence of the product)

A throwaway mirror of the graph (`/tmp/g4scratch/g4mirror.py`, a pytest plugin, never in
the repository) was loaded over base to prove the tests CAN go GREEN: new files + every
re-baselined file → 449 passed, 4 failed — `TC-4752[80-gantt|80-kanban]` (fail on base
already, G-7), `test_LLR_5735_2_view_3_at_a_small_height_keeps_a_whole_frame[8-118]` (the
mirror appends the block and lets `_all_fit` cut it, which covers the App móvil head — the
design the proposal in G-2 rejects), and TC-2104's 118-column label check (fixed: F-4).
It also found that `tests/test_lens_drawn.py` TC-6042, TC-6054, TC-6060 break (G-1).

## Findings

- F-1 LLR-5732.1 says the footer is the last line "in every width set"; at 80 columns
  `notice.80.lines[-1]` is the footer CUT (`… every board sho…`). The test follows the example.
- F-2 `entries.tails.next_bad`: incG2's shipped reader (`entries._iso`) already reads the
  stored `next: "2026-13-45"` as None, so incG4 never sees an unparsable `Roadblock.next`;
  the tail (` · @luis`) matches, the example's `next` value does not reach the product.
- F-3 (E3-G4-9) the small-height rule is proposed in `02-test-cases-G4.md`: the block gives
  way first; no project row is pushed off or covered because of it.
- F-4 view 3 at 118 columns with ≥1 hidden item now takes the compact hint (no `␣ hide` /
  `enter fold` labels): TC-2104's 118-column label clause holds only with nothing hidden.
- F-5 `examples/compute_examples.py` self-checks against the THRESHOLDS literal of
  `tests/test_present_narrow.py`, which this re-baseline replaces (and incG4 changes the
  shipped `_keys_hint`): the script cannot be re-run unchanged after this increment.
- F-6 the implementer's brief names app.py / views.py / report_deck.py only, while §7 unit 10
  and LLR-5734.5 put the `e E` row in `keymap.PRESENT_KEYS` (4th file, Q11): the tests follow
  the requirements (TC-6436, TC-6453, TC-4926 golden).

## Open gaps (one line each)

- G-1 `tests/test_lens_drawn.py` TC-6042 / TC-6054 / TC-6060 (batch-5 presentation hint
  goldens and the `present_bindings` list) break when incG4 lands and are not on the
  re-baseline list: conductor ruling needed.
- G-2 LLR-5735.2 small-height rule not pinned in the requirements/graph; the test encodes F-3.
- G-3 LLR-5735.4 "projects outside the lens" — no lens case written.
- G-4 LLR-5739.1 key baseline compared with base, incG3's `<`/`>` set aside by key name; the key
  bar text is not compared — re-check on the merged incG1–incG3 tree.
- G-5 LLR-5739.2 Windows: the XTermParser + driver path runs; the win32 `EventMonitor` does
  not (no Windows runtime) — CI item.
- G-6 LLR-5739.3 (`H` deck, home flow, start-up modals, status line unchanged) rests on the
  shipped suites, not run here (owner's scope rule).
- G-7 `tests/test_present_html_export.py::test_TC_4752_…[80-gantt|80-kanban]` fail on base
  already (pre-existing, not incG4).
- G-8 LLR-5733.3 locked folder: skipped off POSIX and as root; the Windows ACL / locked-drive
  check is a CI item (E3-G4-10).
