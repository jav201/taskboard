# E4 integration — incT2 (kanban project order)

Worktree: `/home/javierg/github/taskboard-wt/t2-integ` (HEAD `b36e96c`; base `806b9da`).
No git state changed. No requirement or source file changed; both failures were test defects in
the increment's own tests.

## Failures classified and fixed

1. `tests/test_project_order.py::test_TC_5964_the_readme_documents_both_seat_spellings`
   - Cause: the test split the README on the bare substring `"## Kanban"`, which matched the
     first occurrence inside the earlier `### Kanban View (...)` heading (line 39) instead of the
     `## Kanban` section (line 284). The extracted slice was the screenshot blurb, so the
     project/K/J prose check looked in the wrong section; the README row (line 177) and the
     `## Kanban` prose (lines 289–292) are correct.
   - Side: test. Requirement: LLR-5617.4 (HLR-5617).
   - Fix: `tests/test_project_order.py:247` — split on `"\n## Kanban\n"` (exact heading) instead
     of `"## Kanban"`. Assertion unchanged (not weakened).

2. `tests/test_project_order_app.py::test_TC_5956_undo_restores_archived_places`
   - Cause: the test presses `K` once (order becomes `orders.app_up`) and then `u`, but asserted
     `undo.one_undo`. `undo.one_undo` is `undo.after_first` (`["p-app","p-portal","p-old",
     "p-ingest","p-infra"]`), the state after the first of two moves in the two-move undo
     scenario (LLR-5615.1); it equals the moved order here. A single `u` after one move must
     restore the recorded pre-move order `undo.initial` (`["p-portal","p-app","p-old",
     "p-ingest","p-infra"]`, `p-old` still at index 2). The code did exactly that.
   - Side: test. Requirement: LLR-5615.2 (HLR-5615).
   - Fix: `tests/test_project_order_app.py:338` and `:340` — expect `ex["undo"]["initial"]` for
     both the in-memory order and the reloaded board file. Archived-position assertion unchanged.

## GREEN transcript (touched set + law guards)

Package printed before pytest:
```
/home/javierg/github/taskboard-wt/t2-integ/taskboard/__init__.py
```

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_project_order.py tests/test_project_order_app.py tests/test_present_all.py \
  tests/test_kanban_readable.py tests/test_band_shed.py tests/test_kanban_milestones.py \
  tests/test_project_finish.py tests/test_markup_census.py tests/test_markup_sites.py \
  tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
```

Summary:
```
........................................................................ [ 14%]
........................................................................ [ 29%]
........................................................................ [ 44%]
........................................................................ [ 59%]
........................................................................ [ 74%]
........................................................................ [ 89%]
.....................................................                    [100%]
485 passed in 245.77s (0:04:05)
```

## trace_check transcript

From the repository root:
```
python /home/javierg/.claude/skills/dev-flow/trace_check.py \
  --req .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md \
  --base 806b9da --src taskboard
```

Output:
```
CASE   HLR-104 has no test case HLR-104/<n>
CASE   HLR-109 has no test case HLR-109/<n>
CASE   HLR-1103 has no test case HLR-1103/<n>
CASE   HLR-1603 has no test case HLR-1603/<n>
CASE   HLR-2102 has no test case HLR-2102/<n>
CASE   HLR-2105 has no test case HLR-2105/<n>
CASE   HLR-2202 has no test case HLR-2202/<n>
CASE   HLR-2304 has no test case HLR-2304/<n>
CASE   HLR-3005 has no test case HLR-3005/<n>
CASE   HLR-305 has no test case HLR-305/<n>
CASE   HLR-308 has no test case HLR-308/<n>
CASE   HLR-3105 has no test case HLR-3105/<n>
CASE   HLR-603 has no test case HLR-603/<n>
TEST   HLR-3005 is named by no file under tests, and neither is a TC/AT id it lists
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md
trace_check: 1 US, 57 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 15 gap(s)
```
(Exit 1.) No SLICE gap. The EVID line is the expected pre-E5 line. The other 14 lines are
findings for the conductor (below).

## Findings for the conductor

- Requirement-file/parser mismatch (14 non-EVID gap lines, not code/test gaps): the §8
  "Amended or superseded canon requirements" table rows begin with `| HLR-NNNN | amended
  (active) | ...`, so `trace_check.py`'s `DEF_RE` treats all 13 amended canon HLRs
  (HLR-104, 109, 1103, 1603, 2102, 2105, 2202, 2304, 3005, 305, 308, 3105, 603) as active
  requirements of this increment. They are pre-existing canon requirements amended here, not
  newly specified ones with `HLR-<id>/<n>` case rows in `02-test-cases-T2.md`; hence the 13
  CASE lines. `HLR-3005` additionally lists no TC/AT id in §8 and no test file names it, hence
  the one TEST line. These are not fixed here because requirements are not the integrator's
  to edit. Suggested conductor fix: mark those §8 rows/format so `trace_check` does not count
  them as new active requirements (or add the pre-existing test ids/case rows in the
  requirements/case file).
- All 44 increment requirements (`HLR-561*`, `LLR-561*`, `AT-561*`, `TC-5941..5975`) pass and
  the tester's scoped `trace_check --ids ...` is 0 gaps; the 14 lines above are entirely the
  §8 amended-canon table rows.
- EVID: no `04-validation.md` yet — expected before E5.

## For the next workers

- README-splitting tests: split on `"\n## Kanban\n"` (exact heading), never `"## Kanban"` — `### Kanban View` matches first.
- Single-move then `u` restores `undo.initial`, not `undo.one_undo` (`one_undo` is the state after the first of two moves).
- Run `trace_check.py` without `--ids`; §8 amended-canon table rows surface as CASE/TEST gap lines for the conductor.
