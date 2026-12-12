Written
  /home/javierg/github/taskboard-wt/d3-test/tests/test_capture_wait.py        (34 TCs, layer 0 + pilot keys)
  /home/javierg/github/taskboard-wt/d3-test/tests/test_capture_wait_app.py    (AT-5521..AT-5527, real keys)
  .dev-flow/2026-12-11-batch-02/incD3/02-test-cases-D3.md                     (refined; ids kept)

`taskboard/` untouched; git state unchanged (2 untracked test files + the case doc modified).

RED transcript (base tree; full file at /home/javierg/.hermes/cache/scratch/red-transcript.txt)

  $ PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print('taskboard.__file__ =', taskboard.__file__)"
  taskboard.__file__ = /home/javierg/github/taskboard-wt/d3-test/taskboard/__init__.py

  $ PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_capture_wait.py tests/test_capture_wait_app.py
  FFFFFFFFFF.FFFFFFFFFFFFFFFFFFFFFFF.FFF.FFFFFFFFFFFF                      [100%]
  =============================== short test summary info ================================
  FAILED tests/test_capture_wait.py::test_TC_5781_a_wait_line_is_recognised
  FAILED tests/test_capture_wait.py::test_TC_5782_the_at_handle_is_who
  FAILED tests/test_capture_wait.py::test_TC_5783_the_rest_is_who
  FAILED tests/test_capture_wait.py::test_TC_5784_the_first_wait_line_wins
  FAILED tests/test_capture_wait.py::test_TC_5785_a_control_byte_is_dropped
  FAILED tests/test_capture_wait.py::test_TC_5809_a_plain_line_is_not_a_wait_line
  FAILED tests/test_capture_wait.py::test_TC_5786_alt_w_appends_the_wait_line
  FAILED tests/test_capture_wait.py::test_TC_5787_alt_w_on_a_waiting_note_refuses
  FAILED tests/test_capture_wait.py::test_TC_5788_alt_w_is_inert_with_the_field_open
  FAILED tests/test_capture_wait.py::test_TC_5789_alt_w_without_a_note_refuses
  FAILED tests/test_capture_wait.py::test_TC_5791_the_waiting_rail_line
  FAILED tests/test_capture_wait.py::test_TC_5792_the_waiting_line_is_soon
  FAILED tests/test_capture_wait.py::test_TC_5793_no_destination_line_when_waiting
  FAILED tests/test_capture_wait.py::test_TC_5794_the_header_counts_waiting
  FAILED tests/test_capture_wait.py::test_TC_5795_a_wide_waiting_line_is_cut
  FAILED tests/test_capture_wait.py::test_TC_5810_the_then_line_shows_the_destination
  FAILED tests/test_capture_wait.py::test_TC_5811_alt_o_still_cycles_a_waiting_note
  FAILED tests/test_capture_wait.py::test_TC_5796_the_first_seen_date_and_day_count
  FAILED tests/test_capture_wait.py::test_TC_5798_no_entry_reads_today
  FAILED tests/test_capture_wait.py::test_TC_5797_today_is_recorded_once
  FAILED tests/test_capture_wait.py::test_TC_5799_a_departed_note_loses_its_entry
  FAILED tests/test_capture_wait.py::test_TC_5801_an_absent_map_holds_no_entry
  FAILED tests/test_capture_wait.py::test_TC_5802_a_map_of_the_wrong_type_holds_no_entry[7]
  FAILED tests/test_capture_wait.py::test_TC_5802_a_map_of_the_wrong_type_holds_no_entry[value1]
  FAILED tests/test_capture_wait.py::test_TC_5802_a_map_of_the_wrong_type_holds_no_entry[x]
  FAILED tests/test_capture_wait.py::test_TC_5803_a_bad_date_reads_today[2026-13-40]
  FAILED tests/test_capture_wait.py::test_TC_5803_a_bad_date_reads_today[9 Dec]
  FAILED tests/test_capture_wait.py::test_TC_5803_a_bad_date_reads_today[12]
  FAILED tests/test_capture_wait.py::test_TC_5803_a_bad_date_reads_today[2026-12-11T09:00]
  FAILED tests/test_capture_wait.py::test_TC_5804_over_the_cap_holds_no_entry
  FAILED tests/test_capture_wait.py::test_TC_5805_the_store_keeps_its_other_keys
  FAILED tests/test_capture_wait.py::test_TC_5812_a_future_date_reads_today
  FAILED tests/test_capture_wait.py::test_TC_5806_filing_creates_a_blocked_task
  FAILED tests/test_capture_wait.py::test_TC_5807_filing_to_a_task_blocks_it
  FAILED tests/test_capture_wait.py::test_TC_5815_undo_of_a_waiting_append_restores_blocked
  FAILED tests/test_capture_wait.py::test_TC_5813_undo_of_a_waiting_filing
  FAILED tests/test_capture_wait.py::test_TC_5814_undo_when_the_task_is_gone[archive]
  FAILED tests/test_capture_wait_app.py::test_AT_5521_the_waiting_note_in_the_rail_and_the_header
  FAILED tests/test_capture_wait_app.py::test_AT_5522_alt_w_writes_the_wait_line
  FAILED tests/test_capture_wait_app.py::test_AT_5523_the_first_date_and_the_drop
  FAILED tests/test_capture_wait_app.py::test_AT_5524_filing_creates_the_task_blocked[0]
  FAILED tests/test_capture_wait_app.py::test_AT_5524_filing_creates_the_task_blocked[1]
  FAILED tests/test_capture_wait_app.py::test_AT_5524_filing_creates_the_task_blocked[2]
  FAILED tests/test_capture_wait_app.py::test_AT_5525_a_hostile_store_reads_leniently[wrong-type]
  FAILED tests/test_capture_wait_app.py::test_AT_5525_a_hostile_store_reads_leniently[bad-date]
  FAILED tests/test_capture_wait_app.py::test_AT_5525_a_hostile_store_reads_leniently[over-cap]
  FAILED tests/test_capture_wait_app.py::test_AT_5526_filing_to_an_existing_task_blocks_it
  FAILED tests/test_capture_wait_app.py::test_AT_5527_the_undo_of_a_waiting_filing
  48 failed, 3 passed in 22.31s

