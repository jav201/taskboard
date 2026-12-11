# Test cases — incC2, the counters setting (batch 2026-12-11-batch-01)

Requirements: `01-requirements.md` (US-5402 · HLR-5411..5416 · LLR-5411.1–5416.2 · AT-5411..5414).
Tests: `tests/test_counters.py` (layer 0 over the pure `taskboard.models.counter_mode`,
`counter_days` and each counter site in `taskboard.views`, plus `render_setup` for the Setup row)
and `tests/test_counters_app.py` (the Setup keys and the four ATs through Textual's pilot).
Every expected count and token is read from `incC2/examples/examples.json` (computed by
`examples/compute_examples.py` with `holidays` 0.110); none is retyped by hand. TODAY is the
requirements' fixed Friday 2026-12-11.

Layer split: `counter_mode`, `counter_days` and the counter sites (`reldue_token`, `date_chip`,
`card_cell`, `_due_fact`, `band_milestone_facts`, `_chainmap_tile`, `_chainmap_open_tile`,
`gantt_due_chip`, `gantt_milestone_chip`, `_present_due`, `_agenda_when`, `_rail_cells`) and
`render_setup` are tested at layer 0 in `tests/test_counters.py`; the Setup keys (`space`,
`↵`, `ctrl+s`, `esc`) and the four ATs are app behaviour and are tested in `tests/test_counters_app.py`
through the pilot. The E5 fix pass's TC-5576..5579 also live in `tests/test_counters.py`: two read
the product's own painted surfaces (the gantt milestone lane at layer 0, the `M` toast through the
pilot). The seams are reached LAZILY inside each test body (`importlib.import_module`
+ `getattr`), so both files collect on the base tree and each node fails RED on its own.  On the
base tree (incC1 merged, incC2 not):
- SKIP (the seat does not exist, an import error proves nothing): TC-5541..5543 (`counter_mode`),
  TC-5591..5592 (`counter_days`).
- RED (the seat exists but counts `d`, or the row is inert): TC-5551 (the `workdays` /
  `workdays_holidays` labels), TC-5552..5555 and AT-5411 (the counters row is drawn inert by
  incC1, R-E1-33), TC-5562, TC-5563, TC-5571..5574, TC-5581, TC-5582, AT-5412, AT-5413 — the
  sites read `+3d` where the requirement reads `+1wd`.
- GREEN (the behaviour already exists and is the default): TC-5561 (calendar mode), TC-5564
  (unreadable dates), TC-5575 (the exclusions), AT-5414 (calendar mode).

