# E4 integration — incS3 (batch 2026-12-17-batch-02)

Worktree `/home/javierg/github/taskboard-wt/s3-integ`, package under test
`/home/javierg/github/taskboard-wt/s3-integ/taskboard/__init__.py`. Every pytest process used
a throwaway `HOME` and `-p no:cacheprovider`; no network, no clipboard, no git-state changes.

## First run (touched set + law guards)

    10 failed, 628 passed, 1 skipped in 299.83s (0:04:59)

## Failures → cause, side, requirement, fix

1. `test_TC_6194_LLR_5674_2_information_refusals_and_links_warning_stay_notices` and
   `test_TC_6213_LLR_5678_3_nothing_to_undo_refusal_stays_notice`
   - Cause: the main-screen `Nothing to undo.` notice used Textual's default `markup=True`; the
     tests require the notice to be markup-off while remaining an `information`/`Undo` notice.
   - Side: code. Requirement LLR-5678.3 / LLR-5674.2 (refusal stays a notice, not an outcome).
   - Fix: `taskboard/app.py:4856` adds `markup=False` to the shipped literal notice (text, title,
     severity and channel unchanged).

2. `test_TC_6196_LLR_5674_4_notices_leave_outcome_unchanged`
   - Cause: the test built fixture `Task` objects in `"Review"`/`"Next"` (not board phases) and
     passed the detached fixture blocker to `set_task_phase`; `app.board` kept its own open
     blocker, so `waiting_ids` never dropped and no `Ready` notice was produced.
   - Side: test. Requirement LLR-5674.4 (Ready notice leaves the status line byte-identical).
   - Fix: `tests/test_status_line.py:566-583` uses valid phases (`Doing`/`Backlog`) and the live
     board task (`live_blocker`), capturing `waiting = models.waiting_ids(app.board)` before the
     phase move.

3. `test_TC_6203_LLR_5676_2_census_holds_with_safe_status_sink`
   - Cause: `StatusLine` inherited `Static.__init__(content, ...)`, so the signature still had
     `content`; LLR-5676.2 / E3-S3-8 require a constructor taking only `id`/`classes`.
   - Side: code. Requirement LLR-5676.2 (markup-inert sink, no text constructor arg).
   - Fix: `taskboard/ribbon.py:113-114` adds `__init__(*, id=None, classes=None)` calling
     `super().__init__("", id=id, classes=classes, markup=False)`; census stays exemption-free.

4. `test_TC_6214_LLR_5679_1_no_key_changes_and_bindings`
   - Cause: `Textual`'s `BindingsMap({})` is truthy (it has no `__len__`/`__bool__`); the test
     asserted `not BindingsMap({})` instead of checking its entries.
   - Side: test. Requirement LLR-5679.1 (status line has no bindings).
   - Fix: `tests/test_status_line.py:1186-1187` checks `not list(statusline._bindings)`.

5. `test_TC_631_an_undated_dependent_under_together_toasts_never_crashes`
   - Cause: the earlier `m` refusal legitimately leaves a `Move`-titled refusal notice; the
     re-baselined assertion scanned all toasts for a `Move` title and caught that refusal.
   - Side: test. Requirement LLR-5677.6 / LLR-5674.2 (no toast for the moved outcome; refusals
     stay notices).
   - Fix: `tests/test_cascade_app.py:203` clears notifications after the refusal and before `+`;
     the no-Move-toast assertion for the actual move stays.

6. `test_AT_208_urgent_projects_stay_open`
   - Cause: incS3's reserved status-line row reduced the 80x14 viewport by one row, so neither
     Aye nor Bee fit the old body-row budget at terminal 80x14; the test pinned the old panel
     geometry.
   - Side: test. Requirement HLR-5671.1 / R-E1-7 Q6 (statusbar height 3 and reserved row).
   - Fix: `tests/test_gantt_polish.py:193-198` uses terminal 80x15 to restore the pre-incS3
     panel height; all `▾ Bee` / `▸ Aye` and `▾ Ops & Sec` / `▸ API Plat` assertions unchanged.

