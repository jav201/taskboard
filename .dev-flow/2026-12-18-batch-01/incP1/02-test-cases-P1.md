# Test cases — incP1, the Plan engine and `Stage.solo` (batch 2026-12-18-batch-01)

Requirements: `incP1/01-requirements.md` (they win). Examples: `incP1/examples/examples.json`
(every expected value is read from it; none is retyped). Format: the tester card
(`/home/javierg/.claude/skills/dev-flow/roles/tester.md`), one row per alternative of a
requirement: `<requirement id>/<n> | example id | test name | full or partial`.

Test files (all new; one law-guard line added in E4):

| key | file | layer |
|---|---|---|
| G | `tests/test_plan_grammar.py` | layer 0: `plan.read_plan` (grammar, problems, hostile text, timed) |
| L | `tests/test_plan_ladder.py` | layer 0: `plan.words`, `plan.finished_stages`, `plan.size_of` (in-memory boards, per-board calendars, timed) |
| S | `tests/test_plan_schedule.py` | layer 0: `plan.busy_solo`, `plan.schedule`, `plan.plan_records`; the purity seams; timed |
| M | `tests/test_stage_solo.py` | layer 0: `models.Stage`, `Board.load`/`save` under `tmp_path`, `Project.from_dict`, `TeamState.apply_config_to_board`, `models.apply_project_stages`; one pilot: `P` → `e` → rename → `alt+s` |
| F | `tests/plan_fixture.py` | shared seams: the examples loader, `need()` (lazy `importlib` so every file collects on base), the round's three boards in memory keyed `desarrollo`, `comercial`, `operacion` (I-P1-3 as amended), the MX and MX+US calendars, frozen TODAY |
| — | `tests/test_english.py` | law guard: `from taskboard.plan import STOP_WORDS` joins the data exemptions (stop words are data, never painted), as `suggest.STOP` and `entries.KIND_WORDS` did |

Seams are lazy (`need("taskboard.plan", "read_plan")` inside each body), so on base every file
collects and every node fails RED on the missing module, except M's base-visible cases: the
shipped loader drops `solo` (TC-6761/1 RED on base with `solo_model.shipped_round_trip_stage`),
the shipped `Stage` has six fields (TC-6758/1 RED), and the shipped form save loses `solo`
(TC-6762/1 RED). Timed cases take the best of 3 runs (`time.perf_counter`), as
`tests/test_added_list.py:633` does, and run on the CI's windows-latest as well as on Linux
(R-E3-B8-6). No real clipboard, no network, `Path.home()` faked by
`tests/conftest.py`, boards under `tmp_path`.

