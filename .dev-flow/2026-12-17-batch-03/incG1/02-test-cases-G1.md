# Test cases — incG1, stages in the model, the project form's stage editor and the people email (batch 2026-12-17-batch-03)

Requirements: `incG1/01-requirements.md` (they win). Examples: `incG1/examples/examples.json`
(every expected value is read from it; none is retyped). E4 tester: Claude (Opus 5.5), on the
BASE worktree `taskboard-wt/g1-test` (no implementation seen).

Test files (all new; no existing test changed):

| key | file | layer |
|---|---|---|
| M | `tests/test_stages_model.py` | layer 0: `Board.load`/`save`, `Project.from_dict`, `models.project_stages`, `models.task_stage`, `models.apply_project_stages`, `TeamState.apply_config_to_board` |
| E | `tests/test_stage_editor_app.py` | pilot: the stage editor (`p`, `P` → `e`, `alt+n`/`alt+x` posted as the terminal sends them, `n`/`x`, `tab`, `alt+s`, `alt+t`/`alt+d`, `escape`) |
| S | `tests/test_stage_save_app.py` | pilot: saving (new and edit), cancel, the R-E5-1 rollback, three-board registry; `views.render_view`/`render_present` frames |
| P | `tests/test_people_email.py` | layer 0 `people.Directory`; pilot `@` → `n`/`e` → `PersonForm` |
| F | `tests/stages_fixture.py` | shared seams: examples loader, frozen TODAY, clipboard recorders, raw board writer, pilot helpers |

Seams are lazy (`need()` = `importlib.import_module` + `getattr` inside the test body; the new
dataclass fields are passed by keyword inside the bodies), so all four files collect on base and
every node fails RED on its own. No real clipboard (`no_clipboard`, autouse), no network
(`nothing_sent` in P), `Path.home()` faked by `tests/conftest.py`, boards under `tmp_path`.

