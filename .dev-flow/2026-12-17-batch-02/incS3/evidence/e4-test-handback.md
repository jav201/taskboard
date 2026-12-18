# E4 test hand-back — incS3 (batch 2026-12-17-batch-02, US-5653)

Files written / changed by the tester:
- `.dev-flow/2026-12-17-batch-02/incS3/02-test-cases-S3.md` (new; 45 HLR/LLR case alternatives, all full)
- `tests/test_status_line.py` (new; 45 tests, TC-6181..TC-6219 / AT-5671..AT-5679)
- `tests/status_line_fixture.py` (new; board/frozen-date/examples helpers)
- Re-baselined existing tests whose outcome moved off the Toast channel (R-E1-7):
  `tests/test_cascade_app.py`, `tests/test_undo_toast.py`, `tests/test_gantt_polish.py`,
  `tests/test_kanban_readable.py`, `tests/test_gantt_link.py`, `tests/test_link_picker.py`,
  `tests/test_link_migration.py`, `tests/test_milestone_offer.py`, `tests/test_milestones.py`,
  `tests/test_milestone_marks.py`, `tests/test_gantt_milestones.py`,
  `tests/test_project_finish.py`, `tests/test_working_days_app.py`, `tests/test_counters.py`,
  `tests/test_when_strip_app.py`, `tests/test_week_shift_app.py`.
- E4 addenda closed in `01-requirements.md` and `graph-proto-S3.cw.md`:
  E3-S3-7 (incS2 quick-add `Undone — <title> left the board.` via the `_outcome` seat,
  LLR-5678.1 5/5); E3-S3-8 (`StatusLine` constructor takes only `id`/`classes`, no text
  argument, LLR-5676.2); E3-S3-9 (`format_outcome(width <= 0)` blank and start-up
  `Links migrated` painted at real content width, TC-6219 / LLR-5675.4); E3-S3-14
  (`[Interface: statusbar]` height 3 entity added).
- `examples/compute_examples.py` / `examples/examples.json` regenerated on the post-incS1
  tree: backup names corrected to the shipped `board.json.pre-links-migration` /
  `board.json.pre-milestones`, key bar `more` and `bindings` to the post-incS1 ordering
  (`w W m`, `m cascade_mode Chain`). The guard makes the script a no-op keymap shim on the
  post-incS1 tree.
- No file under `taskboard/` was touched; no git state changed; every pytest process ran
  with a throwaway `HOME`.

## trace_check

Command (from the repository root; `HLR-567*`/`LLR-567*` select the 45 incS3
requirements because trace_check matches active requirement ids with fnmatch):

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-02/incS3/01-requirements.md --tests tests \
    --ids "US-5653" "HLR-567*" "LLR-567*" "AT-567*" "TC-61[89]" "TC-62[01]"
trace_check: 45 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

`codewire_lint.py` on the amended graph: `not read=0 nodes=21 entities=3 edges=37`.

## RED on base — new test file (package `__file__` at top)

### tests/test_status_line.py

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/s3-test/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_status_line.py
FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF                            [100%]
=================================== FAILURES ===================================
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: ribbon.format_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:43: AssertionError: ribbon.format_outcome is missing (not built yet)
E   AssertionError: ribbon.StatusLine is missing (not built yet)
    assert False
     +  where False = isinstance(None, type)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:49: AssertionError: ribbon.StatusLine is missing (not built yet)
