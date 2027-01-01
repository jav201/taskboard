# Hand-back, conductor, inc14a

Implemented all 31 slice nodes of `inc14a` across `taskboard/views.py`, `taskboard/keymap.py`, and `taskboard/app.py`, re-keyed `tests/test_markup_census.py` for `hit_map=self._hit_map`, and added 8 full tests in `tests/test_batch14_inc14a.py`.

## Evidence summary

- RED baseline on unmodified base (`9ede9be`): 8 failed in `evidence/red.txt`.
- GREEN on implemented tree: 8 passed in `evidence/green.txt`, plus 88/88 passed across `test_markup_census.py`, `test_span_economy.py`, `test_perf_floor.py`, `test_keymap.py`, and `test_colour_budget_app.py`.
- Mutant battery (`evidence/mutants.txt`): 8/8 killed (0 survived, 0 timeout).
- Added tool pragmas under `taskboard/`: none (0).

Not run: Windows-native CI execution (verified on Linux Python 3.12; deferred to windows-latest CI after push).
