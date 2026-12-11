# Test cases — incB4, national holidays per board (batch 2026-12-10-batch-01)

Requirements: `01-requirements.md` (US-5131 · HLR-5131..5135 · LLR-5131.1–5135.2 · AT-5131..5133).
Tests: `tests/test_holidays.py` (layer 0 over `taskboard.dates.national_holidays`,
`taskboard.models.board_calendar` and the gantt render `views.render_gantt`/`_gantt_frame`) and
`tests/test_holidays_app.py` (the notice, the stored setting and the three ATs through Textual's
pilot). Every expected date is read from `incB4/examples/examples.json` (the requirement's own
thresholds, computed by `examples/compute_examples.py` with `holidays` 0.110); none is retyped by
hand. TODAY is frozen per R-E3-15 at the TODAY each threshold names (the same `_Today` module-date
seam the suite's other tests use).

Layer split: `national_holidays` (I-B4-2) and `board_calendar` (I-B3-2, extended by I-B4-1) are
tested at layer 0 in `tests/test_holidays.py`, and the gantt shading (`render_gantt`'s painted
weekend background) too; the notice, the stored setting and the keys are app behaviour and are
tested in `tests/test_holidays_app.py` through the pilot. The new seams are reached LAZILY inside
each test body (`importlib.import_module` + `getattr`), so both files collect on the base tree; the
one test of the missing `national_holidays` SKIPS on base (an import error proves nothing), and
every test whose behaviour exists on base (the working-day calendar with no holidays, the incB3
notice text and setting, the weekend-only gantt) fails RED there.

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5131/1 | AT-5131 | test_AT_5131_the_default_board | full |
| HLR-5132/1 | AT-5132 | test_AT_5132_the_boards_choice | full |
| HLR-5133/1 | AT-5132 | test_AT_5132_the_boards_choice | full |
| HLR-5134/1 | AT-5133 | test_AT_5133_the_shading | full |
| HLR-5135/1 | AT-5131 | test_AT_5131_the_default_board | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5131.1/1 | TC-5311 | test_TC_5311_the_default_holiday_set_is_non_working | full |
| LLR-5131.1/2 | TC-5311 | test_TC_5311_the_default_holiday_set_is_non_working | full |
| LLR-5131.1/3 | TC-5311 | test_TC_5311_the_default_holiday_set_is_non_working | full |
| LLR-5131.1/4 | TC-5311 | test_TC_5311_the_default_holiday_set_is_non_working | full |
| LLR-5131.2/1 | TC-5312 | test_TC_5312_moves_and_counts_skip_holidays | full |
| LLR-5131.2/2 | TC-5312 | test_TC_5312_moves_and_counts_skip_holidays | full |
| LLR-5131.2/3 | TC-5312 | test_TC_5312_moves_and_counts_skip_holidays | full |
| LLR-5131.3/1 | TC-5313 | test_TC_5313_add_and_drop_shape_the_holiday_set | full |
| LLR-5131.3/2 | TC-5313 | test_TC_5313_add_and_drop_shape_the_holiday_set | full |
| LLR-5131.4/1 | TC-5314 | test_TC_5314_only_add_reaches_outside_the_year_window | full |
| LLR-5131.4/2 | TC-5314 | test_TC_5314_only_add_reaches_outside_the_year_window | full |
| LLR-5132.1/1 | TC-5321 | test_TC_5321_no_countries_means_mx_and_us | full |
| LLR-5132.1/2 | TC-5321 | test_TC_5321_no_countries_means_mx_and_us | full |
| LLR-5132.2/1 | TC-5322 | test_TC_5322_the_countries_are_the_boards_choice | full |
| LLR-5132.2/2 | TC-5322 | test_TC_5322_the_countries_are_the_boards_choice | full |
| LLR-5132.2/3 | TC-5322 | test_TC_5322_the_countries_are_the_boards_choice | full |
| LLR-5132.3/1 | TC-5323 | test_TC_5323_an_empty_countries_list_means_no_holidays | full |
| LLR-5133.1/1 | TC-5331 | test_TC_5331_a_non_mapping_calendar_is_the_default | full |
| LLR-5133.1/2 | TC-5331 | test_TC_5331_a_non_mapping_calendar_is_the_default | full |
| LLR-5133.1/3 | TC-5331 | test_TC_5331_a_non_mapping_calendar_is_the_default | full |
| LLR-5133.2/1 | TC-5332 | test_TC_5332_a_non_list_countries_is_mx_us | full |
| LLR-5133.2/2 | TC-5332 | test_TC_5332_a_non_list_countries_is_mx_us | full |
| LLR-5133.2/3 | TC-5332 | test_TC_5332_a_non_list_countries_is_mx_us | full |
| LLR-5133.3/1 | TC-5333 | test_TC_5333_unknown_country_codes_are_ignored | full |
| LLR-5133.3/2 | TC-5333 | test_TC_5333_unknown_country_codes_are_ignored | full |
| LLR-5133.4/1 | TC-5334 | test_TC_5334_unreadable_add_and_drop_entries_are_ignored | full |
| LLR-5133.5/1 | TC-5335 | test_TC_5335_add_is_bounded_to_366_entries | full |
| LLR-5133.6/1 | TC-5336 | test_TC_5336_a_non_list_add_or_drop_is_empty | full |
| LLR-5133.7/1 | TC-5337 | test_TC_5337_only_an_exact_iso_date_is_read | full |
| LLR-5133.7/2 | TC-5337 | test_TC_5337_only_an_exact_iso_date_is_read | full |
| LLR-5133.8/1 | TC-5338 | test_TC_5338_missing_holidays_counts_weekends_only | full |
| LLR-5133.8/2 | TC-5338 | test_TC_5338_empty_countries_never_imports_holidays | full |
| LLR-5133.9/1 | TC-5339 | test_TC_5339_the_app_warns_once_when_holidays_are_missing | full |
| LLR-5134.1/1 | TC-5341 | test_TC_5341_the_gantt_shades_a_holiday_like_a_weekend | full |
| LLR-5134.1/2 | TC-5341 | test_TC_5341_the_gantt_shades_a_holiday_like_a_weekend | full |
| LLR-5135.1/1 | TC-5351 | test_TC_5351_the_notice_names_the_default_countries | full |
| LLR-5135.2/1 | TC-5352 | test_TC_5352_the_setting_stores_the_countries | full |
| LLR-5135.2/2 | TC-5352 | test_TC_5352_the_setting_stores_the_countries | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5131/1 | LLR-5131.1, LLR-5131.2, LLR-5135.1, LLR-5135.2 | test_AT_5131_the_default_board | full |
| AT-5132/1 | LLR-5132.2, LLR-5133.2, LLR-5133.4 | test_AT_5132_the_boards_choice | full |
| AT-5133/1 | LLR-5134.1 | test_AT_5133_the_shading | full |

## Notes on how the tests reach the behaviour

- Every expected date is loaded from `examples.json` (`_examples`) and never retyped: the holiday
  dates are read off `is_holiday_default`'s keys, the `+` results off `plus_over_mx_feb_1`,
  `plus_over_thanksgiving`, `plus_over_easter_monday_with_de` and `own_add_drop`, and the count off
  `gap_across_feb_1`. A position, length or width is asserted only on the rendered `Text` spans
  (`render_gantt`) — the painted weekend background, never a hand-counted column.
- The layer-0 tests reach `taskboard.dates`, `taskboard.models` and `taskboard.views` lazily
  (`importlib.import_module` + `getattr` inside each test body). `board_calendar`, `Calendar`,
  `add_workdays`, `workdays_between` and the gantt render all exist on base (incB3), so
  TC-5311..5334 and TC-5341 run RED there (base has no holidays); `national_holidays` does not
  exist on base, so its test SKIPS there (an import error proves nothing). TC-5323, TC-5335 and
  TC-5336 assert "working day" outcomes the base already satisfies, so they cannot show RED here —
  their negative controls are strict-reader bugs, not the base's behaviour (see Open gaps).
- Today is frozen at the TODAY each threshold names by monkeypatching the module `date` of
  `taskboard.models` (and `taskboard.views` / `taskboard.app` where the render or the app reads it)
  — the house `_Today` seam (R-E3-15). `board_calendar` keeps I-B3-2's signature and reads today
  through `models.date`, so a 2027 threshold holds in any calendar year of CI.
- Boards live in memory (layer 0) or under `tmp_path` (the app tests), never the operator's home;
  `tests/conftest.py` already points `Path.home()` at a temporary folder.

## Open gaps

- GREEN was not run here: this worktree is the base (7874f65, incB3 with no holidays); G1
  (`dates.py`, `models.py`, `pyproject.toml`, `requirements.txt`) and G2 (`views.py`, `app.py`)
  land in other worktrees. Every GREEN assertion is written but not yet exercised against the real
  implementation.
- TC-5323 (`[]` → none), TC-5335 (the 366 bound) and TC-5336 (a non-list `add`/`drop`) assert
  working-day outcomes the base already produces (no holidays), so they run GREEN on base and their
  negative controls (a strict reader) are not demonstrable there.
- AT-5133's text names key `1` (the lanes view), which draws no day cells; the gantt — where the
  weekend background is painted — is key `3`. The test drives key `3`, the same typo class as
  incB3's AT-5123 (recorded in `02-test-cases-B3.md` open gaps). Left to the conductor.
- `tests/test_present_hide.py:55` still pins `{"weekend": [5, 6]}` as a `setdefault` that only
  suppresses the notice (it fires on a missing `calendar` key, not on its value); the card names
  only `tests/test_working_days_app.py` for re-baselining, so it is left unchanged.
