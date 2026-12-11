Done. Two test files are written and verified RED on this base tree; `taskboard/` and git history are untouched (only the two new test files are added, untracked).

RED transcript (base tree, `taskboard.__file__` first):

```
taskboard.__file__ = /home/javierg/github/taskboard-wt/c3-test/taskboard/__init__.py

$ PYTHONDONTWRITEBYTECODE=1 .../taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_team_country.py tests/test_team_country_app.py

tests/test_team_country_app.py:224: AssertionError: assert '2027-01-26' == '2027-01-27'   (AT-5424, B under board calendar)

24 failed, 2 passed, 5 skipped in 7.93s
```

Representative failure modes:
- `textual.css.query.NoMatches: No nodes match '#f-team' on TaskModal()` — AT-5421/AT-5422 and the dialog TCs (the Team select does not exist on base).
- `AssertionError: assert 'IN Alpha' in '  Alpha ...'` — TC-5641/AT-5423 (no slot on base).
- `AssertionError: assert {0, 5, 6} == {5, 6, 8}` — TC-5643 (the gantt shades the board's set on the IN row).
- `AssertionError: assert '2027-01-26' == '2027-01-27'` — TC-5651/TC-5652/AT-5424 (the moves use the board calendar).

Expected RED because the behaviour does NOT exist on base (absent):
TC-5621..5627, TC-5631..5635, TC-5641, TC-5645, AT-5421, AT-5422, AT-5423 — no `#f-team`, no hint, no code slot.

Expected RED because the base behaves differently (the seam exists but resolves the board calendar / shades the board set / moves by the board):
TC-5611, TC-5612, TC-5614 (task/project_calendar return the board calendar), TC-5643 (board shading on the IN row), TC-5651, TC-5652, AT-5424 (moves by the board calendar).

GREEN on base (negative controls, they guard the edges and only go RED if the implementation over-reaches):
TC-5642 (no slot when no country anywhere), TC-5644 (no other view shows the code/name).

SKIP on base (the seat is absent — an import error proves nothing):
TC-5601..5604 (`country_code`), TC-5613 (`_country_calendar`).

trace_check:

```
$ .../taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-11-batch-01/incC3/01-requirements.md --tests tests --ids 'HLR-542*' 'LLR-542*'
trace_check: 33 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
```

Gaps left open:
1. GREEN was not run here — this worktree is the incC3 base; G1–G3 land in other worktrees, so none of these 31 tests has run against the real implementation (the layer-0 dates/columns were smoke-verified against `holidays` v0.110 and the committed examples only).
2. The gantt slot's exact cell positions depend on the 3-cell reserve the implementers choose; the tests assert the slot's TEXT (`IN ` / `·  `) at the label column, not its width, so they stay stable against the width arithmetic (R-E3-4).
3. The dialog hints are read from the screen's `Label` plain-text (the graph pins a hint Label); if an implementer rendered the hint as a `Static` instead, TC-5622/5623/5627/5632 and AT-5421/5422 would need the widget query widened.
