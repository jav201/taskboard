# E5 fixes hand-back — batch 2026-12-17-batch-02 (incS1, incS2, incS3)

Worktree: `/home/javierg/github/taskboard-wt/b6-fix` (branch `e5-batch06-fix`, no git state changed;
the conductor commits). Every process importing `taskboard` ran with a throwaway `HOME` (and XDG
dirs); no clipboard/network; tests ran only on the touched files and the law guards.

## Requirements added/updated

- incS1 `01-requirements.md`: **LLR-5655.6** (strip cascade/direct/clear save failure rollback),
  **LLR-5656.4** (start-only milestone: its one date is its due).
- incS2 `01-requirements.md`: **LLR-5664.5** (add-strip commit save failure rollback),
  **LLR-5667.4** (created-task undo save failure rollback).
- incS3 `01-requirements.md`: **LLR-5678.4** (other undo branches save failure rollback).
- Counts lines updated in each increment; test-case rows added for the new TCs in each case sheet.

## Findings and fixes (test-first)

### E5-S1-1 / R-E5-1 — cascade commit save failure (incS1)

Test: `tests/test_when_strip_app.py::test_TC_6140_LLR_5655_6_cascade_save_failure_rolls_back`
(single-task and multi-task arms).

RED (before the fix; `HOME` fresh; `PermissionError(13, "Permission denied")`):

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
FF                                                                       [100%]
E           AssertionError: the failed cascade left the move in memory
E           assert {'t-design': ...-12-24'), ...} == {'t-design': ...-12-24'), ...}
E             Differing items:
E             {'t-solo': (None, '2026-12-18')} != {'t-solo': (None, None)}
E       PermissionError: [Errno 13] Permission denied
FAILED tests/test_when_strip_app.py::test_TC_6140_LLR_5655_6_cascade_save_failure_rolls_back[single-t-solo-fri]
FAILED tests/test_when_strip_app.py::test_TC_6140_LLR_5655_6_cascade_save_failure_rolls_back[multi-t-design-fri]
2 failed in 3.79s
```

Fix: `taskboard/app.py:4662-4701` (`_apply_cascade` returns bool; on `(OSError, PermissionError)`
`restore(self.board, snap)`, pop the entry, `refresh_view()`, warn
`Could not save the board: <exc>` title `When`, `severity="warning"`, `markup=False`, return
`False`); `taskboard/app.py:4485-4486` (`_commit_when` cascade returns the result so the strip
stays open). Direct/clear rollback already at `taskboard/app.py:4487-4517` now has a requirement
(LLR-5655.6).

GREEN:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
..                                                                       [100%]
2 passed in 1.44s
```

### E5-S1-2 / R-E5-2 — start-only milestone (incS1)

Test: `tests/test_when_strip_app.py::test_TC_6177_LLR_5656_4_milestone_start_only_one_date`.

RED:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
E           AssertionError: w did not move the start-only milestone as one date
E           assert ('2026-12-18', None) == ('2026-12-25', '2026-12-25')
FAILED tests/test_when_strip_app.py::test_TC_6177_LLR_5656_4_milestone_start_only_one_date
1 failed in 0.50s
```

Fix: `taskboard/models.py:2125-2134` (`_cascade_dates`: a milestone's single date is `d or s`, and
both planned ends are that one date); `taskboard/app.py:4533-4546` (`_week_shift`: a milestone passes
`dd=delta`; `plan_move` ignores `sd` for a milestone); `taskboard/strip.py:141-147` and
`:204-206` (a due word on a start-only milestone reads `stored_start` as its due base, so the same
date reports `(unchanged)` and another date moves one date with start equal due).

GREEN:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
.                                                                        [100%]
1 passed in 1.68s
```

### E5-S2-1 / R-E5-1 — add-strip commit save failure (incS2)

Test: `tests/test_quick_add.py::test_TC_6178_LLR_5664_5_add_strip_save_failure_rolls_back`.

RED:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
E           AssertionError: the failed add left the new task in memory
E           assert ['t-existing', 'f2a3c42a'] == ['t-existing']
E       PermissionError: [Errno 13] Permission denied
FAILED tests/test_quick_add.py::test_TC_6178_LLR_5664_5_add_strip_save_failure_rolls_back
1 failed in 2.60s
```

Fix: `taskboard/app.py:5656-5690` (`_commit_add_strip`: keep the pre-add task list; wrap
`add_task` in `try/except (OSError, PermissionError)`, restore the list, refresh, warn plain, keep
the strip open/focused with its typed line; push the undo entry only after a successful add).

GREEN:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
.                                                                        [100%]
1 passed in 1.64s
```

### E5-S2-2 / R-E5-1 — created-task undo save failure (incS2)

Test: `tests/test_quick_add.py::test_TC_6179_LLR_5667_4_created_undo_save_failure_rolls_back`.