7. `test_TC_208_only_the_move_that_finishes_notifies`
   - Cause: the re-baseline asserted `toasts(app) == []`, but startup notices (working-days
     notice) remain in the toast list; `n = len(toasts(app))` was already captured before `]`.
   - Side: test. Requirement LLR-206.1 amended / LLR-5677.6 (outcome on status line, no toast
     for it).
   - Fix: `tests/test_gantt_polish.py:652-653` asserts the toast count is unchanged and no toast
     contains `kept on the gantt`, keeping the exact status-line assertion.

8. `test_AT_304_a_board_full_of_highs_keeps_its_projects`
   - Cause: at terminal 118x32 the new 3-row statusbar left 29 panel rows instead of 30, so
     LLR-306.1's cap gave 5 shown + `+9 more ↓` instead of 6 + `+8 more ↓`.
   - Side: test. Requirement HLR-5671.1 / R-E1-7 Q6 (reserved row) with LLR-306.1 unchanged.
   - Fix: `tests/test_kanban_readable.py:941-949` uses terminal 118x33 to restore the 30-row
     panel; `+8 more ↓`, rule and overflow-reach assertions unchanged.

9. `test_AT_506_an_old_board_opens_migrated_once_with_its_backup`
   - Cause: the test pre-creates `board.json.pre-links-migration`, so the migration correctly
     writes `board.json.pre-links-migration.1`; the re-baselined status-line expectation omitted
     the `.1` suffix.
   - Side: test. Requirement LLR-5677.5 (`backup <backup>` from the migration result).
   - Fix: `tests/test_link_migration.py:397` expects `board.json{MIGRATION_BACKUP}.1`.

## Amended-canon CASE rows and trace check

Added the amended-canon case rows to `incS3/02-test-cases-S3.md` (HLR-202, HLR-206, HLR-310,
HLR-604, HLR-1103, LLR-2202.1, LLR-401.1, LLR-4404.7, LLR-5015.2, LLR-502.1, LLR-505.3,
LLR-601.2, LLR-602.1, LLR-604.3, LLR-604.4, LLR-605.3, LLR-701.3) and named `LLR-701.3` in
`test_TC_6218` (the amended ladder-width test). `trace_check.py` now reports only the expected
pre-E5 EVID line:

    EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS3/01-requirements.md
    trace_check: 1 US, 62 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)

## Final GREEN run (touched set + law guards)

    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
    /home/javierg/github/taskboard-wt/s3-integ/taskboard/__init__.py
    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_status_line.py tests/test_cascade_app.py tests/test_counters.py tests/test_gantt_link.py tests/test_gantt_milestones.py tests/test_gantt_polish.py tests/test_kanban_readable.py tests/test_link_migration.py tests/test_link_picker.py tests/test_milestone_marks.py tests/test_milestone_offer.py tests/test_milestones.py tests/test_project_finish.py tests/test_undo_toast.py tests/test_week_shift_app.py tests/test_when_strip_app.py tests/test_working_days_app.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
    638 passed, 1 skipped in 300.87s (0:05:00)

## Findings for the conductor

- E3-S3-7 quick-add `created` undo branch is still absent from this incS1-based tree; TC-6211
  pins the swapped `_outcome` seat, and incS2 merge needs its end-to-end re-check.
- The amended-canon re-baseline list names `tests/test_strip.py`, which does not exist in the
  merged tree (incS1's own tests are `test_when_strip_app.py` / `test_week_shift_app.py`).
  Nothing failed or was skipped for that reason.
- Two old geometry tests outside the explicit outcome re-baseline list (`test_AT_208` and
  `test_AT_304`) needed a +1 terminal row to keep their pre-incS3 panel height after the
  reserved status-line row; assertions were not weakened.
- `trace_check.py` ends with only the expected pre-E5 `EVID` gap (no `04-validation.md`).

## For the next workers

- Keep old fixed-height app tests at pre-incS3 panel height +1 terminal row (reserved row costs one row).
- Prefer checking `BindingsMap` contents (`list(...)`) over its truthiness; `BindingsMap({})` is truthy.
- When a new notice assertion touches `markup`, verify the shipped notice's flag before changing code.
