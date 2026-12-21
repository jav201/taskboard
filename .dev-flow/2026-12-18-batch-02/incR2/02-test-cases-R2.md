# Test cases — incR2, the metrics engine (batch 2026-12-18-batch-02)

Requirements: `incR2/01-requirements.md` (they win). Examples: `incR2/examples/examples.json`
(every expected value is read from it; none is retyped). Format: the tester card
(`/home/javierg/.claude/skills/dev-flow/roles/tester.md`), one row per alternative of a
requirement: `<requirement id>/<n> | example id | test name | full or partial`.

Test files (all new):

| key | file | layer |
|---|---|---|
| F | `tests/postmortem_fixture.py` | shared seams: the examples loader; `need()` (lazy `importlib`, so every file collects on base); the fixture board written from `fixture.board_json` to `tmp_path` and read by `models.Board.load`; the records: the `fixture.history_jsonl` lines written to `tmp_path/history.jsonl` and read by R1's `history.read(board_path, every_kind=True)` (R-E3-B9-11: no record is built by hand; `records(lines)` does this for any list of lines); the MX calendar (`dates.Calendar(holidays=models._board_holidays(("MX",), (), (), 2026))`); TODAY frozen to `today`; `plain()` turning a result into the JSON shape of `examples.json` (dates as ISO text) |
| P | `tests/test_postmortem.py` | layer 0: `postmortem.compile_postmortem` over the fixture — the compilation, end and start days, records, stages, the ladder's agreement, roadblocks, owners, weeks, unforeseen, slips, lead times, gap notes |
| B | `tests/test_postmortem_bounds.py` | layer 0: damaged lines through R1's reader and hostile stored values, purity (patched clock and file seams, a fresh interpreter's `sys.modules`, inputs before and after), the working-day index against `dates.workdays_between`, the tray cross-check against `views.silent_wd`, the two timed cases (`tests/plan_fixture.timed` and `assert_within`: a warm-up, the best of 5, the GC paused, a printed `TIMING` line; E3-R2-11, R-E4-B8-12) |

Seams are lazy (`need("taskboard.postmortem", "compile_postmortem")`, `need("taskboard.plan",
"stage_days")` inside each body): on base every file collects and every node fails RED on the
missing name. No behaviour exists on base (card rule 5: no RED transcript is owed). The E1 guard
TC-7223/1 (`git diff 489c32c -- taskboard/plan.py`) is withdrawn (R-E3-B9-12): it failed on CI's
shallow checkout; TC-7223 now checks `plan.stage_days` against `plan.finished_stages`. The timed
cases build the load with `performance.recipe` (seed 5942: written by R1's writer, read by R1's
reader, outside the timer) and assert the time and the shape of `performance.load_result`. No real clipboard,
no network, `Path.home()` faked by `tests/conftest.py`, boards under `tmp_path`. The law guards
(`test_english.py`, `test_markup_census.py`, `test_markup_sites.py`, `test_hygiene.py`) run
unchanged: `postmortem.py`'s literals are English and it paints nothing.

Full / partial (card rule 3): *full* = `compile_postmortem`, the one public call R3 makes,
produces what the test asserts. R2 has no screen: the engine's public call is its route; R3's ATs
pilot the view. *partial* = a row that asserts a private helper's value (`_Workdays`) beside the
public-call row that is full.