Full / partial (card rule 3): *full* = the product function named by the requirement produces
what the test asserts through its public call (P1 has no screen: the engine's public functions
are its route; P2's ATs pilot the view). *partial* = a layer-0 call of a model helper the project
form or team sync also reaches, standing beside the route test that is full (TC-6762/3 pilots the
form; the team sync row drives `TeamState.apply_config_to_board`).

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5820/1 | `grammar.owner, grammar.owner_by_mar26, grammar.estimate, line_helpers` | G::test_at_5820_the_owners_text | full |
| HLR-5821/1 | `problems.one_per_line, hostile` | G::test_at_5821_a_hostile_paste | full |
| HLR-5822/1 | `finished.round, finished.edge` | L::test_at_5822_the_rounds_history | full |
| HLR-5823/1 | `ladder.owner` | L::test_at_5823_where_each_tilde_comes_from | full |
| HLR-5824/1 | `schedule.owner` | S::test_at_5824_the_owners_plan_with_no_deadline | full |
| HLR-5825/1 | `schedule.owner, busy_solo.round` | S::test_at_5825_qa_waits_for_its_slot | full |
| HLR-5826/1 | `deadline.owner_mar26, deadline.owner_feb26` | S::test_at_5826_the_deadline_both_ways | full |
| HLR-5827/1 | `records` | S::test_at_5827_keep_builds_the_records | full |
| HLR-5828/1 | `records.stages, solo_model` | M::test_at_5828_solo_survives_save_and_the_form (its form arm reuses TC-6762/3's pilot `P` → `e` → rename → `alt+s`, E3-P1-14) | full |
| HLR-5829/1 | `performance, grammar.owner, deadline.owner_mar26, records` | S::test_at_5829_pure_and_bounded | full |
| LLR-5820.1/1 | `grammar.lines` | G::test_tc_6700_lines_are_splitlines_numbered_from_1 | full |
| LLR-5820.1/2 | `grammar.owner` | G::test_tc_6700_owner_text_line_numbers | full |
| LLR-5820.2/1 | `grammar.owner` | G::test_tc_6701_stage_names_in_line_order | full |
| LLR-5820.2/2 | `grammar.markup_accents` | G::test_tc_6701_names_keep_accents_case_and_markup | full |
| LLR-5820.3/1 | `grammar.sizes (N, Nd, Nw)` | G::test_tc_6702_size_words_read_in_working_days | full |
| LLR-5820.3/2 | `grammar.sizes `Fase 2`, `Sprint 1 5`` | G::test_tc_6702_a_last_number_is_the_size | full |
| LLR-5820.3/3 | `grammar.estimate `Fase 2 5d`` | G::test_tc_6702_an_explicit_size_keeps_the_number_in_the_name | full |
| LLR-5820.4/1 | `grammar.sizes (no size)` | G::test_tc_6703_no_size_word_keeps_the_word_in_the_name | full |
| LLR-5820.5/1 | `grammar.marks (solo)` | G::test_tc_6704_bang_in_the_marks_is_solo | full |
| LLR-5820.5/2 | `grammar.marks `QA !`` | G::test_tc_6704_a_bang_after_the_name_is_text | full |
| LLR-5820.6/1 | `grammar.marks (alongside)` | G::test_tc_6705_bar_in_the_marks_is_alongside | full |
| LLR-5820.7/1 | `grammar.tasks` | G::test_tc_6706_task_lines_join_the_stage_above | full |
| LLR-5820.7/2 | `grammar.owner` | G::test_tc_6706_owner_tasks_with_their_lines | full |
| LLR-5820.8/1 | `grammar.tasks line 5` | G::test_tc_6707_an_empty_task_line_is_skipped | full |
| LLR-5820.8/2 | `hostile.big_100k_lines` | G::test_tc_6707_bare_dash_lines_add_no_task | full |
| LLR-5820.9/1 | `grammar.deadline` | G::test_tc_6708_by_reads_the_shipped_date_words | full |
| LLR-5820.10/1 | `grammar.blank` | G::test_tc_6709_blank_lines_are_skipped | full |
| LLR-5820.11/1 | `grammar.duplicates` | G::test_tc_6710_duplicate_names_and_titles_are_kept | full |
| LLR-5820.12/1 | `grammar.estimate (`Fase 2 ~`, `Lanzamiento 2027 ~`, `! Fase 2 ~`, `QA ~`, `Sprint 1 ~`)` | G::test_tc_6766_a_trailing_tilde_estimates_and_keeps_the_number | full |
| LLR-5820.13/1 | `line_helpers.with_size (stage rows)` | G::test_tc_6767_with_size_changes_only_the_size_slot | full |
| LLR-5820.13/2 | `line_helpers.round_trip size_none_same_name, size_5_same_name` | G::test_tc_6767_with_size_keeps_name_and_marks_on_every_grammar_line | full |
| LLR-5820.13/3 | `line_helpers.with_size (task, deadline, blank rows)` | G::test_tc_6767_with_size_leaves_other_lines_unchanged | full |
| LLR-5820.14/1 | `line_helpers.with_solo (stage rows)` | G::test_tc_6768_with_solo_sets_the_mark_in_the_marks | full |
| LLR-5820.14/2 | `line_helpers.round_trip solo_flip_same_rest, solo_same_unchanged` | G::test_tc_6768_with_solo_keeps_the_rest_on_every_grammar_line | full |
| LLR-5820.14/3 | `line_helpers.with_solo (task, deadline, blank rows)` | G::test_tc_6768_with_solo_leaves_other_lines_unchanged | full |
| LLR-5820.14/4 | (E5, E5-B8-3) `line_helpers.solo_kind_kept` off unchanged; the kind kept over the 32 and the 4 | G::test_tc_e5_b8_3_with_solo_off_never_changes_the_kind | full |
| LLR-5820.15/1 | (E5, E5-B8-6) `_kind` patched → `read_plan` and both helpers follow it | G::test_tc_e5_b8_6_read_plan_decides_the_kind_through_kind | full |
| LLR-5821.1/1 | `problems.only_size, only_marks_size, only_bar, only_bang; grammar.estimate `~`, `! ~`` | G::test_tc_6711_a_line_with_no_name_is_refused | full |
| LLR-5821.1/2 | `messages.no_name` | G::test_tc_6711_no_name_text_equals_the_forms_notice | full |
| LLR-5821.2/1 | `problems.name_80, name_81, name_81_spaces` | G::test_tc_6712_a_name_over_80_is_refused | full |
| LLR-5821.2/2 | `hostile.one_line_1m` | G::test_tc_6712_a_one_megabyte_line_is_refused | full |
| LLR-5821.2/3 | `messages.name_long` | G::test_tc_6712_name_long_text_equals_the_forms_notice | full |
| LLR-5821.3/1 | `grammar.sizes (not_size); grammar.estimate `QA ~5`, `Fase 2~`` | G::test_tc_6713_a_size_attempt_is_refused | full |
| LLR-5821.4/1 | `grammar.sizes (size_range); grammar.estimate `Lanzamiento 2027`` | G::test_tc_6714_a_size_out_of_range_is_refused | full |
| LLR-5821.4/2 | `grammar.sizes `QA 260`, `QA 52w`` | G::test_tc_6714_the_size_bound_is_inclusive | full |
| LLR-5821.5/1 | `problems.bar_first` | G::test_tc_6715_a_bar_with_no_stage_above_is_refused | full |
| LLR-5821.6/1 | `problems.stages_33` | G::test_tc_6716_the_33rd_stage_is_refused | full |
| LLR-5821.6/2 | `messages.stages_many` | G::test_tc_6716_stages_many_text_equals_the_forms_notice | full |
| LLR-5821.7/1 | `problems.task_first` | G::test_tc_6717_a_task_before_any_stage_is_refused | full |
| LLR-5821.8/1 | `problems.unread_stage_tasks` | G::test_tc_6718_tasks_of_a_refused_stage_are_left_out | full |
| LLR-5821.9/1 | `problems.title_200, title_201` | G::test_tc_6719_a_task_title_over_200_is_refused | full |
| LLR-5821.10/1 | `problems.tasks_201` | G::test_tc_6720_the_201st_task_is_refused | full |
| LLR-5821.11/1 | `problems.deadline_empty, deadline_spanish, deadline_feb30, deadline_far` | G::test_tc_6721_an_unreadable_deadline_is_refused | full |
| LLR-5821.11/2 | `problems.deadline_long` | G::test_tc_6721_a_long_deadline_text_is_not_echoed | full |
| LLR-5821.12/1 | `problems.deadline_twice` | G::test_tc_6722_a_second_deadline_is_refused | full |
| LLR-5821.12/2 | `problems.deadline_after_bad` | G::test_tc_6722_a_deadline_after_a_refused_one_is_read | full |
| LLR-5821.13/1 | `hostile (8 control cases)` | G::test_tc_6723_control_characters_are_removed_first | full |
| LLR-5821.14/1 | `problems.one_per_line` | G::test_tc_6724_one_problem_per_line_in_line_order | full |
| LLR-5821.15/1 | `hostile.big_100k_lines, performance.read_plan` | G::test_tc_6725_a_100k_line_text_reads_in_time | full |
| LLR-5822.1/1 | `finished.round` | L::test_tc_6726_real_working_days_start_through_closed | full |
| LLR-5822.1/2 | `finished.calendar_per_board` | L::test_tc_6726_each_board_counts_on_its_own_calendar | full |
| LLR-5822.2/1 | `finished.edge `Fin de semana`` | L::test_tc_6727_a_weekend_only_stage_counts_one | full |
| LLR-5822.3/1 | `finished.edge_input w2, w3, w4, w5, w9` | L::test_tc_6728_stages_with_no_real_duration_are_left_out | full |
| LLR-5822.3/2 | `finished.round` | L::test_tc_6728_open_stages_are_not_finished | full |
| LLR-5822.4/1 | `finished.edge `Un año`, `Un año y un día`, `Larguísima`` | L::test_tc_6729_stages_over_260_working_days_are_left_out | full |
| LLR-5822.5/1 | `finished.round, finished.round_words` | L::test_tc_6730_finished_stages_in_board_project_stage_order | full |
| LLR-5822.5/2 | `finished.edge `Archivada`, `Hostil`` | L::test_tc_6730_archived_projects_count_and_hostile_stages_read_none | full |
| LLR-5822.6/1 | `finished.edge_dates_input w10, w11, w12; finished.edge` | L::test_tc_6769_edge_day_stages_are_not_learned_from | full |
| LLR-5822.6/2 | `finished.edge `Casi borde inicio`, `Casi borde fin`` | L::test_tc_6769_a_count_beside_the_edge_never_steps_past_it | full |
| LLR-5823.1/1 | `ladder.typed, ladder.owner` | L::test_tc_6731_a_typed_size_wins | full |
| LLR-5823.2/1 | `ladder.owner (similar)` | L::test_tc_6732_similar_stages_on_any_board_give_the_median | full |
| LLR-5823.2/2 | `ladder.accent_case` | L::test_tc_6732_accents_and_case_are_ignored | full |
| LLR-5823.2/3 | `ladder.other_board_similar` | L::test_tc_6732_a_similar_stage_on_another_board_counts | full |
| LLR-5823.3/1 | `words` | L::test_tc_6733_the_words_of_a_name | full |
| LLR-5823.4/1 | `ladder.owner `Capacitación`, ladder.board_rung, ladder.no_words` | L::test_tc_6734_the_boards_median_when_nothing_is_similar | full |
| LLR-5823.4/2 | `ladder.same_name_boards` | L::test_tc_6734_the_board_rung_matches_the_board_key | full |
| LLR-5823.5/1 | `ladder.default_rung` | L::test_tc_6735_three_working_days_by_default | full |
| LLR-5823.6/1 | `median` | L::test_tc_6736_the_median_rounds_half_up | full |
| LLR-5824.1/1 | `schedule.first_day` | S::test_tc_6737_the_plan_starts_today_or_the_next_working_day | full |
| LLR-5824.2/1 | `schedule.span_holiday` | S::test_tc_6738_a_span_skips_holidays | full |
| LLR-5824.2/2 | `schedule.owner `Descubrimiento`` | S::test_tc_6738_owner_span_across_christmas | full |
| LLR-5824.3/1 | `schedule.alongside `D`` | S::test_tc_6739_a_group_follows_the_latest_end_above | full |
| LLR-5824.3/2 | `schedule.owner `Diseño`` | S::test_tc_6739_owner_sequence | full |
| LLR-5824.4/1 | `schedule.alongside `B`, `C`` | S::test_tc_6740_alongside_starts_with_its_group | full |
| LLR-5824.4/2 | `schedule.owner `Integración con SAP`` | S::test_tc_6740_owner_alongside | full |
| LLR-5824.5/1 | `schedule.owner` | S::test_tc_6741_no_deadline_reports_no_fit | full |
| LLR-5824.6/1 | `schedule.no_steps` | S::test_tc_6742_no_step_with_a_deadline | full |
| LLR-5824.6/2 | `schedule.no_steps_empty` | S::test_tc_6742_no_step_no_text | full |
| LLR-5825.1/1 | `schedule.solo_busy` | S::test_tc_6743_a_solo_step_waits_for_a_busy_slot | full |
| LLR-5825.1/2 | `schedule.busy_chain` | S::test_tc_6743_a_solo_step_waits_past_a_chain | full |
| LLR-5825.1/3 | `schedule.solo_plan` | S::test_tc_6743_a_solo_step_waits_for_an_earlier_solo_line | full |
| LLR-5825.1/4 | `schedule.owner `QA`` | S::test_tc_6743_owner_qa_waits_for_app_movil_qa | full |
| LLR-5825.2/1 | `schedule.solo_busy, busy_chain, solo_plan, owner` | S::test_tc_6744_wait_and_behind_of_moved_rows | full |
| LLR-5825.2/2 | `schedule.owner` | S::test_tc_6744_unmoved_rows_wait_zero | full |
| LLR-5825.3/1 | `schedule.not_solo_ignores_busy` | S::test_tc_6745_a_step_that_is_not_solo_never_moves | full |
| LLR-5825.3/2 | `deadline.fits_wait `A`` | S::test_tc_6745_laid_back_step_that_is_not_solo_overlaps_busy | full |
| LLR-5825.4/1 | `schedule.busy_weekend` | S::test_tc_6746_a_weekend_only_interval_holds_no_slot | full |
| LLR-5825.4/2 | `schedule.busy_reversed` | S::test_tc_6746_a_reversed_interval_holds_no_slot | full |
| LLR-5825.5/1 | `busy_solo.round` | S::test_tc_6747_busy_solo_of_the_round | full |
| LLR-5825.5/2 | `busy_solo.edge` | S::test_tc_6747_busy_solo_leaves_out_closed_ended_and_archived | full |
| LLR-5825.5/3 | `busy_solo.overdue_active` | S::test_tc_6747_an_overdue_active_solo_stage_holds_today | full |
| LLR-5825.6/1 | `busy_solo.edge `Solo lejano`, `Solo borde fin`, `Solo borde inicio`, `Solo al límite`; busy_solo.reach` | S::test_tc_6770_out_of_reach_solo_stages_hold_no_slot | full |
| LLR-5825.6/2 | `busy_solo.edge_only` | S::test_tc_6770_an_edge_day_board_plans_without_raising | full |
| LLR-5826.1/1 | `deadline.non_working_one` | S::test_tc_6748_a_weekend_deadline_counts_as_friday | full |
| LLR-5826.1/2 | `deadline.holiday` | S::test_tc_6748_a_holiday_deadline_counts_the_day_before | full |
| LLR-5826.1/3 | `deadline.owner_mar26` | S::test_tc_6748_owner_limit | full |
| LLR-5826.2/1 | `deadline.owner_mar26, owner_mar26_room` | S::test_tc_6749_a_plan_that_fits_is_laid_back | full |
| LLR-5826.2/2 | `deadline.today_exact` | S::test_tc_6749_a_plan_that_ends_today_fits | full |
| LLR-5826.2/3 | `deadline.holiday` | S::test_tc_6749_laid_back_before_a_holiday | full |
| LLR-5826.2/4 | `deadline.fits_wait` | S::test_tc_6749_laid_back_with_a_solo_slot | full |
| LLR-5826.2/5 | `performance.schedule_fit` | S::test_tc_6749_no_fit_in_the_window_lays_from_the_first_day | full |
| LLR-5826.3/1 | `deadline.solo_gap` | S::test_tc_6750_a_solo_slot_ends_the_plan_before_the_limit | full |
| LLR-5826.4/1 | `deadline.owner_feb26` | S::test_tc_6751_a_late_plan_is_planned_from_today | full |
| LLR-5826.4/2 | `deadline.non_working` | S::test_tc_6751_short_against_a_weekend_deadline | full |
| LLR-5826.4/3 | `deadline.today_short` | S::test_tc_6751_short_by_one | full |
| LLR-5826.5/1 | `deadline.owner_feb26` | S::test_tc_6752_the_day_it_should_have_started | full |
| LLR-5826.5/2 | `deadline.past` | S::test_tc_6752_should_have_started_for_a_past_deadline | full |
| LLR-5826.5/3 | `deadline.today_short` | S::test_tc_6752_should_have_started_yesterday | full |
| LLR-5826.5/4 | `deadline.no_clear` | S::test_tc_6752_no_day_clears_the_solo_slots | full |
| LLR-5826.5/5 | `performance.schedule_late` | S::test_tc_6752_no_fit_in_the_window_reads_none | full |
| LLR-5826.6/1 | `deadline.past` | S::test_tc_6753_a_past_deadline_is_late_not_a_problem | full |
| LLR-5827.1/1 | `records.stages, records.stage_keys, records.all_dicts` | S::test_tc_6754_one_planned_stage_dict_per_row | full |
| LLR-5827.1/2 | `records.late` | S::test_tc_6754_a_stage_starting_today_is_planned | full |
| LLR-5827.2/1 | `records.id_pattern` | S::test_tc_6755_stage_ids_are_8_hex | full |
| LLR-5827.2/2 | `records.ids_unique_1000_runs` | S::test_tc_6755_stage_ids_are_unique | full |
| LLR-5827.3/1 | `records.tasks` | S::test_tc_6756_tasks_dated_with_their_stage | full |
| LLR-5827.4/1 | `records.loader_unchanged` | S::test_tc_6757_records_are_returned_unchanged_by_the_amended_loader | full |
| LLR-5827.4/2 | `records.empty` | S::test_tc_6757_no_row_no_record | full |
| LLR-5828.1/1 | `solo_model.stage_fields` | M::test_tc_6758_stage_fields_end_with_solo | full |
| LLR-5828.1/2 | `solo_model.positional` | M::test_tc_6758_a_positional_stage_is_not_solo | full |
| LLR-5828.2/1 | `solo_model.stored_with_solo_keys, stored_without_solo_keys` | M::test_tc_6759_solo_written_only_when_true | full |
| LLR-5828.2/2 | `solo_model.no_solo_bytes_kept_shipped` | M::test_tc_6759_a_board_with_no_solo_keeps_its_bytes | full |
| LLR-5828.3/1 | `solo_model.hostile` | M::test_tc_6760_only_json_true_is_solo | full |
| LLR-5828.4/1 | `solo_model.proposed_round_trip_stage` | M::test_tc_6761_a_solo_stage_survives_load_and_save | full |
| LLR-5828.4/2 | `solo_model.stored_with_solo` | M::test_tc_6761_a_synced_new_project_keeps_solo | full |
| LLR-5828.5/1 | `solo_model.form_keep.result` | M::test_tc_6762_the_form_save_keeps_solo_by_id | partial |
| LLR-5828.5/2 | `solo_model.form_keep.explicit_false` | M::test_tc_6762_an_explicit_payload_solo_is_read | partial |
| LLR-5828.5/3 | `solo_model.form_keep` | M::test_tc_6762_the_project_form_rename_keeps_solo_pilot | full |
| LLR-5829.1/1 | `grammar.owner, ladder.owner, deadline.owner_mar26, records.stages (ids masked)` | S::test_tc_6763_the_engine_reads_no_file_no_clock | full |
| LLR-5829.1/2 | — | S::test_tc_6763_the_engine_imports_no_app_views_or_textual | full |
| LLR-5829.2/1 | `performance.keystroke` | S::test_tc_6764_one_keystroke_of_engine_work_within_50_ms | full |
| LLR-5829.2/2 | `performance.schedule, schedule_fit, schedule_late` | S::test_tc_6764_schedule_bound_cases_within_200_ms | full |
| LLR-5829.3/1 | `performance.finished` | L::test_tc_6765_finished_stages_at_their_bounds_in_time | full |

## Counts

10 AT rows (one per HLR), 131 LLR alternative rows over 71 LLRs
(TC-6700..TC-6770; E3 added 17 rows); 141 rows in all. Every TC id of `01-requirements.md`
appears in a test name above.
