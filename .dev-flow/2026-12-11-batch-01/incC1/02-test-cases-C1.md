# Test cases — incC1, the calendar section in Setup (batch 2026-12-11-batch-01)

Requirements: `01-requirements.md` (US-5401 · HLR-5401..5408 · LLR-5401.1–5408.2 · AT-5401..5405).
Tests: `tests/test_setup_calendar.py` (every TC, both layers — layer 0 over
`taskboard.dates.COUNTRY_NAMES`, `models.calendar_setting`, `models.staged_calendar` and
`views.render_setup`, plus the key-driven TCs through Textual's pilot) and
`tests/test_setup_calendar_app.py` (the five black-box ATs, real keys on `TaskboardApp`).
Every expected date, holiday set and notice is read from `incC1/examples/examples.json` (produced
by `examples/compute_examples.py`); none is retyped by hand. TODAY is the requirements' fixed Friday
2026-12-11, a key of `examples.json`, unless a row names another.

Layer split: `COUNTRY_NAMES`, `calendar_setting`, `staged_calendar` and the calendar part of
`render_setup` (rows + preview) are tested at layer 0; the keys (`tab`, `space`, `a`, `x`,
`ctrl+s`, `esc`), the date prompt and its refusal are app behaviour driven through the pilot. Both
layers of TCs live in `tests/test_setup_calendar.py`; the five ATs live in
`tests/test_setup_calendar_app.py`. The seams are reached LAZILY inside each test body
(`importlib.import_module` + `getattr`), so both files collect on the base tree: layer-0 tests of
functions that do not exist on base (`COUNTRY_NAMES`, `calendar_setting`, `staged_calendar`) and
the date-list mutation tests (`_on_setup_date_added`), plus TC-5518 (cancel/empty — base stages
nothing, so the assertion would pass for the wrong reason) SKIP there; every test whose behaviour
exists on base fails RED there — `render_setup` has no `calendar` section, the header lists three
sections, `tab` cycles three, and `space`/`a`/`x`/`enter`/`ctrl+s` have no calendar branch.

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5401/1 | AT-5401 | test_AT_5401_the_section_cycle_rows_and_preview | full |
| HLR-5402/1 | AT-5401 | test_AT_5401_the_section_cycle_rows_and_preview | partial |
| HLR-5403/1 | AT-5402 | test_AT_5402_edit_and_save_writes_the_file | partial |
| HLR-5404/1 | AT-5402 | test_AT_5402_edit_and_save_writes_the_file | partial |
| HLR-5404/2 | AT-5403 | test_AT_5403_the_refusals | partial |
| HLR-5405/1 | AT-5403 | test_AT_5403_the_refusals | partial |
| HLR-5406/1 | AT-5402 | test_AT_5402_edit_and_save_writes_the_file | partial |
| HLR-5407/1 | AT-5404 | test_AT_5404_the_preview_follows_a_toggle | partial |
| HLR-5407/2 | AT-5405 | test_AT_5405_every_country_off_is_allowed | partial |
| HLR-5408/1 | AT-5405 | test_AT_5405_every_country_off_is_allowed | partial |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5401.1/1 | TC-5501 | test_TC_5501_the_header_names_four_sections | full |
| LLR-5401.2/1 | TC-5502 | test_TC_5502_the_calendar_section_follows_roster | full |
| LLR-5401.2/2 | TC-5502 | test_TC_5502_the_calendar_section_follows_roster | full |
| LLR-5401.3/1 | TC-5503 | test_TC_5503_tab_cycles_four_sections | full |
| LLR-5401.3/2 | TC-5503 | test_TC_5503_tab_cycles_four_sections | full |
| LLR-5401.3/3 | TC-5503 | test_TC_5503_tab_cycles_four_sections | full |
| LLR-5401.3/4 | TC-5503 | test_TC_5503_tab_cycles_four_sections | full |
| LLR-5402.1/1 | TC-5506 | test_TC_5506_the_working_days_row_is_mon_fri | full |
| LLR-5402.2/1 | TC-5507 | test_TC_5507_country_rows_show_names_in_order | full |
| LLR-5402.2/2 | TC-5507 | test_TC_5507_country_rows_show_names_in_order | full |
| LLR-5402.2/3 | TC-5507 | test_TC_5507_country_rows_show_names_in_order | full |
| LLR-5402.2/4 | TC-5507 | test_TC_5507_country_rows_show_names_in_order | full |
| LLR-5402.2/5 | TC-5507 | test_TC_5507_country_rows_show_names_in_order | full |
| LLR-5402.3/1 | TC-5508 | test_TC_5508_own_days_off_rows_are_mon_d_yyyy | full |
| LLR-5402.3/2 | TC-5508 | test_TC_5508_own_days_off_rows_are_mon_d_yyyy | full |
| LLR-5402.4/1 | TC-5509 | test_TC_5509_not_a_day_off_rows_are_mon_d_yyyy | full |
| LLR-5402.5/1 | TC-5510 | test_TC_5510_the_dropped_row_tags_the_first_on_country | full |
| LLR-5402.5/2 | TC-5510 | test_TC_5510_the_dropped_row_tags_the_first_on_country | full |
| LLR-5402.5/3 | TC-5510 | test_TC_5510_the_dropped_row_tags_the_first_on_country | full |
| LLR-5402.5/4 | TC-5510 | test_TC_5510_the_dropped_row_tags_the_first_on_country | full |
| LLR-5403.1/1 | TC-5511 | test_TC_5511_space_flips_a_country | full |
| LLR-5403.1/2 | TC-5511 | test_TC_5511_space_flips_a_country | full |
| LLR-5403.1/3 | TC-5511 | test_TC_5511_space_flips_a_country | full |
| LLR-5403.2/1 | TC-5512 | test_TC_5512_space_is_inert_off_a_country_row | full |
| LLR-5403.2/2 | TC-5512 | test_TC_5512_space_is_inert_off_a_country_row | full |
| LLR-5403.3/1 | TC-5513 | test_TC_5513_enter_aliases_space_and_add | full |
| LLR-5403.3/2 | TC-5513 | test_TC_5513_enter_aliases_space_and_add | full |
| LLR-5403.3/3 | TC-5513 | test_TC_5513_enter_aliases_space_and_add | full |
| LLR-5403.3/4 | TC-5513 | test_TC_5513_enter_aliases_space_and_add | full |
| LLR-5404.1/1 | TC-5516 | test_TC_5516_a_on_a_date_group_opens_a_prompt | full |
| LLR-5404.1/2 | TC-5516 | test_TC_5516_a_on_a_date_group_opens_a_prompt | full |
| LLR-5404.2/1 | TC-5517 | test_TC_5517_a_valid_date_word_stages_the_date | full |
| LLR-5404.2/2 | TC-5517 | test_TC_5517_a_valid_date_word_stages_the_date | full |
| LLR-5404.3/1 | TC-5518 | test_TC_5518_cancel_or_empty_stages_nothing | full |
| LLR-5404.3/2 | TC-5518 | test_TC_5518_cancel_or_empty_stages_nothing | full |
| LLR-5404.4/1 | TC-5519 | test_TC_5519_x_removes_a_date_row | full |
| LLR-5404.4/2 | TC-5519 | test_TC_5519_x_removes_a_date_row | full |
| LLR-5404.5/1 | TC-5520 | test_TC_5520_a_non_date_word_refuses_in_place | partial |
| LLR-5404.5/2 | TC-5520 | test_TC_5520_a_non_date_word_refuses_in_place | partial |
| LLR-5404.5/3 | TC-5520 | test_TC_5520_a_non_date_word_refuses_in_place | partial |
| LLR-5404.5/4 | TC-5520 | test_TC_5520_a_non_date_word_refuses_in_place | partial |
| LLR-5405.1/1 | TC-5521 | test_TC_5521_a_full_list_refuses_the_notice | full |
| LLR-5405.1/2 | TC-5521 | test_TC_5521_a_full_list_refuses_the_notice | full |
| LLR-5405.1/3 | TC-5521 | test_TC_5521_a_full_list_refuses_the_notice | full |
| LLR-5405.1/4 | TC-5521 | test_TC_5521_a_full_list_refuses_the_notice | full |
| LLR-5405.2/1 | TC-5522 | test_TC_5522_an_already_listed_date_notices_and_changes_nothing | full |
| LLR-5405.2/2 | TC-5522 | test_TC_5522_an_already_listed_date_notices_and_changes_nothing | full |
| LLR-5405.3/1 | TC-5523 | test_TC_5523_adding_the_other_lists_date_moves_it | full |
| LLR-5405.3/2 | TC-5523 | test_TC_5523_adding_the_other_lists_date_moves_it | full |
| LLR-5405.3/3 | TC-5523 | test_TC_5523_adding_the_other_lists_date_moves_it | full |
| LLR-5405.3/4 | TC-5523 | test_TC_5523_adding_the_other_lists_date_moves_it | full |
| LLR-5406.1/1 | TC-5526 | test_TC_5526_edits_stage_until_save | full |
| LLR-5406.1/2 | TC-5526 | test_TC_5526_edits_stage_until_save | full |
| LLR-5406.2/1 | TC-5527 | test_TC_5527_no_calendar_stages_the_default | full |
| LLR-5406.2/2 | TC-5527 | test_TC_5527_no_calendar_stages_the_default | full |
| LLR-5406.2/3 | TC-5527 | test_TC_5527_no_calendar_stages_the_default | full |
| LLR-5406.3/1 | TC-5528 | test_TC_5528_a_hostile_calendar_entry_stages_leniently | full |
| LLR-5406.3/2 | TC-5528 | test_TC_5528_a_hostile_calendar_entry_stages_leniently | full |
| LLR-5406.3/3 | TC-5528 | test_TC_5528_a_hostile_calendar_entry_stages_leniently | full |
| LLR-5406.3/4 | TC-5528 | test_TC_5528_a_hostile_calendar_entry_stages_leniently | full |
| LLR-5406.3/5 | TC-5528 | test_TC_5528_a_hostile_calendar_entry_stages_leniently | full |
| LLR-5406.4/1 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/2 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/3 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/4 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/5 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/6 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/7 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/8 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/9 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.4/10 | TC-5529 | test_TC_5529_save_writes_the_calendar_entry | full |
| LLR-5406.5/1 | TC-5530 | test_TC_5530_esc_discards_and_writes_nothing | full |
| LLR-5406.5/2 | TC-5530 | test_TC_5530_esc_discards_and_writes_nothing | full |
| LLR-5407.1/1 | TC-5531 | test_TC_5531_the_preview_lists_the_next_five_non_weekend_days_off | full |
| LLR-5407.2/1 | TC-5532 | test_TC_5532_the_preview_reads_the_staged_state | full |
| LLR-5407.3/1 | TC-5533 | test_TC_5533_the_empty_preview_reads_none | full |
| LLR-5407.4/1 | TC-5534 | test_TC_5534_the_preview_is_not_selectable | full |
| LLR-5407.4/2 | TC-5534 | test_TC_5534_the_preview_is_not_selectable | full |
| LLR-5407.5/1 | TC-5535 | test_TC_5535_a_sparse_calendar_lists_fewer_than_five | full |
| LLR-5408.1/1 | TC-5536 | test_TC_5536_all_countries_off_is_allowed | full |
| LLR-5408.1/2 | TC-5536 | test_TC_5536_all_countries_off_is_allowed | full |
| LLR-5408.2/1 | TC-5537 | test_TC_5537_names_on_screen_codes_in_the_file | full |
| LLR-5408.2/2 | TC-5537 | test_TC_5537_names_on_screen_codes_in_the_file | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5401/1 | HLR-5401, HLR-5402, LLR-5406.2, LLR-5407.1 | test_AT_5401_the_section_cycle_rows_and_preview | full |
| AT-5402/1 | HLR-5403, LLR-5404.1, LLR-5404.2, LLR-5406.1, LLR-5406.4, LLR-5406.5, LLR-5408.2 | test_AT_5402_edit_and_save_writes_the_file | full |
| AT-5403/1 | LLR-5404.5, LLR-5405.2 | test_AT_5403_the_refusals | full |
| AT-5404/1 | LLR-5407.2 | test_AT_5404_the_preview_follows_a_toggle | full |
| AT-5405/1 | LLR-5408.1, LLR-5407.3 | test_AT_5405_every_country_off_is_allowed | full |

## Notes on how the tests reach the behaviour

- Every expected date, tag and notice is loaded from `examples.json` (`next_off_default`,
  `next_off_mx`, `next_off_none`, `next_off_fewer`, `tag_2027-*`, `fmt_*`, `already_listed_notice`,
  `refusal_full`, `refusal_short`, `save_example`, `save_example_empty`) — never retyped and never
  hand-counted. A rendered position or width is asserted only on the text `render_setup`/the app
  actually produces.
- The layer-0 tests reach `taskboard.dates`, `taskboard.models` and `taskboard.views` lazily. On
  base, `COUNTRY_NAMES`, `calendar_setting` and `staged_calendar` do not exist, so TC-5507 (the
  name table) and TC-5527..5529 SKIP there (an import error proves nothing); `render_setup` DOES
  exist on base, so TC-5501, TC-5502, TC-5506, TC-5508..5510, TC-5531 run RED there (base has no
  `calendar` section, header, rows or preview).
- The date-list mutation (full-list, already-listed, move-between — LLR-5405.1–.3) is a unit of the
  `a`-date handler. TC-5521 and TC-5523 drive it by calling the handler's seam directly with a
  pre-filled `app._setup_state` (a 366-entry list is built in the test, not by 366 keypresses);
  TC-5522 additionally drives it through the pilot (AT-5403). The full-list check comes first
  (R-E3-5): the move-into-a-full-list alternative of LLR-5405.3 is asserted with a 366-entry
  `own days off` list, the notice `Calendar: at most 366 dates in a list`, and both lists unchanged.
  The existing setup tests establish the convention of setting
  `app._setup_state["cursor_section"]`/`["cursor_row"]` before pressing a key
  (`tests/test_setup_help.py`), which every calendar AT follows.
- The app tests import only names that exist on base (`models`, `app`), freeze the `date` the app
  and views read to 2026-12-11 (the same `_Today` seam the suite's other tests use), and boards live
  under `tmp_path` only — `tests/conftest.py` already points `Path.home()` at a temporary folder.
- TC-5520 (the refusal) asserts the exact notice from `refusal_notice("date", text)` for the short
  (≤32 chars, `banana`) and the short form for a text with a control character or a 40-character
  string, and that no row is staged — the inherited incB2 path, not a new message.
- TC-5529 (the save) is layer 0 over `calendar_setting`: it passes the old entry, the staged on
  codes and the staged date lists, and asserts the exact dict `save_example` plus the preservation
  of an unknown key, the empty `add`/`drop` → `[]` (`save_example_empty`), the preservation of a
  `counters` key (R-E1-25), the reorder of on codes into `HOLIDAY_CODES` order from a
  non-`HOLIDAY_CODES`-ordered staged input `("US","CZ","DE")` → `["US","DE","CZ"]` (R-E3-1), and a
  non-dict old entry (`{"calendar": 7}`) read as `{}` and written as the default (R-E3-3). AT-5402
  proves the same through the pilot and the board file.
- TC-5513 (`↵`, R-E1-24) is an app test: with the cursor parked on the MX row, `enter` flips it;
  on the `own days off` group, `enter` opens the prompt; on `working days` or a date row, `enter`
  changes nothing. TC-5533 (`next off: none`, R-E1-22) is layer 0 over `render_setup` with an
  all-off staged state; TC-5534 (the non-selectable preview, R-E1-23) is an app test over
  `_setup_cursor_item`'s row count (9 on the default board, the preview never among them), and also
  asserts the inert counters row text `counters   calendar days` (R-E1-33, E3-incC1-9).
- TC-5531 asserts the preview text `next off: Dec 25 · Jan 1 · Jan 18 · Feb 1 · Feb 15` (MX + US,
  TODAY 2026-12-11) from `examples.json`, and the NC (a weekend-inclusive preview) is proven by the
  mutant battery, not by a second assertion here.
- TC-5535 (fewer than five, R-E3-2) is layer 0 over `render_setup` with every country off and
  `2027-03-04` added: the line reads `next off: Mar 4` from `examples.json` `next_off_fewer`, one
  date and no padding to five.

## Open gaps

- GREEN was not run here: this worktree is the base (`d8126ff`); the slice lands in other worktrees
  (G1 `dates.py`/`models.py`, G2 `app.py`/`views.py`). The layer-0 tests were smoke-verified against
  a spec-conforming scratch stub built from `compute_examples.py`'s rules, never against the real
  implementation.
- The existing Setup tests (`tests/test_setup_help.py`, `tests/test_view_survival.py`,
  `tests/test_sync_fields.py`) pin the three-section header, the `% 3` section cycle and the
  `equipo`/`proyectos`/`roster` cursor names. They are superseded by LLR-5401.1/.3 and the
  `calendar` section, not amended requirements, and are left for the implementers to re-baseline
  with the four-section Setup.
- `tests/test_view_survival.py:42` exempts `setup` from the rectangle-width law (only overflow is
  guarded); the calendar section's variable row count (date lists) keeps Setup exempt, and no width
  law is added here.

## Added at E5 (R-E5-5)

| HLR-5409/1 | AT-5406 | test_AT_5406_the_counters_row_is_on_screen_at_194x29 | full |
| LLR-5409.1/1 | TC-5538 | test_TC_5538_the_setup_view_follows_the_cursor_when_taller_than_the_screen | full |
| LLR-5409.1/2 | AT-5406 | test_AT_5406_the_counters_row_is_on_screen_at_194x29 | full |
