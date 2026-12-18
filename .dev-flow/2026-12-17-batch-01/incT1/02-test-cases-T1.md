# Test cases — incT1, tags on projects (batch 2026-12-17-batch-01)

Requirements: `01-requirements.md` (US-5601 · HLR-5601..5608 · LLR-5601.1–5608.3 · AT-5601..5608).
Tests: `tests/test_project_tags.py` (layer 0 over `models` normalisation/reader/stored shape,
`team_sync` and the views/keymap) and `tests/test_project_tags_app.py` (the project form, its
in-use label, saves, refusals and the eight ATs through Textual's pilot).
Every expected label, prefill, notice, stored shape, box width and key line is read from
`incT1/examples/examples.json`; none is retyped. The new seams (`normalise_tag_entry`,
`parse_tag_field`, `project_tags`, `#f-tags`, `#f-tags-label`, `tags_in_use`) are reached lazily
inside each test body; every node collects on base and runs RED individually there (the absent
seam is an assertion failure, never an import error).

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5601/1 | stored_shape.with_tags | test_AT_5601_stored_shape_and_round_trip | full (TC-5901, TC-5902 at layer 0) |
| HLR-5602/1 | normalization[0..23] | test_AT_5602_normalisation_through_the_form | partial (reader/normaliser at layer 0: TC-5903..5907) |
| HLR-5603/1 | hostile.* | test_AT_5603_hostile_board_opens_and_saves_safely | full (TC-5908..5913, TC-5932, TC-5933 at layer 0) |
| HLR-5604/1 | in_use.label | test_AT_5605_new_project_form_label_and_open_board_only | full (TC-5914..5918) |
| HLR-5605/1 | stored_shape.with_tags | test_AT_5606_editing_clearing_and_cancelling | partial (new project via AT-5605; TC-5919..5921) |
| HLR-5606/1 | messages.invalid_echo | test_AT_5607_refusals_in_place | full (TC-5922..5925, TC-5934) |
| HLR-5607/1 | project_key_line | test_AT_5608_keys_geometry_and_typed_input | full (TC-5926..5928, TC-5935, TC-5936) |
| HLR-5608/1 | project_box_width | test_AT_5608_keys_geometry_and_typed_input | full (TC-5929..5931) |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5601.1/1 | stored_shape.with_tags | test_TC_5901_stored_shape_and_round_trip | full |
| LLR-5601.1/2 | stored_shape.without_tags | test_TC_5901_stored_shape_and_round_trip | full |
| LLR-5601.1/3 | stored_shape.without_tags (round-trip bytes) | test_TC_5901_stored_shape_and_round_trip | full |
| LLR-5601.2/1 | stored[0] | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5601.2/2 | stored[1] | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5601.2/3 | stored[2] | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5601.2/4 | project_tags.none | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5601.2/5 | project_tags.non_project_dict | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5601.2/6 | project_tags.non_project_int | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5601.2/7 | project_tags.empty_field_with_legacy_extra | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5601.2/8 | project_tags.legacy_absent_field | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-5602.1/1 | normalization[0] | test_TC_5903_entry_case_nfc_leading_hash_and_controls | full |
| LLR-5602.1/2 | normalization[2] | test_TC_5903_entry_case_nfc_leading_hash_and_controls | full |
| LLR-5602.1/3 | normalization[4] | test_TC_5903_entry_case_nfc_leading_hash_and_controls | full |
| LLR-5602.1/4 | normalization[6] | test_TC_5903_entry_case_nfc_leading_hash_and_controls | full |
| LLR-5602.1/5 | normalization[12] | test_TC_5903_entry_case_nfc_leading_hash_and_controls | full |
| LLR-5602.2/1 | normalization[3] | test_TC_5904_entries_split_on_commas_and_whitespace | full |
| LLR-5602.2/2 | normalization[7] | test_TC_5904_entries_split_on_commas_and_whitespace | full |
| LLR-5602.2/3 | normalization[8] | test_TC_5904_entries_split_on_commas_and_whitespace | full |
| LLR-5602.2/4 | normalization[22] | test_TC_5904_entries_split_on_commas_and_whitespace | full |
| LLR-5602.2/5 | normalization[23] | test_TC_5904_entries_split_on_commas_and_whitespace | full |
| LLR-5602.2/6 | stored[1] | test_TC_5904_entries_split_on_commas_and_whitespace | full |
| LLR-5602.3/1 | normalization[1] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/2 | normalization[5] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/3 | normalization[10] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/4 | normalization[11] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/5 | normalization[13] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/6 | normalization[14] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/7 | normalization[15] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/8 | normalization[16] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.3/9 | normalization[17] | test_TC_5905_tag_characters_and_length_bounds | full |
| LLR-5602.4/1 | normalization[9] | test_TC_5906_duplicates_keep_first_and_order | full |
| LLR-5602.4/2 | stored[0] | test_TC_5906_duplicates_keep_first_and_order | full |
| LLR-5602.5/1 | hostile.over_max | test_TC_5907_at_most_eight_tags | full |
| LLR-5602.5/2 | hostile.thousands | test_TC_5907_at_most_eight_tags | full |
| LLR-5602.5/3 | normalization[19] | test_TC_5907_at_most_eight_tags | full |
| LLR-5603.1/1 | hostile.not_list[0] | test_TC_5908_non_list_stored_tags_read_empty | full |
| LLR-5603.1/2 | hostile.not_list[1] | test_TC_5908_non_list_stored_tags_read_empty | full |
| LLR-5603.1/3 | hostile.not_list[2] | test_TC_5908_non_list_stored_tags_read_empty | full |
| LLR-5603.1/4 | hostile.not_list[3] | test_TC_5908_non_list_stored_tags_read_empty | full |
| LLR-5603.1/5 | hostile.not_list[4] | test_TC_5908_non_list_stored_tags_read_empty | full |
| LLR-5603.2/1 | hostile.non_strings | test_TC_5909_non_strings_and_nested_lists_are_ignored | full |
| LLR-5603.2/2 | hostile.nested | test_TC_5909_non_strings_and_nested_lists_are_ignored | full |
| LLR-5603.3/1 | hostile.controls | test_TC_5910_controls_removed_from_stored_tags | full |
| LLR-5603.4/1 | hostile.huge | test_TC_5911_overlong_stored_entry_ignored_not_truncated | full |
| LLR-5603.4/2 | max_tag_len (25-character entry) | test_TC_5911_overlong_stored_entry_ignored_not_truncated | full |
| LLR-5603.5/1 | hostile.thousands | test_TC_5912_thousands_of_stored_entries_read_totally | full |
| LLR-5603.6/1 | hostile.non_strings + stored[0] | test_TC_5913_team_json_new_project_takes_normalised_tags | full |
| LLR-5603.7/1 | team.json existing project | test_TC_5932_team_json_existing_project_keeps_its_tags | full |
| LLR-5603.8/1 | hostile.not_list[2] | test_TC_5933_team_json_hostile_tags_new_project_no_raise | full |
| LLR-5604.1/1 | prefill.with_tags | test_TC_5914_tags_field_prefill_and_placeholder | full |
| LLR-5604.1/2 | prefill.single | test_TC_5914_tags_field_prefill_and_placeholder | full |
| LLR-5604.1/3 | prefill.none + project_tags.none | test_TC_5914_tags_field_prefill_and_placeholder | full |
| LLR-5604.1/4 | prefill.placeholder | test_TC_5914_tags_field_prefill_and_placeholder | full |
| LLR-5604.2/1 | in_use.label | test_TC_5915_in_use_label_and_none | full |
| LLR-5604.2/2 | in_use.label_none | test_TC_5915_in_use_label_and_none | full |
| LLR-5604.3/1 | in_use.archived_excluded + in_use.counts | test_TC_5916_archived_excluded_one_read_and_nothing_written | full |
| LLR-5604.3/2 | in_use.counts (duplicates once) | test_TC_5916_duplicates_once_and_unsaved_open_board_tag | full |
| LLR-5604.3/3 | unsaved in-memory open board | test_TC_5916_duplicates_once_and_unsaved_open_board_tag | full |
| LLR-5604.3/4 | other boards byte-identical | test_TC_5916_archived_excluded_one_read_and_nothing_written | full |
| LLR-5604.3/5 | other board read once; folder entries and mtimes | test_TC_5916_archived_excluded_one_read_and_nothing_written | full |
| LLR-5604.4/1 | in_use.open_only.label + in_use.open_only.counts | test_TC_5917_missing_unreadable_permission_and_windows_path | full |
| LLR-5604.4/2 | G:\work\board.json (missing board) | test_TC_5917_missing_unreadable_permission_and_windows_path | full |
| LLR-5604.5/1 | in_use.twelve.label / wrapped_rows | test_TC_5918_twelve_tag_label_wraps_inside_the_box | full |
| LLR-5604.5/2 | project_box_width | test_TC_5918_twelve_tag_label_wraps_inside_the_box | full |
| LLR-5604.5/3 | in_use.twelve.label_width_max + DEFAULT_CSS | test_TC_5918_twelve_tag_label_wraps_inside_the_box | full |
| LLR-5605.1/1 | stored_shape.with_tags | test_TC_5919_new_project_saves_normalised_tags | full |
| LLR-5605.1/2 | stored_shape.without_tags | test_TC_5919_new_project_saves_normalised_tags | full |
| LLR-5605.2/1 | normalization[0] + normalization[5] | test_TC_5920_edit_replaces_tags_and_clearing_removes_the_key | full |
| LLR-5605.2/2 | clearing the Tags field | test_TC_5920_edit_replaces_tags_and_clearing_removes_the_key | full |
| LLR-5605.3/1 | edit then escape | test_TC_5921_cancel_changes_nothing | full |
| LLR-5605.3/2 | new then Cancel | test_TC_5921_cancel_changes_nothing | full |
| LLR-5606.1/1 | messages.invalid_echo | test_TC_5922_invalid_entry_is_refused_in_place | full |
| LLR-5606.1/2 | messages.invalid_too_long_echo | test_TC_5922_invalid_entry_is_refused_in_place | full |
| LLR-5606.1/3 | messages.invalid_no_echo | test_TC_5922_invalid_entry_is_refused_in_place | full |
| LLR-5606.2/1 | messages.too_many (nine distinct) | test_TC_5923_too_many_tags_is_refused_in_place | full |
| LLR-5606.2/2 | messages.too_many (ten thousand entries) | test_TC_5923_too_many_tags_is_refused_in_place | full |
| LLR-5606.2/3 | normalization[8] (one distinct repeated) | test_TC_5923_one_distinct_tag_repeated_is_accepted | full |
| LLR-5606.3/1 | hostile.controls | test_TC_5924_control_characters_are_removed_before_reading | full |
| LLR-5606.4/1 | date refusal + tags | test_TC_5925_refused_date_writes_neither_date_nor_tags | full |
| LLR-5606.5/1 | messages.invalid_echo + valid date | test_TC_5934_refused_tag_with_valid_date_writes_nothing | full |
| LLR-5607.1/1 | p opens ProjectModal | test_TC_5926_shipped_keys_p_P_e_alt_s_and_escape | full |
| LLR-5607.1/2 | P then e opens ProjectModal | test_TC_5926_shipped_keys_p_P_e_alt_s_and_escape | full |
| LLR-5607.1/3 | alt+s saves | test_TC_5926_shipped_keys_p_P_e_alt_s_and_escape | full |
| LLR-5607.1/4 | escape cancels | test_TC_5926_shipped_keys_p_P_e_alt_s_and_escape | full |
| LLR-5607.2/1 | normalization[21] via alt+s | test_TC_5927_typed_tags_save_with_alt_s | full |
| LLR-5607.2/2 | normalization[21] via tab + enter | test_TC_5927_typed_tags_save_by_tab_to_save_and_enter | full |
| LLR-5607.3/1 | keymap p/P and ProjectPicker e | test_TC_5928_keymap_keeps_p_P_and_binds_no_tags_key | full |
| LLR-5607.3/2 | no keymap entry mentions tags | test_TC_5928_keymap_keeps_p_P_and_binds_no_tags_key | full |
| LLR-5607.3/3 | p and P then e open ProjectModal | test_TC_5928_p_and_P_e_open_the_project_form | full |
| LLR-5607.4/1 | tab order f-name, f-tags, f-color | test_TC_5935_tab_order_name_tags_color | full |
| LLR-5607.5/1 | project_key_line at 118x30 | test_TC_5936_project_key_line_is_unchanged | full |
| LLR-5607.5/2 | project_key_line at 80x24 | test_TC_5936_project_key_line_is_unchanged | full |
| LLR-5608.1/1 | with tags vs stripped frames | test_TC_5929_tags_draw_nowhere_else | full |
| LLR-5608.1/2 | keymap key list unchanged | test_TC_5929_tags_draw_nowhere_else | full |
| LLR-5608.2/1 | project_box_width (62) | test_TC_5930_project_form_geometry_is_unchanged | full |
| LLR-5608.2/2 | .modal-grid heights; Tags widgets outside | test_TC_5930_project_form_geometry_is_unchanged | full |
| LLR-5608.2/3 | project_key_line unchanged | test_TC_5930_project_form_geometry_is_unchanged | full |
| LLR-5608.3/1 | open board only; other folders and mtimes | test_TC_5931_saving_writes_only_the_open_board | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5601/1 | stored_shape.with_tags / without_tags | test_AT_5601_stored_shape_and_round_trip | full |
| AT-5602/1 | normalization[3,4,5,8,9,19] | test_AT_5602_normalisation_through_the_form | full |
| AT-5603/1 | hostile.* | test_AT_5603_hostile_board_opens_and_saves_safely | full |
| AT-5604/1 | hostile.non_strings / not_list / team.json | test_AT_5604_team_json_project_tags | full |
| AT-5605/1 | in_use.label / prefill / project_box_width | test_AT_5605_new_project_form_label_and_open_board_only | full |
| AT-5605/2 | in_use.open_only | test_AT_5605_hostile_and_missing_boards_keep_the_form_open | full |
| AT-5606/1 | prefill.with_tags | test_AT_5606_editing_clearing_and_cancelling | full |
| AT-5607/1 | messages.* / hostile.controls | test_AT_5607_refusals_in_place | full |
| AT-5608/1 | normalization[21] / project_box_width / project_key_line | test_AT_5608_keys_geometry_and_typed_input | full |

## Amended canon requirements — rows for the amended clause

The canon requirements this increment amends (its "Amended or superseded canon
requirements" table): HLR-404, LLR-404.1 and LLR-2102.1. Each row maps an
amended clause to the existing test(s) that verify it.

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-404/1 | normalization[0] + normalization[5] (team.json new project tags) | test_TC_5913_team_json_new_project_takes_normalised_tags | full |
| HLR-404/2 | hostile.not_list[2] (team.json hostile tags) | test_TC_5933_team_json_hostile_tags_new_project_no_raise | full |
| HLR-404/3 | team.json existing project keeps old tags | test_TC_5932_team_json_existing_project_keeps_its_tags | full |
| HLR-404/4 | team.json project tags through the app | test_AT_5604_team_json_project_tags | full |
| HLR-404/5 | ARMS shipped synced-field matrix | test_TC_413_a_synced_field_passes_the_loading_rule | full |
| LLR-404.1/1 | hostile.not_list[0..4] | test_TC_5908_non_list_stored_tags_read_empty | full |
| LLR-404.1/2 | hostile.non_strings + hostile.nested | test_TC_5909_non_strings_and_nested_lists_are_ignored | full |
| LLR-404.1/3 | hostile.controls | test_TC_5910_controls_removed_from_stored_tags | full |
| LLR-404.1/4 | hostile.huge | test_TC_5911_overlong_stored_entry_ignored_not_truncated | full |
| LLR-404.1/5 | hostile.thousands | test_TC_5912_thousands_of_stored_entries_read_totally | full |
| LLR-404.1/6 | hostile.non_strings + stored[0] (team.json via from_dict) | test_TC_5913_team_json_new_project_takes_normalised_tags | full |
| LLR-404.1/7 | team.json existing project keeps old tags | test_TC_5932_team_json_existing_project_keeps_its_tags | full |
| LLR-404.1/8 | hostile.not_list[2] (team.json hostile tags) | test_TC_5933_team_json_hostile_tags_new_project_no_raise | full |
| LLR-404.1/9 | shipped synced-field matrix (rest of loading rule unchanged) | test_TC_413_a_synced_field_passes_the_loading_rule | full |
| LLR-404.1/10 | absent keys are not applied | test_TC_413_absent_keys_are_not_applied | full |
| LLR-404.1/11 | new synced project is Project.from_dict | test_TC_413_new_projects_and_duplicate_ids | full |
| LLR-2102.1/1 | stored_shape.without_tags (tags key dropped when empty; round-trip bytes) | test_TC_5901_stored_shape_and_round_trip | full |
| LLR-2102.1/2 | project_tags.empty_field_with_legacy_extra | test_TC_5902_project_tags_is_the_one_reader | full |
| LLR-2102.1/3 | show_in_present raw matrix | test_TC_2102_show_in_present_is_false_only_for_the_json_false | full |
| LLR-2102.1/4 | present_rank raw matrix | test_TC_2102_present_rank_is_kept_only_as_an_integer | full |
| LLR-2102.1/5 | show_in_present/present_rank written only off defaults | test_TC_2102_the_keys_are_written_only_off_their_default | full |
| LLR-2102.1/6 | PRES-V3 oracle board keeps its bytes | test_TC_2102_the_oracle_board_keeps_its_bytes | full |
| LLR-2102.1/7 | presentation order | test_TC_2102_the_presentation_order | full |
| LLR-2102.1/8 | team pull does not curate presentation | test_TC_2102_a_team_pull_never_curates_this_presentation | full |

## Notes on how the tests reach the behaviour

- Layer 0 in `tests/test_project_tags.py` calls `normalise_tag_entry`, `normalise_tags`,
  `parse_tag_field`, `tag_refusal`, `project_tags`, stored shapes through `Project.from_dict`,
  `Board._to_dict`/`Board.save`, `team_sync.apply_config_to_board`, `render_view` and `keymap`.
  New names are fetched with `getattr` inside the test body; an absent one is an assertion
  failure (RED) on base, and `Project.from_dict`/`Board._to_dict` run RED there too (raw `Acme`
  survives).
- `tests/test_project_tags_app.py` starts `TaskboardApp` over boards under `tmp_path` (the
  conftest `Path.home` seam, overridden per test by `frozen`), freezes `date` and `datetime`,
  and drives keys: `p`, `P`, `e`, `tab`, `alt+s`, `escape`, `enter` and typed characters. No
  clipboard key is pressed and no real home or board is touched.
- Multi-board fixtures mirror `incT1/examples/compute_examples.py`'s `BOARDS` and
  `BOARDS_TWELVE`; labels and open-only counts are loaded from `examples.json`
  (`in_use.label`, `in_use.label_none`, `in_use.open_only`, `in_use.twelve`).
- `TC-5918` constructs the label's expected text from `in_use.twelve.label` and checks the
  painted region's width/height and the `#f-tags-label` CSS rule; `TC-5929` compares full frame
  signatures (plain text and style spans) of the kanban, gantt and presentation renderers.
- Hostile/missing-board arms pass `BoardEntry`s directly (including `G:\work\board.json`) and
  patch `Path.read_text`/`read_bytes` for the `PermissionError` path; no file is written beside
  another board.

## Open gaps

- GREEN was not run here: this worktree is the base tree for incT1 (no implementation); on base
  the layer-0 nodes run RED on the absent new helpers (`normalise_tag_entry`, `normalise_tags`,
  `parse_tag_field`, `project_tags`) and the app nodes run RED on the absent
  `#f-tags`/`#f-tags-label` seam, while the preservation pins (keymap, key line, frames)
  stay green (8 of 63 nodes). G1 runs in the implementation worktree.
- `E3-T1-10` (save failure path for the project form): the requirements now state explicitly in
  HLR-5605 that save failures keep the shipped unguarded `board.save()` behaviour (backlog);
  no save-failure test is added in incT1.
- Cross-increment hand-off from `E3-T1-4` (incT3 lens side: `p`/`P`→`e`/label operate on the
  real open board, never `LensBoard`) lives in incT3's tests, outside incT1's files.
