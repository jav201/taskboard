# E4 test hand-back — incS1 (batch 2026-12-17-batch-02, US-5651)

Files written / changed by the tester:
- `.dev-flow/2026-12-17-batch-02/incS1/02-test-cases-S1.md`
- `tests/test_when_strip.py` (pure strip layer + `models.apply_plan` FIXED 7)
- `tests/test_when_strip_app.py` (strip through the pilot, hostile input, keys)
- `tests/test_week_shift_app.py` (`w`/`W` through the pilot)
- `tests/when_strip_fixture.py` (boards/examples loader; mirrors compute_examples.py)
- re-baseline named in §9: `tests/test_keymap.py` (`delete`/`d` rows + README map),
  `tests/test_links.py:522`, `tests/test_markup_sites.py:262`,
  `tests/test_colour_budget_app.py` `KEYBAR_BASE`, `README.md` key table.
- no file under `taskboard/` was touched; no git state changed.

## trace_check

Command (from the repository root; `HLR-565*`/`LLR-565*` select the 46 incS1
requirements because trace_check matches active requirement ids with fnmatch):

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md --tests tests \
    --ids "US-5651" "HLR-565*" "LLR-565*" "AT-565*" "TC-61[0-3]"
trace_check: 46 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

## RED on base (worktree tree, package `__file__` at top of each transcript)

### tests/test_when_strip.py

```
$ H=$(mktemp -d); HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/s1-test/taskboard/__init__.py
$ HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_when_strip.py
FFFFFFFFFFFFFFFFFFFFFFF                                                  [100%]
=================================== FAILURES ===================================
E   AssertionError: assert 'd,delete' == 'delete'
      
      - delete
      + d,delete
      ? ++
/home/javierg/github/taskboard-wt/s1-test/tests/test_when_strip.py:43: AssertionError: assert 'd,delete' == 'delete'
E   AssertionError: due
    assert 'due' in {'legend': Key(keys='?', show='?', action='legend', label='Map', universal=True, priority=False, views=None, primary=T...ion='boards', label='Boards', universal=True, priority=False, views=None, primary=True, group='system', bar=True), ...}
/home/javierg/github/taskboard-wt/s1-test/tests/test_when_strip.py:66: AssertionError: due
E   ModuleNotFoundError: No module named 'taskboard.strip'  (the 19 lazy strip imports)
E   AssertionError: assert None == '2026-12-18'
     +  where None = Task(title='Solo', project_id='p7', phase='Backlog', priority='normal', start_date=None, due_date='2026-12-18', notes=..., depends_on=[], phase_changed=None, milestone=False, mark=None, show_in_present=True, created=None, extra={}, id='t7').start_date
     +  and   '2026-12-18' = <function ex at 0x7fef1eb88510>('fixed7', 'fixed_expected', 'start_date')
/home/javierg/github/taskboard-wt/s1-test/tests/test_when_strip.py:400: AssertionError: assert None == '2026-12-18'
=========================== short test summary info ============================
FAILED tests/test_when_strip.py::test_TC_6101_LLR_5651_1_delete_row_has_no_d_alias
FAILED tests/test_when_strip.py::test_TC_6102_LLR_5651_2_d_w_W_rows_and_bar_scope
FAILED tests/test_when_strip.py::test_TC_6106_LLR_5653_1_one_parser_and_no_none_sent
FAILED tests/test_when_strip.py::test_TC_6107_LLR_5653_2_start_word_and_due_default
FAILED tests/test_when_strip.py::test_TC_6108_LLR_5653_3_none_clears_and_clear_is_refused
FAILED tests/test_when_strip.py::test_TC_6109_LLR_5653_4_parser_refusal_notices
FAILED tests/test_when_strip.py::test_TC_6110_LLR_5653_5_ordering_refusals - ...
FAILED tests/test_when_strip.py::test_TC_6111_LLR_5653_6_milestone_start_refused
FAILED tests/test_when_strip.py::test_TC_6112_LLR_5653_7_empty_unchanged_clear_absent
FAILED tests/test_when_strip.py::test_TC_6113_LLR_5654_1_change_echo_texts - ...
FAILED tests/test_when_strip.py::test_TC_6114_LLR_5654_2_push_clause - Module...
FAILED tests/test_when_strip.py::test_TC_6115_LLR_5654_3_ends_clause - Module...
FAILED tests/test_when_strip.py::test_TC_6116_LLR_5654_4_clear_echo - Module...
FAILED tests/test_when_strip.py::test_TC_6117_LLR_5654_5_echo_leaves_board_identical
FAILED tests/test_when_strip.py::test_TC_6119_LLR_5655_1_preview_plan_cascade
FAILED tests/test_when_strip.py::test_TC_6120_LLR_5655_2_preview_plan_direct_set
FAILED tests/test_when_strip.py::test_TC_6121_LLR_5655_3_preview_plan_clear
FAILED tests/test_when_strip.py::test_TC_6127_LLR_5657_1_clean_line_caps_the_long_paste
FAILED tests/test_when_strip.py::test_TC_6128_LLR_5657_2_clean_line_removes_controls_and_tab
FAILED tests/test_when_strip.py::test_TC_6129_LLR_5657_3_clean_line_reads_line_breaks_as_space
FAILED tests/test_when_strip.py::test_TC_6130_LLR_5657_4_ime_composition_refused
FAILED tests/test_when_strip.py::test_TC_6131_LLR_5657_5_out_of_range_date_refused
FAILED tests/test_when_strip.py::test_TC_6132_LLR_5658_1_apply_plan_writes_missing_start
23 failed in 0.22s
```

