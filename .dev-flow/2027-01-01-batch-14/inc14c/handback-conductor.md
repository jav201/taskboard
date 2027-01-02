# Hand-back, conductor, inc14c

Implemented all 20 slice nodes of `inc14c` across `taskboard/views.py` and `taskboard/app.py`, folded E5 code/security review findings `F-9..F-15` (hardened `_board_drag_start` GanttAxis and Kanban geometry validation, blocked mid-drag right-click ContextMenu and ordered stale-drag cancel before `_suppress_click` reset, coerced inverted `s >= d` bars and guarded extreme dates against `OverflowError`, aligned off-window 1-day and narrow-milestone `_task_bar_bounds`, switched preview finish dates to canonical `plan.project_end_before`/`plan.project_end_after`, and expanded `tests/test_batch14_inc14c.py`), and amended `tests/test_perf_floor.py::test_TC_5151_a_drag_selects_nothing` per E3 ruling `F-2` while preserving `HLR-5006`/`LLR-5006.1`.

## Evidence summary

- RED baseline on unmodified base (`1365d5f`): 9 failed in `evidence/red.txt`.
- GREEN on implemented tree: 9 passed in `evidence/green.txt`, plus 155/155 passed across the 12 law-guard and regression suites during E5 review.
- Mutant battery (`evidence/mutants.txt`): 9/9 killed (0 survived, 0 timeout).
- Added tool pragmas under `taskboard/`: none (0).

Not run: Windows-native CI execution (verified on Linux Python 3.12; deferred to windows-latest CI after push).