On the incC2 GREEN commit (`bb3a9e5`, the seats R-E1-9's survey missed): TC-5576 (the gantt
milestone lane's late chip), TC-5577 (the `M` toast) and TC-5578 (the swimlanes' `pressure_chip`,
`_grid_c_hub` and lead tail) run RED — they read `▲7d` where the requirement reads `▲5wd` — and
TC-5579 runs GREEN there (calendar mode is today's default).

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5411/1 | AT-5414 | test_AT_5414_calendar_mode_is_byte_identical | partial |
| HLR-5412/1 | AT-5411 | test_AT_5411_the_setup_counters_row_cycles_and_saves | partial |
| HLR-5413/1 | AT-5412 | test_AT_5412_workdays_changes_the_counts_on_screen | partial |
| HLR-5414/1 | AT-5412 | test_AT_5412_workdays_changes_the_counts_on_screen | partial |
| HLR-5415/1 | AT-5413 | test_AT_5413_workdays_holidays_skips_holidays | partial |
| HLR-5416/1 | TC-5591, TC-5592 | test_TC_5591_the_count_equals_the_day_by_day_reference_within_60_day_checks · test_TC_5592_the_perf_floor_holds_with_workdays_holidays | partial |

Re-marked per E3-C2-6: an AT that covers only a subset of a HLR's LLRs marks that HLR `partial`;
HLR-5416 is validated by TC-5591/TC-5592, so its false AT-5412 trace is dropped.

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5411.1/1 | TC-5541 | test_TC_5541_the_three_counter_units_are_recognised | full |
| LLR-5411.1/2 | TC-5541 | test_TC_5541_the_three_counter_units_are_recognised | full |
| LLR-5411.1/3 | TC-5541 | test_TC_5541_the_three_counter_units_are_recognised | full |
| LLR-5411.2/1 | TC-5542 | test_TC_5542_a_board_without_a_calendar_dict_counts_calendar_days | full |
| LLR-5411.2/2 | TC-5542 | test_TC_5542_a_board_without_a_calendar_dict_counts_calendar_days | full |
| LLR-5411.2/3 | TC-5542 | test_TC_5542_a_board_without_a_calendar_dict_counts_calendar_days | full |
| LLR-5411.3/1 | TC-5543 | test_TC_5543_an_unreadable_counters_value_counts_calendar_days | full |
| LLR-5411.3/2 | TC-5543 | test_TC_5543_an_unreadable_counters_value_counts_calendar_days | full |
| LLR-5411.3/3 | TC-5543 | test_TC_5543_an_unreadable_counters_value_counts_calendar_days | full |
| LLR-5411.3/4 | TC-5543 | test_TC_5543_an_unreadable_counters_value_counts_calendar_days | full |
| LLR-5411.3/5 | TC-5543 | test_TC_5543_an_unreadable_counters_value_counts_calendar_days | full |
| LLR-5411.3/6 | TC-5543 | test_TC_5543_an_unreadable_counters_value_counts_calendar_days | full |
| LLR-5412.1/1 | TC-5551 | test_TC_5551_the_setup_counters_row_reads_the_unit_label | full |
| LLR-5412.1/2 | TC-5551 | test_TC_5551_the_setup_counters_row_reads_the_unit_label | full |
| LLR-5412.1/3 | TC-5551 | test_TC_5551_the_setup_counters_row_reads_the_unit_label | full |
| LLR-5412.2/1 | TC-5552 | test_TC_5552_space_cycles_the_counters_row | full |
| LLR-5412.2/2 | TC-5552 | test_TC_5552_space_cycles_the_counters_row | full |
| LLR-5412.2/3 | TC-5552 | test_TC_5552_space_cycles_the_counters_row | full |
| LLR-5412.3/1 | TC-5553 | test_TC_5553_save_writes_the_counters_setting | full |
| LLR-5412.3/2 | TC-5553 | test_TC_5553_save_writes_the_counters_setting | full |
| LLR-5412.3/3 | TC-5553 | test_TC_5553_save_writes_the_counters_setting | full |
| LLR-5412.4/1 | TC-5554 | test_TC_5554_esc_discards_the_counters_change | full |
| LLR-5412.5/1 | TC-5555 | test_TC_5555_enter_on_the_counters_row_acts_as_space | full |
| LLR-5412.5/2 | TC-5555 | test_TC_5555_enter_on_the_counters_row_acts_as_space | full |
| LLR-5412.5/3 | TC-5555 | test_TC_5555_enter_on_the_counters_row_acts_as_space | full |
| LLR-5413.1/1 | TC-5561 | test_TC_5561_calendar_mode_stays_byte_identical | full |
| LLR-5413.1/2 | TC-5561 | test_TC_5561_calendar_mode_stays_byte_identical | full |
| LLR-5413.1/3 | TC-5561 | test_TC_5561_calendar_mode_stays_byte_identical | full |
| LLR-5413.1/4 | TC-5561 | test_TC_5561_calendar_mode_stays_byte_identical | full |
| LLR-5413.1/5 | TC-5561 | test_TC_5561_calendar_mode_stays_byte_identical | full |
| LLR-5413.1/6 | TC-5579 | test_TC_5579_the_new_seats_stay_byte_identical_in_calendar_mode | full |
| LLR-5413.2/1 | TC-5562 | test_TC_5562_a_due_counts_working_days | full |
| LLR-5413.2/2 | TC-5562 | test_TC_5562_a_due_counts_working_days | full |
| LLR-5413.2/3 | TC-5562 | test_TC_5562_a_due_counts_working_days | full |
| LLR-5413.2/4 | TC-5562 | test_TC_5562_a_due_counts_working_days | full |
| LLR-5413.2/5 | TC-5562 | test_TC_5562_a_due_counts_working_days | full |
| LLR-5413.2/6 | TC-5562 | test_TC_5562_a_due_counts_working_days | full |
| LLR-5413.3/1 | TC-5563 | test_TC_5563_an_age_counts_working_days | full |
| LLR-5413.3/2 | TC-5563 | test_TC_5563_an_age_counts_working_days | full |
| LLR-5413.3/3 | TC-5563 | test_TC_5563_an_age_counts_working_days | full |
| LLR-5413.4/1 | TC-5564 | test_TC_5564_an_unreadable_date_keeps_its_existing_form | full |
| LLR-5413.4/2 | TC-5564 | test_TC_5564_an_unreadable_date_keeps_its_existing_form | full |
| LLR-5414.1/1 | TC-5571 | test_TC_5571_the_signed_due_tokens_write_wd | full |
| LLR-5414.1/2 | TC-5571 | test_TC_5571_the_signed_due_tokens_write_wd | full |
| LLR-5414.1/3 | TC-5571 | test_TC_5571_the_signed_due_tokens_write_wd | full |
| LLR-5414.1/4 | TC-5571 | test_TC_5571_the_signed_due_tokens_write_wd | full |
| LLR-5414.1/5 | TC-5571 | test_TC_5571_the_signed_due_tokens_write_wd | full |
| LLR-5414.2/1 | TC-5572 | test_TC_5572_the_late_and_ahead_chips_write_wd | full |
| LLR-5414.2/2 | TC-5572 | test_TC_5572_the_late_and_ahead_chips_write_wd | full |
| LLR-5414.2/3 | TC-5572 | test_TC_5572_the_late_and_ahead_chips_write_wd | full |
| LLR-5414.2/4 | TC-5572 | test_TC_5572_the_late_and_ahead_chips_write_wd | full |
| LLR-5414.2/5 | TC-5576 | test_TC_5576_the_gantt_milestone_lane_late_chip_follows_the_unit | full |
| LLR-5414.2/6 | TC-5577 | test_TC_5577_the_milestone_toggle_toast_follows_the_unit | full |
| LLR-5414.2/7 | TC-5578 | test_TC_5578_the_swimlane_due_counters_follow_the_unit | full |
| LLR-5414.3/1 | TC-5573 | test_TC_5573_the_age_tokens_write_wd | full |
| LLR-5414.3/2 | TC-5573 | test_TC_5573_the_age_tokens_write_wd | full |
| LLR-5414.3/3 | TC-5573 | test_TC_5573_the_age_tokens_write_wd | full |
| LLR-5414.4/1 | TC-5574 | test_TC_5574_today_stays_today_in_every_unit | full |
| LLR-5414.4/2 | TC-5574 | test_TC_5574_today_stays_today_in_every_unit | full |
| LLR-5414.5/1 | TC-5575 | test_TC_5575_the_excluded_counts_stay_in_calendar_days | full |
| LLR-5414.5/2 | TC-5575 | test_TC_5575_the_excluded_counts_stay_in_calendar_days | full |
| LLR-5414.5/3 | TC-5575 | test_TC_5575_the_excluded_counts_stay_in_calendar_days | full |
| LLR-5414.5/4 | TC-5575 | test_TC_5575_the_excluded_counts_stay_in_calendar_days | full |
| LLR-5415.1/1 | TC-5581 | test_TC_5581_workdays_counts_weekends_only | full |
| LLR-5415.1/2 | TC-5581 | test_TC_5581_workdays_counts_weekends_only | full |
| LLR-5415.1/3 | TC-5581 | test_TC_5581_workdays_counts_weekends_only | full |
| LLR-5415.2/1 | TC-5582 | test_TC_5582_workdays_holidays_counts_the_step_calendar | full |
| LLR-5415.2/2 | TC-5582 | test_TC_5582_workdays_holidays_counts_the_step_calendar | full |
| LLR-5415.2/3 | TC-5582 | test_TC_5582_workdays_holidays_counts_the_step_calendar | full |
| LLR-5416.1/1 | TC-5591 | test_TC_5591_the_count_equals_the_day_by_day_reference_within_60_day_checks | full |
| LLR-5416.1/2 | TC-5591 | test_TC_5591_the_count_equals_the_day_by_day_reference_within_60_day_checks | full |
| LLR-5416.1/3 | TC-5591 | test_TC_5591_the_count_equals_the_day_by_day_reference_within_60_day_checks | full |
| LLR-5416.2/1 | TC-5592 | test_TC_5592_the_perf_floor_holds_with_workdays_holidays | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5411/1 | LLR-5412.1, LLR-5412.2, LLR-5412.3 | test_AT_5411_the_setup_counters_row_cycles_and_saves | full |
| AT-5412/1 | LLR-5413.2, LLR-5413.3, LLR-5414.1, LLR-5414.3 | test_AT_5412_workdays_changes_the_counts_on_screen | full |
| AT-5413/1 | LLR-5414.1, LLR-5415.2 | test_AT_5413_workdays_holidays_skips_holidays | full |
| AT-5414/1 | LLR-5413.1, LLR-5414.4 | test_AT_5414_calendar_mode_is_byte_identical | full |

## Notes on how the tests reach the behaviour

- Every expected count and token is loaded from `examples.json` (a key per due/stamp date, with
  the `due_token`/`late_chip`/`ahead_chip`/`late_fact`/`due_fact`/`date_chip`/`age_dot`/`ago`/
  `done_ago` strings per mode) or computed HERE from the requirement's definition (a local
  gap-rule oracle) — never retyped and never hand-counted.