Why each is RED

  Does not exist on base (new names/seats): TC-5781..5785, TC-5809, TC-5796, TC-5798 (wait_target/wait_of/wait_since_label);
    TC-5797, TC-5799, TC-5801..5805 (no `wait_seen` on Inbox); TC-5786..5789 (no `alt+w` binding — base types `w`);
    TC-5791..5795, TC-5810, TC-5811 (no waiting rail/then row/header token); AT-5521..AT-5525 (same, through the app).
  Base behaves differently (path exists, this increment's rule does not): TC-5806/5807/5815 (dump/append exist; `blocked`
    stays off and no `blocked_before`), TC-5813 (`_unchanged` compares `blocked` at its default), TC-5814[archive]
    (an archived task reads "changed", not "gone"), AT-5526 (append works, flag stays false), AT-5527's archive arm.
  GREEN on base by design: TC-5790 (key-row guard), TC-5808 (blocked defaults off), TC-5814[delete] (the gone path is
    incD2's, R-E3-5).

GREEN check (scratch shim of the §6 slices, never the real implementation): 51/51 passed. The shim breaks one shipped
test: tests/test_inbox_store.py::test_TC_4583 (entry_for now carries the ninth `blocked_before`); re-baselined by
LLR-5526.1 / R-E3-3. All other shipped capture/store/append tests pass.

trace_check (run from the repository root)

  $ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-11-batch-02/incD3/01-requirements.md --tests tests --ids 'HLR-552*' 'LLR-552*'
  trace_check: 40 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)

Gaps left open

  1. examples.json `then_row.hit/.cursor/.other` were computed with project-only `suggest`; the pad uses `suggest_all`, so
     the tests compute the mixed-list `then →` row. `then_row.new` still matches and is asserted from the example.
  2. LLR-5526.2's archived arm: base undo treats an archived task as "changed", not "gone"; §6 lists no undo change, so
     the test stays RED unless the undo path checks `archived` (or the requirement is amended).
  3. AT-5523/5524/5527 notes whose chosen option is `+ new project` make `alt+d` open the project-name field; the ATs type
     a name and `enter`. AT-5524 therefore does not assert "no project was added".
  4. Shipped `tests/test_inbox_store.py::test_TC_4583` must be re-baselined for entry_for's `blocked_before` (LLR-5526.1).
  5. GREEN was not run against the real implementation (this worktree is the base); the 51-pass result above is the shim.
