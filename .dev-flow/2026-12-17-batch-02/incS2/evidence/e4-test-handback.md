# E4 test hand-back — incS2 (batch 2026-12-17-batch-02, US-5652)

Files written / changed by the tester:
- `.dev-flow/2026-12-17-batch-02/incS2/02-test-cases-S2.md`
- `tests/test_quick_add.py` (36 TC + 9 AT; `TC-6141..TC-6176`, `AT-5661..AT-5669`)
- re-baseline named in the requirements (§Tests this changes): `tests/test_app.py`,
  `tests/test_modal_keys.py`, `tests/test_edit_window.py`, `tests/test_added_list.py`,
  `tests/test_capture_view.py`, `tests/test_date_echo.py`, `tests/test_date_echo_app.py`,
  `tests/test_date_words_dialogs.py`, `tests/test_emoji_picker.py`,
  `tests/test_marks_manager.py`, `tests/test_milestones.py`, `tests/test_present_hide.py`,
  `tests/test_task_created.py`, `tests/test_team_country.py`, `tests/test_team_country_app.py`
  (main-screen `a` → `a`, `tab`; the four `PhaseEditor` modal `a` sites and the
  presentation `a` sites are untouched).
- no file under `taskboard/` was touched; no git state changed.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md --tests tests \
    --ids "US-5652" "HLR-566*" "LLR-566*" "AT-566*" "TC-61[4-7]"
trace_check: 45 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

## RED on base (worktree tree, package `__file__` at top)

The base tree is post-incS1 (`strip.py` exists with the when strip, no add kind:
`read_add_line`/`echo_add` absent, `a` still pushes `TaskModal`). Every test body
reaches the new seams lazily; the suite collects (45 tests) and fails RED per node.
The three passing nodes are regression pins for behaviour already present on base:
`TC-6142` (setup keeps its own `a`), `TC-6143` (seat gating), `TC-6175` (`KEYMAP`
unchanged / key bar). A re-baselined existing test also goes RED on base:
`tests/test_modal_keys.py::test_AT_2407_alt_s_saves_and_letters_type[size0|size1]`
(2 failed).

### tests/test_quick_add.py

