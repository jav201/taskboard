# E4 tester hand-back — incT1 (tags on projects)

Batch 2026-12-17-batch-01. Written: `02-test-cases-T1.md`, `tests/project_tags_fixture.py`,
`tests/test_project_tags.py` (layer 0), `tests/test_project_tags_app.py` (the form and ATs).
Applied the E4 addenda: graph-proto-T1 `Project` node / `from_dict` / `[Data: Project.tags]`
(E3-T1-9, re-linted `not read=0`), and HLR-5605's explicit save-failure backlog note (E3-T1-10).

## trace_check

Command run from the repository root (`/home/javierg/github/taskboard-wt/t1-test`). The literal
shorthand `US-5601 HLR-560 LLR-560 AT-560 TC-59[0-3]` matches no active id under `fnmatch`
(exit 2); the wildcard form of the same patterns was used:

```
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md \
    --tests tests --ids "HLR-560*" "LLR-560*" "AT-560*" "TC-59*"
trace_check: 44 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
exited 0
```

Graph lint after the E3-T1-9 edit:

```
$ python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-17-batch-01/incT1/graph-proto-T1.cw.md
not read=0 nodes=15 entities=5 edges=29
exited 0
```

## RED transcript — base tree (package `__file__` printed at the top)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
taskboard.__file__ = /home/javierg/github/taskboard-wt/t1-test/taskboard/__init__.py

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line -rf tests/test_project_tags.py
FFFFFFFFFFFFFFFFFFF....                                                  [100%]
=================================== FAILURES ===================================
E   AssertionError: ('tags', 'acme, lanzamiento')
    assert ['Acme', 'lanzamiento'] == ['acme', 'lanzamiento']
      
      At index 0 diff: 'Acme' != 'acme'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:108: AssertionError: ('tags', 'acme, lanzamiento')
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.normalise_tag_entry is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.normalise_tag_entry is not on this tree
E   AssertionError: taskboard.models.parse_tag_field is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.parse_tag_field is not on this tree
E   AssertionError: taskboard.models.normalise_tag_entry is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.normalise_tag_entry is not on this tree
E   AssertionError: taskboard.models.parse_tag_field is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.parse_tag_field is not on this tree
E   AssertionError: taskboard.models.parse_tag_field is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.parse_tag_field is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
E   AssertionError: taskboard.models.project_tags is not on this tree
    assert None is not None
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags.py:46: AssertionError: taskboard.models.project_tags is not on this tree
=========================== short test summary info ============================
FAILED tests/test_project_tags.py::test_TC_5901_stored_shape_and_round_trip
FAILED tests/test_project_tags.py::test_TC_5902_project_tags_is_the_one_reader
FAILED tests/test_project_tags.py::test_TC_5903_entry_case_nfc_leading_hash_and_controls
FAILED tests/test_project_tags.py::test_TC_5904_entries_split_on_commas_and_whitespace
FAILED tests/test_project_tags.py::test_TC_5905_tag_characters_and_length_bounds
FAILED tests/test_project_tags.py::test_TC_5906_duplicates_keep_first_and_order
FAILED tests/test_project_tags.py::test_TC_5907_at_most_eight_tags - Assertio...
FAILED tests/test_project_tags.py::test_TC_5908_non_list_stored_tags_read_empty['acme']
FAILED tests/test_project_tags.py::test_TC_5908_non_list_stored_tags_read_empty[{'acme': 1}]
FAILED tests/test_project_tags.py::test_TC_5908_non_list_stored_tags_read_empty[7]
FAILED tests/test_project_tags.py::test_TC_5908_non_list_stored_tags_read_empty[True]
FAILED tests/test_project_tags.py::test_TC_5908_non_list_stored_tags_read_empty[None]
FAILED tests/test_project_tags.py::test_TC_5909_non_strings_and_nested_lists_are_ignored
FAILED tests/test_project_tags.py::test_TC_5910_controls_removed_from_stored_tags
FAILED tests/test_project_tags.py::test_TC_5911_overlong_stored_entry_ignored_not_truncated
FAILED tests/test_project_tags.py::test_TC_5912_thousands_of_stored_entries_read_totally
FAILED tests/test_project_tags.py::test_TC_5913_team_json_new_project_takes_normalised_tags
FAILED tests/test_project_tags.py::test_TC_5932_team_json_existing_project_keeps_its_tags
FAILED tests/test_project_tags.py::test_TC_5933_team_json_hostile_tags_new_project_no_raise
19 failed, 4 passed in 0.26s

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
taskboard.__file__ = /home/javierg/github/taskboard-wt/t1-test/taskboard/__init__.py

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line -rf tests/test_project_tags_app.py
FFFFFFFFFFFFFFFFFFFFFFFFFFFFFF.FF.FFF..F                                 [100%]
=================================== FAILURES ===================================
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:236: AssertionError: assert 'f-color' == 'f-tags'
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:633: AssertionError: assert 'f-color' == 'f-tags'
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:633: AssertionError: assert 'f-color' == 'f-tags'
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags-label' on ProjectModal()
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:899: AssertionError: assert 'f-color' == 'f-tags'
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:1061: AssertionError: assert 'f-color' == 'f-tags'
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual/dom.py:1505: textual.css.query.NoMatches: No nodes match '#f-tags' on ProjectModal()
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:1182: AssertionError: assert 'f-color' == 'f-tags'
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:1203: AssertionError: assert 'f-color' == 'f-tags'
E   AssertionError: [None, None, 'f-name', None, None, 'board-hint', ...]
    assert [None, None] == ['f-tags-label', 'f-tags']
      
      At index 0 diff: None != 'f-tags-label'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:206: AssertionError: [None, None, 'f-name', None, None, 'board-hint', ...]
