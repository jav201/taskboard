# Hand-back, conductor, inc14c

Implemented all 20 slice nodes of `inc14c` across `taskboard/views.py` and `taskboard/app.py` (pure Gantt bar drag mode/delta, aligned `_task_bar_bounds`, bounded `kanban_col_at` with `body_y1`, live pure `plan_move` cascade preview, single-undo Gantt move/resize and Kanban column/rail drop with rollback and post-drop outcome preservation, `Escape` / `MouseRelease` / `refresh_view` cancellation, and `LensBoard`/`PlanView` isolation), amended `tests/test_perf_floor.py::test_TC_5151_a_drag_selects_nothing` per E3 ruling `F-2` while preserving `HLR-5006`/`LLR-5006.1` (`ALLOW_SELECT = False`), and added 9 full tests in `tests/test_batch14_inc14c.py`.

## Evidence summary

- RED baseline on unmodified base (`1365d5f`): 9 failed in `evidence/red.txt`.
- GREEN on implemented tree: 9 passed in `evidence/green.txt`, plus 58/58 passed across `test_batch14_inc14a.py`, `test_batch14_inc14b.py`, `test_perf_floor.py`, `test_markup_census.py`, and `test_span_economy.py`.
- Mutant battery (`evidence/mutants.txt`): 9/9 killed (0 survived, 0 timeout).
- Added tool pragmas under `taskboard/`: none (0).

Not run: Windows-native CI execution (verified on Linux Python 3.12; deferred to windows-latest CI after push).
