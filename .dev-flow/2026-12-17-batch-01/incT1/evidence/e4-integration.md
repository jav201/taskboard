# E4 integration — incT1 (batch 2026-12-17-batch-01)

Worktree `/home/javierg/github/taskboard-wt/t1-integ`, HEAD `2f57381`, increment base `806b9da`.
Changed by the integrator: `tests/test_project_tags.py`, `tests/test_project_tags_app.py` only.
No requirement, source file, or git state was changed. Every test run used a throwaway HOME and
no clipboard/network.

## Failures classified and fixed

### 1. `tests/test_project_tags.py::test_TC_5901_stored_shape_and_round_trip`
- Cause: the round-trip arm wrote a minimal raw project dict (`id`, `name`, `color`, `status`
  only) and expected `Board.load(path).save()` to be byte-identical. The shipped `Board.save()`
  canonicalises a project (key order, `archived`, `pinned`, `start_date`, `due_date`) even with
  no tags, so this fixture could never round-trip byte-identically on the base or worktree. The
  impl-only difference (`tags` handling) was not the cause.
- Side: test (fixture was not in saved/canonical form).
- Requirement: HLR-5601 / LLR-5601.1 / I-T1-2 ("a board with no tags loads and saves
  byte-identical", and no `tags` key written).
- Fix: `tests/test_project_tags.py:116-122` builds the no-tag board through
  `Board([...]).save()` (canonical fixture), asserts `"tags"` is absent from those bytes, then
  asserts the load→save round-trip is byte-identical. Assertion kept (and the absence of `tags`
  is now explicit).

### 2. `tests/test_project_tags_app.py::test_AT_5604_team_json_project_tags`
- Cause: `team.json` has project `p3` named `Synced Existing`; the board has existing project
  `p3` named `Existing`. Shipped `TeamState.apply_config_to_board` copies `name` (among the
  unchanged fields `name,color,status,start_date,due_date,archived`) onto the existing project,
  so it is listed as `Synced Existing`; the test looked up `Existing` and raised
  `ValueError: list.index(x): x not in list`. Tags were correctly kept (`old`).
- Side: test (expected the pre-sync name; sync field list is shipped and outside incT1's slice).
- Requirement: HLR-5603 / LLR-5603.7 / AT-5604 (existing project keeps its own tags against a
  synced entry of the same id).
- Fix: `tests/test_project_tags_app.py:386-391` looks up `Synced Existing` with prefill `old`,
  with a comment noting the shipped sync copies the name. The `old` prefill assertion is
  unchanged.

## Final pytest run (full touched set + law guards)

```
$ cd /home/javierg/github/taskboard-wt/t1-integ
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print('taskboard', taskboard.__file__)"
taskboard /home/javierg/github/taskboard-wt/t1-integ/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_project_tags.py tests/test_project_tags_app.py tests/test_team_sync.py tests/test_boards_home.py tests/test_edit_window.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
........................................................................ [ 32%]
........................................................................ [ 64%]
........................................................................ [ 96%]
........                                                                 [100%]
224 passed in 226.79s (0:03:46)
```

Targeted re-run after the two edits:

```
taskboard /home/javierg/github/taskboard-wt/t1-integ/taskboard/__init__.py
24 passed in 1.84s
```

## trace_check output

Run from the repository root (`/home/javierg/github/taskboard-wt/t1-integ`):

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md --base 806b9da --src taskboard
CASE   HLR-404 has no test case HLR-404/<n>
CASE   LLR-2102.1 has no test case LLR-2102.1/<n>
CASE   LLR-404.1 has no test case LLR-404.1/<n>
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md
trace_check: 1 US, 47 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
exit=1
```

US, TEST and SLICE report 0 gaps. EVID is expected before E5. The three CASE lines are findings
below.

## Findings for the conductor

1. **CASE gaps on amended canon ids** — `trace_check.py` parses the
   "Amended or superseded canon requirements" table in `01-requirements.md:649-651` as active
   definitions `HLR-404`, `LLR-404.1`, `LLR-2102.1`, but `02-test-cases-T1.md` has no
   `<id>/<n>` case rows for them. Their behaviour is exercised by the incT1 TCs
   (TC-5601/5901 for the stored shape, TC-5913/5932/5933 for `Project.from_dict`/team.json);
   the tester's `--ids "HLR-560*" "LLR-560*" ...` run excluded these ids. Needs a decision:
   case rows in `02-test-cases-T1.md` or trace_check treatment; not changed here.
2. **EVID gap** expected before E5 (`04-validation.md` not yet written).
3. **Shipped `team_sync.apply_config_to_board` copies `name`** from `team.json` onto an
   existing project; only `tags` is left untouched per LLR-5603.7 and the unchanged field list
   in R-E1-1. The AT-5604 test now reflects that; no source change requested.

## For the next workers

- `Board.load(path).save()` canonicalises project dicts even with no tags; byte-identical
  fixtures must be saved once first.
- `team_sync.apply_config_to_board` copies `name` (shipped) and leaves `tags`; existing synced
  projects can change display name.
- Full `trace_check` (no `--ids`) catches CASE gaps on amended canon ids that the tester's
  filtered run misses.