E   AssertionError: ribbon.format_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:43: AssertionError: ribbon.format_outcome is missing (not built yet)
E   AssertionError: assert '▌Build compo...for this move' == '▌Build compo...for this move'
      
      Skipping 59 identical leading characters in diff, use -v to show
      -  Dec 11 · m change for this move
      +  Dec 11 · u undo · m change for this move
      ?           +++++++++
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:810: AssertionError: assert '▌Build compo...for this move' == '▌Build compo...for this move'
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: ('cascade', '▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · m change for this move · u undo', ['Move
      ▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · m change for this move · u undo'])
    assert not True
     +  where True = any(<generator object test_TC_6210_LLR_5677_6_no_toast_for_moved_outcomes.<locals>.<genexpr> at 0x7f8c18e8fd80>)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:1041: AssertionError: ('cascade', '▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · m change for this move · u undo', ['Move
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: no #statusline is mounted (incS3 seat missing)
/home/javierg/github/taskboard-wt/s3-test/tests/status_line_fixture.py:236: AssertionError: no #statusline is mounted (incS3 seat missing)
E   AssertionError: TaskboardApp.say_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:55: AssertionError: TaskboardApp.say_outcome is missing (not built yet)
E   AssertionError: ribbon.format_outcome is missing (not built yet)
    assert False
     +  where False = callable(None)
/home/javierg/github/taskboard-wt/s3-test/tests/test_status_line.py:43: AssertionError: ribbon.format_outcome is missing (not built yet)
=========================== short test summary info ============================
FAILED tests/test_status_line.py::test_TC_6181_LLR_5671_1_status_line_own_row_under_clock[size0]
FAILED tests/test_status_line.py::test_TC_6181_LLR_5671_1_status_line_own_row_under_clock[size1]
FAILED tests/test_status_line.py::test_TC_6181_LLR_5671_1_status_line_own_row_under_clock[size2]
FAILED tests/test_status_line.py::test_TC_6181_LLR_5671_1_status_line_own_row_under_clock[size3]
FAILED tests/test_status_line.py::test_TC_6182_LLR_5671_2_content_width_and_height_one[196]
FAILED tests/test_status_line.py::test_TC_6182_LLR_5671_2_content_width_and_height_one[194]
FAILED tests/test_status_line.py::test_TC_6182_LLR_5671_2_content_width_and_height_one[118]
FAILED tests/test_status_line.py::test_TC_6182_LLR_5671_2_content_width_and_height_one[80]
FAILED tests/test_status_line.py::test_TC_6183_LLR_5671_3_blank_reserved_row_on_launch
FAILED tests/test_status_line.py::test_TC_6184_LLR_5671_4_ink_suffix_mut_no_reserved_hue
FAILED tests/test_status_line.py::test_TC_6185_LLR_5671_5_clock_and_keybar_unchanged_at_118
FAILED tests/test_status_line.py::test_TC_6186_LLR_5672_1_say_outcome_appends_suffix
FAILED tests/test_status_line.py::test_TC_6187_LLR_5672_2_say_outcome_no_undo_has_no_suffix
FAILED tests/test_status_line.py::test_TC_6188_LLR_5672_3_say_outcome_replaces_previous
FAILED tests/test_status_line.py::test_TC_6189_LLR_5672_4_say_outcome_never_posts_toast
FAILED tests/test_status_line.py::test_TC_6216_LLR_5672_5_incS1_outcome_seat_one_suffix_no_toast
FAILED tests/test_status_line.py::test_TC_6190_LLR_5673_1_outcome_persists_across_keys_and_ticks
FAILED tests/test_status_line.py::test_TC_6191_LLR_5673_2_board_switch_clears_outcome
FAILED tests/test_status_line.py::test_TC_6217_LLR_5673_2_failed_switch_restores_outcome
FAILED tests/test_status_line.py::test_TC_6192_LLR_5673_3_u_replaces_or_clears_outcome
FAILED tests/test_status_line.py::test_TC_6193_LLR_5674_1_warning_and_error_stay_notices
FAILED tests/test_status_line.py::test_TC_6194_LLR_5674_2_information_refusals_and_links_warning_stay_notices
FAILED tests/test_status_line.py::test_TC_6195_LLR_5674_3_capture_view_outcomes_stay_notices
FAILED tests/test_status_line.py::test_TC_6196_LLR_5674_4_notices_leave_outcome_unchanged
FAILED tests/test_status_line.py::test_TC_6197_LLR_5675_1_short_outcome_whole_at_each_width
FAILED tests/test_status_line.py::test_TC_6198_LLR_5675_2_long_outcome_cut_keeps_suffix_at_each_width
FAILED tests/test_status_line.py::test_TC_6199_LLR_5675_3_long_no_undo_cut_to_content_width
FAILED tests/test_status_line.py::test_TC_6200_LLR_5675_4_resize_redraws_cut
FAILED tests/test_status_line.py::test_TC_6201_LLR_5675_5_wide_glyph_cells_one_row
FAILED tests/test_status_line.py::test_TC_6202_LLR_5676_1_markup_literal_no_action
FAILED tests/test_status_line.py::test_TC_6203_LLR_5676_2_census_holds_with_safe_status_sink
FAILED tests/test_status_line.py::test_TC_6204_LLR_5676_3_controls_and_line_breaks_cleaned
FAILED tests/test_status_line.py::test_TC_6205_LLR_5677_1_cascade_outcome_on_status_line
FAILED tests/test_status_line.py::test_TC_6218_LLR_5677_1_cascade_band_rung_at_118_and_80
FAILED tests/test_status_line.py::test_TC_6206_LLR_5677_2_phase_done_outcomes
FAILED tests/test_status_line.py::test_TC_6207_LLR_5677_3_milestone_toggle_outcomes
FAILED tests/test_status_line.py::test_TC_6208_LLR_5677_4_link_add_remove_outcomes
FAILED tests/test_status_line.py::test_TC_6209_LLR_5677_5_migration_and_offer_outcomes
FAILED tests/test_status_line.py::test_TC_6210_LLR_5677_6_no_toast_for_moved_outcomes
FAILED tests/test_status_line.py::test_TC_6211_LLR_5678_1_undo_confirmations_on_status_line
FAILED tests/test_status_line.py::test_TC_6212_LLR_5678_2_cascade_undo_clears_silently
FAILED tests/test_status_line.py::test_TC_6213_LLR_5678_3_nothing_to_undo_refusal_stays_notice
FAILED tests/test_status_line.py::test_TC_6214_LLR_5679_1_no_key_changes_and_bindings
FAILED tests/test_status_line.py::test_TC_6215_LLR_5679_2_windows_wide_glyph_and_control_one_row
FAILED tests/test_status_line.py::test_TC_6219_E3_S3_9_width_zero_blank_and_startup_outcome_painted
45 failed in 7.10s
exit=1
```

## RED on base — named re-baselined shipped tests

Every transcript below was run with the same throwaway-HOME command and printed
`/home/javierg/github/taskboard-wt/s3-test/taskboard/__init__.py` at its top (the package
under test is the base worktree tree, no implementation).

```
tests/test_cascade_app.py
  python -m pytest -q -p no:cacheprovider --tb=line tests/test_cascade_app.py
  8 failed, 7 passed in 8.86s   exit=1
  NoMatches: No nodes match '#statusline' on Screen(id='_default')
  FAILED test_AT_607_the_bump_moves_the_chain_and_says_so
  FAILED test_AT_608_m_reapplies_the_last_move_under_the_next_mode
  FAILED test_TC_631_an_undated_dependent_under_together_toasts_never_crashes
  FAILED test_AT_609_the_editor_date_save_routes_through_the_cascade
  (4 more outcome assertions querying #statusline)

tests/test_undo_toast.py
  2 failed in 1.01s   exit=1
  NoMatches: No nodes match '#statusline' on Screen(id='_default')
  FAILED test_AT_1103_undo_names_the_single_task
  FAILED test_AT_1103_purged_entry_stays_silent

tests/test_gantt_polish.py
  7 failed, 27 passed in 18.25s   exit=1
  FAILED test_AT_206_a_finished_task_says_it_keeps_its_row  (base still posts fold Toast)
  FAILED test_TC_208_only_the_move_that_finishes_notifies
  FAILED test_TC_208_the_toast_is_unchanged_with_v_on
  FAILED test_TC_208_the_toast_is_unchanged_under_a_filter
  FAILED test_TC_208_a_markup_title_is_shown_literally[[b]x[/b]]
  FAILED test_TC_208_a_markup_title_is_shown_literally[[/]] (from 7-failure list)
  FAILED test_TC_208_a_markup_title_is_shown_literally[[@click=app.quit]q[/]]
  (failures 2-7: NoMatches '#statusline')

tests/test_kanban_readable.py
  4 failed, 174 passed in 18.60s   exit=1
  NoMatches '#statusline'
  FAILED test_AT_308_finishing_a_card_keeps_the_cursor_on_the_board[size0-to3-ta6]
  FAILED test_AT_308_finishing_a_card_keeps_the_cursor_on_the_board[size1-tw2-tm6]
  FAILED test_AT_308_finishing_a_card_keeps_the_cursor_on_the_board[size2-to3-None]
  FAILED test_TC_312_the_notification_prints_a_bracket_title_literally

tests/test_gantt_link.py
  1 failed, 15 passed in 17.37s   exit=1
  NoMatches '#statusline'
  FAILED test_AT_503_link_in_the_gantt

tests/test_link_picker.py
  1 failed, 8 passed in 4.39s   exit=1
  NoMatches '#statusline'
  FAILED test_AT_502_L_links_from_the_picker

tests/test_link_migration.py
  2 failed, 25 passed, 1 skipped in 1.88s   exit=1
  NoMatches '#statusline'
  FAILED test_TC_516_one_toast_one_undo_step_mark_kept
  FAILED test_AT_506_an_old_board_opens_migrated_once_with_its_backup

tests/test_milestone_offer.py
  3 failed, 34 passed in 7.64s   exit=1
  NoMatches '#statusline'
  FAILED test_TC_616_a_task_that_stops_being_a_candidate_is_counted_not_converted
  FAILED test_TC_616_both_migrations_on_one_start_undo_the_offer_first
  FAILED test_AT_604_only_what_was_picked_is_converted_backed_up_logged_and_undoable

tests/test_milestones.py
  4 failed, 38 passed in 10.77s   exit=1
  NoMatches '#statusline'
  FAILED test_TC_604_the_toast_says_where_the_milestone_shows[band-on the Website Redesign band]
  FAILED test_TC_604_the_toast_says_where_the_milestone_shows[last-card-shown on the gantt]
  FAILED test_TC_604_the_toast_says_where_the_milestone_shows[inbox-shown on the gantt]
  FAILED test_AT_601_a_task_becomes_a_milestone_saved_undoable_said_and_pushed

tests/test_milestone_marks.py
  1 failed, 14 passed in 5.03s   exit=1
  NoMatches '#statusline'
  FAILED test_AT_2603_the_state_shows_in_text

tests/test_gantt_milestones.py
  1 failed, 28 passed in 4.87s   exit=1
  NoMatches '#statusline'
  FAILED test_AT_602_milestones_read_as_dates_reached_ones_quiet_the_ruler_marks_them

tests/test_project_finish.py
  1 failed, 53 passed in 3.97s   exit=1
  NoMatches '#statusline'
  FAILED test_AT_5014_the_toast_through_keys

tests/test_working_days_app.py
  3 failed, 11 passed in 5.30s   exit=1
  NoMatches '#statusline'
  FAILED test_TC_5292_the_message_writes_N_wd_past_diamond
  FAILED test_TC_5293_the_shift_amounts_read_working_days
  FAILED test_AT_5122_the_cascade_moves_by_working_days

tests/test_counters.py
  2 failed, 19 passed in 0.57s   exit=1
  NoMatches '#statusline'
  FAILED test_TC_5577_the_milestone_toggle_toast_follows_the_unit
  FAILED test_TC_5579_the_new_seats_stay_byte_identical_in_calendar_mode

tests/test_when_strip_app.py
  4 failed, 20 passed in 25.90s   exit=1
  NoMatches '#statusline'
  FAILED test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start
  FAILED test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start
  FAILED test_TC_6121_LLR_5655_3_enter_clear_due_and_start
  FAILED test_TC_6135_LLR_5659_3_enter_and_ctrl_m_submit_no_details

tests/test_week_shift_app.py
  2 failed, 1 passed in 1.29s   exit=1
  NoMatches '#statusline'
  FAILED test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade
  FAILED test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade
  (test_TC_6126 week refusal still passes: refusals remain notices)
```

## Gaps left open (one line each)

- E3-S3-5 follow-through: `compute_examples.py` / `examples.json` were regenerated on this post-incS1 worktree (backup names fixed to shipped `.pre-links-migration` / `.pre-milestones`; key bar and 67-entry `app_bindings()` snapshots follow the post-incS1 ordering `w W m`); any later merge must keep these snapshots against the post-incS1 tree.
- E3-S3-7 follow-through: incS2's quick-add `created` branch is not in this worktree, so its `Undone — <title> left the board.` confirmation is pinned through the swapped `_outcome`/`say_outcome` seat (TC-6211) and needs end-to-end re-check once incS2 is merged; incS2 tests expecting a creation notice may need their own re-baseline.
- Windows CI: AT-5679/TC-6215 exercise the wide-glyph and control-character one-row laws platform-independently on this Linux host; the Windows CI leg itself was not run here.
- No GREEN run is possible in this base worktree (incS3 implementation absent): all 45 new tests fail individually RED and every re-baselined outcome assertion fails against the base Toast/no-#statusline tree; implementation GREEN remains for the implementer/conductor.
- `tests/test_markup_census.py` itself was not edited: its existing census over `taskboard/` will pick up the new `StatusLine` sink automatically; TC-6203 asserts the census holds without an EXEMPT row and that `StatusLine`'s constructor takes no text/markup string (E3-S3-8).