Full / partial (card rule 3): *full* = the product itself produces what the test asserts,
through the route the requirement names. *partial* = a layer-0 call of a helper the form route
also uses, standing beside the pilot test that is full.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5701/1 | `stored_shape`, `task_stage`, `fields`, `form.saved_payload` | S::test_at_5701_stored_shape_round_trip_and_readers | full |
| HLR-5702/1 | `hostile` | E::test_at_5702_a_hostile_board_opens_the_form_with_safe_stages | full |
| HLR-5703/1 | `task_stage`, `form.orphan` | S::test_at_5703_a_tasks_stage_and_unknown_ids | full |
| HLR-5704/1 | `form.prefill`, `form.add_draft`, `form.too_many`, `form.hostile_rows`, `new_id` | E::test_at_5704_the_stage_editor | full |
| HLR-5705/1 | `date_words`, `date_refusals`, `form.refusals`, `hostile.controls` | E::test_at_5705_date_words_state_and_refusals | full |
| HLR-5706/1 | `form.saved_payload`, `form.orphan`, `form.clear_all` | S::test_at_5706_saving_new_and_edit_orphans_and_cancel | full |
| HLR-5707/1 | `messages.save_failed` | S::test_at_5707_a_failed_save_rolls_back | full |
| HLR-5708/1 | `project_key_line`, `stage_label`, `grid_heights`, `project_box_width` | E::test_at_5708_keys_windows_first_and_the_modal_geometry[118×30, 80×24] | full |
| HLR-5709/1 | `project_box_width`, `grid_heights` (R-E5-1: gantt by incG3's rule) | S::test_at_5709_no_other_surface_changed | full |
| HLR-5710/1 | `email.*`, `email.record` | P::test_at_5710_the_people_directory_email | full |
| LLR-5701.1/1 | `stored_shape.with_stages`, `stage_record_keys` | M::test_tc_6301_stages_are_written_only_when_non_empty | full |
| LLR-5701.1/2 | `stored_shape.without_stages` | M::test_tc_6301_stages_are_written_only_when_non_empty | full |
| LLR-5701.1/3 | (no-stage board round-trip, bytes) | M::test_tc_6301_stages_are_written_only_when_non_empty | full |
| LLR-5701.2/1 | `stored_shape.task_with_stage` | M::test_tc_6302_a_task_stage_is_written_only_when_set | full |
| LLR-5701.2/2 | `stored_shape.task_without_stage` | M::test_tc_6302_a_task_stage_is_written_only_when_set | full |
| LLR-5701.2/3 | (no-stage-key board round-trip, bytes) | M::test_tc_6302_a_task_stage_is_written_only_when_set | full |
| LLR-5701.3/1 | `project_stages_read.with_stages` | M::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects | full |
| LLR-5701.3/2 | `project_stages_read.none` | M::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects | full |
| LLR-5701.3/3 | `project_stages_read.dict` (+ every type of `rejected`) | M::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects | full |
| LLR-5701.3/4 | `project_stages_read.int` | M::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects | full |
| LLR-5701.3/5 | `project_stages_read.legacy_no_attribute` | M::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects | full |
| LLR-5701.3/6 | `project_stages_read.field_empty_legacy_present` | M::test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects | full |
| LLR-5701.4/1 | `task_stage.valid` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.4/2 | `task_stage.cleaned` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.4/3 | `task_stage.no_stage` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.4/4 | `task_stage.non_task` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.4/5 | `task_stage.unknown.with_project` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.4/6 | `task_stage.unknown.without_project` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.4/7 | `task_stage.legacy_extra.no_attribute` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.4/8 | `task_stage.legacy_extra.none_attribute` | M::test_tc_6304_task_stage_reads_the_field_against_the_project | full |
| LLR-5701.5/1 | (the requirement's `team.json` entry; `stage_state_default`) | M::test_tc_6305_a_synced_new_project_reads_its_stages_through_the_loading_rule | full |
| LLR-5701.5/2 | (synced `"stages": 7` → `()`) | M::test_tc_6305_a_synced_new_project_reads_its_stages_through_the_loading_rule | full |
| LLR-5701.6/1 | `stored_shape.with_stages` | M::test_tc_6306_an_existing_project_keeps_its_stages_against_team_json | full |
| LLR-5701.7/1 | `stage_closed.read_done` | M::test_tc_6340_closed_is_kept_only_while_the_stage_is_done | full |
| LLR-5701.7/2 | `stage_closed.read_bad` | M::test_tc_6340_closed_is_kept_only_while_the_stage_is_done | full |
| LLR-5701.7/3 | `stage_closed.read_not_done` | M::test_tc_6340_closed_is_kept_only_while_the_stage_is_done | full |
| LLR-5701.8/1 | `task_stage.field_writer` | M::test_tc_6508_the_field_is_the_one_store_and_extra_is_never_written | full |
| LLR-5701.8/2 | `task_stage.extra_writer` | M::test_tc_6508_the_field_is_the_one_store_and_extra_is_never_written | full |
| LLR-5701.9/1 | `fields.task_proposed_last`, `task_shipped_last` | M::test_tc_6509_the_new_fields_are_appended_after_id | full |
| LLR-5701.9/2 | `fields.project_proposed_last`, `project_shipped_last` | M::test_tc_6509_the_new_fields_are_appended_after_id | full |
| LLR-5701.9/3 | `fields.positional_probe` | M::test_tc_6509_the_new_fields_are_appended_after_id | full |
| LLR-5701.9/4 | `fields.project_positional_stages` | M::test_tc_6509_the_new_fields_are_appended_after_id | full |
| LLR-5702.1/1 | `hostile.not_list[0]` (`"s1"`) | M::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty['s1'] | full |
| LLR-5702.1/2 | `hostile.not_list[1]` (object) | M::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[{…}] | full |
| LLR-5702.1/3 | `hostile.not_list[2]` (`7`) | M::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[7] | full |
| LLR-5702.1/4 | `hostile.not_list[3]` (`true`) | M::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[True] | full |
| LLR-5702.1/5 | `hostile.not_list[4]` (`null`) | M::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty[None] | full |
| LLR-5702.2/1 | `hostile.non_objects` | M::test_tc_6308_non_object_entries_are_ignored | full |
| LLR-5702.3/1 | `hostile.bad_ids[0]` (`7`) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.3/2 | `hostile.bad_ids[1]` (`""`) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.3/3 | `hostile.bad_ids[2]` (blanks) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.3/4 | `hostile.bad_ids[3]` (`s 1`) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.3/5 | `hostile.bad_ids[4]` (65 `a`) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.3/6 | `hostile.bad_ids[5]` (64 `a`, `stage_id_max`) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.3/7 | `hostile.bad_ids[6]` (`" s\x0701 "`) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.3/8 | `hostile.bad_ids[7]` (`s2`) | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-5702.4/1 | `hostile.duplicates` | M::test_tc_6310_duplicate_ids_keep_the_first | full |
| LLR-5702.5/1 | `hostile.count` (5,000 → 32) | M::test_tc_6311_a_long_list_keeps_the_first_stages_max | full |
| LLR-5702.5/2 | `hostile.thirty_three` | M::test_tc_6311_a_long_list_keeps_the_first_stages_max | full |
| LLR-5702.6/1 | `hostile.names[0]` (100,000 `a`) | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-5702.6/2 | `hostile.names[1]` (blanks) | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-5702.6/3 | `hostile.names[2]` (`null`) | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-5702.6/4 | `hostile.names[3]` (`7`) | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-5702.6/5 | `hostile.names[4]` (whitespace runs) | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-5702.6/6 | `hostile.names[5]` (`word `×30) | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-5702.6/7 | `hostile.controls` | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-5702.7/1 | `hostile.dates[0]` (`2026-12-01`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/2 | `hostile.dates[1]` (`20261201`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/3 | `hostile.dates[2]` (`2026-W49-2`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/4 | `hostile.dates[3]` (`2026-1-5`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/5 | `hostile.dates[4]` (`2026-02-30`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/6 | `hostile.dates[5]` (`7`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/7 | `hostile.dates[6]` (`null`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/8 | `hostile.dates[7]` (`""`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.7/9 | `hostile.dates[8]` (`2026-12-01\x07`) | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-5702.8/1 | `hostile.end_before_start.before` → `.stage` | M::test_tc_6314_an_end_before_the_start_reads_null | full |
| LLR-5702.8/2 | `hostile.end_before_start.same_day` | M::test_tc_6314_an_end_before_the_start_reads_null | full |
| LLR-5702.8/3 | `hostile.end_before_start.end_only` | M::test_tc_6314_an_end_before_the_start_reads_null | full |
| LLR-5702.9/1 | `hostile.states[0..2]` (the three names) | M::test_tc_6315_an_unknown_state_reads_planned | full |
| LLR-5702.9/2 | `hostile.states[3]` (`PLANNED`) | M::test_tc_6315_an_unknown_state_reads_planned | full |
| LLR-5702.9/3 | `hostile.states[4]` (`blocked`) | M::test_tc_6315_an_unknown_state_reads_planned | full |
| LLR-5702.9/4 | `hostile.states[5..7]` (`""`, `7`, `null`) | M::test_tc_6315_an_unknown_state_reads_planned | full |
| LLR-5702.9/5 | `hostile.states[8]` (`" done "`) | M::test_tc_6315_an_unknown_state_reads_planned | full |
| LLR-5703.1/1 | `task_stage.no_stage` | M::test_tc_6316_a_task_stage_is_read_totally | full |
| LLR-5703.1/2 | `task_stage.non_task` | M::test_tc_6316_a_task_stage_is_read_totally | full |
| LLR-5703.1/3 | `task_stage.valid` | M::test_tc_6316_a_task_stage_is_read_totally | full |
| LLR-5703.1/4 | `task_stage.legacy_extra.no_attribute` | M::test_tc_6316_a_task_stage_is_read_totally | full |
| LLR-5703.1/5 | `task_stage.legacy_extra.none_attribute` | M::test_tc_6316_a_task_stage_is_read_totally | full |
| LLR-5703.2/1 | `task_stage.cleaned` | M::test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id | full |
| LLR-5703.2/2 | `task_stage.hostile[0..4]` (`7`, `null`, `""`, blanks, 65 `a`) | M::test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id | full |
| LLR-5703.2/3 | `task_stage.hostile[5]` (64 `a`) | M::test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id | full |
| LLR-5703.2/4 | `task_stage.hostile[6..7]` (`s 1`, `" s\x07u n "`) | M::test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id | full |
| LLR-5703.2/5 | `task_stage.hostile[8]` (`s01`) | M::test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id | full |
| LLR-5703.3/1 | `task_stage.unknown` | M::test_tc_6318_an_unknown_stage_id_reads_none_and_the_file_keeps_it | full |
| LLR-5703.3/2 | `task_stage.unknown.stored_id` (board bytes kept) | M::test_tc_6318_an_unknown_stage_id_reads_none_and_the_file_keeps_it | full |
| LLR-5704.1/1 | `stage_label`, `stage_label_width`, `modal_content_width`, `form.prefill.placeholders` (name: the R-E5-2 hint, the list being empty), `state_options` (`p`) | E::test_tc_6319_the_stage_editor_shows_in_the_new_and_the_edit_form | full |
| LLR-5704.1/2 | same (`P` → `e`) | E::test_tc_6319_the_stage_editor_shows_in_the_new_and_the_edit_form | full |
| LLR-5704.2/1 | `form.prefill.rows`, `highlighted`, `fields` | E::test_tc_6320_the_list_and_the_fields_are_prefilled | full |
| LLR-5704.2/2 | `form.prefill.empty_project` | E::test_tc_6320_the_list_and_the_fields_are_prefilled | full |
| LLR-5704.2/3 | `form.row_unnamed` | E::test_tc_6320_the_list_and_the_fields_are_prefilled | full |
| LLR-5704.2/4 | `form.row_named` | E::test_tc_6320_the_list_and_the_fields_are_prefilled | full |
| LLR-5704.2/5 | `form.add_draft` | E::test_tc_6320_the_list_and_the_fields_are_prefilled | full |
| LLR-5704.3/1 | `stored_shape.with_stages.stages[1]` (row 1's fields) | E::test_tc_6321_the_highlight_shows_the_draft_and_typing_updates_it | full |
| LLR-5704.3/2 | (typed `Diseño 2` → row text; board bytes) | E::test_tc_6321_the_highlight_shows_the_draft_and_typing_updates_it | full |
| LLR-5704.3/3 | `form.saved_stage.start` (draft kept across highlight moves) | E::test_tc_6321_the_highlight_shows_the_draft_and_typing_updates_it | full |
| LLR-5704.4/1 | `form.add_draft`, `new_id` (`alt+n` from inside `#f-name`) | E::test_tc_6322_alt_n_and_n_in_the_list_add_a_draft | full |
| LLR-5704.4/2 | (`n` with `#f-stages` focused) | E::test_tc_6322_alt_n_and_n_in_the_list_add_a_draft | full |
| LLR-5704.4/3 | (`n` typed in `#f-stage-name`) | E::test_tc_6322_alt_n_and_n_in_the_list_add_a_draft | full |
| LLR-5704.4/4 | `new_id.pattern`, `new_id.length` | E::test_tc_6322_alt_n_and_n_in_the_list_add_a_draft | full |
| LLR-5704.5/1 | `form.too_many` (32 + `alt+n`, 32 + `n` in the list) | E::test_tc_6323_a_full_draft_adds_nothing_and_says_so | full |
| LLR-5704.5/2 | `form.too_many.draft_count` − 1 adds the 32nd | E::test_tc_6323_a_full_draft_adds_nothing_and_says_so | full |
| LLR-5704.6/1 | `form.prefill.rows`, `stored_shape.with_stages.stages[2]` | E::test_tc_6324_alt_x_and_x_in_the_list_delete_the_highlighted_draft | full |
| LLR-5704.6/2 | `form.prefill.empty_project` (last draft deleted) | E::test_tc_6324_alt_x_and_x_in_the_list_delete_the_highlighted_draft | full |
| LLR-5704.6/3 | (`alt+x` on an empty list) | E::test_tc_6324_alt_x_and_x_in_the_list_delete_the_highlighted_draft | full |
| LLR-5704.6/4 | (`x` with `#f-stages` focused) | E::test_tc_6324_alt_x_and_x_in_the_list_delete_the_highlighted_draft | full |
| LLR-5704.6/5 | (`x` typed in `#f-stage-name`; bytes unchanged) | E::test_tc_6324_alt_x_and_x_in_the_list_delete_the_highlighted_draft | full |
| LLR-5704.7/1 | `form.hostile_rows[0]` (`[b]x[/b]`) | E::test_tc_6510_a_stage_name_holding_markup_is_shown_literally | full |
| LLR-5704.7/2 | `form.hostile_rows[1]` (`[@click=app.quit]x[/]`, click runs nothing) | E::test_tc_6510_a_stage_name_holding_markup_is_shown_literally | full |
| LLR-5704.7/3 | `form.hostile_rows[2]` (`[link=…]`) | E::test_tc_6510_a_stage_name_holding_markup_is_shown_literally | full |
| LLR-5704.7/4 | `stage_label` (a `Text`) | E::test_tc_6510_a_stage_name_holding_markup_is_shown_literally | full |
| LLR-5704.8/1 | `stages_max`, `grid_heights` (196×62, 194×29, 118×30; `p` and `P` → `e`: rows at their tallest child, `#f-team`/`#f-date-links` paint their value; R-BE-1) | E::test_tc_6515_every_row_of_the_form_keeps_its_readable_height[size] | full |
| LLR-5705.1/1 | `date_words.fri` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/2 | `date_words.+3d` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/3 | `date_words.dec 11` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/4 | `date_words.eom` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/5 | `date_words.jan 11` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/6 | `date_words.today` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/7 | `date_words.2026-12-01` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/8 | `form.saved_stage` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.1/9 | (a blank end saves `null`) | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5705.2/1 | `date_refusals.start_banana` | E::test_tc_6326_an_unreadable_stage_date_is_refused_in_place | full |
| LLR-5705.2/2 | `date_refusals.end_banana` | E::test_tc_6326_an_unreadable_stage_date_is_refused_in_place | full |
| LLR-5705.2/3 | `date_refusals.start_ime` | E::test_tc_6326_an_unreadable_stage_date_is_refused_in_place | full |
| LLR-5705.2/4 | `date_refusals.start_control` | E::test_tc_6326_an_unreadable_stage_date_is_refused_in_place | full |
| LLR-5705.2/5 | `date_refusals.start_long` | E::test_tc_6326_an_unreadable_stage_date_is_refused_in_place | full |
| LLR-5705.3/1 | `form.refusals.end_before_start`, `hostile.end_before_start.before` | E::test_tc_6327_an_end_before_the_start_is_refused_and_the_same_day_saves | full |
| LLR-5705.3/2 | `hostile.end_before_start.same_day` | E::test_tc_6327_an_end_before_the_start_is_refused_and_the_same_day_saves | full |
| LLR-5705.3/3 | `hostile.end_before_start.end_only` | E::test_tc_6327_an_end_before_the_start_is_refused_and_the_same_day_saves | full |
| LLR-5705.4/1 | `form.refusals.no_name` | E::test_tc_6328_a_blank_or_long_name_is_refused_and_a_typed_one_cleaned | full |
| LLR-5705.4/2 | `form.refusals.name_too_long` (`stage_name_max` + 1) | E::test_tc_6328_a_blank_or_long_name_is_refused_and_a_typed_one_cleaned | full |
| LLR-5705.4/3 | `stage_name_max` (80 accepted) | E::test_tc_6328_a_blank_or_long_name_is_refused_and_a_typed_one_cleaned | full |
| LLR-5705.4/4 | `hostile.controls.raw.name` → `hostile.controls.stage.name` | E::test_tc_6328_a_blank_or_long_name_is_refused_and_a_typed_one_cleaned | full |
| LLR-5706.1/1 | `form.saved_payload` (names, dates, states, 8-hex ids; `closed` per `stage_closed.editor.new_done`, see gap G-1) | S::test_tc_6329_a_new_project_saves_its_stages | full |
| LLR-5706.1/2 | `form.empty_payload`, `stored_shape.without_stages` | S::test_tc_6329_a_new_project_saves_its_stages | full |
| LLR-5706.1/3 | (undo stack unchanged) | S::test_tc_6329_a_new_project_saves_its_stages | full |
| LLR-5706.2/1 | `form.orphan` | S::test_tc_6330_an_edit_saves_the_stages_and_clears_orphaned_tasks | full |
| LLR-5706.2/2 | `stored_shape.with_stages.stages[0]` (renamed keeps id and `closed`; other fields) | S::test_tc_6330_an_edit_saves_the_stages_and_clears_orphaned_tasks | full |
| LLR-5706.2/3 | (undo stack unchanged) | S::test_tc_6330_an_edit_saves_the_stages_and_clears_orphaned_tasks | full |
| LLR-5706.2/4 | `form.orphan` (another project's task untouched) | M::test_tc_6330_layer0_apply_project_stages_clears_only_this_projects_orphans | partial |
| LLR-5706.3/1 | `form.prefill.rows`, `form.orphan.before` (`escape`) | S::test_tc_6331_cancel_discards_every_stage_edit | full |
| LLR-5706.3/2 | same (the Cancel button) | S::test_tc_6331_cancel_discards_every_stage_edit | full |
| LLR-5706.3/3 | (a new project with a stage cancelled) | S::test_tc_6331_cancel_discards_every_stage_edit | full |
| LLR-5706.4/1 | (`s2` renamed keeps `s2`, `t1` keeps it) | S::test_tc_6332_existing_ids_are_kept_and_new_ones_minted | full |
| LLR-5706.4/2 | `new_id.pattern`, `new_id.length` | S::test_tc_6332_existing_ids_are_kept_and_new_ones_minted | full |
| LLR-5706.4/3 | (two new drafts, two ids) | S::test_tc_6332_existing_ids_are_kept_and_new_ones_minted | full |
| LLR-5706.4/4 | `hostile.bad_ids[5]`, `stage_id_max` | S::test_tc_6332_existing_ids_are_kept_and_new_ones_minted | full |
| LLR-5706.5/1 | `stage_closed.editor.becomes_done` | S::test_tc_6501_closed_is_stamped_kept_and_cleared | full |
| LLR-5706.5/2 | `stage_closed.editor.leaves_done` | S::test_tc_6501_closed_is_stamped_kept_and_cleared | full |
| LLR-5706.5/3 | `stage_closed.editor.stays_done` | S::test_tc_6501_closed_is_stamped_kept_and_cleared | full |
| LLR-5706.5/4 | `stage_closed.editor.new_done` | S::test_tc_6501_closed_is_stamped_kept_and_cleared | full |
| LLR-5706.5/5 | `stage_closed.editor.new_planned` | S::test_tc_6501_closed_is_stamped_kept_and_cleared | full |
| LLR-5706.6/1 | `form.clear_all.payload` | S::test_tc_6511_clearing_every_stage_sends_an_empty_list | full |
| LLR-5706.6/2 | (`project_stages` → `()`) | S::test_tc_6511_clearing_every_stage_sends_an_empty_list | full |
| LLR-5706.6/3 | `form.clear_all.stored_project` | S::test_tc_6511_clearing_every_stage_sends_an_empty_list | full |
| LLR-5706.6/4 | `form.clear_all.after` (+ undo unchanged) | S::test_tc_6511_clearing_every_stage_sends_an_empty_list | full |
| LLR-5706.6/5 | `form.clear_all` through `apply_project_stages` | M::test_tc_6511_layer0_an_empty_list_clears_every_stage_of_the_project | partial |
| LLR-5707.1/1 | `messages.save_failed` | S::test_tc_6333_a_failed_new_project_save_rolls_back | full |
| LLR-5707.2/1 | `messages.save_failed`, `form.orphan.before` | S::test_tc_6334_a_failed_edit_save_rolls_back | full |
| LLR-5708.1/1 | (`ESC n` parses `alt+n`; posted from inside `#f-name` it adds) | E::test_tc_6335_terminal_alt_keys_act_and_plain_letters_stay_text | full |
| LLR-5708.1/2 | (`ESC x` parses `alt+x`; posted from inside `#f-stage-name` it removes) | E::test_tc_6335_terminal_alt_keys_act_and_plain_letters_stay_text | full |
| LLR-5708.1/3 | (`n` / `x` with `#f-stages` focused) | E::test_tc_6335_terminal_alt_keys_act_and_plain_letters_stay_text | full |
| LLR-5708.1/4 | (`n` / `x` in `#f-stage-name`, `#f-stage-start`, `#f-stage-end`, `#f-name`) | E::test_tc_6335_terminal_alt_keys_act_and_plain_letters_stay_text | full |
| LLR-5708.1/5 | (E3-G1-9: `n` / `x` on `#f-color` and `#save` change no stage) | E::test_tc_6335_terminal_alt_keys_act_and_plain_letters_stay_text | full |
| LLR-5708.2/1 | `project_key_line` (118×30 and 80×24) | E::test_tc_6336_the_shipped_keys_key_line_ids_and_tab_order_stand[size] | full |
| LLR-5708.2/2 | (shipped ids' relative order) | E::test_tc_6336_the_shipped_keys_key_line_ids_and_tab_order_stand[size] | full |
| LLR-5708.2/3 | (`tab` from `#f-date-links` → `#f-stages` … `save`) | E::test_tc_6336_the_shipped_keys_key_line_ids_and_tab_order_stand[size] | full |
| LLR-5708.2/4 | (`p`, `P` → `e`, `alt+t`, `alt+d`, `escape`, `alt+s` act) | E::test_tc_6336_the_shipped_keys_key_line_ids_and_tab_order_stand[size] | full |
| LLR-5708.3/1 | (`ProjectModal.BINDINGS` priority `alt+n`/`alt+x`) | E::test_tc_6337_the_stage_keys_are_bound_only_on_the_form | full |
| LLR-5708.3/2 | (no `KEYMAP` row binds `alt+n`/`alt+x` or a stage add/delete action; see gap G-2) | E::test_tc_6337_the_stage_keys_are_bound_only_on_the_form | full |
| LLR-5708.3/3 | `stage_label` | E::test_tc_6337_the_stage_keys_are_bound_only_on_the_form | full |
| LLR-5708.3/4 | (the shipped button set) | E::test_tc_6337_the_stage_keys_are_bound_only_on_the_form | full |
| LLR-5708.4/1 | (`fri` in `#f-start`: shipped `date_echo` painted, mixin handler once) | E::test_tc_6512_the_date_echo_runs_once_and_stage_typing_leaves_it | full |
| LLR-5708.4/2 | `project_key_line` (typing in `#f-stage-name`, no echo run) | E::test_tc_6512_the_date_echo_runs_once_and_stage_typing_leaves_it | full |
| LLR-5708.4/3 | incD5 `examples.json` (TC-5861, TC-5877 stay green; rerun, unchanged) | tests/test_date_echo.py::test_TC_5861_the_echo_is_the_key_line, ::test_TC_5877_the_refusal_is_the_shipped_one | full |
| LLR-5708.5/1 | (R-E5-2 hint; `p`: four fields disabled, hint placeholder) | E::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint | full |
| LLR-5708.5/2 | (`p`: focus call and `tab` never rest on a disabled field; `#f-stages` → `save`) | E::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint | full |
| LLR-5708.5/3 | (`p`: `Obra` typed in `#f-name` lands there) | E::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint | full |
| LLR-5708.5/4 | `form.prefill.placeholders` (`alt+n` enables, `stage name`, `Diseño` saved) | E::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint | full |
| LLR-5708.5/5 | (edit: `alt+x` ×3 from `#f-stage-name` → disabled, hint, focus `#f-stages`, `abc` inert) | E::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint | full |
| LLR-5708.5/6 | `form.prefill.placeholders` (`alt+n` after the empty edit enables the four) | E::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint | full |
| LLR-5709.1/1 | (kanban frame) | S::test_tc_6338_every_view_renders_the_same_with_and_without_stages | full |
| LLR-5709.1/2 | (gantt frame, R-E5-1: staged = `stage_gantt`, bare = shipped `render_gantt` byte for byte) | S::test_tc_6338_every_view_renders_the_same_with_and_without_stages | full |
| LLR-5709.1/3 | (agenda frame) | S::test_tc_6338_every_view_renders_the_same_with_and_without_stages | full |
| LLR-5709.1/4 | (presentation frame) | S::test_tc_6338_every_view_renders_the_same_with_and_without_stages | full |
| LLR-5709.2/1 | `project_box_width` | S::test_tc_6339_the_box_the_grid_and_only_the_open_board_written | full |
| LLR-5709.2/2 | `grid_heights` | S::test_tc_6339_the_box_the_grid_and_only_the_open_board_written | full |
| LLR-5709.2/3 | (no stage widget inside `.modal-grid`) | S::test_tc_6339_the_box_the_grid_and_only_the_open_board_written | full |
| LLR-5709.2/4 | (three-board registry: open writes nothing; save writes only the open board) | S::test_tc_6339_the_box_the_grid_and_only_the_open_board_written | full |
| LLR-5710.1/1 | `email.valid` | P::test_tc_6502_the_email_is_stored_and_a_legacy_record_reads_empty | full |
| LLR-5710.1/2 | `email.legacy_missing` | P::test_tc_6502_the_email_is_stored_and_a_legacy_record_reads_empty | full |
| LLR-5710.2/1 | `email.control` | P::test_tc_6503_an_email_is_cleaned[control] | full |
| LLR-5710.2/2 | `email.spaces` | P::test_tc_6503_an_email_is_cleaned[spaces] | full |
| LLR-5710.2/3 | `email.empty` | P::test_tc_6503_an_email_is_cleaned[empty] | full |
| LLR-5710.3/1 | `email.long`, `email_max` | P::test_tc_6504_a_long_email_is_cut_to_email_max | full |
| LLR-5710.4/1 | `email.shape` (layer 0 and the `@` form) | P::test_tc_6505_an_email_that_is_not_an_address_is_kept_as_text | full |
| LLR-5710.5/1 | `email.valid.clean` shown in `#f-email` | P::test_tc_6506_the_people_form_shows_and_saves_the_email | full |
| LLR-5710.5/2 | `email.shape` saved and reopened | P::test_tc_6506_the_people_form_shows_and_saves_the_email | full |
| LLR-5710.6/1 | `email.valid`, `email.control` (board bytes, push output hold none) | P::test_tc_6507_the_email_never_leaves_people_json | full |
| LLR-5710.6/2 | (no connection, no clipboard call) | P::test_tc_6507_the_email_never_leaves_people_json | full |
| LLR-5710.7/1 | `email.record.legacy_keys`, `shipped_keys` | P::test_tc_6513_a_record_writes_email_only_when_set | full |
| LLR-5710.7/2 | `email.record.legacy_text` | P::test_tc_6513_a_record_writes_email_only_when_set | full |
| LLR-5710.7/3 | `email.record.with_email` (+ the shipped exact-record files rerun unchanged) | P::test_tc_6513_a_record_writes_email_only_when_set | full |

### Amended canon requirements (E4 mutant pass, rows added)

Rows for the canon ids of `01-requirements.md` § "Amended or superseded canon requirements"
(trace_check reads only the first id of a table row, so the second ids of a row are listed too)
and for `R-E3-2`, which trace_check reads as a requirement from its bold lead in § "Cross-increment
seams". Each row maps the AMENDED clause to the test that verifies it; a clause the amendment
says stays unchanged maps to the shipped test that pins it (rerun green beside this pass,
`evidence/e4-mutants-handback.md`). Shipped files: `tests/test_markup_sites.py` (MS),
`tests/test_present_all.py` (PA), `tests/test_date_echo.py` (DE), `tests/test_people_directory.py`
(PD), `tests/test_modal_keys.py` (MK).

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-404/1 | (the LLR-5701.5 `team.json` entry; `stage_state_default`) — a synced new project's stages read by `Project.from_dict` | M::test_tc_6305_a_synced_new_project_reads_its_stages_through_the_loading_rule | full |
| HLR-404/2 | `stored_shape.with_stages` — an existing project keeps its stages under `apply_config_to_board` | M::test_tc_6306_an_existing_project_keeps_its_stages_against_team_json | full |
| HLR-404/3 | `hostile.duplicates` (new synced project), `form.saved_payload` (existing kept) | S::test_at_5701_stored_shape_round_trip_and_readers | full |
| LLR-404.1/1 | `hostile.not_list` (`Project.from_dict`) | M::test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty | full |
| LLR-404.1/2 | `hostile.non_objects` | M::test_tc_6308_non_object_entries_are_ignored | full |
| LLR-404.1/3 | `hostile.bad_ids` | M::test_tc_6309_an_unusable_stage_id_drops_its_stage | full |
| LLR-404.1/4 | `hostile.duplicates` | M::test_tc_6310_duplicate_ids_keep_the_first | full |
| LLR-404.1/5 | `hostile.count`, `hostile.thirty_three` | M::test_tc_6311_a_long_list_keeps_the_first_stages_max | full |
| LLR-404.1/6 | `hostile.names`, `hostile.controls` | M::test_tc_6312_stage_names_are_cleaned | full |
| LLR-404.1/7 | `hostile.dates` | M::test_tc_6313_stage_dates_read_canonical_or_null | full |
| LLR-404.1/8 | `hostile.end_before_start` | M::test_tc_6314_an_end_before_the_start_reads_null | full |
| LLR-404.1/9 | `hostile.states` | M::test_tc_6315_an_unknown_state_reads_planned | full |
| LLR-404.1/10 | (the synced `team.json` entry through `Project.from_dict`) | M::test_tc_6305_a_synced_new_project_reads_its_stages_through_the_loading_rule | full |
| LLR-404.1/11 | (the existing fields' rules unchanged: hostile `team.json`) | MS::test_AT_407_a_shared_config_cannot_act_or_crash | full |
| LLR-2102.1/1 | `stored_shape.without_stages` (`stages` dropped when empty) | M::test_tc_6301_stages_are_written_only_when_non_empty | full |
| LLR-2102.1/2 | `stored_shape.task_without_stage` (`stage` dropped when `None`) | M::test_tc_6302_a_task_stage_is_written_only_when_set | full |
| LLR-2102.1/3 | `fields` (both appended after `id`) | M::test_tc_6509_the_new_fields_are_appended_after_id | full |
| LLR-2102.1/4 | `hostile.duplicates`, `task_stage.cleaned` (`stages`/`stage` are known keys: never kept raw in `extra`) | M::test_llr_2102_1_stages_and_stage_are_known_keys_never_kept_in_extra | full |
| LLR-2102.1/5 | (`show_in_present` / `present_rank` unchanged) | PA::test_TC_2102_the_keys_are_written_only_off_their_default | full |
| HLR-5546/1 | `date_words`, `form.saved_stage` (stage dates read through the date words on save) | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| HLR-5546/2 | `date_refusals` (an unreadable stage date refused with `dates.refusal_notice`) | E::test_tc_6326_an_unreadable_stage_date_is_refused_in_place | full |
| HLR-5546/3 | (the shipped `#f-start`/`#f-due` refusal and save unchanged) | DE::test_TC_5877_the_refusal_is_the_shipped_one, DE::test_TC_5878_the_save_stores_the_resolved_date | full |
| LLR-5546.2/1 | `date_refusals` (stage start / end) | E::test_tc_6326_an_unreadable_stage_date_is_refused_in_place | full |
| LLR-5546.2/2 | (the shipped `#f-start` refusal unchanged) | DE::test_TC_5877_the_refusal_is_the_shipped_one | full |
| LLR-5546.3/1 | `date_words`, `form.saved_stage` | E::test_tc_6325_stage_dates_are_read_through_the_date_words | full |
| LLR-5546.3/2 | (the shipped `#f-start`/`#f-due` save unchanged) | DE::test_TC_5878_the_save_stores_the_resolved_date | full |
| LLR-5545.3/1 | `form.prefill.placeholders` (`start` / `end`, never the examples) | E::test_tc_6319_the_stage_editor_shows_in_the_new_and_the_edit_form | full |
| LLR-5545.3/2 | (the shipped `#f-start`/`#f-due` placeholders stay `start`/`due`) | DE::test_TC_5884_the_placeholders_name_the_fields | full |
| HLR-2501/1 | `email.valid`, `email.legacy_missing` | P::test_tc_6502_the_email_is_stored_and_a_legacy_record_reads_empty | full |
| HLR-2501/2 | `email.control`, `email.spaces`, `email.empty` | P::test_tc_6503_an_email_is_cleaned | full |
| HLR-2501/3 | `email.long`, `email_max` | P::test_tc_6504_a_long_email_is_cut_to_email_max | full |
| HLR-2501/4 | `email.record` (the key only when non-empty) | P::test_tc_6513_a_record_writes_email_only_when_set | full |
| LLR-2501.1/1 | `email.valid`, `email.legacy_missing` (`Person.email`, read on load) | P::test_tc_6502_the_email_is_stored_and_a_legacy_record_reads_empty | full |
| LLR-2501.1/2 | `email.control`, `email.spaces`, `email.empty` | P::test_tc_6503_an_email_is_cleaned | full |
| LLR-2501.1/3 | `email.long`, `email_max` | P::test_tc_6504_a_long_email_is_cut_to_email_max | full |
| LLR-2501.1/4 | `email.shape` (`add` / `edit` at layer 0) | P::test_tc_6505_an_email_that_is_not_an_address_is_kept_as_text | full |
| LLR-2501.1/5 | `email.record` | P::test_tc_6513_a_record_writes_email_only_when_set | full |
| LLR-2501.1/6 | (the other fields' rules unchanged) | PD::test_TC_2501_the_file_is_read_and_bad_entries_are_skipped | full |
| HLR-2504/1 | `email.valid.clean` shown, `email.shape` saved and reopened | P::test_tc_6506_the_people_form_shows_and_saves_the_email | full |
| HLR-2504/2 | `email.shape` through the `@` form | P::test_tc_6505_an_email_that_is_not_an_address_is_kept_as_text | full |
| LLR-2504.3/1 | (`#f-email` labelled `Email`, prefilled as given, after `#f-note`) | P::test_tc_6506_the_people_form_shows_and_saves_the_email | full |
| LLR-2504.3/2 | `email.shape` (the fourth field returned and saved) | P::test_tc_6505_an_email_that_is_not_an_address_is_kept_as_text | full |
| LLR-2504.3/3 | (buttons and key line unchanged) | MK::test_TC_2407_every_button_has_its_key[PersonForm], MK::test_TC_2407_alt_s_does_what_save_does[PersonForm] | full |
| R-E3-2/1 | `task_stage.field_writer`, `task_stage.extra_writer` (`Task.stage` the one store) | M::test_tc_6508_the_field_is_the_one_store_and_extra_is_never_written | full |

## Gaps and notes for the conductor

- **G-1 (examples vs LLR-5706.5):** `form.saved_payload.stages[0]` (done, `closed` `2026-11-27`)
  is the edit path's value; LLR-5706.1's threshold applies it to a NEW project, where LLR-5706.5
  stamps a new done draft with TODAY (`stage_closed.editor.new_done`). The requirements win:
  TC-6329 / AT-5701 / AT-5706 compare names, dates and states with `saved_payload` and expect
  `closed` = `new_done` for the done stage (`None` for the active one). The edit path's
  `saved_payload` values are asserted on `s1`/`s2` in TC-6325 and TC-6330.
- **G-2 (KEYMAP wording vs incG3):** LLR-5708.3 says "`KEYMAP` has no row whose action names
  stages"; incG3 adds a `<`/`>` stage-move row (R-E1-2) to `KEYMAP`. TC-6337 / AT-5708 therefore
  assert that no `KEYMAP` row binds `alt+n`/`alt+x` or a `stage_add`/`stage_delete` action, which
  holds after both increments merge; the literal wording would go RED at the batch merge.
- **G-3 (trace_check patterns):** the brief's id patterns (`HLR-570`, `LLR-570`, …) are
  prefixes; `trace_check --ids` matches with fnmatch, so the run uses `HLR-570*`, `HLR-5710`,
  `LLR-570*`, `LLR-5710.*` (US/AT/TC patterns select no requirement and are not passed).
- **G-4 (save seam):** TC-6333/6334 and AT-5707 make the save fail by patching `Board.save` (the
  requirement's named seam; `Board.add_project` calls it). A save path that wrote through
  another method (e.g. `save_atomic`) would not see the failure and the tests would go RED.
- **G-5 (PersonForm callers):** LLR-5710.5 turns `PersonForm`'s result into a four-field tuple;
  any shipped test that asserts the three-field dismiss would need the re-baseline the
  requirements do not list. Rerun `tests/test_people_view.py`, `tests/test_people_directory.py`,
  `tests/test_people_picker.py` at E5 (E3-G1-5's note).
