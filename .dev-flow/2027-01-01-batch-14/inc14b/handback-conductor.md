# Hand-back, conductor, inc14b

Implemented all 28 slice nodes of `inc14b` across `taskboard/views.py`, `taskboard/ribbon.py`, `taskboard/modals.py`, and `taskboard/app.py`, folded E5 code/security review findings `F-10..F-14` (fixed Stage dataclass attribute lookup and `entries.project_entries` total reader in `_board_hover`, moved `CalendarModal` `_last_day_click` check before `get_widget_at` for 6w->5w odd-height double-clicks, added `ContextMenu` scrollbar width reservation and keyboard scroll-into-view, and strengthened `tests/test_batch14_inc14b.py`), registered `"ContextMenu": {}` in `tests/test_modal_keys.py::INVENTORY` per E3 ruling `F-2`, and updated `tests/test_batch14_inc14a.py` non-left button check to middle click (`button=2`).

## Evidence summary

- RED baseline on unmodified base (`e13f3a1`): 10 failed in `evidence/red.txt`.
- GREEN on implemented tree: 10 passed in `evidence/green.txt`, plus 985 passed (2 POSIX skips on Windows case-sensitivity paths, 0 failed) across the 18 law-guard and regression suites during E5 review.
- Mutant battery (`evidence/mutants.txt`): 10/10 killed (0 survived, 0 timeout).
- Added tool pragmas under `taskboard/`: none (0).

Not run: Windows-native CI execution (verified on Linux Python 3.12; deferred to windows-latest CI after push).