### tests/test_when_strip_app.py

```
$ H=$(mktemp -d); HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/s1-test/taskboard/__init__.py
$ HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_when_strip_app.py
FFFFFFFFFFFFFFFFFFFFFFFF                                                 [100%]
=================================== FAILURES ===================================
E   AssertionError: d is still a delete alias
    assert 'ConfirmModal' != 'ConfirmModal'
     +  where 'ConfirmModal' = <class 'taskboard.modals.ConfirmModal'>.__name__
     +    where <class 'taskboard.modals.ConfirmModal'> = type(ConfirmModal())
     +      where ConfirmModal() = TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'focus', 'dark'}).screen
/home/javierg/github/taskboard-wt/s1-test/tests/test_when_strip_app.py:149: AssertionError: d is still a delete alias
E   ModuleNotFoundError: No module named 'taskboard.strip'  (the 23 lazy strip imports)
=========================== short test summary info ============================
FAILED tests/test_when_strip_app.py::test_TC_6101_TC_6136_LLR_5659_4_delete_confirms_and_d_opens_strip
FAILED tests/test_when_strip_app.py::test_TC_6103_LLR_5652_1_d_opens_one_docked_focused_strip
FAILED tests/test_when_strip_app.py::test_TC_6104_LLR_5652_2_no_selection_opens_nothing
FAILED tests/test_when_strip_app.py::test_TC_6105_LLR_5652_3_esc_closes_unchanged
FAILED tests/test_when_strip_app.py::test_TC_6109_LLR_5653_4_refused_word_in_place_no_outcome
FAILED tests/test_when_strip_app.py::test_TC_6117_LLR_5654_5_typing_leaves_board_file_bytes
FAILED tests/test_when_strip_app.py::test_TC_6118_LLR_5654_6_echo_line_cut_and_markup_inert
FAILED tests/test_when_strip_app.py::test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start
FAILED tests/test_when_strip_app.py::test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start
FAILED tests/test_when_strip_app.py::test_TC_6121_LLR_5655_3_enter_clear_due_and_start
FAILED tests/test_when_strip_app.py::test_TC_6138_E3_S1_14_direct_set_save_failure_rolls_back
FAILED tests/test_when_strip_app.py::test_TC_6139_E3_S1_14_clear_save_failure_rolls_back
FAILED tests/test_when_strip_app.py::test_TC_6122_LLR_5655_4_no_change_enter_closes_unchanged
FAILED tests/test_when_strip_app.py::test_TC_6123_LLR_5655_5_refusal_enter_keeps_strip_and_writes_nothing
FAILED tests/test_when_strip_app.py::test_TC_6132_LLR_5658_1_strip_start_fri_on_undated_task
FAILED tests/test_when_strip_app.py::test_TC_6127_LLR_5657_1_app_paste_keeps_the_cap
FAILED tests/test_when_strip_app.py::test_TC_6128_LLR_5657_2_app_paste_control_cleaned
FAILED tests/test_when_strip_app.py::test_TC_6129_LLR_5657_3_app_paste_line_breaks
FAILED tests/test_when_strip_app.py::test_TC_6130_LLR_5657_4_typed_ime_refused_in_place
FAILED tests/test_when_strip_app.py::test_TC_6131_LLR_5657_5_typed_out_of_range_refused_in_place
FAILED tests/test_when_strip_app.py::test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action
FAILED tests/test_when_strip_app.py::test_TC_6134_LLR_5659_2_esc_on_gantt_and_kanban_keeps_focus_state
FAILED tests/test_when_strip_app.py::test_TC_6135_LLR_5659_3_enter_and_ctrl_m_submit_no_details
FAILED tests/test_when_strip_app.py::test_TC_6137_LLR_5659_5_tab_and_shift_tab_keep_focus_on_strip
24 failed in 6.08s
```

