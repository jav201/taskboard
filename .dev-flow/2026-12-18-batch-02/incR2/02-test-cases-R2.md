# Test cases — incR2, the metrics engine (batch 2026-12-18-batch-02)

Requirements: `incR2/01-requirements.md` (they win). Examples: `incR2/examples/examples.json`
(every expected value is read from it; none is retyped). Format: the tester card
(`/home/javierg/.claude/skills/dev-flow/roles/tester.md`), one row per alternative of a
requirement: `<requirement id>/<n> | example id | test name | full or partial`.

Test files (all new):

| key | file | layer |
|---|---|---|
| F | `tests/postmortem_fixture.py` | shared seams: the examples loader; `need()` (lazy `importlib`, so every file collects on base); the fixture board written from `fixture.board_json` to `tmp_path` and read by `models.Board.load`; the records `json.loads` of each `fixture.history_jsonl` line; the MX calendar (`dates.Calendar(holidays=models._board_holidays(("MX",), (), (), 2026))`); TODAY frozen to `today`; `plain()` turning a result into the JSON shape of `examples.json` (dates as ISO text) |
| P | `tests/test_postmortem.py` | layer 0: `postmortem.compile_postmortem` over the fixture — the compilation, end and start days, records, stages, the ladder's agreement, roadblocks, owners, weeks, unforeseen, slips, lead times, gap notes |
| B | `tests/test_postmortem_bounds.py` | layer 0: hostile records and stored values, purity (patched clock and file seams, a fresh interpreter's `sys.modules`, inputs before and after), the working-day index against `dates.workdays_between`, the two timed cases (best of 3, `time.perf_counter`, as `tests/test_added_list.py:633` does) |

Seams are lazy (`need("taskboard.postmortem", "compile_postmortem")` inside each body): on base
every file collects and every node fails RED on the missing module. No behaviour exists on base
(card rule 5: no RED transcript is owed), except TC-7223's guard, which is GREEN on base by
design (the ladder is unchanged). The timed cases build the load with `performance.recipe`
(seed 5942) and assert the time and the shape of `performance.load_result`. No real clipboard,
no network, `Path.home()` faked by `tests/conftest.py`, boards under `tmp_path`. The law guards
(`test_english.py`, `test_markup_census.py`, `test_markup_sites.py`, `test_hygiene.py`) run
unchanged: `postmortem.py`'s literals are English and it paints nothing.

Full / partial (card rule 3): *full* = `compile_postmortem`, the one public call R3 makes,
produces what the test asserts. R2 has no screen: the engine's public call is its route; R3's ATs
pilot the view. *partial* = a row that asserts a private helper's value (`_Workdays`) beside the
public-call row that is full.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5930/1 | `acme, app, initech, unknown_project` | P::test_at_5930_portal_acme_closed | full |
| HLR-5931/1 | `order.reversed_equal, hostil.skipped_records, unreadable` | P::test_at_5931_a_damaged_log | full |
| HLR-5932/1 | `acme.stages, app.stages` | P::test_at_5932_planned_against_actual | full |
| HLR-5933/1 | `agreement` | P::test_at_5933_the_ladder_agrees | full |
| HLR-5934/1 | `acme.roadblocks.rows, initech.roadblocks.rows` | P::test_at_5934_roadblocks | full |
| HLR-5935/1 | `acme.roadblocks.owners` | P::test_at_5935_roadblocks_by_owner | full |
| HLR-5936/1 | `acme.entries` | P::test_at_5936_entries_per_week | full |
| HLR-5937/1 | `acme.unforeseen` | P::test_at_5937_the_unforeseen | full |
| HLR-5938/1 | `acme.slips` | P::test_at_5938_slips | full |
| HLR-5939/1 | `acme.phases` | P::test_at_5939_lead_times | full |
| HLR-5940/1 | `app (notes), empty_history` | P::test_at_5940_a_partial_history_says_so | full |
| HLR-5941/1 | `hostil, unknown_project, skipped.cases` | B::test_at_5941_hostile_input | full |
| HLR-5942/1 | `acme, hostil, performance` | B::test_at_5942_pure_and_bounded | full |
| LLR-5930.1/1 | `acme, app, globex, initech, hostil` | P::test_tc_7200_each_project_compiles_to_its_example | full |
| LLR-5930.2/1 | `acme.closed, globex.closed` | P::test_tc_7201_completed_and_cancelled_are_closed | full |
| LLR-5930.2/2 | `initech.closed, end_day.initech_archived, end_day.acme_reopened` | P::test_tc_7201_archived_or_on_track_is_not_closed | full |
| LLR-5930.3/1 | `end_day.acme, end_day.globex` | P::test_tc_7202_the_status_record_gives_the_end_day | full |
| LLR-5930.4/1 | `end_day.app, end_day.acme_without_status_record, empty_history.end` | P::test_tc_7203_no_status_record_ends_at_the_last_activity | full |
| LLR-5930.5/1 | `end_day.globex_no_activity` | P::test_tc_7204_no_activity_ends_today | full |
| LLR-5930.6/1 | `end_day.initech, end_day.acme_reopened, hostil.end` | P::test_tc_7205_an_open_project_ends_today | full |
| LLR-5930.7/1 | `project_start.initech, initech_start_date, acme.start, hostil.start` | P::test_tc_7206_the_earliest_stage_start_is_the_start | full |
| LLR-5930.7/2 | `project_start.initech_no_stages` | P::test_tc_7206_the_start_date_when_no_stage_starts | full |
| LLR-5930.7/3 | `project_start.no_start, project_start.after_end` | P::test_tc_7206_no_start_or_after_the_end_is_none | full |
| LLR-5930.8/1 | `unknown_project` | P::test_tc_7207_an_unknown_project_is_none | full |
| LLR-5931.1/1 | `order.reversed_equal, acme` | P::test_tc_7208_records_read_by_moment_not_file_order | full |
| LLR-5931.2/1 | `app.phases.rows` | P::test_tc_7209_kindless_records_are_phase_moves | full |
| LLR-5931.2/3 | `hostil.phases.rows (Doing, the undo's phase line)` | B::test_tc_7209_a_phase_kind_line_is_a_phase_move | full |
| LLR-5931.2/2 | `acme.unforeseen (foreseen 7, unknown 1)` | P::test_tc_7209_a_kindless_birth_dates_a_task | full |
| LLR-5931.3/1 | `acme.phases.rows (Backlog 10)` | P::test_tc_7210_a_record_belongs_by_its_project | full |
| LLR-5931.3/2 | `acme.unforeseen (a09 moved)` | P::test_tc_7210_a_reassignment_belongs_by_its_to | full |
| LLR-5931.3/3 | `app.phases.rows` | P::test_tc_7210_a_kindless_record_belongs_by_its_task | full |
| LLR-5931.4/1 | `skipped.cases (8 unreadable)` | B::test_tc_7211_unreadable_records_are_skipped_and_counted | full |
| LLR-5931.5/1 | `skipped.cases (to 12, stage 7, project list, kind list), skipped.total` | B::test_tc_7212_damaged_kinds_and_fields_are_skipped | full |
| LLR-5931.6/1 | `skipped.cases (blocked, comment), acme.skipped_records` | B::test_tc_7213_unknown_kinds_are_ignored_not_skipped | full |
| LLR-5931.7/1 | `unreadable` | P::test_tc_7214_none_records_give_the_unreadable_note | full |
| LLR-5931.7/2 | `unreadable_int` | P::test_tc_7214_a_non_list_reads_as_unreadable | full |
| LLR-5931.7/3 | `unreadable.roadblocks, acme.roadblocks` | P::test_tc_7214_board_fed_sections_still_compile | full |
| LLR-5932.1/1 | `acme.stages.rows, hostil.stages.rows, globex.stages.rows` | P::test_tc_7215_one_row_per_stage_in_stored_order | full |
| LLR-5932.2/1 | `acme.stages.rows (planned, history)` | P::test_tc_7216_the_plan_as_first_set | full |
| LLR-5932.2/2 | `hostil.stages.rows (h6)` | P::test_tc_7216_unreadable_values_are_passed_over | full |
| LLR-5932.3/1 | `app.stages.rows (stored)` | P::test_tc_7217_no_stage_record_takes_the_stored_plan | full |
| LLR-5932.3/2 | `unreadable.stages.rows` | P::test_tc_7217_no_history_takes_the_stored_plan | full |
| LLR-5932.4/1 | `acme.stages.rows (planned_days)` | P::test_tc_7218_planned_days_both_ends_counted | full |
| LLR-5932.4/2 | `hostil.stages.rows (Borde, Al revés)` | P::test_tc_7218_no_planned_days_without_both_days | full |
| LLR-5932.5/1 | `acme, app, globex (delta)` | P::test_tc_7219_delta_is_actual_minus_planned | full |
| LLR-5932.6/1 | `agreement.rows (why), messages.why` | P::test_tc_7220_the_first_reason_that_applies | full |
| LLR-5933.1/1 | `agreement` | P::test_tc_7221_every_ladder_stage_reads_the_same_days | full |
| LLR-5933.2/1 | `agreement.rows (ladder null)` | P::test_tc_7222_no_ladder_record_no_actual_days | full |
| LLR-5933.3/1 | — | P::test_tc_7223_plan_py_is_unchanged (`git diff --quiet 489c32c -- taskboard/plan.py` via `subprocess`, skipped when git is absent) | full |
| LLR-5933.3/2 | `tests/test_plan_ladder.py` | the batch-8 suite itself, run in E4's segment (TC-6726..TC-6736, TC-6765, TC-6769) | full |
| LLR-5934.1/1 | `acme.roadblocks.rows` | P::test_tc_7224_one_row_per_roadblock_with_its_resolution | full |
| LLR-5934.2/1 | `acme.roadblocks.rows (resolved), app.roadblocks.rows` | P::test_tc_7225_days_open_in_working_days | full |
| LLR-5934.3/1 | `acme e12, initech i01, end_day.acme_reopened` | P::test_tc_7226_an_open_roadblock_counts_to_the_end_day | full |
| LLR-5934.4/1 | `acme.roadblocks.rows (days_silent)` | P::test_tc_7227_days_without_follow_up_note_by_note | full |
| LLR-5934.4/2 | `initech.roadblocks.rows, app.roadblocks.rows` | P::test_tc_7227_days_without_follow_up_open_and_old | full |
| LLR-5934.5/1 | `hostil.roadblocks.rows (x02)` | B::test_tc_7228_a_resolution_before_the_opening_counts_zero | full |
| LLR-5934.6/1 | `hostil.skipped_entries, hostil.roadblocks, hostil.entries` | B::test_tc_7229_out_of_reach_entries_are_skipped | full |
| LLR-5935.1/1 | `acme.roadblocks.owners, initech.roadblocks.owners` | P::test_tc_7230_owner_totals | full |
| LLR-5935.2/1 | `acme.roadblocks.owners (order)` | P::test_tc_7231_the_busiest_owner_first | full |
| LLR-5935.3/1 | `acme.roadblocks.owners (labels)` | P::test_tc_7232_owner_labels | full |
| LLR-5935.3/2 | `messages.no_owner` | P::test_tc_7232_no_owner_equals_the_strips_label (against `views.STAGE_OWNERLESS`) | full |
| LLR-5936.1/1 | `acme.entries.weeks (W48, W49)` | P::test_tc_7233_iso_weeks_monday_first | full |
| LLR-5936.2/1 | `acme.entries.weeks, app.entries.weeks, globex.entries.weeks` | P::test_tc_7234_every_week_first_to_last | full |
| LLR-5936.3/1 | `acme.entries.totals, hostil.entries.totals` | P::test_tc_7235_totals_per_kind | full |
| LLR-5937.1/1 | `acme.unforeseen.rows (sources)` | P::test_tc_7236_the_added_day_and_its_source | full |
| LLR-5937.1/2 | `unreadable.unforeseen.rows` | P::test_tc_7236_with_no_records_the_created_stamp | full |
| LLR-5937.2/1 | `acme.unforeseen, app.unforeseen` | P::test_tc_7237_added_after_the_start_is_unforeseen | full |
| LLR-5937.3/1 | `acme.unforeseen (unknown 1), messages.unknown_one` | P::test_tc_7238_one_unknown_added_day | full |
| LLR-5937.3/2 | `hostil.unforeseen (unknown 2), messages.unknown_many` | B::test_tc_7238_offset_and_far_stamps_are_unknown | full |
| LLR-5937.4/1 | `project_start.no_start, project_start.after_end, messages.no_start` | P::test_tc_7239_no_start_lists_none | full |
| LLR-5938.1/1 | `acme.slips.rows` | P::test_tc_7240_slips_later_by_a_working_day | full |
| LLR-5938.1/2 | `initech.slips.rows` | P::test_tc_7240_an_open_projects_slip | full |
| LLR-5938.2/1 | `acme.slips` | P::test_tc_7241_rows_order_and_totals | full |
| LLR-5938.3/1 | `acme.slips.rows (a06, a08 absent)` | P::test_tc_7242_set_or_cleared_is_not_a_slip | full |
| LLR-5938.3/2 | `hostil.slips.rows` | B::test_tc_7242_unreadable_or_far_days_are_not_slips | full |
| LLR-5938.4/1 | `acme.slips.rows (a13)` | P::test_tc_7243_a_deleted_tasks_slip_has_no_title | full |
| LLR-5938.5/1 | `acme.slips.rows (a07), mutants.undo_ignored` | P::test_tc_7258_an_undone_slip_is_withdrawn | full |
| LLR-5939.1/1 | `acme.phases.rows` | P::test_tc_7244_a_stay_runs_to_the_next_move | full |
| LLR-5939.2/1 | `acme.phases.rows, initech.phases.rows` | P::test_tc_7245_per_phase_count_median_max_open | full |
| LLR-5939.3/1 | `hostil.phases, acme.phases.left_out` | B::test_tc_7246_a_phase_off_the_board_is_left_out | full |
| LLR-5940.1/1 | `acme/app/globex/initech/hostil since` | P::test_tc_7247_since_is_the_boards_first_day | full |
| LLR-5940.2/1 | `app.stages.notes, app.slips.notes, app.phases.notes, acme notes` | P::test_tc_7248_no_data_before_the_log_began | full |
| LLR-5940.2/2 | `hostil.phases.notes` | B::test_tc_7248_no_data_before_the_first_phase_move | full |
| LLR-5940.3/1 | `empty_history, messages.no_records, messages.what` | P::test_tc_7249_an_empty_history_says_so | full |
| LLR-5941.1/1 | `hostil (names, titles, texts)` | B::test_tc_7250_texts_come_back_as_held | full |
| LLR-5941.1/2 | `texts.in_memory_title` | B::test_tc_7250_a_control_byte_held_in_memory_comes_back | full |
| LLR-5941.2/1 | `hostil (Borde, Del año 9999, h-t1)` | B::test_tc_7251_far_stored_days_read_as_none | full |
| LLR-5941.3/1 | `hostil, unreadable, unreadable_int, unknown_project, skipped.cases` | B::test_tc_7252_any_input_never_raises | full |
| LLR-5942.1/1 | `acme, hostil (seams patched)` | B::test_tc_7253_no_file_no_clock | full |
| LLR-5942.1/2 | — | B::test_tc_7253_no_app_views_or_textual_imported | full |
| LLR-5942.2/1 | `purity.inputs_unchanged` | B::test_tc_7254_inputs_unchanged | full |
| LLR-5942.3/1 | `workdays_check` | B::test_tc_7255_the_index_counts_as_workdays_between | partial |
| LLR-5942.3/2 | `acme.roadblocks.rows, acme.stages.rows` | B::test_tc_7255_counts_through_the_public_call | full |
| LLR-5942.4/1 | `performance.load, performance.load_result` | B::test_tc_7256_the_load_within_200_ms | full |
| LLR-5942.5/1 | `performance.wide, performance.wide_result` | B::test_tc_7257_forty_years_of_entries_within_200_ms | full |

## Counts

13 AT rows (one per HLR), 82 LLR alternative rows over 59 LLRs (TC-7200..TC-7258); 95 rows in
all. Every TC id of `01-requirements.md` appears in a test name above, except TC-7223's second
row, which is the batch-8 suite itself.