R2 integration (R-E3-B9-19, R-E4-B9-13): LLR-5932.9/1–/2 (`StageRow.size_end`, TC-7270) and
LLR-5942.1/3 (the sealed environment) are added; TC-7206 and TC-7239 read the late stage from
`project_start.after_end_stage` instead of retyping it.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5930/1 | `acme, app, initech, unknown_project` | P::test_at_5930_portal_acme_closed | full |
| HLR-5931/1 | `order.reversed_equal, hostil.skipped_records, skipped.cases` | P::test_at_5931_a_damaged_log | full |
| HLR-5932/1 | `acme.stages, app.stages, initech.stages` | P::test_at_5932_planned_against_actual | full |
| HLR-5933/1 | `agreement, stage_days` | P::test_at_5933_the_ladder_agrees | full |
| HLR-5934/1 | `acme.roadblocks.rows, initech.roadblocks.rows` | P::test_at_5934_roadblocks | full |
| HLR-5935/1 | `acme.roadblocks.owners` | P::test_at_5935_roadblocks_by_owner | full |
| HLR-5936/1 | `acme.entries` | P::test_at_5936_entries_per_week | full |
| HLR-5937/1 | `acme.unforeseen` | P::test_at_5937_the_unforeseen | full |
| HLR-5938/1 | `acme.slips` | P::test_at_5938_slips | full |
| HLR-5939/1 | `acme.phases` | P::test_at_5939_lead_times | full |
| HLR-5940/1 | `app (notes), route, empty_history` | P::test_at_5940_a_partial_history_says_so | full |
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
| LLR-5930.7/3 | `project_start.no_start, project_start.after_end, project_start.after_end_stage` | P::test_tc_7206_no_start_or_after_the_end_is_none | full |
| LLR-5930.8/1 | `unknown_project` | P::test_tc_7207_an_unknown_project_is_none | full |
| LLR-5930.9/1 | `acme.summary, initech.summary, globex.summary, project_start.no_start.summary, mutants.last_set_summary` | P::test_tc_7259_the_projects_plan_against_actual | full |
| LLR-5930.10/1 | `acme.summary` and each project's sections | P::test_tc_7260_the_summary_row_totals_its_sections | full |
| LLR-5931.1/1 | `order.reversed_equal, acme, order.file_order_mutant` | P::test_tc_7208_records_read_by_moment_not_file_order | full |
| LLR-5931.2/1 | `app.phases.rows, route.legacy_line_as_read` | P::test_tc_7209_legacy_lines_are_phase_moves | full |
| LLR-5931.2/2 | `acme.unforeseen (foreseen 7, unknown 1)` | P::test_tc_7209_a_legacy_birth_dates_a_task | full |
| LLR-5931.2/3 | `route.phase_undo_as_read, acme.phases.rows` | P::test_tc_7209_an_undos_phase_record_is_read | full |
| LLR-5931.3/1 | `acme.unforeseen (a09 moved), mutants.reassign_by_from` | P::test_tc_7210_a_project_move_belongs_by_its_to | full |
| LLR-5931.3/2 | `acme.slips.rows (p-acme, s3, a03)` | P::test_tc_7210_date_records_belong_by_their_project | full |
| LLR-5931.3/3 | `acme.end, acme.end_basis` | P::test_tc_7210_a_status_record_belongs_by_its_project | full |
| LLR-5931.4/1 | `skipped.cases (the two far moments), hostil.skipped_records, mutants.moment_no_reach` | B::test_tc_7211_far_moments_are_skipped_and_counted | full |
| LLR-5931.6/1 | `skipped.cases (blocked, deleted), acme.skipped_records, mutants.unknown_kind_skipped` | B::test_tc_7213_unread_kinds_are_ignored_not_skipped | full |
| LLR-5931.8/1 | `acme.phases.rows (Backlog 10), mutants.by_current_project` | P::test_tc_7261_a_legacy_line_belongs_to_its_tasks_project_that_day | full |
| LLR-5931.8/2 | `app.phases.rows` | P::test_tc_7261_with_no_project_move_the_current_project | full |
| LLR-5932.1/1 | `acme.stages.rows, hostil.stages.rows (Borde start none), globex.stages.rows` | P::test_tc_7215_one_row_per_stage_in_stored_order | full |
| LLR-5932.2/1 | `acme.stages.rows (planned, history)` | P::test_tc_7216_the_plan_as_first_set | full |
| LLR-5932.2/2 | `hostil.stages.rows (h6)` | P::test_tc_7216_null_and_far_values_are_passed_over | full |
| LLR-5932.3/1 | `app.stages.rows (stored)` | P::test_tc_7217_no_stage_record_takes_the_stored_plan | full |
| LLR-5932.3/2 | `empty_history.stages.rows` | P::test_tc_7217_no_history_takes_the_stored_plan | full |
| LLR-5932.4/1 | `acme.stages.rows (planned_days)` | P::test_tc_7218_planned_days_both_ends_counted | full |
| LLR-5932.4/2 | `hostil.stages.rows (Borde, Al revés)` | P::test_tc_7218_no_planned_days_without_both_days | full |
| LLR-5932.5/1 | `acme, app, globex (delta)` | P::test_tc_7219_delta_is_actual_minus_planned | full |
| LLR-5932.6/1 | `agreement.rows (why), messages.why` | P::test_tc_7220_the_first_reason_that_applies | full |
| LLR-5932.7/1 | `acme, initech, app, hostil (start_shift), mutants.shift_through` | P::test_tc_7262_the_start_shift | full |
| LLR-5932.7/2 | `workdays_check.examples (signed)` | B::test_tc_7262_the_signed_count | partial |
| LLR-5932.8/1 | `initech.stages.rows, globex.stages.rows (so_far), mutants.so_far_today` | P::test_tc_7263_an_active_stages_days_so_far | full |
| LLR-5932.9/1 | `size_end.rows, size_end.over_size, mutants.size_end_elapsed` (each row against R3's `dates.add_workdays` rule; R-E3-B9-19) | P::test_tc_7270_a_stages_size_end | full |
| LLR-5932.9/2 | `size_end.window_last_workday, size_end.past_window` (and 400 seeded starts and sizes against R3's rule) | B::test_tc_7270_the_size_end_by_the_index | partial |
| LLR-5933.1/1 | `agreement` | P::test_tc_7221_every_ladder_stage_reads_the_same_days | full |
| LLR-5933.2/1 | `agreement.rows (ladder null)` | P::test_tc_7222_no_ladder_record_no_actual_days | full |
| LLR-5933.3/1 | `stage_days` | P::test_tc_7223_stage_days_equals_the_ladder_on_every_stage | full |
| LLR-5933.3/2 | `tests/test_plan_ladder.py` | the batch-8 suite itself, run in E4's segment (TC-6726..TC-6736, TC-6765, TC-6769) | full |
| LLR-5934.1/1 | `acme.roadblocks.rows` | P::test_tc_7224_one_row_per_roadblock_with_its_resolution | full |
| LLR-5934.2/1 | `acme.roadblocks.rows (resolved), app.roadblocks.rows` | P::test_tc_7225_days_open_in_working_days | full |
| LLR-5934.3/1 | `acme e12, initech i01, end_day.acme_reopened` | P::test_tc_7226_an_open_roadblock_counts_to_the_end_day | full |
| LLR-5934.4/1 | `acme.roadblocks.rows (days_silent)` | P::test_tc_7227_days_without_follow_up_note_by_note | full |
| LLR-5934.4/2 | `initech.roadblocks.rows, app.roadblocks.rows` | P::test_tc_7227_days_without_follow_up_open_and_old | full |
| LLR-5934.4/3 | `tray_check.initech` | B::test_tc_7269_the_last_silence_equals_the_trays_count (against `views.silent_wd`, R0b; E3-R2-9) | full |
| LLR-5934.5/1 | `hostil.roadblocks.rows (x02)` | B::test_tc_7228_a_resolution_before_the_opening_counts_zero | full |
| LLR-5934.6/1 | `hostil.skipped_entries, hostil.roadblocks, hostil.entries` | B::test_tc_7229_out_of_reach_entries_are_skipped | full |
| LLR-5934.7/1 | `acme.roadblocks.rows (followups, silent), initech.roadblocks.rows, mutants.silent_day_before` | P::test_tc_7264_follow_up_days_and_silent_spans | full |
| LLR-5935.1/1 | `acme.roadblocks.owners, initech.roadblocks.owners` | P::test_tc_7230_owner_totals | full |
| LLR-5935.2/1 | `acme.roadblocks.owners (order)` | P::test_tc_7231_the_busiest_owner_first | full |
| LLR-5935.3/1 | `acme.roadblocks.owners (labels)` | P::test_tc_7232_owner_labels | full |
| LLR-5935.3/2 | `messages.no_owner` | P::test_tc_7232_no_owner_equals_the_strips_label (against `views.STAGE_OWNERLESS`) | full |
| LLR-5936.1/1 | `acme.entries.weeks (W48, W49)` | P::test_tc_7233_iso_weeks_monday_first | full |
| LLR-5936.2/1 | `acme.entries.weeks, app.entries.weeks, globex.entries.weeks` | P::test_tc_7234_every_week_first_to_last | full |
| LLR-5936.3/1 | `acme.entries.totals, hostil.entries.totals` | P::test_tc_7235_totals_per_kind | full |
| LLR-5937.1/1 | `acme.unforeseen.rows (sources)` | P::test_tc_7236_the_added_day_and_its_source | full |
| LLR-5937.1/2 | `empty_history.unforeseen.rows` | P::test_tc_7236_with_no_records_the_created_stamp | full |
| LLR-5937.2/1 | `acme.unforeseen, app.unforeseen` | P::test_tc_7237_added_after_the_start_is_unforeseen | full |
| LLR-5937.3/1 | `acme.unforeseen (unknown 1), messages.unknown_one` | P::test_tc_7238_one_unknown_added_day | full |
| LLR-5937.3/2 | `hostil.unforeseen (unknown 2), messages.unknown_many` | B::test_tc_7238_offset_and_far_stamps_are_unknown | full |
| LLR-5937.4/1 | `project_start.no_start, project_start.after_end, project_start.after_end_stage, messages.no_start` | P::test_tc_7239_no_start_lists_none | full |
| LLR-5938.1/1 | `acme.slips.rows, mutants.start_slips, mutants.zero_slips` | P::test_tc_7240_slips_later_by_a_working_day | full |
| LLR-5938.1/2 | `initech.slips.rows, globex.slips.rows` | P::test_tc_7240_stage_end_and_open_project_slips | full |
| LLR-5938.2/1 | `acme.slips, mutants.slips_first` | P::test_tc_7241_rows_order_and_totals | full |
| LLR-5938.3/1 | `acme.slips.rows (a06, a08 absent)` | P::test_tc_7242_set_or_cleared_is_not_a_slip | full |
| LLR-5938.3/2 | `hostil.slips.rows (h-t1; no h6 row)` | B::test_tc_7242_null_or_far_days_are_not_slips | full |
| LLR-5938.4/1 | `acme.slips.rows (a13)` | P::test_tc_7243_a_deleted_tasks_slip_has_no_title | full |
| LLR-5938.5/1 | `acme.slips.rows (a07), mutants.undo_ignored` | P::test_tc_7258_an_undone_slip_is_withdrawn | full |
| LLR-5938.6/1 | `acme.slips.rows (values), hostil.slips.rows, mutants.chain_keeps_undone` | P::test_tc_7265_the_chain_of_values | full |
| LLR-5939.1/1 | `acme.phases.rows` | P::test_tc_7244_a_stay_runs_to_the_next_move | full |
| LLR-5939.2/1 | `acme.phases.rows, initech.phases.rows, mutants.float_median, mutants.p90_floor_index` | P::test_tc_7245_per_phase_count_median_p90_max_open | full |
| LLR-5939.3/1 | `hostil.phases, acme.phases.left_out` | B::test_tc_7246_a_phase_off_the_board_is_left_out | full |
| LLR-5939.4/1 | `acme.phases.rows, hostil.phases.rows, mutants.phase_undo_ignored` | P::test_tc_7266_an_undone_phase_move_is_cancelled | full |
| LLR-5939.5/1 | `acme.phases.lead, app.phases.lead, initech.phases.lead, mutants.lead_from_birth` | P::test_tc_7267_the_lead_time | full |
| LLR-5940.1/1 | `acme/app/globex/initech/hostil since, mutants.since_any_kind` | P::test_tc_7247_since_is_the_first_r1_era_day | full |
| LLR-5940.2/1 | `app.stages.notes, app.slips.notes, app.phases.notes, acme notes` | P::test_tc_7248_no_data_before_the_log_began | full |
| LLR-5940.2/2 | `hostil.phases.notes` | B::test_tc_7248_no_data_before_the_first_phase_move | full |
| LLR-5940.2/3 | `route.app_stages_notes, route.app_slips_notes` | P::test_tc_7268_the_notes_through_r1s_reader (the lines written to `tmp_path/history.jsonl`, `history.read(board_path, every_kind=True)`, compiled; R-E3-B9-11) | full |
| LLR-5940.3/1 | `empty_history, messages.no_records, messages.what` | P::test_tc_7249_an_empty_history_says_so | full |
| LLR-5941.1/1 | `hostil (names, titles, texts)` | B::test_tc_7250_texts_come_back_as_held | full |
| LLR-5941.1/2 | `texts.in_memory_title` | B::test_tc_7250_a_control_byte_held_in_memory_comes_back | full |
| LLR-5941.2/1 | `hostil (Borde, Del año 9999, h-t1)` | B::test_tc_7251_far_stored_days_read_as_none | full |
| LLR-5941.3/1 | `hostil, unknown_project, skipped.cases (19 lines through R1's reader)` | B::test_tc_7252_any_board_and_any_line_never_raise | full |
| LLR-5942.1/1 | `acme, hostil (seams patched)` | B::test_tc_7253_no_file_no_clock | full |
| LLR-5942.1/2 | — | B::test_tc_7253_no_app_views_or_textual_imported | full |
| LLR-5942.1/3 | `acme, hostil` (`os.environ` sealed, R-E4-B9-13) | B::test_tc_7253_no_environment_read | full |
| LLR-5942.2/1 | `purity.inputs_unchanged` | B::test_tc_7254_inputs_unchanged | full |
| LLR-5942.3/1 | `workdays_check` | B::test_tc_7255_the_index_counts_as_workdays_between | partial |
| LLR-5942.3/2 | `acme.roadblocks.rows, acme.stages.rows` | B::test_tc_7255_counts_through_the_public_call | full |
| LLR-5942.4/1 | `performance.load, performance.load_result` | B::test_tc_7256_the_load_within_200_ms | full |
| LLR-5942.5/1 | `performance.wide, performance.wide_result` | B::test_tc_7257_forty_years_of_entries_within_200_ms | full |

## Counts

13 AT rows (one per HLR) and 94 LLR alternative rows over the 67 active LLRs (TC-7200..TC-7270,
TC-7212 and TC-7214 withdrawn with LLR-5931.5 and LLR-5931.7); 107 rows in all. Every active TC
id of `01-requirements.md` appears in a test name above, except LLR-5933.3's second row, which is
the batch-8 suite itself. The E1 rows LLR-5931.4/1's eight unreadable records, LLR-5931.5/1 and
LLR-5931.7/1–/3 are gone: a damaged line is R1's reader's to skip (LLR-5941.3/1 still feeds every
one of them through the reader), and `records` is never `None`.

## E5 fix pass (`00-e5-rulings.md`, E5-B9-11)

| E5-B9-11/1 | — (inspection: `stage_section` reads every parameter, aliases no name; `slip_section` has no always-true `fields[...] is not None`) | P::test_tc_e5_b9_11_no_unused_parameter_alias_or_dead_test | inspection |

No requirement changes: the simplicity pass changes no behaviour, and the R2 suite stays green.

## CI fix pass (`evidence/ci-b9-fixes.md`, R-CI-B9-2)

| LLR-5942.3/3 | custom weekend + reach-edge holidays + Calendar subclass | B::test_tc_7255_workdays_fast_path_custom_calendar_and_subclass_fallback | partial |
| LLR-5942.4/2 | `acme`, `app`, `initech`, `hostil` with non-19-char ISO timestamps | B::test_tc_7256_read_records_slow_path_matches_canonical_fast_path | full |
| LLR-5939.4/2 | task re-entering last phase, plain and with undo | B::test_tc_7246_reentering_last_phase_does_not_double_count_lead | full |
