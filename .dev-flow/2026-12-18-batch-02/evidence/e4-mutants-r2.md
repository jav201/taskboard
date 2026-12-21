# E4 mutant battery, increment R2 (the postmortem engine), batch 9

Tree: `feat/ux-a-batch9-postmortem 713f033, GREEN`. Runner: `evidence/e4_mutants_r2.py`; raw: `evidence/e4-mutants-r2.json`. Each mutant is the minimal edit its requirement's NC names, applied to `taskboard/postmortem.py` in a scratch copy, run against that requirement's tests only (`-k`), then restored. A timeout is a finding, never a kill.

Totals: 84 mutants, 84 KILLED.

| mutant | NC | anchor | tests (-k) | result | first failing test / note |
|---|---|---|---|---|---|
| LLR-5930.1 | leave a section out (no `entries`) | postmortem.py:378, postmortem.py:761 | `-k 'tc_7200'` | KILLED | test_tc_7200_each_project_compiles_to_its_example |
| LLR-5930.2 | read archived as closed | postmortem.py:389 | `-k 'tc_7201'` | KILLED | test_tc_7201_archived_or_on_track_is_not_closed |
| LLR-5930.3 | ignore the status record | postmortem.py:392 | `-k 'tc_7202'` | KILLED | test_tc_7202_the_status_record_gives_the_end_day |
| LLR-5930.4 | take the last stage's closed day only | postmortem.py:396 | `-k 'tc_7203'` | KILLED | test_tc_7203_no_status_record_ends_at_the_last_activity |
| LLR-5930.5 | return no end day | postmortem.py:400 | `-k 'tc_7204'` | KILLED | test_tc_7204_no_activity_ends_today |
| LLR-5930.6 | take the last activity for an open project | postmortem.py:390 | `-k 'tc_7205'` | KILLED | test_tc_7205_an_open_project_ends_today |
| LLR-5930.7 | the project's start_date first | postmortem.py:404 | `-k 'tc_7206'` | KILLED | test_tc_7206_the_earliest_stage_start_is_the_start |
| LLR-5930.8 | project looked up by board.project_by_id, no guard | postmortem.py:741 | `-k 'tc_7207'` | KILLED | test_tc_7207_an_unknown_project_is_none |
| LLR-5930.9 | the last value set as the plan (summary planned_end) | postmortem.py:452, postmortem.py:454 | `-k 'tc_7259'` | KILLED | test_tc_7259_the_projects_plan_against_actual |
| LLR-5930.10 | total the open roadblocks only | postmortem.py:732 | `-k 'tc_7260'` | KILLED | test_tc_7260_the_summary_row_totals_its_sections |
| LLR-5931.1 | read in file order | postmortem.py:183 | `-k 'tc_7208'` | KILLED | test_tc_7208_records_read_by_moment_not_file_order |
| LLR-5931.2 | skip legacy lines (a phase record without undo) | postmortem.py:157 | `-k 'tc_7209'` | KILLED | test_tc_7209_legacy_lines_are_phase_moves |
| LLR-5931.3 | take a project move by its from | postmortem.py:161 | `-k 'tc_7210'` | KILLED | test_tc_7210_a_project_move_belongs_by_its_to |
| LLR-5931.4 | keep a far moment | postmortem.py:142 | `-k 'tc_7211'` | KILLED | test_tc_7211_far_moments_are_skipped_and_counted |
| LLR-5931.6 | count an unread kind as skipped | postmortem.py:158 | `-k 'tc_7213'` | KILLED | test_tc_7213_unread_kinds_are_ignored_not_skipped |
| LLR-5931.8 | take the task's current project | postmortem.py:180 | `-k 'tc_7261'` | KILLED | test_tc_7261_a_legacy_line_belongs_to_its_tasks_project_that_day |
| LLR-5932.1 | list only done stages | postmortem.py:459 | `-k 'tc_7215'` | KILLED | test_tc_7215_one_row_per_stage_in_stored_order |
| LLR-5932.2 | the last value set | postmortem.py:452, postmortem.py:454 | `-k 'tc_7216'` | KILLED | test_tc_7216_the_plan_as_first_set |
| LLR-5932.3 | leave the plan empty with no record | postmortem.py:463 | `-k 'tc_7217'` | KILLED | test_tc_7217_no_stage_record_takes_the_stored_plan |
| LLR-5932.4 | an elapsed count for the planned days | postmortem.py:465 | `-k 'tc_7218'` | KILLED | test_tc_7218_planned_days_both_ends_counted |
| LLR-5932.5 | planned minus actual | postmortem.py:479 | `-k 'tc_7219'` | KILLED | test_tc_7219_delta_is_actual_minus_planned |
| LLR-5932.6 | test the length before the edge | postmortem.py:433 | `-k 'tc_7220'` | KILLED | test_tc_7220_the_first_reason_that_applies |
| LLR-5932.7 | both ends counted for the start shift | postmortem.py:472 | `-k 'tc_7262'` | KILLED | test_tc_7262_the_start_shift |
| LLR-5932.8 | days so far counted to TODAY | postmortem.py:474 | `-k 'tc_7263'` | KILLED | test_tc_7263_an_active_stages_days_so_far |
| LLR-5932.9 | size end: the start uncounted | postmortem.py:80 | `-k 'tc_7270'` | KILLED | test_tc_7270_a_stages_size_end |
| LLR-5933.1 | actual days counted to the stage's end | postmortem.py:468 | `-k 'tc_7221'` | KILLED | test_tc_7221_every_ladder_stage_reads_the_same_days |
| LLR-5933.2 | count every done stage with a start and a closed day | postmortem.py:468 | `-k 'tc_7222'` | KILLED | test_tc_7222_no_ladder_record_no_actual_days |
| LLR-5933.3 | a second count in postmortem.py, to the stage's end | postmortem.py:468 | `-k 'tc_7223'` | KILLED | test_tc_7223_stage_days_equals_the_ladder_on_every_stage |
| LLR-5934.1 | the roadblock's next as its resolution | postmortem.py:505 | `-k 'tc_7224'` | KILLED | test_tc_7224_one_row_per_roadblock_with_its_resolution |
| LLR-5934.2#calendar | calendar days open | postmortem.py:522 | `-k 'tc_7225'` | KILLED | test_tc_7225_days_open_in_working_days |
| LLR-5934.2#inclusive | both ends counted for days open | postmortem.py:522 | `-k 'tc_7225'` | KILLED | test_tc_7225_days_open_in_working_days |
| LLR-5934.3 | an open roadblock counted to TODAY | postmortem.py:506 | `-k 'tc_7226'` | KILLED | test_tc_7226_an_open_roadblock_counts_to_the_end_day |
| LLR-5934.4 | the last interval only (the tray's current silence) | postmortem.py:516 | `-k 'tc_7227'` | KILLED | test_tc_7227_days_without_follow_up_note_by_note |
| LLR-5934.5 | ignore an early resolution, count to the end day | postmortem.py:506 | `-k 'tc_7228'` | KILLED | test_tc_7228_a_resolution_before_the_opening_counts_zero |
| LLR-5934.6 | bucket an out-of-reach entry day | postmortem.py:542 | `-k 'tc_7229'` | KILLED | test_tc_7229_out_of_reach_entries_are_skipped |
| LLR-5934.7 | each silent span ends the day before the next note | postmortem.py:518 | `-k 'tc_7264'` | KILLED | test_tc_7264_follow_up_days_and_silent_spans |
| LLR-5935.1 | leave out the roadblocks with no owner | postmortem.py:526 | `-k 'tc_7230'` | KILLED | test_tc_7230_owner_totals |
| LLR-5935.2 | owners by name | postmortem.py:533 | `-k 'tc_7231'` | KILLED | test_tc_7231_the_busiest_owner_first |
| LLR-5935.3 | format every owner as @<handle> | postmortem.py:532 | `-k 'tc_7232'` | KILLED | test_tc_7232_owner_labels |
| LLR-5936.1 | weeks from Sunday | postmortem.py:545 | `-k 'tc_7233'` | KILLED | test_tc_7233_iso_weeks_monday_first |
| LLR-5936.2 | only the weeks with entries | postmortem.py:552 | `-k 'tc_7234'` | KILLED | test_tc_7234_every_week_first_to_last |
| LLR-5936.3 | totals over the stored entries | postmortem.py:554 | `-k 'tc_7235'` | KILLED | test_tc_7235_totals_per_kind |
| LLR-5937.1 | the created stamp first | postmortem.py:570 | `-k 'tc_7236'` | KILLED | test_tc_7236_the_added_day_and_its_source |
| LLR-5937.2 | on or after the start | postmortem.py:581 | `-k 'tc_7237'` | KILLED | test_tc_7237_added_after_the_start_is_unforeseen |
| LLR-5937.3 | read the offset stamp | postmortem.py:118 | `-k 'tc_7238'` | KILLED | test_tc_7238_offset_and_far_stamps_are_unknown |
| LLR-5937.4 | no start: count every task as foreseen | postmortem.py:579 | `-k 'tc_7239'` | KILLED | test_tc_7239_no_start_lists_none |
| LLR-5938.1#start_slips | count a change of the project's start | postmortem.py:601 | `-k 'tc_7240'` | KILLED | test_tc_7240_slips_later_by_a_working_day |
| LLR-5938.1#zero_slips | a later move of 0 working days counts | postmortem.py:630 | `-k 'tc_7240'` | KILLED | test_tc_7240_slips_later_by_a_working_day |
| LLR-5938.2 | order by slips first | postmortem.py:654 | `-k 'tc_7241'` | KILLED | test_tc_7241_rows_order_and_totals |
| LLR-5938.3 | no reach | postmortem.py:104 | `-k 'tc_7242'` | KILLED | test_tc_7242_null_or_far_days_are_not_slips |
| LLR-5938.4 | drop rows of items not on the board | postmortem.py:652 | `-k 'tc_7243'` | KILLED | test_tc_7243_a_deleted_tasks_slip_has_no_title |
| LLR-5938.5 | ignore undo | postmortem.py:621 | `-k 'tc_7258'` | KILLED | test_tc_7258_an_undone_slip_is_withdrawn |
| LLR-5938.6 | the chain keeps the undone change | postmortem.py:633 | `-k 'tc_7265'` | KILLED | test_tc_7265_the_chain_of_values |
| LLR-5939.1 | both ends counted for a stay | postmortem.py:697 | `-k 'tc_7244'` | KILLED | test_tc_7244_a_stay_runs_to_the_next_move |
| LLR-5939.2#float_median | FLOW's .5 median | postmortem.py:714 | `-k 'tc_7245'` | KILLED | test_tc_7245_per_phase_count_median_p90_max_open |
| LLR-5939.2#p90_floor_index | p90 at index floor(0.9 k) | postmortem.py:668 | `-k 'tc_7245'` | KILLED | test_tc_7245_per_phase_count_median_p90_max_open |
| LLR-5939.3 | a row for a phase off the board | postmortem.py:692 | `-k 'tc_7246'` | KILLED | test_tc_7246_a_phase_off_the_board_is_left_out |
| LLR-5939.4 | read the undo as a move | postmortem.py:675 | `-k 'tc_7266'` | KILLED | test_tc_7266_an_undone_phase_move_is_cancelled |
| LLR-5939.5 | lead time from the task's birth | postmortem.py:702 | `-k 'tc_7267'` | KILLED | test_tc_7267_the_lead_time |
| LLR-5940.1 | since from any record's day, legacy lines included | postmortem.py:146 | `-k 'tc_7247'` | KILLED | test_tc_7247_since_is_the_first_r1_era_day |
| LLR-5940.2 | no gap note (compare with the project's own first record: approximated by never noting) | postmortem.py:417 | `-k 'tc_7248 or tc_7268'` | KILLED | test_tc_7248_no_data_before_the_log_began; NC reads the project's own first record; approximated by never emitting the gap note |
| LLR-5940.3 | no note when the history is empty | postmortem.py:416 | `-k 'tc_7249'` | KILLED | test_tc_7249_an_empty_history_says_so |
| LLR-5941.1 | escape the markup of a title | postmortem.py:582 | `-k 'tc_7250'` | KILLED | test_tc_7250_texts_come_back_as_held |
| LLR-5941.2 | read stored days with no reach | postmortem.py:104 | `-k 'tc_7251'` | KILLED | test_tc_7251_far_stored_days_read_as_none |
| LLR-5941.3 | read a record's undo by key | postmortem.py:124 | `-k 'tc_7252'` | KILLED | test_tc_7252_any_board_and_any_line_never_raise |
| LLR-5942.1#clock | read date.today() for an open project's end day | postmortem.py:391 | `-k 'tc_7253'` | KILLED | test_tc_7253_no_file_no_clock |
| LLR-5942.1#environ | read os.environ.get(TZ) in the compile | postmortem.py:745 | `-k 'tc_7253'` | KILLED | test_tc_7253_no_environment_read |
| LLR-5942.2 | sort the records list in place | postmortem.py:136 | `-k 'tc_7254'` | KILLED | test_tc_7254_inputs_unchanged |
| LLR-5942.3 | index the window one day off | postmortem.py:52 | `-k 'tc_7255'` | KILLED | test_tc_7255_the_index_counts_as_workdays_between |
| LLR-5942.4 | count each interval day by day | postmortem.py:58, postmortem.py:64 | `-k 'tc_7256'` | KILLED | test_tc_7256_the_load_within_200_ms; timing test: run serially |
| LLR-5942.5 | scan every entry for each week of the span | postmortem.py:552 | `-k 'tc_7257'` | KILLED | test_tc_7257_forty_years_of_entries_within_200_ms; timing test: run serially |
| HLR-5930 | read an archived open project as closed | postmortem.py:389 | `-k 'tc_7201 or at_5930'` | KILLED | test_tc_7201_archived_or_on_track_is_not_closed; same edit as LLR-5930.2 |
| HLR-5931 | read the records in file order | postmortem.py:183 | `-k 'tc_7208 or at_5931'` | KILLED | test_at_5931_a_damaged_log; same edit as LLR-5931.1 |
| HLR-5932 | take the last value set as the plan | postmortem.py:452, postmortem.py:454 | `-k 'tc_7216 or at_5932'` | KILLED | test_at_5932_planned_against_actual; same edit as LLR-5932.2 |
| HLR-5933 | count the actual to the stage's end | postmortem.py:468 | `-k 'tc_7221 or at_5933'` | KILLED | test_at_5933_the_ladder_agrees; same edit as LLR-5933.1 |
| HLR-5934 | count only the silence after the last note | postmortem.py:516 | `-k 'tc_7227 or at_5934'` | KILLED | test_at_5934_roadblocks; same edit as LLR-5934.4 |
| HLR-5935 | sort owners by name | postmortem.py:533 | `-k 'tc_7231 or at_5935'` | KILLED | test_at_5935_roadblocks_by_owner; same edit as LLR-5935.2 |
| HLR-5936 | start weeks on Sunday | postmortem.py:545 | `-k 'tc_7233 or at_5936'` | KILLED | test_at_5936_entries_per_week; same edit as LLR-5936.1 |
| HLR-5937 | count a task added on the start day | postmortem.py:581 | `-k 'tc_7237 or at_5937'` | KILLED | test_at_5937_the_unforeseen; same edit as LLR-5937.2 |
| HLR-5938 | count every move, earlier ones too | postmortem.py:628 | `-k 'tc_7240 or at_5938'` | KILLED | test_at_5938_slips |
| HLR-5939 | the FLOW view's .5 median | postmortem.py:714 | `-k 'tc_7245 or at_5939'` | KILLED | test_at_5939_lead_times; same edit as LLR-5939.2#float_median |
| HLR-5940 | take any record's day as the log's first day | postmortem.py:146 | `-k 'tc_7247 or tc_7268 or at_5940'` | KILLED | test_at_5940_a_partial_history_says_so; same edit as LLR-5940.1 |
| HLR-5941 | read stored days with no reach | postmortem.py:104 | `-k 'tc_7251 or at_5941'` | KILLED | test_at_5941_hostile_input; same edit as LLR-5941.2 |
| HLR-5942 | count each interval day by day | postmortem.py:58, postmortem.py:64 | `-k 'tc_7256 or at_5942'` | KILLED | test_at_5942_pure_and_bounded; timing test: run serially; same edit as LLR-5942.4 |

## First pass kept (mutants whose first-pass result was not KILLED)

A SURVIVED mutant is re-run after its mutant is corrected; the first-pass lines stay (`e4-mutants-r2-pass1.json`). Both survivors were weak mutants, not product gaps (see Findings).

| mutant | first-pass result | first-pass edit |
|---|---|---|
| LLR-5930.9 | SURVIVED | the last value set as the plan (summary planned_end) (first-pass edit; 1 passed, 105 deselected in 0.79s) |
| LLR-5942.4 | SURVIVED | count each interval day by day (first-pass edit; 1 passed, 105 deselected in 2.39s) |
| HLR-5942 | SURVIVED | count each interval day by day (first-pass edit; 2 passed, 104 deselected in 3.75s) |

## Findings

- Anchors: all 84 validated against the pristine file before the battery (0 missing, 0 ambiguous). Baseline: the 106 tests of `test_postmortem.py` and `test_postmortem_bounds.py` pass on the GREEN tree.
- Coverage: 84 mutants = the 67 active LLR negative controls (+4 second variants named by the NC text: LLR-5934.2, 5938.1, 5939.2, 5942.1) + the 13 HLR negative controls (run with the HLR's AT). No NC was not applicable; no timeout.
- First pass: 3 SURVIVED rows, all weak mutants of mine, not product gaps. LLR-5930.9 (and so LLR-5932.2 shared its edit): my "last value set" took the last record's `from` when non-null, which left the last stage's end unchanged; corrected to take the last record's `to` (`reversed(values)`), then KILLED by TC-7259 and TC-7216. LLR-5942.4 / HLR-5942: my day-by-day count (an `is_workday` loop) stayed under 0.2 s; re-run with the NC's own engine (`dates.workdays_between`) it is KILLED by TC-7256 (206 ms against the 200 ms bound, 3 of 3 re-runs).
- Fragility to rule: the TC-7256 kill margin is thin (about 3 percent: 206 ms against 200 ms; the shipped engine measures 132 ms). A faster machine could let the NC engine pass; the kill is not robust to a quicker CPU.
- Approximations: LLR-5940.2's NC (compare with the project's own first record) is run as "never emit the gap note"; LLR-5933.1/.3 count `through(start, end or closed)` as the stage's-end count.