E   AssertionError: [None, None, 'f-name', None, None, 'board-hint', ...]
    assert [None, None] == ['f-tags-label', 'f-tags']
      
      At index 0 diff: None != 'f-tags-label'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:206: AssertionError: [None, None, 'f-name', None, None, 'board-hint', ...]
E   AssertionError: assert 'f-color' == 'f-tags'
      
      - f-tags
      + f-color
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:1270: AssertionError: assert 'f-color' == 'f-tags'
E   AssertionError: assert ['f-name', 'f...', 'f-status'] == ['f-name', 'f...s', 'f-color']
      
      At index 1 diff: 'f-color' != 'f-tags'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t1-test/tests/test_project_tags_app.py:1312: AssertionError: assert ['f-name', 'f...', 'f-status'] == ['f-name', 'f...s', 'f-color']
=========================== short test summary info ============================
FAILED tests/test_project_tags_app.py::test_AT_5601_stored_shape_and_round_trip
FAILED tests/test_project_tags_app.py::test_AT_5602_normalisation_through_the_form[combined]
FAILED tests/test_project_tags_app.py::test_AT_5602_normalisation_through_the_form[dedupe]
FAILED tests/test_project_tags_app.py::test_AT_5602_normalisation_through_the_form[eight]
FAILED tests/test_project_tags_app.py::test_AT_5603_hostile_board_opens_and_saves_safely
FAILED tests/test_project_tags_app.py::test_AT_5604_team_json_project_tags - ...
FAILED tests/test_project_tags_app.py::test_AT_5605_new_project_form_label_and_open_board_only
FAILED tests/test_project_tags_app.py::test_AT_5605_hostile_and_missing_boards_keep_the_form_open
FAILED tests/test_project_tags_app.py::test_AT_5606_editing_clearing_and_cancelling
FAILED tests/test_project_tags_app.py::test_AT_5607_refusals_in_place - textu...
FAILED tests/test_project_tags_app.py::test_AT_5608_keys_geometry_and_typed_input[118x30]
FAILED tests/test_project_tags_app.py::test_AT_5608_keys_geometry_and_typed_input[80x24]
FAILED tests/test_project_tags_app.py::test_TC_5914_tags_field_prefill_and_placeholder
FAILED tests/test_project_tags_app.py::test_TC_5915_in_use_label_and_none - t...
FAILED tests/test_project_tags_app.py::test_TC_5916_archived_excluded_one_read_and_nothing_written
FAILED tests/test_project_tags_app.py::test_TC_5916_duplicates_once_and_unsaved_open_board_tag
FAILED tests/test_project_tags_app.py::test_TC_5917_missing_unreadable_permission_and_windows_path
FAILED tests/test_project_tags_app.py::test_TC_5918_twelve_tag_label_wraps_inside_the_box
FAILED tests/test_project_tags_app.py::test_TC_5919_new_project_saves_normalised_tags
FAILED tests/test_project_tags_app.py::test_TC_5920_edit_replaces_tags_and_clearing_removes_the_key
FAILED tests/test_project_tags_app.py::test_TC_5921_cancel_changes_nothing - ...
FAILED tests/test_project_tags_app.py::test_TC_5922_invalid_entry_is_refused_in_place[slash]
FAILED tests/test_project_tags_app.py::test_TC_5922_invalid_entry_is_refused_in_place[25chars]
FAILED tests/test_project_tags_app.py::test_TC_5922_invalid_entry_is_refused_in_place[100kchars]
FAILED tests/test_project_tags_app.py::test_TC_5923_too_many_tags_is_refused_in_place[nine]
FAILED tests/test_project_tags_app.py::test_TC_5923_too_many_tags_is_refused_in_place[ten_thousand]
FAILED tests/test_project_tags_app.py::test_TC_5923_one_distinct_tag_repeated_is_accepted
FAILED tests/test_project_tags_app.py::test_TC_5924_control_characters_are_removed_before_reading
FAILED tests/test_project_tags_app.py::test_TC_5925_refused_date_writes_neither_date_nor_tags
FAILED tests/test_project_tags_app.py::test_TC_5934_refused_tag_with_valid_date_writes_nothing
FAILED tests/test_project_tags_app.py::test_TC_5927_typed_tags_save_with_alt_s
FAILED tests/test_project_tags_app.py::test_TC_5927_typed_tags_save_by_tab_to_save_and_enter
FAILED tests/test_project_tags_app.py::test_TC_5930_project_form_geometry_is_unchanged[118x30]
FAILED tests/test_project_tags_app.py::test_TC_5930_project_form_geometry_is_unchanged[80x24]
FAILED tests/test_project_tags_app.py::test_TC_5931_saving_writes_only_the_open_board
FAILED tests/test_project_tags_app.py::test_TC_5935_tab_order_name_tags_color
36 failed, 4 passed in 26.25s
```

## Open gaps (one line each)

- GREEN was not run in this base worktree: all 63 nodes collect on base and run individually there (55 fail RED: 19 layer-0 and 36 app; 8 pass on base: the shipped keymap/key-line pins and the layer-0 frame/keymap scope guards), pending the implementation worktree's G1.
- trace_check with the literal shorthand patterns `US-5601 HLR-560 LLR-560 AT-560 TC-59[0-3]` matches no active id under fnmatch (exit 2); the wildcard form `HLR-560* LLR-560* AT-560* TC-59*` matches all 44 active requirements with 0 gaps.
- E3-T1-9 graph text applied (`field(default_factory=list)`, `tags=list(normalise_tags(...))`, "always a list") and re-linted `not read=0`.
- E3-T1-10 resolved as an explicit HLR-5605 backlog note (save failures keep the shipped unguarded `board.save()` behaviour; no save-failure test in incT1).
- Cross-increment hand-off from E3-T1-4 (incT3 lens side: open board for `p`/`P`→`e`/label, never `LensBoard`) remains in incT3's own requirements/tests, outside incT1's files.
- No real clipboard, real home, or board outside each test's `tmp_path` was touched; the multi-board registry/board fixtures are written under `tmp_path` only.