```
$ H=$(mktemp -d); HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/s2-test/taskboard/__init__.py
$ HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_quick_add.py
F..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF.FFFFFFFFF                            [100%]
=================================== FAILURES ===================================
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:465: AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
E   AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:485: AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
E   AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:509: AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:585: AttributeError: module 'taskboard.strip' has no attribute 'echo_add'. Did you mean: 'echo_due'?
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:81: AttributeError: module 'taskboard.strip' has no attribute 'read_add_line'
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
E   AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_quick_add.py:114: AssertionError: expected one WhenStrip, found 0 (screen TaskModal)
=========================== short test summary info ============================
FAILED tests/test_quick_add.py::test_TC_6141_LLR_5661_1_a_opens_the_docked_add_strip
FAILED tests/test_quick_add.py::test_TC_6144_LLR_5661_4_add_strip_key_hint - ...
FAILED tests/test_quick_add.py::test_TC_6145_LLR_5662_1_longest_trailing_date_word
FAILED tests/test_quick_add.py::test_TC_6146_LLR_5662_2_no_date_word_keeps_whole_title
FAILED tests/test_quick_add.py::test_TC_6147_LLR_5662_3_date_only_line_is_the_title
FAILED tests/test_quick_add.py::test_TC_6148_LLR_5662_4_not_trailing_date_stays_in_title
FAILED tests/test_quick_add.py::test_TC_6149_LLR_5663_1_echo_without_due - At...
FAILED tests/test_quick_add.py::test_TC_6150_LLR_5663_2_echo_with_due - Attri...
FAILED tests/test_quick_add.py::test_TC_6151_LLR_5663_3_empty_echo - Attribut...
FAILED tests/test_quick_add.py::test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert
FAILED tests/test_quick_add.py::test_TC_6176_LLR_5663_5_echo_cut_at_widths - ...
FAILED tests/test_quick_add.py::test_TC_6153_LLR_5664_1_enter_creates_one_task_stamped
FAILED tests/test_quick_add.py::test_TC_6154_LLR_5664_2_landing_project_phase_defaults
FAILED tests/test_quick_add.py::test_TC_6155_LLR_5664_3_strip_closed_task_selected_saved
FAILED tests/test_quick_add.py::test_TC_6156_LLR_5664_4_outcome_text - Assert...
FAILED tests/test_quick_add.py::test_TC_6157_LLR_5665_1_empty_refusal_in_place
FAILED tests/test_quick_add.py::test_TC_6158_LLR_5665_2_esc_closes_unchanged
FAILED tests/test_quick_add.py::test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal
FAILED tests/test_quick_add.py::test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line
FAILED tests/test_quick_add.py::test_TC_6161_LLR_5666_3_modal_save_creates_without_undo
FAILED tests/test_quick_add.py::test_TC_6162_LLR_5666_4_modal_esc_cancels_cleanly
FAILED tests/test_quick_add.py::test_TC_6163_LLR_5666_5_hostile_prefill_is_cleaned
FAILED tests/test_quick_add.py::test_TC_6164_LLR_5667_1_one_undo_entry_per_commit
FAILED tests/test_quick_add.py::test_TC_6165_LLR_5667_2_u_removes_created_and_skips_stale
FAILED tests/test_quick_add.py::test_TC_6166_LLR_5667_3_modal_save_stays_outside_undo
FAILED tests/test_quick_add.py::test_TC_6167_LLR_5668_1_controls_removed - At...
FAILED tests/test_quick_add.py::test_TC_6168_LLR_5668_2_line_breaks_read_as_space
FAILED tests/test_quick_add.py::test_TC_6169_LLR_5668_3_cap_at_strip_max_chars
FAILED tests/test_quick_add.py::test_TC_6170_LLR_5668_4_out_of_range_trailing_word
FAILED tests/test_quick_add.py::test_TC_6171_LLR_5668_5_unicode_kept_literally
FAILED tests/test_quick_add.py::test_TC_6172_LLR_5669_1_printable_keys_and_seat_release
FAILED tests/test_quick_add.py::test_TC_6173_LLR_5669_2_tab_does_not_toggle_layout
FAILED tests/test_quick_add.py::test_TC_6174_LLR_5669_3_esc_keeps_search_and_focus
FAILED tests/test_quick_add.py::test_AT_5661_opening_setup_and_the_seat - Ass...
FAILED tests/test_quick_add.py::test_AT_5662_reading_the_line - AttributeErro...
FAILED tests/test_quick_add.py::test_AT_5663_the_live_echo - AssertionError: ...
FAILED tests/test_quick_add.py::test_AT_5664_enter_creates - AssertionError: ...
FAILED tests/test_quick_add.py::test_AT_5665_empty_refusal_and_esc - Assertio...
FAILED tests/test_quick_add.py::test_AT_5666_tab_opens_the_prefilled_form - A...
FAILED tests/test_quick_add.py::test_AT_5667_undo - AssertionError: expected ...
FAILED tests/test_quick_add.py::test_AT_5668_hostile_input - AssertionError: ...
FAILED tests/test_quick_add.py::test_AT_5669_key_reach_and_routing - Assertio...
42 failed, 3 passed in 15.33s
```

### re-baselined existing tests (sample RED on base)

```
$ H=$(mktemp -d); HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/s2-test/taskboard/__init__.py
$ HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_modal_keys.py -k "AT_2407"
FF                                                                       [100%]
=================================== FAILURES ===================================
E   assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_modal_keys.py:390: assert 0 == 1
E   assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/s2-test/tests/test_modal_keys.py:390: assert 0 == 1
=========================== short test summary info ============================
FAILED tests/test_modal_keys.py::test_AT_2407_alt_s_saves_and_letters_type[size0]
FAILED tests/test_modal_keys.py::test_AT_2407_alt_s_saves_and_letters_type[size1]
2 failed, 33 deselected in 3.44s
```

## Gaps left open

- `examples.json` `key_bar` 118 more-layer snapshots were computed from a synthetic post-incS1 KEYMAP that puts `w`/`W` after `C` (`… m w W ⇥`), while the actual post-incS1 tree places `w`/`W` before `m` (`… w W m ⇥`); `TC-6175`/`AT-5669` assert exact text on the primary snapshots and token-set equality on the `more` layer; the example snapshot should be re-computed on the actual post-incS1 tree (R-E3-3).
- E3-S2-17 (impl addendum): `TC-6160` adds the `#f-team` Default-label threshold for the prefilled landing project (`Default (India)` for a focused `Casa` with `IN`); it requires `TaskModal.compose` to compute `proj_value` once (implementation).
- AT-5664 selected-arm wording: the committed `cases[...]` outcomes are computed for the Inbox fixture, while the AT's selected-`Portal` arm lands in `Portal`; the test asserts `landing.selected.outcome` there and checks `cases["Call the printer"].outcome` on the no-selection arm (examples are consistent; the AT prose is not).
- E3-S2-10 (incS1 docs) already applied on the base (`incS1/01-requirements.md` names `clean_line`/`STRIP_MAX_CHARS`); E3-S2-7/R-E3-3 incS3 items are outside the incS2 tester's files.
