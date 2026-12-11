# Test cases — incB3, working days (batch 2026-12-10-batch-01)

Requirements: `01-requirements.md` (US-5121 · HLR-5121..5126 · LLR-5121.1–5126.3 · AT-5121..5124).
Tests: `tests/test_working_days.py` (layer 0 over the pure `taskboard.dates`, `models.plan_move`
and `views.plan_finish_text` + the three surfaces) and `tests/test_working_days_app.py` (the keys,
the message, the notice and the four ATs through Textual's pilot).
Every expected date is read from `incB3/examples/examples.json` (the requirement's own thresholds,
computed by `examples/compute_examples.py`); none is retyped by hand. TODAY is the requirements'
fixed Wednesday 2026-12-09, a key of `examples.json`, unless a row names another TODAY (also a key
of `examples.json`).

Layer split: `Calendar`, `is_workday`, `add_workdays`, `workdays_between`,
`last_workday_on_or_before`, `first_workday_after`, `board_calendar` and the working-day
`plan_move`/`plan_finish_text` are tested at layer 0 in `tests/test_working_days.py`; the keys, the
notice and the toast are app behaviour and are tested in `tests/test_working_days_app.py` through
the pilot. The working-day seams are reached LAZILY inside each test body, so both files collect on
the base tree; layer-0 tests of functions that do not exist on base (the `dates` working-day
functions) SKIP there, and every test whose behaviour exists on base (the keys move one calendar
day, the cascade shifts calendar days, the gap says `d`) fails RED there.

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5121/1 | AT-5121 | test_AT_5121_the_keys_move_by_working_days | full |
| HLR-5122/1 | AT-5121 | test_AT_5121_the_keys_move_by_working_days | full |
| HLR-5123/1 | AT-5122 | test_AT_5122_the_cascade_moves_by_working_days | full |
| HLR-5124/1 | AT-5123 | test_AT_5123_the_gap_reads_working_days | full |
| HLR-5125/1 | AT-5122 | test_AT_5122_the_cascade_moves_by_working_days | full |
| HLR-5126/1 | AT-5124 | test_AT_5124_the_notice_shows_once_and_saves | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5121.1/1 | TC-5251 | test_TC_5251_saturday_and_sunday_are_not_working_days | full |
| LLR-5121.1/2 | TC-5251 | test_TC_5251_saturday_and_sunday_are_not_working_days | full |
| LLR-5121.1/3 | TC-5251 | test_TC_5251_saturday_and_sunday_are_not_working_days | full |
| LLR-5121.1/4 | TC-5251 | test_TC_5251_saturday_and_sunday_are_not_working_days | full |
| LLR-5121.2/1 | TC-5252 | test_TC_5252_add_workdays_moves_by_working_days | full |
| LLR-5121.2/2 | TC-5252 | test_TC_5252_add_workdays_moves_by_working_days | full |
| LLR-5121.2/3 | TC-5252 | test_TC_5252_add_workdays_moves_by_working_days | full |
| LLR-5121.2/4 | TC-5252 | test_TC_5252_add_workdays_moves_by_working_days | full |
| LLR-5121.3/1 | TC-5253 | test_TC_5253_workdays_between_counts_working_days_and_last_workday | full |
| LLR-5121.3/2 | TC-5253 | test_TC_5253_workdays_between_counts_working_days_and_last_workday | full |
| LLR-5121.3/3 | TC-5253 | test_TC_5253_workdays_between_counts_working_days_and_last_workday | full |
| LLR-5121.3/4 | TC-5253 | test_TC_5253_workdays_between_counts_working_days_and_last_workday | full |
| LLR-5122.1/1 | TC-5261 | test_TC_5261_plus_moves_to_the_first_working_day_after | full |
| LLR-5122.1/2 | TC-5261 | test_TC_5261_plus_moves_to_the_first_working_day_after | full |
| LLR-5122.1/3 | TC-5261 | test_TC_5261_plus_moves_to_the_first_working_day_after | full |
| LLR-5122.2/1 | TC-5262 | test_TC_5262_minus_moves_to_the_last_working_day_before | full |
| LLR-5122.2/2 | TC-5262 | test_TC_5262_minus_moves_to_the_last_working_day_before | full |
| LLR-5122.2/3 | TC-5262 | test_TC_5262_minus_moves_to_the_last_working_day_before | full |
| LLR-5122.3/1 | TC-5263 | test_TC_5263_an_undated_task_bumps_from_today | full |
| LLR-5122.3/2 | TC-5263 | test_TC_5263_an_undated_task_bumps_from_today | full |
| LLR-5122.4/1 | TC-5264 | test_TC_5264_a_milestone_moves_whole | full |
| LLR-5123.1/1 | TC-5271 | test_TC_5271_push_moves_the_dependent_by_working_days | full |
| LLR-5123.1/2 | TC-5271 | test_TC_5271_push_moves_the_dependent_by_working_days | full |
| LLR-5123.2/1 | TC-5272 | test_TC_5272_a_no_start_dependent_moves_by_working_days | full |
| LLR-5123.2/2 | TC-5272 | test_TC_5272_a_no_start_dependent_moves_by_working_days | full |
| LLR-5123.3/1 | TC-5273 | test_TC_5273_together_moves_the_downstream_by_working_days | full |
| LLR-5123.3/2 | TC-5273 | test_TC_5273_together_moves_the_downstream_by_working_days | full |
| LLR-5123.4/1 | TC-5274 | test_TC_5274_every_cascaded_date_is_a_weekday | full |
| LLR-5123.5/1 | TC-5275 | test_TC_5275_the_dialog_stores_typed_dates_and_moves_dependents | full |
| LLR-5123.5/2 | TC-5275 | test_TC_5275_the_dialog_stores_typed_dates_and_moves_dependents | full |
| LLR-5124.1/1 | TC-5281 | test_TC_5281_the_gap_counts_working_days | full |
| LLR-5124.1/2 | TC-5281 | test_TC_5281_the_gap_counts_working_days | full |
| LLR-5124.1/3 | TC-5281 | test_TC_5281_the_gap_counts_working_days | full |
| LLR-5124.1/4 | TC-5281 | test_TC_5281_the_gap_counts_working_days | full |
| LLR-5124.1/5 | TC-5281 | test_TC_5281_the_gap_counts_working_days | full |
| LLR-5124.2/1 | TC-5282 | test_TC_5282_the_three_surfaces_write_wd_never_d | full |
| LLR-5124.2/2 | TC-5282 | test_TC_5282_the_three_surfaces_write_wd_never_d | full |
| LLR-5124.2/3 | TC-5282 | test_TC_5282_the_three_surfaces_write_wd_never_d | full |
| LLR-5125.1/1 | TC-5291 | test_TC_5291_the_past_due_amount_counts_working_days | full |
| LLR-5125.2/1 | TC-5292 | test_TC_5292_the_message_writes_N_wd_past_diamond | full |
| LLR-5125.3/1 | TC-5293 | test_TC_5293_the_shift_amounts_read_working_days | full |
| LLR-5125.3/2 | TC-5293 | test_TC_5293_the_shift_amounts_read_working_days | full |
| LLR-5126.1/1 | TC-5301 | test_TC_5301_a_board_without_calendar_shows_the_notice_once | full |
| LLR-5126.2/1 | TC-5302 | test_TC_5302_the_notice_sets_the_setting_in_memory_only | full |
| LLR-5126.2/2 | TC-5302 | test_TC_5302_the_notice_sets_the_setting_in_memory_only | full |
| LLR-5126.2/3 | TC-5302 | test_TC_5302_the_notice_sets_the_setting_in_memory_only | full |
| LLR-5126.3/1 | TC-5303 | test_TC_5303_a_reopened_board_shows_no_notice | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5121/1 | LLR-5122.1, LLR-5122.2, LLR-5122.3 | test_AT_5121_the_keys_move_by_working_days | full |
| AT-5122/1 | LLR-5123.1, LLR-5123.4, LLR-5125.1, LLR-5125.2, LLR-5125.3 | test_AT_5122_the_cascade_moves_by_working_days | full |
| AT-5123/1 | LLR-5124.1, LLR-5124.2 | test_AT_5123_the_gap_reads_working_days | full |
| AT-5124/1 | LLR-5126.1, LLR-5126.2, LLR-5126.3 | test_AT_5124_the_notice_shows_once_and_saves | full |

## Notes on how the tests reach the behaviour

- Every expected date is loaded from `examples.json` (`_exp`) or computed HERE from the requirement's
  definition (a local working-day oracle) — never retyped and never hand-counted. A position, length
  or width is asserted only on the text the renderers/board actually produce.
- The layer-0 tests reach `taskboard.dates`, `taskboard.models` and `taskboard.views` lazily
  (`importlib.import_module` + `getattr` inside each test body). On base the `dates` working-day
  functions do not exist, so TC-5251..5253 SKIP there (an import error proves nothing); `plan_move`
  and `plan_finish_text` DO exist on base, so TC-5271..5275, TC-5291 and TC-5281..5282 run RED there
  (base shifts calendar days and writes `d`). `plan_finish_text` gains a required `cal` (I-B3-3), so
  the tests call it with three arguments only when `models.Calendar` exists, else with the base's two
  — that is what makes the RED show `d` rather than a TypeError.
- The app tests import only names that exist on base (`models`, `app`), freeze the `date` the app and
  models read to 2026-12-09 (the same `_Today` seam the suite's other tests use), and boards live
  under `tmp_path` only — the operator's home and boards are never touched, and `tests/conftest.py`
  already points `Path.home()` at a temporary folder.
- TC-5275 is layer 0 over `plan_move`: the dialog's calendar-day delta for the edited task arrives as
  the `due_delta`, so the test asserts the moved task's planned due is the calendar result (12-12, as
  typed) while its dependent moves by working days (12-14) — the R-E1-8 split, without driving the
  dialog itself.
- TC-5282 reuses fixture F of incA2 (`tests/test_project_finish.py::fixture_f`, TODAY 2026-01-08) for
  the three surfaces, because the requirement's LLR-5124.2 threshold names that fixture and its
  committed values `examples.json` `fixture_F_portal` / `fixture_F_signals`.

## Open gaps

- GREEN was not run here: this worktree is the base (9acd43b, no working-day code); G1 and G2 land in
  other worktrees. The layer-0 tests were smoke-verified against a spec-conforming scratch stub built
  from `compute_examples.py`'s rules, never against the real implementation.
- The existing calendar-day cascade/keys tests (`tests/test_cascade.py`,
  `tests/test_cascade_app.py`'s date assertions, `tests/test_app.py`'s bump dates) pin the superseded
  calendar-day dates, not the `d` unit; they are NOT amended requirements and are left for the
  implementers to re-baseline with the working-day dates.
- The committed band golden frames `tests/band_shed_base_frames.json` and
  `tests/band_shed_app_frames.json` still carry the calendar-day gap (`3d spare`, `▲3d over`, `14d
  spare`, …). They can only be regenerated by running the committed generators
  (`tests/make_band_shed_base_frames.py` / `make_band_shed_app_frames.py`) against the merged
  worktree, so they are left open here.
- AT-5123's text names keys `1`, `4` and `6`, but the three plan-finish surfaces the requirement's
  LLR-5124.2 and the slice name are the gantt span row, the kanban band and the chain-map band —
  keys `3`, `4`, `6`. Key `1` (lanes) draws no `ends` fact, so AT-5123 drives keys 3/4/6 and this
  apparent typo is left to the conductor.
