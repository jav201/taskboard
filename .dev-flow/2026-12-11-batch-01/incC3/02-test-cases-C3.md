# Test cases — incC3, a country per step (batch 2026-12-11-batch-01)

Requirements: `01-requirements.md` (US-5403 · HLR-5421..5426 · LLR-5421.1–5426.2 · AT-5421..5424).
Tests: `tests/test_team_country.py` (layer 0 over the pure `taskboard.models` country
reader and resolution and `taskboard.views` gantt slot/shading) and
`tests/test_team_country_app.py` (the two dialogs, the gantt through the pilot, and the
moves/ATs through Textual's pilot).
Every expected date and shading column is read from `incC3/examples/examples.json` (the
requirement's own thresholds, computed by `examples/compute_examples.py`); none is retyped by
hand. TODAY is the requirements' fixed Friday 2026-12-11 (a key of `examples.json`), unless a
row names another date (also a key of `examples.json`).

Layer split: `country_code`, `_country_calendar`, `task_calendar`, `project_calendar` and the
`_gantt_frame` slot/shading are tested at layer 0 in `tests/test_team_country.py`; the
dialogs, the gantt through the key `3`, and the moves through `+`/`m` are app behaviour and are
tested in `tests/test_team_country_app.py` through the pilot. The seams are reached LAZILY
(`importlib.import_module` + `getattr` inside each test body), so both files collect on the base
tree; layer-0 tests of functions that do not exist on base (`country_code`,
`_country_calendar`) SKIP there, and every test whose behaviour exists on base (`task_calendar`
returns the board calendar, the dialogs have no `Team` select, the gantt shades the board's
set, the moves use the board calendar) fails RED there.

## HLR rows — the acceptance test each high-level requirement is verified by

`full` = the named AT exercises every LLR of the HLR; `partial` = some LLRs are exercised
only at layer 0, and the cell names their covering test(s).

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5421/1 | AT-5421 | test_AT_5421_the_task_dialog_sets_and_clears_the_country | partial (the reader is layer 0: TC-5601..5604) |
| HLR-5422/1 | AT-5423, AT-5424 | test_TC_5611_task_calendar_resolves_own_then_project_then_board | partial (the resolution is layer 0: TC-5611..5614) |
| HLR-5423/1 | AT-5421 | test_AT_5421_the_task_dialog_sets_and_clears_the_country | partial (.2 via TC-5622) |
| HLR-5424/1 | AT-5422 | test_AT_5422_the_project_dialog_sets_and_clears_the_country | full |
| HLR-5425/1 | AT-5423 | test_AT_5423_the_gantt_shows_the_code_and_shades_its_row | partial (.2/.4/.5 via TC-5642/5644/5645) |
| HLR-5426/1 | AT-5424 | test_AT_5424_the_moves_follow_each_steps_calendar | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5421.1/1 | TC-5601 | test_TC_5601_the_reader_keeps_only_the_offered_codes | full |
| LLR-5421.1/2 | TC-5601 | test_TC_5601_the_reader_keeps_only_the_offered_codes | full |
| LLR-5421.1/3 | TC-5601 | test_TC_5601_the_reader_keeps_only_the_offered_codes | full |
| LLR-5421.2/1 | TC-5602 | test_TC_5602_a_non_string_country_reads_none | full |
| LLR-5421.2/2 | TC-5602 | test_TC_5602_a_non_string_country_reads_none | full |
| LLR-5421.2/3 | TC-5602 | test_TC_5602_a_non_string_country_reads_none | full |
| LLR-5421.2/4 | TC-5602 | test_TC_5602_a_non_string_country_reads_none | full |
| LLR-5421.2/5 | TC-5602 | test_TC_5602_a_non_string_country_reads_none | full |
| LLR-5421.3/1 | TC-5603 | test_TC_5603_a_non_code_string_country_reads_none | full |
| LLR-5421.3/2 | TC-5603 | test_TC_5603_a_non_code_string_country_reads_none | full |
| LLR-5421.3/3 | TC-5603 | test_TC_5603_a_non_code_string_country_reads_none | full |
| LLR-5421.3/4 | TC-5603 | test_TC_5603_a_non_code_string_country_reads_none | full |
| LLR-5421.4/1 | TC-5604 | test_TC_5604_the_country_round_trips_through_extra | full |
| LLR-5421.4/2 | TC-5604 | test_TC_5604_the_country_round_trips_through_extra | full |
| LLR-5422.1/1 | TC-5611 | test_TC_5611_task_calendar_resolves_own_then_project_then_board | partial (E5-C3-4: the project alternative was untested at review; TC-5615 closes it) |
| LLR-5422.1/2 | TC-5611 | test_TC_5611_task_calendar_resolves_own_then_project_then_board | partial (E5-C3-4: the project alternative was untested at review; TC-5615 closes it) |
| LLR-5422.1/3 | TC-5611 | test_TC_5611_task_calendar_resolves_own_then_project_then_board | partial (E5-C3-4: the project alternative was untested at review; TC-5615 closes it) |
| LLR-5422.1/4 | TC-5615 | test_TC_5615_a_project_country_holiday_tells_the_project_from_the_board | full |
| LLR-5422.2/1 | TC-5612 | test_TC_5612_project_calendar_resolves_project_then_board | full |
| LLR-5422.2/2 | TC-5612 | test_TC_5612_project_calendar_resolves_project_then_board | full |
| LLR-5422.3/1 | TC-5613 | test_TC_5613_a_country_calendar_is_weekend_plus_that_country_only | full |
| LLR-5422.3/2 | TC-5613 | test_TC_5613_a_country_calendar_is_weekend_plus_that_country_only | full |
| LLR-5422.3/3 | TC-5613 | test_TC_5613_a_country_calendar_is_weekend_plus_that_country_only | full |
| LLR-5422.4/1 | TC-5614 | test_TC_5614_the_boards_own_dates_stay_board_only | full |
| LLR-5422.4/2 | TC-5614 | test_TC_5614_the_boards_own_dates_stay_board_only | full |
| LLR-5423.1/1 | TC-5621 | test_TC_5621_the_task_team_select_lists_default_then_the_five_names | full |
| LLR-5423.2/1 | TC-5622 | test_TC_5622_the_task_option_names_the_projects_country | full |
| LLR-5423.3/1 | TC-5623 | test_TC_5623_the_task_option_names_the_board | full |
| LLR-5423.3/2 | TC-5623 | test_TC_5623_the_task_option_names_the_board | full |
| LLR-5423.4/1 | TC-5624 | test_TC_5624_saving_a_country_stores_the_code | full |
| LLR-5423.5/1 | TC-5625 | test_TC_5625_saving_default_removes_the_country | full |
| LLR-5423.6/1 | TC-5626 | test_TC_5626_the_dialog_selects_the_stored_country_or_default | full |
| LLR-5423.6/2 | TC-5626 | test_TC_5626_the_dialog_selects_the_stored_country_or_default | full |
| LLR-5423.7/1 | TC-5627 | test_TC_5627_the_task_option_updates_when_the_project_changes | full |
| R-E5-3/1 | TC-5628 | test_TC_5628_the_team_select_sits_in_the_title_row_with_no_hint_label | full |
| LLR-5424.1/1 | TC-5631 | test_TC_5631_the_project_team_select_lists_board_then_the_five_names | full |
| LLR-5424.2/1 | TC-5632 | test_TC_5632_the_project_hint_names_the_boards_on_countries | full |
| LLR-5424.2/2 | TC-5632 | test_TC_5632_the_project_hint_names_the_boards_on_countries | full |
| LLR-5424.3/1 | TC-5633 | test_TC_5633_saving_a_country_stores_the_code | full |
| LLR-5424.4/1 | TC-5634 | test_TC_5634_saving_board_removes_the_country | full |
| LLR-5424.5/1 | TC-5635 | test_TC_5635_the_dialog_selects_the_stored_country_or_board | full |
| LLR-5424.5/2 | TC-5635 | test_TC_5635_the_dialog_selects_the_stored_country_or_board | full |
| LLR-5425.1/1 | TC-5641 | test_TC_5641_a_country_row_gets_the_code_slot | partial (E5-C3-9: the project alternative was untested at review; TC-5646 closes it) |
| LLR-5425.1/2 | TC-5641 | test_TC_5641_a_country_row_gets_the_code_slot | partial (E5-C3-9: the project alternative was untested at review; TC-5646 closes it) |
| LLR-5425.1/3 | TC-5646 | test_TC_5646_the_slot_ignores_the_fold_the_selection_and_the_height | full |
| LLR-5425.2/1 | TC-5642 | test_TC_5642_no_slot_when_no_task_has_a_country | partial (E5-C3-5: the byte-identity was unasserted at review; TC-5642 now digests the base frame) |
| LLR-5425.3/1 | TC-5643 | test_TC_5643_a_country_row_shades_its_own_non_working_days | full |
| LLR-5425.3/2 | TC-5643 | test_TC_5643_a_country_row_shades_its_own_non_working_days | full |
| LLR-5425.4/1 | TC-5644 | test_TC_5644_no_other_view_shows_the_country | full |
| LLR-5425.4/2 | TC-5644 | test_TC_5644_no_other_view_shows_the_country | full |
| LLR-5425.4/3 | TC-5644 | test_TC_5644_no_other_view_shows_the_country | full |
| LLR-5425.4/4 | TC-5644 | test_TC_5644_no_other_view_shows_the_country | full |
| LLR-5425.4/5 | TC-5644 | test_TC_5644_no_other_view_shows_the_country | full |
| LLR-5425.5/1 | TC-5645 | test_TC_5645_the_lane_row_draws_no_code_slot | partial (E5-C3-3: the negative control could not fail at review; TC-5645 now compares the lane label with the no-country one) |
| LLR-5425.5/2 | TC-5645 | test_TC_5645_the_lane_row_draws_no_code_slot | partial (E5-C3-3: the negative control could not fail at review; TC-5645 now compares the lane label with the no-country one) |
| LLR-5426.1/1 | TC-5651 | test_TC_5651_plus_moves_by_the_tasks_own_calendar | full |
| LLR-5426.1/2 | TC-5651 | test_TC_5651_plus_moves_by_the_tasks_own_calendar | full |
| LLR-5426.2/1 | TC-5652 | test_TC_5652_the_cascade_moves_a_dependent_by_its_own_calendar | full |
| LLR-5426.2/2 | TC-5652 | test_TC_5652_the_cascade_moves_a_dependent_by_its_own_calendar | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5421/1 | LLR-5423.1, LLR-5423.3, LLR-5423.4, LLR-5423.5, LLR-5423.6, LLR-5423.7 | test_AT_5421_the_task_dialog_sets_and_clears_the_country | full |
| AT-5422/1 | LLR-5424.1, LLR-5424.2, LLR-5424.3, LLR-5424.4, LLR-5424.5, LLR-5421.4 | test_AT_5422_the_project_dialog_sets_and_clears_the_country | full |
| AT-5423/1 | LLR-5425.1, LLR-5425.3 | test_AT_5423_the_gantt_shows_the_code_and_shades_its_row | full |
| AT-5424/1 | LLR-5426.1, LLR-5426.2, LLR-5422.1 | test_AT_5424_the_moves_follow_each_steps_calendar | full |

## Notes on how the tests reach the behaviour

- Every expected date and shading column is loaded from `examples.json` (`_exp`) — never
  retyped and never hand-counted. A column index or a date is asserted only on the text or the
  model the renderer/engine actually produces.
- The layer-0 tests reach `taskboard.models` and `taskboard.views` lazily
  (`importlib.import_module` + `getattr` inside each test body). On base `country_code` and
  `_country_calendar` do not exist, so TC-5601..5604 and TC-5613..5614 SKIP there; `task_calendar`,
  `project_calendar` and `_gantt_frame` DO exist on base, so TC-5611, TC-5612 and
  TC-5641..5643 run RED there (base resolves the board calendar and shades the board's set).
  The reader tests build a `Board` from a JSON dict whose task/project carries a `country`
  key, so they exercise `Task.from_dict`/`Project.from_dict`'s `_extra_keys` pass and the new
  reader together.
- The app tests import only names that exist on base (`models`, `app`, `TaskModal`,
  `ProjectModal`), freeze the `date` the app and models read to 2026-12-11 (the same `_Today`
  seam the suite's other tests use), and boards live under `tmp_path` only — `tests/conftest.py`
  already points `Path.home()` at a temporary folder, so the operator's home and boards are
  never touched.
- The dialog tests drive the `Team` select the way `tests/test_app.py` drives other Selects
  (`app.screen.query_one("#f-team", Select).value = "IN"`, or the key path `tab`/`down`/`enter`
  as `tests/test_marks_manager.py` drives `alt+m`), then `alt+s`; on base `#f-team` does not
  exist, so those tests error RED there (a `NoMatches`, never an import failure).
- TC-5643 and AT-5423 build the fixed window 2027-01-18..01-29 by giving the two tasks dates
  that fit a daily scale, then assert the shaded columns against `examples.json`
  `gantt_shading` (india_cols `[5, 6, 8]`, board_cols `[0, 5, 6]`) on the row the renderer
  produces.
- TC-5627 (the live option, R-E1-27, R-E5-3) drives `#f-project` the same way
  (`Select.value = "<p2-id>"`) and asserts the `Team` select's FIRST OPTION re-reads the new
  project's default at once, before any save, and that the country the user chose is kept.
- TC-5628 (R-E5-3, E5-C3-1) pins the seat: `#f-team` is a child of `#task-head` right after
  `#f-present`, is not inside `#task-chips`, is wholly on screen at 80x24, and the dialog
  composes no `#team-hint` label. `tests/test_edit_window.py`'s `TAB_ORDER` carries `f-team`
  right after `f-present` — the only edit that file takes.
- TC-5615 (E5-C3-4) builds a task with NO own country inside a project that HAS one and reads
  the date from `examples.json` `project_only_holiday` — the project-country holiday that is
  neither a weekend nor a board (MX/US) holiday, computed by `compute_examples.py`. The task's
  calendar must read it off, the board's calendar must work it, and `effective_country` must
  be the project's code: deleting the project branch of `task_calendar` or of
  `effective_country` each fails this test.
- TC-5646 (R-E5-4, E5-C3-2) renders a 5-project board whose only country task sits in the last
  project at heights 10 and 40 with the selection inside and outside that project, and asserts
  EVERY drawn task row carries its 3-cell slot — the fold, the selection and the height never
  toggle it.
- TC-5642 (E5-C3-5) asserts LLR-5425.2's threshold as a byte-identity: a sha256 over the
  plain text, every style span and the line map of the frame, recorded from tree `bb3a9e5`
  (before the slot existed) for the same fixture, width, height and frozen today.
- TC-5644 renders the lanes, agenda, kanban, focus and chain-map views for a board whose one
  IN task has a title holding neither `IN` nor `India` (so the assertion cannot be satisfied or
  defeated by the user's own text), and asserts neither the code nor the name appears.
- TC-5645 (the lane row, R-E1-29, E5-C3-3) renders the gantt for a board with one IN task and
  a shared milestone lane with a selected member — the lane member itself carrying a country —
  and asserts the lane row's label column EQUALS the one the same board draws with no country
  anywhere, while the IN task's own row still slots `IN `. The mutant that draws the slot on
  the lane row (NC-5425.5) fails this.
- TC-5652 and AT-5424 use the `together` cascade mode (`m`), where the dependent's move is the
  moved task's working-day move applied in the dependent's own calendar — the deterministic
  path that exposes Republic Day; the project's `date_links` rule may equally be `together`.

## Open gaps

- GREEN was not run here: this worktree is the base for incC3 (the country reader, resolution,
  dialogs and gantt slot do not exist yet); G1–G3 land in other worktrees. The layer-0 tests
  were smoke-verified against `compute_examples.py`'s own rules and the `holidays` package
  (v0.110), never against the real implementation.
- The gantt slot's exact cell positions depend on the 3-cell reserve the implementers choose in
  `_gantt_frame`; the tests assert the slot's TEXT (`IN ` / `·  `) at the start of the label
  column, not its pixel width, so the assertion is stable against the width arithmetic.
- The empty-board-hint case (open question 2) is now ruled by R-E1-28 and covered by TC-5623
  and TC-5632; the live hint (open question 1) by R-E1-27 and TC-5627/AT-5421; the lane row
  (open question 3) by R-E1-29 and TC-5645.

| LLR-5423.8/1 | TC-5629 | test_TC_5629_below_96_columns_the_team_select_hides_and_keeps_the_country | full |
