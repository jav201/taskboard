Done. Both test files are written, the case file refined (ids kept), and the hand-back is verified on the base tree.

What I changed
- tests/test_setup_calendar.py — the 31 TCs (TC-5501..5503, 5506..5513, 5516..5523, 5526..5535, 5536..5537), layer-0 over `render_setup`/`staged_calendar`/`calendar_setting`/`COUNTRY_NAMES` plus key-driven TCs through the pilot. Seams reached lazily (`importlib` + `getattr`) inside each body.
- tests/test_setup_calendar_app.py — the 5 black-box ATs (AT-5401..AT-5405), real keys on `TaskboardApp` via `app.run_test` over a `tmp_path` board.
- .dev-flow/2026-12-11-batch-01/incC1/02-test-cases-C1.md — refined to name the two real files and the TC/AT split; every id, test name and `<id>/<n>` row kept.
- No `taskboard/` edits, no git state changes (`git status`: 1 modified case file, 2 untracked test files).

RED transcript (base tree, run from the repository root)
```
taskboard.__file__ = /home/javierg/github/taskboard-wt/c1-test/taskboard/__init__.py

FAILED tests/test_setup_calendar.py::test_TC_5501_the_header_names_four_sections
FAILED tests/test_setup_calendar.py::test_TC_5502_the_calendar_section_follows_roster
FAILED tests/test_setup_calendar.py::test_TC_5503_tab_cycles_four_sections
FAILED tests/test_setup_calendar.py::test_TC_5506_the_working_days_row_is_mon_fri
FAILED tests/test_setup_calendar.py::test_TC_5508_own_days_off_rows_are_mon_d_yyyy
FAILED tests/test_setup_calendar.py::test_TC_5509_not_a_day_off_rows_are_mon_d_yyyy
FAILED tests/test_setup_calendar.py::test_TC_5510_the_dropped_row_tags_the_first_on_country
FAILED tests/test_setup_calendar.py::test_TC_5511_space_flips_a_country
FAILED tests/test_setup_calendar.py::test_TC_5512_space_is_inert_off_a_country_row
FAILED tests/test_setup_calendar.py::test_TC_5513_enter_aliases_space_and_add
FAILED tests/test_setup_calendar.py::test_TC_5516_a_on_a_date_group_opens_a_prompt
FAILED tests/test_setup_calendar.py::test_TC_5517_a_valid_date_word_stages_the_date
FAILED tests/test_setup_calendar.py::test_TC_5519_x_removes_a_date_row
FAILED tests/test_setup_calendar.py::test_TC_5520_a_non_date_word_refuses_in_place
FAILED tests/test_setup_calendar.py::test_TC_5522_an_already_listed_date_notices_and_changes_nothing
FAILED tests/test_setup_calendar.py::test_TC_5526_edits_stage_until_save
FAILED tests/test_setup_calendar.py::test_TC_5530_esc_discards_and_writes_nothing
FAILED tests/test_setup_calendar.py::test_TC_5531_the_preview_lists_the_next_five_non_weekend_days_off
FAILED tests/test_setup_calendar.py::test_TC_5532_the_preview_reads_the_staged_state
FAILED tests/test_setup_calendar.py::test_TC_5533_the_empty_preview_reads_none
FAILED tests/test_setup_calendar.py::test_TC_5534_the_preview_is_not_selectable
FAILED tests/test_setup_calendar.py::test_TC_5535_a_sparse_calendar_lists_fewer_than_five
FAILED tests/test_setup_calendar.py::test_TC_5536_all_countries_off_is_allowed
FAILED tests/test_setup_calendar.py::test_TC_5537_names_on_screen_codes_in_the_file
FAILED tests/test_setup_calendar_app.py::test_AT_5401_the_section_cycle_rows_and_preview
FAILED tests/test_setup_calendar_app.py::test_AT_5402_edit_and_save_writes_the_file
FAILED tests/test_setup_calendar_app.py::test_AT_5403_the_refusals
FAILED tests/test_setup_calendar_app.py::test_AT_5404_the_preview_follows_a_toggle
FAILED tests/test_setup_calendar_app.py::test_AT_5405_every_country_off_is_allowed
29 failed, 7 skipped in 8.97s
```

Skip reasons (base):
```
SKIPPED tests/test_setup_calendar.py:246: COUNTRY_NAMES is not on this tree          (TC-5507)
SKIPPED tests/test_setup_calendar.py:156: the calendar section is not on this tree   (TC-5518)
SKIPPED tests/test_setup_calendar.py:455: _on_setup_date_added is not on this tree   (TC-5521)
SKIPPED tests/test_setup_calendar.py:492: _on_setup_date_added is not on this tree   (TC-5523)
SKIPPED tests/test_setup_calendar.py:536: staged_calendar is not on this tree        (TC-5527)
SKIPPED tests/test_setup_calendar.py:549: staged_calendar is not on this tree        (TC-5528)
SKIPPED tests/test_setup_calendar.py:572: calendar_setting is not on this tree       (TC-5529)
```

RED vs SKIP, split by cause
- RED because the base behaves differently: TC-5503 only — `action_setup_section` cycles `% 3`, so after three `tab`s `cursor_section` is 0, never 3.
- RED because the behaviour does not exist on base (the calendar section, rows, preview, staged `calendar` and the date prompt are all absent, so the asserted text/state is missing): TC-5501, 5502, 5506, 5508, 5509, 5510, 5511, 5512, 5513, 5516, 5517, 5519, 5520, 5522, 5526, 5530, 5531, 5532, 5533, 5534, 5535, 5536, 5537 and AT-5401..AT-5405. (On base `a`/`x`/`enter` on section 3 fall through to the roster branch, e.g. `a` opens the member-id prompt — a different action, but every one of these still fails because the calendar state/text it asserts is absent.)
- SKIP on base (the seat is absent; an import/attribute error proves nothing, and TC-5518 would pass for the wrong reason because base also stages nothing): TC-5507, TC-5518, TC-5521, TC-5523, TC-5527, TC-5528, TC-5529.

trace_check (run from the repository root)
```
/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-11-batch-01/incC1/01-requirements.md --tests tests --ids 'HLR-540*' 'LLR-540*'
trace_check: 39 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

Gaps left open
- GREEN was not run: this worktree is the base; the slice lands in other worktrees (G1 `dates.py`/`models.py`, G2 `app.py`/`views.py`), so GREEN must be confirmed there.
- The country on/off STATE is verified through the staged state (TC-5527 default, TC-5511 toggle, TC-5536 all-off) and the saved file, not by parsing the rendered control's styling; TC-5507 asserts names + HOLIDAY_CODES order + an on/off token on the row, because no ruling pins whether the control renders "on" alone or " on   off" (team-mode style), so I did not over-constrain it.
- The full-list notice `Calendar: at most 366 dates in a list` has no variable part, so `examples.json` omits it; TC-5521/TC-5523 use a module constant for it (every value with a variable part — the already-listed notice, both refusal forms, all formatted dates/previews/tags — is loaded from `examples.json`, none retyped).
- The base Setup tests (`tests/test_setup_help.py` et al.) pin the three-section header and `% 3` cycle; they are superseded by LLR-5401.1/.3 and left for the implementers to re-baseline with the four-section Setup (already noted in the case file's open gaps).
