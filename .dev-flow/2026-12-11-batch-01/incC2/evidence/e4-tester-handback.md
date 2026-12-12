Done. Both test files are written and verified RED/SKIP/GREEN on the base tree; the cases file is refined (ids kept). Here is the hand-back.

Files delivered (uncommitted, per the tester role — git state untouched):
- /home/javierg/github/taskboard-wt/c2-test/tests/test_counters.py (17 layer-0 TCs)
- /home/javierg/github/taskboard-wt/c2-test/tests/test_counters_app.py (4 Setup-key TCs + 4 ATs)
- .dev-flow/2026-12-11-batch-01/incC2/02-test-cases-C2.md (prose notes corrected to the incC1-merged base; ids and row tables unchanged)

RED transcript (run from the repo root, taskboard.__file__ first):

```
taskboard.__file__ = /home/javierg/github/taskboard-wt/c2-test/taskboard/__init__.py
$ PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_counters.py tests/test_counters_app.py
...
16 failed, 4 passed, 5 skipped in 2.70s
```

Every failure is a clean AssertionError (RED for the right reason — e.g. `assert '+1wd' in ...` where the base paints `+3d`; `assert '▲5wd' in ...` where the base paints `▲7d`; `assert 'working days (Mon–Fri)' in ...` where the inert row paints `calendar days`). No collection errors, no TypeErrors.

Which tests are which:
- RED because the base behaves differently (the seat exists but counts `d`, or the counters row is drawn inert by incC1): TC-5551, TC-5552, TC-5553, TC-5554, TC-5555, TC-5562, TC-5563, TC-5571, TC-5572, TC-5573, TC-5574, TC-5581, TC-5582, AT-5411, AT-5412, AT-5413. No test is RED "because the behaviour does not exist" — those are the SKIPs below.
- SKIP because the seat does not exist on base (an import error proves nothing): TC-5541, TC-5542, TC-5543 (`counter_mode`), TC-5591, TC-5592 (`counter_days`).
- GREEN on base because the behaviour already exists and is the default (regression guards, must stay green): TC-5561 (calendar mode), TC-5564 (unreadable dates), TC-5575 (the exclusions), AT-5414 (calendar mode).

trace_check output (pasted):

```
/home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-11-batch-01/incC2/01-requirements.md --tests tests --ids 'HLR-541*' 'LLR-541*'
trace_check: 27 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

Gaps left open:
- GREEN was not run: this worktree is the base (incC1 merged, no counters code); the tests are verified RED/SKIP/GREEN on base only, never against the real incC2 implementation.
- The LLR-5413.1 "golden frames stay byte-identical" clause is asserted at the token level in TC-5561/AT-5414 and rests on the existing test_band_shed.py and test_perf_floor.py golden frames; the counters files do not re-assert the frame bytes.
- TC-5592's render-path ≤60 day-check bound (R-E1-30) is written by construction against `Calendar.is_workday`; it is unverified against the implementation since counter_days does not exist here.