### tests/test_week_shift_app.py

```
$ H=$(mktemp -d); HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/s1-test/taskboard/__init__.py
$ HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_week_shift_app.py
FFF                                                                      [100%]
=================================== FAILURES ===================================
E   AssertionError: assert 0 == (0 + 1)
     +  where 0 = len([])
     +    where [] = TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'dark', 'focus'})._undo_stack
/home/javierg/github/taskboard-wt/s1-test/tests/test_week_shift_app.py:77: AssertionError: assert 0 == (0 + 1)
E   AssertionError: assert 0 == (0 + 1)
     +  where 0 = len([])
     +    where [] = TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'dark', 'focus'})._undo_stack
/home/javierg/github/taskboard-wt/s1-test/tests/test_week_shift_app.py:77: AssertionError: assert 0 == (0 + 1)
E   AssertionError: no notification 'A week shift needs a task with dates.'; got []
    assert []
/home/javierg/github/taskboard-wt/s1-test/tests/test_week_shift_app.py:54: AssertionError: no notification 'A week shift needs a task with dates.'; got []
=========================== short test summary info ============================
FAILED tests/test_week_shift_app.py::test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade
FAILED tests/test_week_shift_app.py::test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade
FAILED tests/test_week_shift_app.py::test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing
3 failed in 0.80s
```

### Named re-baseline tests on base

```
tests/test_keymap.py:
/home/javierg/github/taskboard-wt/s1-test/taskboard/__init__.py
..F...F..
E   AssertionError: assert ('delete' in {...})            line 126
E   AssertionError: d (Del) is bound but the README never mentions it  line 430
2 failed, 22 passed

tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words:
/home/javierg/github/taskboard-wt/s1-test/taskboard/__init__.py
F
E   AssertionError: '? Map  ; More ... d  L ...' == '? Map  ;  q ... d  del ...'  (base bar is pre-incS1)
1 failed

tests/test_links.py::test_TC_517_delete_is_judged_again_after_its_confirm:
/home/javierg/github/taskboard-wt/s1-test/taskboard/__init__.py
.   (delete still binds on base; the re-baselined key is the accepted `delete` pin)
1 passed
```

## Gaps left open (one line each)

- E3-S1-14: tests TC-6138/TC-6139 cover rollback + plain warning on a failed direct-set/clear board write, but `01-requirements.md` has no If requirement/NC text for it and slice unit 13 does not name the `save_atomic`/OSError wrap; requirement text and implementation remain for the conductor/implementer.
- E3-S1-10 (incS2): incS1 tests pin `WhenStrip`/`WhenStripInput` and the one `clean_line` rule; incS2's `StripLine*` nodes and `kind="add"` still need rebasing onto those names in incS2's own E4 work.
- E3-S1-1 (incS2): incS2 must align its `clean_line` order/cap with incS1 (CR/LF/CRLF → space, `models.strip_controls`, whitespace collapse incl. tab, strip outer, cap `strip_max_chars`) — incS1 tests cover S1's rule.
- E3-S1-5 follow-through: incS3's `keybar` fixture/examples (`LLR-5679.1`, `LLR-5671.5`, `AT-5679`) must be regenerated against the post-incS1 KEYMAP by whichever increment merges second; incS1's own KEYBAR_BASE/README re-baseline is in this hand-back.
- Existing main-screen delete tests outside the named §9 re-baseline still press `d` expecting delete and will need their own re-baseline at integration: `tests/test_links.py:463` (AT-505 loop `("x", "d")`), `tests/test_task_created.py:299` (`d`, `y`), `tests/test_modal_keys.py:174` (AT-2406 task delete).
- Pure strip tests (echo_due / clean_line / parse) show RED as lazy `ModuleNotFoundError: taskboard.strip` on base because the module does not exist there; assertion RED was shown for the base-existing behaviours (KEYMAP rows TC-6101/6102, `apply_plan` TC-6132, delete alias vs `d` TC-6101/6136) and for the new `w`/`W` key behaviour (TC-6124..6126).