- The layer-0 tests reach `taskboard.models` and `taskboard.views` lazily. On base
  `counter_mode`/`counter_days` do not exist, so TC-5541..5543 and TC-5591..5592 SKIP there (an
  import error proves nothing). The counter sites DO exist on base but count `d`, so TC-5562,
  TC-5563, TC-5571..5574 and TC-5581..5582 run RED there — the sites read `+3d` where the
  requirement reads `+1wd`. TC-5561 (calendar mode), TC-5564 (unreadable dates) and TC-5575 (the
  exclusions) already hold on base and stay GREEN there. The tests call a site with its new
  `board`/`task` arguments only when `models.counter_mode` exists, else with the base's
  signature — that is what makes the base RED show `+3d` rather than a TypeError.
- The counter sites resolve their calendar through `counter_days(a, b, board, task)`, which
  itself reads `counter_mode(board)` and, in `workdays_holidays`, `task_calendar(board, task)`.
  Layer-0 tests build a `Board` with the wanted `settings["calendar"]["counters"]` and freeze
  `models.date`/`views.date` to TODAY 2026-12-11 (the same `_Today` seam the suite's other tests
  use).
- The app tests import only names that exist on base (`models`, `app`), freeze the `date` the app
  and models read to 2026-12-11, and keep boards under `tmp_path` only (the suite-wide `Path.home`
  seam in `conftest.py` plus tmp boards keep the operator's home and boards untouched).
- AT-5411 drives the Setup through real keys: `0` opens Setup, `tab` reaches the calendar section
  (incC1's four-section cycle), `space` cycles, `ctrl+s` saves and `esc` discards. The `counters`
  row is found by the app's own `_calendar_row` classifier (which names the `counters` row),
  never a hand-counted index.
- TC-5555 drives the same Setup path and presses `↵` on the `counters` row, asserting it cycles
  the unit exactly as `space` does (LLR-5412.5); the `↵` dispatch is `action_setup_edit`'s
  calendar-section branch (incC1's I-C1-4), and this test pins only the counters-row case.
- TC-5575 reaches the exclusions through their own pure seats: `urgency` (`views.py:506`), `ago`
  (`views.py:8364`), `plan_finish_text` (`views.py:3103`) and `report._due_word` (`report.py:85`),
  asserting each stays calendar-day regardless of the unit.
- The E5 fix pass's TC-5576..5579 (R-E5-1, R-E5-2) read the product's own painted text, never a
  retyped position: TC-5576 reads the seat (`views.milestone_mark`) and the gantt milestone lane
  (`views.gantt_milestone_row` over a `GanttAxis` built for the lane — its pass 3 is where the late
  chip is painted); TC-5577 presses `M` on a `tmp_path` board through the pilot and reads
  `app._notifications`, the toast of `action_milestone_toggle`; TC-5578 takes the `LaneFacts`
  `lanes_of` returns and reads `pressure_chip` (through `inspect.signature`, so the pre-fix
  one-argument signature still runs), `_grid_c_hub` and `lead_band`'s tail row; TC-5579 holds every
  one of those seats in calendar mode. Their expected tokens come from `examples.json`,
  cross-checked against `_gap_law` — the gap rule re-derived day by day in the test file, never
  the product's `counter_days`.
- TC-5561 compares the calendar-mode frame against the committed golden frames
  (`tests/band_shed_base_frames.json` / `tests/band_shed_app_frames.json`) and the perf-floor
  byte-identity, so "byte-identical" is measured on the product's own frames, not retyped.
- TC-5591 asserts the observable equality of LLR-5416.1 — the count equals the day-by-day
  `workdays_between` reference on every example in `examples.json` — and bounds the work
  white-box: it instruments `Calendar.is_workday` and asserts that counting the far range
  2026-12-11 → 2028-12-11 calls it at most 60 times (R-E1-30); the arithmetic or memoised form is
  the implementer's choice, never the test's.

## Open gaps

- GREEN was not run here: this worktree is the base (incC1 merged, no counters code); the slice
  lands in other worktrees. The layer-0 and app tests are verified RED/SKIP/GREEN on the base
  tree only — never against the real implementation.
- The golden frames that pin the calendar-mode tokens (`band_shed_*.json` and the perf-floor
  byte-identity) are the base's; the E4 implementer must re-baseline nothing — LLR-5413.1 requires
  them to stay byte-identical, not to change.
