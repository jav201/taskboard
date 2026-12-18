# E4 integration — incS1 (batch 2026-12-17-batch-02)

Worktree: `/home/javierg/github/taskboard-wt/s1-integ` (HEAD `0a643c9`, base `f33718e`).
No git state changed. The merged groups were brought to GREEN; below is each failure's
cause, side, requirement and fix.

## Failures classified and fixed

1. `tests/test_task_created.py::test_TC_4310_undo_restores_a_deleted_task_with_its_created`
   - Cause: shipped test still pressed `d` then `y` to delete; incS1 binds `d` to the when
     strip and `delete` to delete.
   - Side: test (re-baseline required by LLR-5651.1/LLR-5659.4 and §9).
   - Requirement: LLR-5651.1, LLR-5659.4.
   - Fix: `tests/test_task_created.py:299` `press(pilot, "d", "y")` → `"delete", "y"`.

2. `tests/test_modal_keys.py::test_AT_2406_a_confirmation_is_one_written_key[size0]` and `[size1]`
   - Cause: same shipped main-screen delete test pressing `d` for delete.
   - Side: test (re-baseline required by LLR-5651.1/LLR-5659.4 and §9).
   - Requirement: LLR-5651.1, LLR-5659.4.
   - Fix: `tests/test_modal_keys.py:174` `_press(pilot, "d")` → `"delete"`.

3. `tests/test_links.py::test_AT_505_work_others_wait_on_is_not_put_away`
   - Cause: shipped test loop still pressed `("x", "d")` expecting the delete refusal on `d`.
   - Side: test (re-baseline required by LLR-5651.1/LLR-5659.4 and §9).
   - Requirement: LLR-5651.1, LLR-5659.4.
   - Fix: `tests/test_links.py:463` loop `("x", "d")` → `("x", "delete")`.

4. `tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words`
   - Cause: the re-baselined `KEYBAR_BASE` strings did not match the post-incS1 KEYMAP order
     actually emitted by `key_bar_plain`: the bar emits `del  d` (delete row kept in place,
     new `d` row after it) and the more layer emits `+  -  w  W  m` (w/W rows are in the date
     group after `+`/`-`).
   - Side: test (re-baseline value; requirement pins the rows/views, not their relative order).
   - Requirement: HLR-5651, LLR-5651.1, LLR-5651.2, LLR-202.1.
   - Fix: `tests/test_colour_budget_app.py:481,497-498` frozen `KEYBAR_BASE` values corrected
     to the computed post-incS1 bar.

5. `tests/test_when_strip_app.py::test_TC_6104_LLR_5652_2_no_selection_opens_nothing`
   - Cause: the test set `selected_task_id = None` and then called `app.refresh_view()`;
     shipped `refresh_view` calls `_select_first()` and re-selects the first task, so `d` was
     pressed with a task selected. `action_due` already guards `selected_task is None`.
   - Side: test (setup bug; comment in shipped `test_milestone_row.py:726` records the same
     re-selection law).
   - Requirement: LLR-5652.2.
   - Fix: `tests/test_when_strip_app.py:205-206` cleared the selection without `refresh_view`.

6. `tests/test_week_shift_app.py::test_TC_6126_LLR_5656_3_week_refusal_warns_and_writes_nothing`
   - Cause: same re-selection in the `none-w` arm: `_select(pilot, app, None)` called
     `refresh_view()`, which selected a task, so `w` moved it instead of warning.
   - Side: test (setup bug). Requirement: LLR-5656.3.
   - Fix: `tests/test_week_shift_app.py:37-38` skip `refresh_view()` when `tid is None`.

7. `tests/test_when_strip_app.py::test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start`
   - Cause: at the 118-column test width the 120-cell `echo.due_fri.text` is cut to 118 cells
     ending in `…` by LLR-5654.6; the test compared the painted line to the uncut text.
   - Side: test (did not apply the required width cut to its expected text).
   - Requirement: LLR-5654.6 (app display), LLR-5654.1 (pure text is already checked in
     `test_when_strip.py`), LLR-5655.1.
   - Fix: `tests/test_when_strip_app.py:24,365` compare `_painted(...)` to
     `views.clip(expected["text"], 118)` (exact cut, no assertion weakened).

8. `tests/test_when_strip_app.py::test_TC_6128_LLR_5657_2_app_paste_control_cleaned`
   - Cause: same 120-cell `due_fri` echo compared uncut at 118 columns.
   - Side: test. Requirement: LLR-5657.2, LLR-5654.6.
   - Fix: `tests/test_when_strip_app.py:700` compare to `_clip(expected_echo, 118)`.

9. `tests/test_when_strip_app.py::test_6138_E3_S1_14_direct_set_save_failure_rolls_back`
   - Cause: the test forbade any notification titled `When`/`Move`; the requirement only says
     a failed write warns outside the outcome seat (severity warning, `markup=False`, no
     ` · u undo`). The implementation warns with `title="When"`, `severity="warning"`,
     `markup=False`, no undo suffix, after rollback and undo-pop.
   - Side: test (over-specified title check not in the requirement).
   - Requirement: E3-S1-14 addendum, LLR-5655.2.
   - Fix: `tests/test_when_strip_app.py:509-513` assert a plain warning exists and no
     notification carries ` · u undo` (outcome seat not used).