RED:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
E           AssertionError: the failed undo removed the created task from memory
E           assert ['t-existing'] == ['t-existing', '33dff9e0']
E       PermissionError: [Errno 13] Permission denied
FAILED tests/test_quick_add.py::test_TC_6179_LLR_5667_4_created_undo_save_failure_rolls_back
1 failed in 2.45s
```

Fix: `taskboard/app.py:4811-4834` (`action_undo` created branch: capture index, catch
`delete_task` save failure, re-insert the same task at its position, re-push the entry, warn plain;
selection/status line untouched on failure).

GREEN:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
.                                                                        [100%]
1 passed in 1.76s
```

### E5-S3-1 / R-E5-1 — other undo branches' save failure (incS3)

Test: `tests/test_status_line.py::test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back`
(single-task, cascade, milestone-conversion, link-migration, template-insert arms).

RED:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
E           AssertionError: the failed single-task undo left the mutation in memory
E           assert [('t1', False, 'Doing', None)] == [('t1', True, 'Doing', None)]
E       PermissionError: [Errno 13] Permission denied
FAILED tests/test_status_line.py::test_TC_6220_LLR_5678_4_undo_branches_save_failure_rolls_back
1 failed in 1.20s
```

Fix: `taskboard/app.py:4789-4959` (`action_undo`: shared `fail_save`; every branch — created,
milestones, migration, cascade, templates, single-task — snapshots what it mutates, catches
`(OSError, PermissionError)`, restores the pre-key board/selection, re-pushes the entry, refreshes
and warns plain `Could not save the board: <exc>`; single-task success outcome moved after the
save so a failed save leaves the status line unchanged).

GREEN:

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
.                                                                        [100%]
1 passed in 2.19s
```

### E5-S2-3 / R-E5-3 — stale key-bar examples (incS2)

Fix: `.dev-flow/2026-12-17-batch-02/incS2/examples/compute_examples.py:92-94`
(`post_incs1_keymap()` now returns `tuple(keymap.KEYMAP)` — the real tree's KEYMAP, no synthetic
rows). Re-ran the script with the project interpreter and a throwaway `HOME`:

```
rc=0
wrote /home/javierg/github/taskboard-wt/b6-fix/.dev-flow/2026-12-17-batch-02/incS2/examples/examples.json
```

`examples.json` diff (2 lines, `more` layer order `m w W` → `w W m`):

```
-      "plain": "?  ;  q  B  ... !  b  +  -  m  w  W  ⇥ +5",
+      "plain": "?  ;  q  B  ... !  b  +  -  w  W  m  ⇥ +5",
-      "plain": "?  ;  q  B  ... !  b  +  -  m  w  W  s +11",
+      "plain": "?  ;  q  B  ... !  b  +  -  w  W  m  s +11",
```

Also restored exact snapshot equality in `tests/test_quick_add.py:238`
(`assert plain == snap["plain"]`, no sorted-token branch). The touched quick-add suite is GREEN in
the final run below (includes TC-6175 and AT-5669).

### R-E5-4 — test-case re-marks and id corrections

- `incS1/02-test-cases-S1.md`: 30 HLR rows `full → partial`; 9 LLR rows `full → partial`
  (`LLR-5652.2/1-2`, `LLR-5652.3/1-2`, `LLR-5653.4/2`, `LLR-5655.5/1-4`); the two spurious
  `E3-S1-14` rows removed and re-homed as `LLR-5655.6/1-4`; `LLR-5658.1/2` example id corrected
  to `echo.start_on_empty.moved`; new `LLR-5656.4/1-4` rows added (39 rows to `partial`, 2
  spurious removed).
- `incS2/02-test-cases-S2.md`: 13 rows `full → partial` (the reviewer's list);
  `LLR-5661.1/2` example id corrected from `key_hint` to `placeholder`, `empty_echo`; new
  `LLR-5664.5/1` and `LLR-5667.4/1` rows added.
- `incS3/02-test-cases-S3.md`: 6 rows `full → partial` (`HLR-5674/4`, `LLR-5674.4/1`,
  `LLR-5674.4/2`, `HLR-5677/7`, `LLR-5677.6/1`, `LLR-5678.1/5`); `HLR-5678/5` example corrected
  from `outcomes.undo_single` to `outcomes.cascade.line`; new `LLR-5678.4/1-5` rows added.

## Final touched set + law guards

Command (fresh `HOME` / XDG dirs; `-p no:cacheprovider`):

```
python -m pytest -q -p no:cacheprovider \
  tests/test_when_strip_app.py tests/test_quick_add.py tests/test_status_line.py \
  tests/test_when_strip.py tests/test_week_shift_app.py \
  tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py \
  tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
```

```
taskboard.__file__: /home/javierg/github/taskboard-wt/b6-fix/taskboard/__init__.py
........................................................................ [ 32%]
........................................................................ [ 65%]
........................................................................ [ 98%]
....                                                                     [100%]
220 passed in 324.24s (0:05:24)
```

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-17-batch-02/inc*/01-requirements.md" --base 3e5cfa0 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS3/01-requirements.md
trace_check: 3 US, 171 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 3 gap(s)
```

(Only the three not-yet-written `04-validation.md` EVID records remain; no US/CASE/TEST/SLICE gap.)
