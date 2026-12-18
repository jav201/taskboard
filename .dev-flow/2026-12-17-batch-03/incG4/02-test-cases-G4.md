# Test cases — incG4 (batch 2026-12-17-batch-03) — follow-up notice at start, entries in `R` and its deck

Group G4 · E4 tester · requirements `01-requirements.md` (45: HLR-5731..5739, 36 LLR) ·
examples `examples/examples.json` · graph `graph-proto-G4.cw.md` · interfaces `../interfaces.md`.

**Test files** (new): `tests/test_followup_notice.py`, `tests/test_present_entries_views.py`,
`tests/test_present_entries_keys.py`, `tests/test_present_entries_deck.py`; shared seams
`tests/followup_present_fixture.py`; the shipped oracle `tests/present_entries_shipped.json`
(frames and key pairs computed once on the BASE tree by
`python tests/followup_present_fixture.py --write-shipped`, which refuses a tree whose
`render_present` takes `entries`). **Re-baselined** (the requirements' list only): see the
last section.

**Rules kept.** Every expected value is read from `examples.json` or computed in the test
(the hint first-fits rule over the committed wordings; a notice line's cut with `views.clip`);
the fixture INPUTS (Fixture G, Fixture P, hostile/control/wide/backslash projects, the
10-roadblock and long rows, the deep probe boards) are extracted from the committed examples
script with `ast`; the tasks are the fixture's own inputs (the examples hold none). New
seams are reached lazily inside each test (`need`, `takes_entries`), so the files collect on
base and every node fails RED alone. TODAY is frozen to `examples.json` `today`. No real
clipboard (`no_clipboard`), no network, `Path.home()` is the conftest's temporary folder.

Status: **full** = the product produces what is asserted through its own route (the pure
seam the graph wires into the route counts; the pilot cases drive real keys); **partial** =
see the reason in the row.

## Case table

`<requirement>/<n> | example id | test | full or partial`

### HLR-5731 — the notice at start: when, once, never under the home

| case | example | test | status |
|---|---|---|---|
| HLR-5731/1 | `notice.196` via AT-5731 | `test_followup_notice.py::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home` | full |
| LLR-5731.1/1 | `notice.title_two`, `notice.196.message` (Fixture G after `enter`) | `test_followup_notice.py::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home`, `test_AT_5732_the_notice_at_start_equals_the_examples[196]` | full |
| LLR-5731.1/2 | no silent roadblock → no Toast | `test_followup_notice.py::test_TC_6455_LLR_5739_3_no_silent_roadblock_no_notice`, `test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount` (2nd app) | full |
| LLR-5731.1/3 | `notice.one` at mount (single board) | `test_followup_notice.py::test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount` | full |
| LLR-5731.2/1 | home pushed → no follow-up Toast | `test_followup_notice.py::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home` | full |
| LLR-5731.2/2 | `_notify_followups` / `notice_lanes` not called until `enter` | `test_followup_notice.py::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home` | full |
| LLR-5731.2/3 | `B` later → no second Toast | `test_followup_notice.py::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home` | full |
| LLR-5731.3/1 | switch Comercial → Operación → Desarrollo: one Toast | `test_followup_notice.py::test_TC_6423_AT_5731_LLR_5731_3_once_per_application_start` | full |

### HLR-5732 — the notice's text, owner text and order

| case | example | test | status |
|---|---|---|---|
| HLR-5732/1 | `notice.<w>.message` at 196 and 80 | `test_followup_notice.py::test_AT_5732_the_notice_at_start_equals_the_examples` | full |
| LLR-5732.1/1 | `notice.title_two` | `test_followup_notice.py::test_TC_6424_LLR_5732_1_plural_title_and_footer` | full |
| LLR-5732.1/2 | `notice.title_one`, `notice.one` | `test_followup_notice.py::test_TC_6424_LLR_5732_1_plural_title_and_footer` | full |
| LLR-5732.1/3 | `notice.footer` last (cut as `notice.<w>.lines[-1]`) | `test_followup_notice.py::test_TC_6424_LLR_5732_1_plural_title_and_footer` | full |
| LLR-5732.2/1 | `notice.sources.silent[0]` `@maria`, `notice.<w>.lines[0]` | `test_followup_notice.py::test_TC_6425_LLR_5732_2_line_format_and_owner_text` | full |
| LLR-5732.2/2 | `notice.sources.silent[1]` `sin responsable` (`entries.owner_none`) | `test_followup_notice.py::test_TC_6425_LLR_5732_2_line_format_and_owner_text` | full |
| LLR-5732.3/1 | `notice.sources.silent` order; swapped lanes swap it | `test_followup_notice.py::test_TC_6426_LLR_5732_3_order_is_lanes_then_projects_then_entries` | full |

### HLR-5733 — every active board read without a write; bad boards named; cap; cut

| case | example | test | status |
|---|---|---|---|
| HLR-5733/1 | AT-5733: bytes unchanged, bad boards named (R-E5-8: through the home, the notice's read) | `test_followup_notice.py::test_TC_6427_AT_5733_the_start_reads_every_board_without_a_write`, `test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched`, `test_TC_6427_AT_5733_through_the_home_the_notice_read_writes_nothing` | full |
| LLR-5733.1/1 | `notice.readonly.states`, `new_files []`, `deep40_*` | `test_followup_notice.py::test_TC_6460_TC_6427_TC_6429_LLR_5733_1_the_quiet_read_writes_nothing` | full |
| LLR-5733.1/2 | Fixture G start: every file + `boards.json` byte/mtime-identical, no Legal file | `test_followup_notice.py::test_TC_6427_AT_5733_the_start_reads_every_board_without_a_write` | full |
| LLR-5733.1/3 | 1,000-deep board in the app (`--open` start): `file unreadable`, no `.corrupt` | `test_followup_notice.py::test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched` | full |
| LLR-5733.1/4 | R-E5-8: start through the home: no write after `↵`; the home's `.corrupt` backup the only added file | `test_followup_notice.py::test_TC_6427_AT_5733_through_the_home_the_notice_read_writes_nothing` | full |
| LLR-5733.2/1 | `notice.unreadable.missing` after the roadblocks, before the footer | `test_followup_notice.py::test_TC_6428_TC_6429_LLR_5733_2_3_bad_boards_named_before_the_footer` | full |
| LLR-5733.2/2 | `notice.only_bad` (count 0, no Toast, nothing written) | `test_followup_notice.py::test_TC_6464_LLR_5733_2_only_bad_boards_give_no_notice`, `test_TC_6464_AT_5732_only_bad_boards_show_no_toast_and_write_nothing` | full |
| LLR-5733.2/3 | `notice.readonly.states["legal.json"]` `file missing` | `test_followup_notice.py::test_TC_6460_TC_6427_TC_6429_LLR_5733_1_the_quiet_read_writes_nothing` | full |
| LLR-5733.3/1 | `notice.unreadable.unreadable` (Calidad) beside Legal | `test_followup_notice.py::test_TC_6428_TC_6429_LLR_5733_2_3_bad_boards_named_before_the_footer` | full |
| LLR-5733.3/2 | `calidad.json`, `array.json` → `file unreadable` | `test_followup_notice.py::test_TC_6460_TC_6427_TC_6429_LLR_5733_1_the_quiet_read_writes_nothing` | full |
| LLR-5733.3/3 | `notice.readonly.locked_state`, `locked_path_exists_says` | `test_followup_notice.py::test_TC_6465_LLR_5733_3_a_locked_board_is_unreadable_not_missing` | full (POSIX non-root only; skipped elsewhere) |
| LLR-5733.3/4 | locked board named in the app's notice, never `file missing` | `test_followup_notice.py::test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched` | partial — the line name is the test's own registry name (no example row) |
| LLR-5733.4/1 | `notice.many` (`… +2 more`) | `test_followup_notice.py::test_TC_6430_LLR_5733_4_eight_rows_then_the_elision` | full |
| LLR-5733.5/1 | `toast.content_width`, `notice.<w>.lines` ×4 | `test_followup_notice.py::test_TC_6431_LLR_5733_5_lines_cut_to_the_toast_content_width` | full |
| LLR-5733.5/2 | `notice.long.<w>.lines` ×4 | `test_followup_notice.py::test_TC_6431_LLR_5733_5_lines_cut_to_the_toast_content_width` | full |
| LLR-5733.5/3 | `toast.content_width`, `notice.<w>.lines` ×4 against the painted Toast (196×62, 194×29, 118×30, 80×24; R-BE-2) | `test_followup_notice.py::test_TC_6431_LLR_5733_5_each_cut_line_fits_the_painted_toast[size]` | full |
| LLR-5733.6/1 | FIFO: `locked_state` within 2 s, never opened (R-E5-7) | `test_followup_notice.py::test_TC_6466_LLR_5733_6_a_path_that_is_not_a_regular_file_is_never_opened` | full (the FIFO part runs where `os.mkfifo` exists) |
| LLR-5733.6/2 | a folder and `/dev/null`: `locked_state`, never opened | `test_followup_notice.py::test_TC_6466_LLR_5733_6_a_path_that_is_not_a_regular_file_is_never_opened` | full |
| LLR-5733.6/3 | a regular board reads `""`; an absent path `file missing` | `test_followup_notice.py::test_TC_6466_LLR_5733_6_a_path_that_is_not_a_regular_file_is_never_opened` | full |

### HLR-5734 — `e` / `E` in the presentation

| case | example | test | status |
|---|---|---|---|
| HLR-5734/1 | AT-5734: `?`, hints 118/80, toggle | `test_present_entries_keys.py::test_AT_5734_the_keys_window_and_the_hints_through_the_pilot`, `test_TC_6432_AT_5734_LLR_5734_1_e_and_E_toggle_without_a_write` | full |
| LLR-5734.1/1 | `entries.views.118.block` hidden/shown by `e`,`e`,`E`,`E` | `test_present_entries_keys.py::test_TC_6432_AT_5734_LLR_5734_1_e_and_E_toggle_without_a_write` | full |
| LLR-5734.1/2 | board bytes unchanged | `test_present_entries_keys.py::test_TC_6432_AT_5734_LLR_5734_1_e_and_E_toggle_without_a_write` | full |
| LLR-5734.1/3 | 30 columns: narrow frame unchanged by `e` | `test_present_entries_keys.py::test_TC_6432_AT_5734_LLR_5734_1_e_and_E_toggle_without_a_write` | full |
| LLR-5734.1/4 | view 2 scrolled: `e` → `_scroll` 0, frame from the notes' top | `test_present_entries_keys.py::test_TC_6432_LLR_5734_1_e_resets_the_split_scroll` | full |
| LLR-5734.2/1 | hidden kept through `2`,`3`,`1`,`tab`,`shift+tab` | `test_present_entries_keys.py::test_TC_6433_LLR_5734_2_the_state_lives_for_one_presentation` | full |
| LLR-5734.2/2 | `esc` + `R` → shown again; no board field | `test_present_entries_keys.py::test_TC_6433_LLR_5734_2_the_state_lives_for_one_presentation` | full |
| LLR-5734.3/1 | `  e E       show / hide the entries` once, key style, every view | `test_present_entries_keys.py::test_TC_6434_LLR_5734_3_the_keys_window_lists_the_row_live_in_every_view` | full |
| LLR-5734.3/2 | `keys.present_key_rows_before` all still listed | `test_present_entries_keys.py::test_TC_6434_LLR_5734_3_the_keys_window_lists_the_row_live_in_every_view` | full |
| LLR-5734.4/1 | `hints.<view>.<w>.plain` ×12 | `test_present_entries_keys.py::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key` | full |
| LLR-5734.4/2 | below 36: `esc leave`; 36–200 first-fits over the amended wordings | `test_present_entries_keys.py::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key` | full |
| LLR-5734.5/1 | `keys.new` = `keys.free`, the one row's fields | `test_present_entries_keys.py::test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E` | full |
| LLR-5734.5/2 | `present_bindings()` = seat + `e`/`E`, all priority | `test_present_entries_keys.py::test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E` | full |

### HLR-5735 — the entries in views 1/2/3

| case | example | test | status |
|---|---|---|---|
| HLR-5735/1 | AT-5735 through the pilot | `test_present_entries_views.py::test_AT_5735_AT_5736_the_frames_through_the_pilot` | full |
| LLR-5735.1/1 | `entries.views.<w>.block` under the `─` separator, views 1 and 2, ×4 widths | `test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator` | full |
| LLR-5735.1/2 | `entries.views.80.block` (clipped rows) | `test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[80-*]` | full |
| LLR-5735.1/3 | `entries.views.<w>.rule`, `.elision` | `test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator` | full |
| LLR-5735.2/1 | `entries.view3.<w>.timeline_width` | `test_present_entries_views.py::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline` | full |
| LLR-5735.2/2 | `entries.view3.<w>.block` after the last project, rail untouched | `test_present_entries_views.py::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline` | full |
| LLR-5735.2/3 | 118×30: no `+N more rows not shown` over a block line | `test_present_entries_views.py::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline[118]` | full |
| LLR-5735.2/4 | E3-G4-9: 80×10, 118×8, two projects, 7-line block | `test_present_entries_views.py::test_LLR_5735_2_view_3_at_a_small_height_keeps_a_whole_frame` | partial — the rule is this tester's proposal (see "E3-G4-9" below), not yet in LLR-5735.2 |
| LLR-5735.3/1 | `entries.portal_rows`, `entries.sample_rows`, `entries.glyphs` | `test_present_entries_views.py::test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails` | full |
| LLR-5735.3/2 | `@maria · NO FOLLOW-UP · 2d` (`sample_rows.roadblock_silent`) | `test_present_entries_views.py::test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails` | full |
| LLR-5735.3/3 | `entries.tails.next_date` (` · @luis · next Dec 18`) | `test_present_entries_views.py::test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails` | full |
| LLR-5735.3/4 | `sin responsable · NO FOLLOW-UP · 3d` (Soporte, `notice.sources.silent[1]`) | `test_present_entries_views.py::test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails` | full |
| LLR-5735.3/5 | `entries.tails.next_none` | `test_present_entries_views.py::test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails` | full |
| LLR-5735.3/6 | `entries.tails.next_bad` (` · @luis`, `raised` null) | `test_present_entries_views.py::test_TC_6439_TC_6463_LLR_5735_3_glyphs_and_tails` | partial — incG2's shipped reader already reads `2026-13-45` as None, so incG4's own unparsable branch is never reached (finding F-2) |
| LLR-5735.3/7 | uncut `NO FOLLOW-UP · 2d` in one reverse `over` span at 118 | `test_present_entries_views.py::test_TC_6439_LLR_5735_3_the_no_follow_up_token_is_reverse_over_only_when_whole` | full |
| LLR-5735.3/8 | `entries.views.80.block[5]` cut: no reverse span | `test_present_entries_views.py::test_TC_6439_LLR_5735_3_the_no_follow_up_token_is_reverse_over_only_when_whole` | full |
| LLR-5735.4/1 | `entries.views.118.block[1:6]` order (Portal only) | `test_present_entries_views.py::test_TC_6440_LLR_5735_4_order_and_scope` | full |
| LLR-5735.4/2 | first-visible fallback draws the same block | `test_present_entries_views.py::test_TC_6440_LLR_5735_4_order_and_scope` | full |
| LLR-5735.4/3 | `entries.view3.118.block[1:]` (Portal then App móvil) | `test_present_entries_views.py::test_TC_6440_LLR_5735_4_order_and_scope` | full |
| LLR-5735.4/4 | App móvil hidden → its rows gone | `test_present_entries_views.py::test_TC_6440_LLR_5735_4_order_and_scope` | full |
| LLR-5735.4/5 | projects outside the lens excluded | — | gap G-3 (no lens case written) |
| LLR-5735.5/1 | `wide.80` (80 cells, 48 codepoints, `…`) | `test_present_entries_views.py::test_TC_6441_TC_6451_LLR_5735_5_LLR_5738_4_wide_rows_cut_on_a_glyph_boundary[80]` | full |
| LLR-5735.5/2 | `wide.118` (89 cells, uncut) | `test_present_entries_views.py::test_TC_6441_TC_6451_LLR_5735_5_LLR_5738_4_wide_rows_cut_on_a_glyph_boundary[118]` | full |
| LLR-5735.5/3 | `entries.views.80.block[5]` ends `…` | `test_present_entries_views.py::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator[80-gantt]` | full |
| LLR-5735.6/1 | `entries.views.<w>.block_cells`, views 1/2 pass `_present_finish` | `test_present_entries_views.py::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width` | full |
| LLR-5735.6/2 | `entries.view3.<w>.block_cells` | `test_present_entries_views.py::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width` | full |
| LLR-5735.6/3 | `present_entries_block` painted = `entries.views.<w>.block` | `test_present_entries_views.py::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width` | full |

### HLR-5736 — hidden entries leave the shipped frame

| case | example | test | status |
|---|---|---|---|
| HLR-5736/1 | AT-5736 through the pilot (shipped frames after `e`) | `test_present_entries_views.py::test_AT_5735_AT_5736_the_frames_through_the_pilot` | full |
| LLR-5736.1/1 | hidden = shipped frame (plain + spans), views 1/2/3, 118×29 and 80×23 | `test_present_entries_views.py::test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame` | full |
| LLR-5736.1/2 | no entries, shown = shipped frame | `test_present_entries_views.py::test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame` | full |
| LLR-5736.2/1 | view 3 stops equal shown/hidden, never an entry | `test_present_entries_views.py::test_TC_6443_LLR_5736_2_entries_are_no_cursor_stops` | full |
| LLR-5736.2/2 | cursor kept on `Pasarela de pagos` / `Portal Acme`, `↑`/`↓`, bytes | `test_present_entries_views.py::test_TC_6443_AT_5736_the_toggle_keeps_the_cursor_and_the_board` | full |

### HLR-5737 — the deck follows the state

| case | example | test | status |
|---|---|---|---|
| HLR-5737/1 | AT-5737 through `x` | `test_present_entries_deck.py::test_TC_6444_AT_5737_LLR_5737_1_x_with_entries_shown`, `test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden` | full |
| LLR-5737.1/1 | `deck.rows` (11, no cap) | `test_present_entries_deck.py::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows` | full |
| LLR-5737.1/2 | `deck.small_rows` (Fixture P) | `test_present_entries_deck.py::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows`, `test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope` | full |
| LLR-5737.1/3 | `deck.section`, `deck.items` on Portal's slide, before the footer | `test_present_entries_deck.py::test_TC_6444_AT_5737_LLR_5737_1_x_with_entries_shown` | full |
| LLR-5737.2/1 | hidden: no heading, no entry text/owner/stage, no `NO FOLLOW-UP` | `test_present_entries_deck.py::test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden` | full |
| LLR-5737.2/2 | shown: the same texts present | `test_present_entries_deck.py::test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden` | full |
| LLR-5737.3/1 | view 1 excludes App móvil's entries | `test_present_entries_deck.py::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope` | full |
| LLR-5737.3/2 | view 3, App móvil hidden: no slide, no entries | `test_present_entries_deck.py::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope` | full |
| LLR-5737.3/3 | archived project's entries absent; board file unchanged | `test_present_entries_deck.py::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope` | full |
| LLR-5737.3/4 | `H`'s dict (no `entries`) draws the shipped slides | `test_present_entries_deck.py::test_LLR_5737_3_the_H_deck_dict_carries_no_entries` | partial — layer 0 render of `extract`'s dict, not `H` pressed |
| LLR-5737.4/1 | `deck.section` from the rows | `test_present_entries_deck.py::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows` | full |
| LLR-5737.4/2 | `deck.empty_section` | `test_present_entries_deck.py::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows`, `test_TC_6447_AT_5737_LLR_5737_4_empty_slides_and_the_write_error` | full |
| LLR-5737.4/3 | `PermissionError(13, …)` → `Report not (fully) written: …`, no offer, bytes | `test_present_entries_deck.py::test_TC_6447_AT_5737_LLR_5737_4_empty_slides_and_the_write_error` | full |

### HLR-5738 — markup, control and wide text

| case | example | test | status |
|---|---|---|---|
| HLR-5738/1 | AT-5738: frame + deck on hostile text | `test_present_entries_views.py::test_TC_6449_LLR_5738_2_markup_in_board_text_is_painted_literally`, `test_present_entries_deck.py::test_TC_6448_AT_5738_the_hostile_deck_holds_no_raw_markup` | full |
| LLR-5738.1/1 | `markup.deck_row_plain` → `markup.deck_item` / `deck_row_escaped` | `test_present_entries_deck.py::test_TC_6448_TC_6458_LLR_5738_1_a_hostile_row_is_escaped` | full |
| LLR-5738.1/2 | the written deck: item present, no raw script/tag, 0 external requests | `test_present_entries_deck.py::test_TC_6448_AT_5738_the_hostile_deck_holds_no_raw_markup` | full |
| LLR-5738.2/1 | `markup.row_painted_118` / `row_clipped_118`, no action | `test_present_entries_views.py::test_TC_6449_LLR_5738_2_markup_in_board_text_is_painted_literally` | full |
| LLR-5738.2/2 | `markup.backslash` exact at 29/29 widths | `test_present_entries_views.py::test_TC_6462_LLR_5738_2_backslashes_paint_exactly_at_every_width` | full |
| LLR-5738.2/3 | markup census: no new sink / EXEMPT row | `tests/test_markup_census.py` (law guard, unchanged) | partial — the shipped census, run in the law-guard set |
| LLR-5738.3/1 | notice line: `«<control.flattened>»`, one line | `test_followup_notice.py::test_TC_6450_LLR_5738_3_control_characters_flattened_in_a_notice_line` | full |
| LLR-5738.3/2 | frame row `control.row_plain` | `test_present_entries_views.py::test_TC_6450_LLR_5738_3_controls_flattened_in_a_row` | full |
| LLR-5738.3/3 | deck row holds `control.flattened`, no control byte | `test_present_entries_deck.py::test_TC_6450_LLR_5738_3_a_control_row_in_the_deck_is_one_line` | full |
| LLR-5738.4/1 | `wide.80` / `wide.118` cells, codepoints, ellipsis | `test_present_entries_views.py::test_TC_6441_TC_6451_LLR_5735_5_LLR_5738_4_wide_rows_cut_on_a_glyph_boundary` | full |
| LLR-5738.4/2 | `notice.long.80.lines` | `test_followup_notice.py::test_TC_6431_LLR_5733_5_lines_cut_to_the_toast_content_width` | full |
| LLR-5738.5/1 | hostile stored entries: notice lists the readable boards | `test_followup_notice.py::test_TC_6452_LLR_5738_5_hostile_stored_entries_never_raise` | full |
| LLR-5738.5/2 | same board in the running start | `test_followup_notice.py::test_TC_6452_AT_5733_a_hostile_board_does_not_stop_the_start` | full |
| LLR-5738.5/3 | presentation draws only the valid entries, clipped | `test_present_entries_views.py::test_TC_6452_LLR_5738_5_hostile_entries_draw_only_the_valid_ones_clipped` | full |

### HLR-5739 — Windows delivery, shipped keys unchanged

| case | example | test | status |
|---|---|---|---|
| HLR-5739/1 | AT-5739 | `test_present_entries_keys.py::test_TC_6459_AT_5739_LLR_5739_2_parsed_letters_toggle_in_the_app`, `test_TC_6453_LLR_5739_1_every_shipped_key_kept_and_no_app_key_added` | partial — no Windows runtime (§5 source evidence; CI item) |
| LLR-5739.1/1 | `keys.present_key_rows_before` kept; bound = `bound_before` + `new` | `test_present_entries_keys.py::test_TC_6453_LLR_5739_1_every_shipped_key_kept_and_no_app_key_added` | full |
| LLR-5739.1/2 | app bindings / KEYMAP = base (incG3's `<`/`>` set aside) | `test_present_entries_keys.py::test_TC_6453_LLR_5739_1_every_shipped_key_kept_and_no_app_key_added` | partial — the merged incG1–incG3 tree does not exist yet; incG3's rows are set aside by their keys (`<`, `>`, `less_than_sign`, `greater_than_sign`); the key-bar text is not compared |
| LLR-5739.2/1 | parser: `Key("e","e")`, `Key("E","E")` match the seat | `test_present_entries_keys.py::test_TC_6454_LLR_5739_2_the_parser_keeps_e_and_E_as_printable_letters` | full |
| LLR-5739.2/2 | parsed letters sent through the driver toggle | `test_present_entries_keys.py::test_TC_6459_AT_5739_LLR_5739_2_parsed_letters_toggle_in_the_app` | partial — the XTermParser and driver message path, not the win32 `EventMonitor` |
| LLR-5739.3/1 | no silent roadblock → no Toast (evaluated) | `test_followup_notice.py::test_TC_6455_LLR_5739_3_no_silent_roadblock_no_notice` | full |
| LLR-5739.3/2 | hint rows = `hints.*.plain` | `test_present_entries_keys.py::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key` | full |
| LLR-5739.3/3 | `H` deck, home flow, modals, status line unchanged | the shipped suites (`tests/test_present_html_export.py`, `tests/test_boards_home.py`, law guards) | partial — covered by shipped tests, none written here |

### Amended canon requirements (E4 integration, rows added)

Rows for the first canon id of each row of `01-requirements.md` § "Amended or superseded canon
requirements" that trace_check reads (it reads only a row's first id, R-E4-1's tool note). Each
row maps the amended clause to the test that verifies it; a clause the amendment says stays
unchanged maps to the shipped test that pins it, run green at this integration. Files: KEYS
`tests/test_present_entries_keys.py`, DECK `tests/test_present_entries_deck.py`, HX
`tests/test_present_html_export.py`, MR `tests/test_present_milestone_row.py`, MC
`tests/test_markup_census.py`, FN `tests/test_followup_notice.py`.

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-2403/1 | `keys.new` — the `e E` row in `PRESENT_KEYS`, every shipped row kept | KEYS::test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E, KEYS::test_TC_6453_LLR_5739_1_every_shipped_key_kept_and_no_app_key_added | full |
| HLR-2403/2 | the generated bindings with `e`/`E` (`bindings` oracle) | MR::test_TC_4926_LLR_4653_6_the_keys_and_the_window_are_base | full |
| LLR-2403.2/1 | the `?` window lists `e E show / hide the entries` in every view | KEYS::test_TC_6434_LLR_5734_3_the_keys_window_lists_the_row_live_in_every_view | full |
| LLR-1803.2/1 | `hints.<view>.<w>.plain` with `e entries` / `e` (first-fits rule kept) | KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key, `tests/test_present_narrow.py::test_TC_1904_the_hint_takes_the_first_wording_that_fits`, `tests/test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short`, `tests/test_present_views_app.py::test_TC_1808_the_hint_row_per_view` | full |
| HLR-4501/1 | the `x` deck's `Entries` section while shown | DECK::test_TC_6444_AT_5737_LLR_5737_1_x_with_entries_shown | full |
| HLR-4501/2 | hidden entries: byte identity with `H`'s deck (LLR-4501.3/.4) | DECK::test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden, HX::test_TC_4703_LLR_4501_3_bytes_equal_independent_url_free_H_fixture, HX::test_TC_4704_LLR_4501_4_all_bytes_equal_independent_url_free_H_fixture | full |
| HLR-4502/1 | no entry of a hidden project/task or outside the deck's scope | DECK::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope | full |
| HLR-4502/2 | the shipped `show_in_present` clauses stand | HX::test_TC_4721_LLR_4502_1_hidden_task_and_id_have_zero_occurrences, HX::test_TC_4722_LLR_4502_2_hidden_project_and_its_tasks_have_zero_occurrences | full |
| HLR-4506/1 | bindings = base + `o` + `e`/`E`; the hint reads the amended wordings | HX::test_TC_4763_LLR_4506_3_present_bindings_are_base_plus_only_o, HX::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base | full |
| HLR-4503/1 | a write error on the entries path keeps `Report not (fully) written: <error>`, no offer | DECK::test_TC_6447_AT_5737_LLR_5737_4_empty_slides_and_the_write_error, HX::test_TC_4734_LLR_4503_4_write_oserror_toasts_without_crashing | full |
| HLR-3105/1 | the per-project slide's `<h3>Entries</h3>` / `<li class="entry">` rows | DECK::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows | full |
| HLR-3105/2 | `H`'s deck keeps its shipped slides (no `entries` key) | DECK::test_LLR_5737_3_the_H_deck_dict_carries_no_entries | full |
| HLR-3106/1 | every entry row escaped through `report._e` | DECK::test_TC_6448_TC_6458_LLR_5738_1_a_hostile_row_is_escaped, DECK::test_TC_6448_AT_5738_the_hostile_deck_holds_no_raw_markup | full |
| HLR-3101/1 | one `report_html.extract` dict; `x` attaches `entries` at the press | DECK::test_LLR_5737_3_the_H_deck_dict_carries_no_entries, DECK::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope | full |
| HLR-401/1 | the census holds: no new sink, no new EXEMPT row (`notify(..., markup=False)`) | MC::test_TC_401_no_textual_sink_takes_a_markup_str, MC::test_TC_402_every_exemption_names_one_live_site | full |
| HLR-401/2 | the notice is sent with `markup=False` (severity warning, 60 s) | FN::test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount, FN::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home | full |
| HLR-2204/1 | the one follow-up toast at start when a silent roadblock exists; none under the home | FN::test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount, FN::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home | full |
| HLR-2202/1 | `switch_board` re-runs the start; the notice stays once per application start | FN::test_TC_6423_AT_5731_LLR_5731_3_once_per_application_start | full |
| HLR-1001/1 | the LOG block only while shown and the scope has entries; hidden / no entries byte-identical to the shipped frames | `tests/test_present_entries_views.py::test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame`, `tests/test_present_entries_views.py::test_AT_5735_AT_5736_the_frames_through_the_pilot` | full |
| HLR-2402/1 | the chip first, the shortened hint with the amended `e entries` token in the cells left | `tests/test_lens_drawn.py::test_TC_6042_present_key_line_opens_with_lens_chip` (`present_hint` recomputed at E4), KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key | full |
| HLR-4504/1 | unchanged: one `.html` file, no process, no rasteriser (TC-4741..TC-4743) | HX::test_TC_4741_LLR_4504_1_one_file_oracle, HX::test_TC_4742_LLR_4504_2_export_starts_no_subprocess, HX::test_TC_4743_LLR_4504_3_package_has_no_svg_or_rasteriser_route | full |

### Amended canon requirements — every other id of each row (E4 mutant pass, rows added)

trace_check reads only the FIRST id of an amended-canon row; these rows give every other id
of each row of `01-requirements.md` § "Amended or superseded canon requirements" its case,
mapped to the test(s) read to verify the amended clause (shipped tests that pin a clause the
amendment says stands included). Two tests were written for clauses no test verified
(marked *written here*). Extra file: VIEWS `tests/test_present_entries_views.py`. The row
`HLR-4504 / HLR-4506.1, .2, .5` names no `HLR-4506.1` in the canon (`REQUIREMENTS.md` has
`LLR-4506.1`, `.2`, `.5`); the rows below use the canon ids.

| case | example id | test | full / partial |
|---|---|---|---|
| LLR-2403.1/1 | `PRESENT_KEYS` gains the `e E` → `entries` row (`show / hide the entries`, CURATE, every view); bindings and `?` window generated from the seat; every shipped row kept | KEYS::test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E, KEYS::test_TC_6453_LLR_5739_1_every_shipped_key_kept_and_no_app_key_added, `tests/test_present_backlog_round.py::test_TC_2403_the_bindings_are_the_seat`, `tests/test_present_backlog_round.py::test_TC_2403_the_window_is_the_seat_live_by_view` | full |
| LLR-1904.1/1 | first-fits over the amended wordings (`· e entries`, compact `⇥ ←→ ␣ e x esc`); `esc leave` below 36 (`hints.narrow_rebaseline`) | KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key, `tests/test_present_narrow.py::test_TC_1904_the_hint_takes_the_first_wording_that_fits` | full |
| HLR-1904/1 | the hint row paints the first amended wording that fits (layer 0 over widths 1–140 and the pilot at 118 / 80) | `tests/test_present_narrow.py::test_TC_1904_the_hint_takes_the_first_wording_that_fits`, KEYS::test_AT_5734_the_keys_window_and_the_hints_through_the_pilot | full |
| LLR-2002.1/1 | the middle wording, with `· e entries`, between the long and the short | `tests/test_present_polish.py::test_TC_2002_the_middle_wording_sits_between_the_long_and_the_short`, KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key | full |
| HLR-2002/1 | the app's hint row at 80 / 118 columns is the amended first-fits wording (`hints.<view>.80.plain`) | `tests/test_present_polish.py::test_AT_2002_the_80_column_hint_names_next_and_show_all`, KEYS::test_AT_5734_the_keys_window_and_the_hints_through_the_pilot | full |
| LLR-2405.1/1 | view 3's wordings, rail and no rail, with `· e entries` after `a show all` / `a all` and `e` in the glyph wording | KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key (view `all`, 196/194/118/80 and 36–200) | full |
| HLR-2405/1 | `K J` still named in every view 3 wording beside the entries token | `tests/test_present_backlog_round.py::test_TC_2405_the_hint_names_K_J`, KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key | full |
| LLR-4501.3/1 | views 1/2: `x` byte-identical to `H`'s project deck while the scope has no entries or entries are hidden | HX::test_TC_4703_LLR_4501_3_bytes_equal_independent_url_free_H_fixture (no entries), HX::test_LLR_4501_3_LLR_4501_4_hidden_entries_keep_the_H_deck_bytes[1], [2] (*written here*: a board with entries, `e` then `x` equals `H`; shown differs and holds `Entries`) | full |
| LLR-4501.4/1 | view 3: the same against `H`'s all-projects deck | HX::test_TC_4704_LLR_4501_4_all_bytes_equal_independent_url_free_H_fixture, HX::test_LLR_4501_3_LLR_4501_4_hidden_entries_keep_the_H_deck_bytes[3] (*written here*) | full |
| LLR-4502.1/1 | no hidden task or id in the deck; extended: no entry of a hidden task (an entry whose `task_id` names a task the presentation hides) | HX::test_TC_4721_LLR_4502_1_hidden_task_and_id_have_zero_occurrences, DECK::test_LLR_4502_1_x_holds_no_entry_of_a_hidden_task (*written here*) | partial — the extension is RED on the integrated tree: the entry `e7` of hidden `t-sso` reaches the deck (finding F-4, `evidence/e4-mutants-handback.md`) |
| LLR-4502.2/1 | a hidden project and its tasks absent; extended: its entries absent | HX::test_TC_4722_LLR_4502_2_hidden_project_and_its_tasks_have_zero_occurrences, DECK::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope (App móvil hidden: no slide, no entry text) | full |
| LLR-4502.3/1 | archived / projectless tasks excluded; extended: an archived project's entries absent | HX::test_TC_4723_LLR_4502_3_archived_and_projectless_tasks_are_excluded, DECK::test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope (archived Campaña Q4) | full |
| LLR-4502.4/1 | a hidden-class milestone excluded (stands) | HX::test_TC_4724_LLR_4502_4_hidden_milestone_class_is_excluded | full |
| LLR-4502.5/1 | the legend lists only the held classes (stands) | HX::test_TC_4725_LLR_4502_5_legend_omits_class_used_only_by_hidden_task | full |
| LLR-4502.6/1 | the hide flags, and now the entries state, read at each press | HX::test_TC_4726_LLR_4502_6_export_reads_hide_flags_at_each_press, DECK::test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden | full |
| LLR-4506.3/1 | `PresentScreen` binds the base keys + `o` + `e` / `E` | HX::test_TC_4763_LLR_4506_3_present_bindings_are_base_plus_only_o, KEYS::test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E | full |
| LLR-4506.4/1 | the hint row reads the amended wordings | HX::test_TC_4764_LLR_4506_4_hint_text_is_byte_stable_with_base, KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key | full |
| LLR-4506.1/1 | unchanged: `?` names `x` `export this view · HTML deck` | HX::test_TC_4761_LLR_4506_1_present_help_names_only_HTML_deck | full |
| LLR-4506.2/1 | unchanged: `?` names `o` `open the last export (10 s)` | HX::test_TC_4762_LLR_4506_2_present_help_names_o_offer | full |
| LLR-4506.5/1 | unchanged: README names the HTML deck only | HX::test_TC_4765_LLR_4506_5_readme_names_html_deck_not_svg_or_png | full |
| LLR-4503.4/1 | a write `OSError` on the entries path keeps `Report not (fully) written: <error>`, no offer, no board change | DECK::test_TC_6447_AT_5737_LLR_5737_4_empty_slides_and_the_write_error, HX::test_TC_4734_LLR_4503_4_write_oserror_toasts_without_crashing | full |
| LLR-3105.1/1 | the project slide optionally carries `<h3>Entries</h3>` + `<li class="entry">` after its notes, before its footer; `H`'s slides unchanged | DECK::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows, DECK::test_TC_6444_AT_5737_LLR_5737_1_x_with_entries_shown, DECK::test_LLR_5737_3_the_H_deck_dict_carries_no_entries | full |
| LLR-3106.1/1 | every entry row escaped through `report._e` | DECK::test_TC_6448_TC_6458_LLR_5738_1_a_hostile_row_is_escaped, DECK::test_TC_6448_AT_5738_the_hostile_deck_holds_no_raw_markup, `tests/test_report_deck.py::test_AT_3106_board_text_is_escaped_in_both_reports` (skips without `playwright`; the two DECK tests carry the clause) | full |
| LLR-3101.3/1 | one `extract` dict; `x` attaches `entries` in `app.py`; the deck still reads only the dict (`report_html` its only package import) | DECK::test_LLR_5737_3_the_H_deck_dict_carries_no_entries, `tests/test_report_deck.py::test_TC_3104_the_deck_reads_the_dict_only` | full |
| HLR-2701/1 | under the home no notice path runs and no follow-up toast exists; the home still touches nothing | FN::test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home, `tests/test_home_deferred_start.py::test_AT_2701_the_home_touches_nothing` | full |
| HLR-2708/1 | single board / `--open`: the start at mount shows the notice once, no home | FN::test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount, FN::test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched (`--open` unlisted board) | full |
| LLR-2708.1/1 | `on_mount` runs the full start, the notice included, for a single board / `--open` | FN::test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount, FN::test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched | full |
| LLR-2202.1/1 | the per-board start re-runs on a switch in the shipped order; the notice once per application start | FN::test_TC_6423_AT_5731_LLR_5731_3_once_per_application_start, `tests/test_boards.py::test_TC_2202_the_mount_order_is_the_shipped_one`, `tests/test_boards.py::test_TC_2202_a_switched_board_gets_the_start_a_board_gets` | full |
| LLR-1001.1/1 | `render_present`: the LOG block under the `─` separator only while shown with entries; no entries / hidden = the shipped frame | VIEWS::test_TC_6437_TC_6456_LLR_5735_1_the_log_block_under_the_separator, VIEWS::test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame, `tests/test_present.py::test_TC_1001_the_exact_presc_frame_at_118x30` | full |
| HLR-2103/1 | view 3: the LOG block after the last project row inside the timeline width; hidden / no entries = shipped; header and task rows stand | VIEWS::test_TC_6438_TC_6457_LLR_5735_2_view_3_block_inside_the_timeline, VIEWS::test_TC_6442_LLR_5736_1_hidden_entries_draw_the_shipped_frame, `tests/test_present_all.py::test_TC_2103_the_frame_sweep` | full |
| LLR-2103.1/1 | `render_present_all(..., entries=)`: stops never an entry; every timeline and frame line its width | VIEWS::test_TC_6443_LLR_5736_2_entries_are_no_cursor_stops, VIEWS::test_TC_6461_LLR_5735_6_every_block_line_is_exactly_the_width | full |
| LLR-401.1/1 | no new markup sink and no new EXEMPT row | MC::test_TC_401_no_textual_sink_takes_a_markup_str, MC::test_TC_402_every_exemption_names_one_live_site | full |
| LLR-401.2/1 | the notice is `notify(..., markup=False)`, its message built without `escape` | FN::test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount (markup False), MC::test_TC_405_a_markup_off_notify_shows_the_raw_text | full |
| LLR-401.3/1 | the LOG block in the views seat: plain clip, then `views._literal`; no user value reaches a parser | MC::test_TC_406_no_user_value_reaches_a_markup_parser, VIEWS::test_TC_6449_LLR_5738_2_markup_in_board_text_is_painted_literally, VIEWS::test_TC_6462_LLR_5738_2_backslashes_paint_exactly_at_every_width | full |
| LLR-2402.1/1 | the chip first, the amended hint fitted to the cells left | `tests/test_present_backlog_round.py::test_TC_2402_the_hint_opens_with_the_chip`, `tests/test_lens_drawn.py::test_TC_6042_present_key_line_opens_with_lens_chip`, KEYS::test_TC_6435_LLR_5734_4_the_hint_rows_name_the_entries_key | full |

## E3-G4-9 — the small-height rule in view 3 (addendum; proposal)

The tester's choice, for the conductor to pin in LLR-5735.2 and the graph (the implementer
works in parallel and may choose otherwise; neither edits the requirements alone):
**the block gives way first** — the projects' rows, as folded, are never pushed off the
frame or covered because of the block; the block takes only the rows left after the last
project row, its rule first, then its rows in order (cut by `_all_fit`'s overflow row when
it does not fit). Thresholds written: 80×10 and 118×8 on Fixture G's Desarrollo (two
projects, a 7-line block): whole frame, both project heads drawn, the rule after the last
head, the drawn block lines a prefix of the full block. A design where the overflow row
covers a project head at 118×8 fails it (measured on a scratch mirror that appends the
block and lets `_all_fit` cut: the App móvil head is lost).

## Re-baselined existing tests (the requirements' list)

See `evidence/e4-test-handback.md` for each file's change and its RED on base.