10. `tests/test_when_strip_app.py::test_6139_E3_S1_14_clear_save_failure_rolls_back`
    - Cause: same title check as TC-6138 for the clear rollback warning.
    - Side: test. Requirement: E3-S1-14 addendum, LLR-5655.3.
    - Fix: `tests/test_when_strip_app.py:549-553` same warning/outcome assertion.

11. `tests/test_when_strip_app.py::test_TC_6135_LLR_5659_3_enter_and_ctrl_m_submit_no_details`
    - Cause: Textual 8.2.8 maps `KEY_ALIASES["enter"] = ["ctrl+m"]` one-way from `enter`, and
      binding dispatch looks up `event.key`; a `ctrl+m` key event therefore did not match
      `Input`'s `enter` → `submit` binding in the pilot (the implementer's probe had set the
      stored due to the target date first, so its check was a false positive). Real Windows
      CR arrives as `enter`, but the requirement/tests exercise the `ctrl+m` key name too.
    - Side: code.
    - Requirement: LLR-5659.3.
    - Fix: `taskboard/strip.py:237-243` add
      `Binding("ctrl+m", "submit", "Submit", show=False)` to `WhenStripInput.BINDINGS` so
      `ctrl+m` posts `Input.Submitted` through `action_submit`.

## Final pytest (touched set + law guards)

```
$ H=$(mktemp -d); HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/s1-integ/taskboard/__init__.py
$ HOME="$H" /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_when_strip.py tests/test_when_strip_app.py tests/test_week_shift_app.py \
    tests/test_links.py tests/test_cascade_app.py tests/test_undo_toast.py tests/test_app.py \
    tests/test_modal_keys.py tests/test_task_created.py tests/test_markup_census.py \
    tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py \
    tests/test_colour_budget_app.py tests/test_hygiene.py
........................................................................ [ 18%]
........................................................................ [ 36%]
..................s.......s............................................. [ 54%]
........................................................................ [ 72%]
........................................................................ [ 90%]
.......................................                                  [100%]
397 passed, 2 skipped in 257.49s (0:04:17)
```

The targeted re-run of the 12 previously failing cases was `12 passed in 15.83s`.

## trace_check (from the repository root)

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md --base f33718e --src taskboard
CASE   HLR-1103 has no test case HLR-1103/<n>
CASE   HLR-5015 has no test case HLR-5015/<n>
CASE   HLR-5122 has no test case HLR-5122/<n>
CASE   HLR-604 has no test case HLR-604/<n>
CASE   LLR-604.2 has no test case LLR-604.2/<n>
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md
trace_check: 1 US, 51 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 6 gap(s)
```

The EVID line is expected before E5. TEST and SLICE have no gaps.

## Findings for the conductor

- **CASE gaps are a requirements-file parsing artifact, not missing incS1 coverage.** The five
  ids (`HLR-1103`, `HLR-5015`, `HLR-5122`, `HLR-604`, `LLR-604.2`) come from §9
  "Amended or superseded canon requirements" bullets written as `- **<ID> — ...**`, which
  `trace_check.py`'s `DEF_RE` treats as active requirement definitions; they have no
  `02-test-cases-S1.md` rows because they are canon requirements reused/amended, not incS1
  requirements. Reword those §9 bullets (e.g. drop the leading `**`/id format) or handle them
  at the batch-level canon check; requirements text was not changed here.
- **E3-S1-14 addendum still lacks requirement text/NC.** `TC-6138`/`TC-6139` and the
  implementation cover the direct/clear save-failure rollback and plain warning, but
  `01-requirements.md` still has no If requirement/NC text for a failed/read-only board write,
  and the Windows CI test named by the addendum remains outstanding.
- **`Enter`/`ctrl+m` wording:** requirements §8 cites `keys.py`'s `enter`→`ctrl+m` alias as
  if it made the Input's `enter` binding fire on a `ctrl+m` key event; in Textual 8.2.8 the
  alias is one-way (`_get_key_aliases("ctrl+m") == ["ctrl+m"]`) and binding dispatch uses
  `event.key`, so `WhenStripInput` now binds `ctrl+m` explicitly (code fix above).

## For the next workers

- `refresh_view()` re-selects the first task when `selected_task_id` is None; tests for a
  no-selection arm must clear the selection without calling `refresh_view()`.
- The app echo line is cut to the actual screen width (LLR-5654.6): compare painted app echoes
  at 118 columns with `views.clip(text, 118)`, not the uncut 120-cell `echo.due_fri.text`.
- `trace_check.py` treats `- **ID — ...**` bullets as requirement definitions; keep §9 canon
  references out of that shape or expect CASE gaps for them.
