# E4 hand-back — incG2 tester (batch 2026-12-17-batch-03)

Tester: Claude (Opus 5.5), BASE worktree `taskboard-wt/g2-test` (incG1 merged, no incG2
implementation seen). No git state changed; nothing under `taskboard/` written; every python
run with `HOME=$(mktemp -d)`; no clipboard (`no_clipboard` recorders) and no network
(`nothing_sent`) touched; only the two new test files and the law guards were run.

## Written

- `.dev-flow/2026-12-17-batch-03/incG2/02-test-cases-G2.md` — 211 case rows over the 45
  requirements (one per threshold alternative), gaps G-1..G-11.
- `tests/entries_fixture.py` (shared seams; reads every expected value from `examples.json` and
  every input line/selection/fixture from `compute_examples.py` by `ast`), `tests/test_entries.py`
  (52 nodes, layer 0), `tests/test_entries_app.py` (53 nodes, pilot) — 105 nodes. No existing
  test changed.

## trace_check (run from the repository root)

```
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md --tests tests --ids "HLR-571*" "LLR-571*"
trace_check: 45 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
exit=0

$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md --tests tests --ids US-5702 HLR-571 LLR-571 AT-571 "TC-63[4-8]"
trace_check: no active requirement matches --ids US-5702 HLR-571 LLR-571 AT-571 TC-63[4-8]
exit=2
```

The brief's literal patterns are prefixes (fnmatch matches none of them); the wildcard run is
the one that covers the increment: 45/45 requirements, 0 gaps.

## RED on base — both files (102 failed, 3 passed, 0 errors at collection)

```
$ cd /home/javierg/github/taskboard-wt/g2-test   # BASE tree (no incG2 implementation)
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/g2-test/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line tests/test_entries.py tests/test_entries_app.py | grep -v "^FAILED"   # the per-node summary lines dropped for length; every node's failure line is kept
.FFFFFFFF.FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF.FFFFFFFFFFFFFF [ 68%]
FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF                                        [100%]
=================================== FAILURES ===================================
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: []
    assert 0 == 1
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/g2-test/tests/test_entries.py:222: AssertionError: []
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: ('import taskboard.entries, taskboard.strip', 'Traceback (most recent call last):
        File "<string>", line 1, in <module>
          import taskboard.entries, taskboard.strip
      ModuleNotFoundError: No module named \'taskboard.entries\'
      ')
    assert 1 == 0
     +  where 1 = CompletedProcess(args=['/home/javierg/github/taskboard/.venv/bin/python', '-c', 'import taskboard.entries, taskboard.s...<module>\n    import taskboard.entries, taskboard.strip\nModuleNotFoundError: No module named \'taskboard.entries\'\n').returncode
/home/javierg/github/taskboard-wt/g2-test/tests/test_entries.py:269: AssertionError: ('import taskboard.entries, taskboard.strip', 'Traceback (most recent call last):
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   AssertionError: taskboard.strip.echo_entry does not exist
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:56: AssertionError: taskboard.strip.echo_entry does not exist
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: assert 'E Entry' in ' ? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4 Kanban  5 Focus  6 Chains  7 Flow  8 Standup  9 People  0 Setup  ↵ Details  a Add  e Edit  del Del  d Due  L Link  O  ⇥  H  ↓  ↑'
     +  where 'E Entry' = ex('key_token')
     +  and   ' ? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4 Kanban  5 Focus  6 Chains  7 Flow  8 Standup  9 People  0 Setup  ↵ Details  a Add  e Edit  del Del  d Due  L Link  O  ⇥  H  ↓  ↑' = painted(TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'dark', 'focus'}), KeyBar(id='keybar'))
/home/javierg/github/taskboard-wt/g2-test/tests/test_entries_app.py:180: AssertionError: assert 'E Entry' in ' ? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4 Kanban  5 Focus  6 Chains  7 Flow  8 Standup  9 People  0 Setup  ↵ Details  a Add  e Edit  del Del  d Due  L Link  O  ⇥  H  ↓  ↑'
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   ModuleNotFoundError: No module named 'taskboard.entries'
<frozen importlib._bootstrap>:1335: ModuleNotFoundError: No module named 'taskboard.entries'
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
E   AssertionError: expected one WhenStrip, found 0
/home/javierg/github/taskboard-wt/g2-test/tests/entries_fixture.py:474: AssertionError: expected one WhenStrip, found 0
=========================== short test summary info ============================
102 failed, 3 passed in 15.17s
```

Reading the RED (card rule 5):
- RED on behaviour that exists on base: `E` does nothing (`expected one WhenStrip, found 0`, 39
  nodes), `KEYMAP` has no `E` row (`AssertionError: []`), the painted key bar has no `E Entry`.
- Import-level only (rule 5: proves nothing beyond absence): `taskboard.entries` missing (46),
  `strip.echo_entry` missing (14), the subprocess import-order test.
- The 3 passing on base are guards whose behaviour base already has: TC-6341 (a no-entry board
  keeps its bytes), TC-6352 (the shipped `clean_line` rows), TC-6349 (`E` over home/modal/
  capture/Added list opens nothing).

## Satisfiability and negative controls (throwaway probe, outside the repo)

A throwaway mirror of the contract (`/tmp/g2probe/probe_entries.py`, `probe_plugin.py`,
injected with `-p probe_plugin`; nothing in the repo) passes 104/105 nodes; the one failure is
the subprocess import-order test, which only a real `taskboard/entries.py` can satisfy. Seven
of the requirements' NCs injected into the probe are each caught: silent days ignoring
`last_note` (TC-6346, TC-6361), `stage_blocked` without the membership check (TC-6347), the
default follow-up in calendar days (TC-6360 and 5 more), the single-open-roadblock `r:`
fallback (TC-6363), two saves on a `t:` commit (TC-6372), no rollback on a failed save
(TC-6375 ×2), undo removing the last entry regardless (TC-6374).

## Law guards

- BASE: `test_markup_census.py test_markup_sites.py test_keymap.py test_readme.py
  test_colour_budget_app.py test_hygiene.py` → 73 passed (the new test files break none).
- With the `E` row injected (probe): 2 fail — `test_keymap.py::test_the_readme_keybinding_table_matches_the_seat`
  ("E (Entry) is bound but the README never mentions it": E3-G2-20, the implementation pass) and
  `test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words`
  (`KEYBAR_BASE`, not named by §9). Computed from the merged `KEYMAP` plus the `E` row:
  - gantt 80 primary: `?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  E  e  del  d  L  O  C  #  H +2`
    (was `… H  ↓  ↑`: the arrows overflow — the first time a key, not a word, leaves this bar)
  - gantt 118 more: `?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  E  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  w  W  m +10`
  - incS3 swimlanes 116 primary: `? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3  4  5  6  7  8  9  0  ↵  a  E  e  del  d  L  O  ⇥  H  ↓  ↑`
  - incS3 swimlanes 116 more: `?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  E  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  w  W +7`
  - `len(KEYMAP)` 70 → 71.

## Open gaps (one line each)

- G-1 LLR-5713.6/3: Windows Terminal delivery has no pytest evidence; §8's source record stands, a manual Windows check is the only full proof.
- G-2 E3-G2-16: `E` in the `setup` view is undecided; no test.
- G-3 E3-G2-17: per-kind token grammar (`t: … next <day>`, `r: … @owner`) undecided; no test.
- G-4 E3-G2-14: `stage_sel` reset on `switch_board` is incG3's; no test here.
- G-5 E3-G2-12: `echo.roadblock_default_with_holiday` is an f-string in the examples script, not its `echo_entry`; tests compare to it as written.
- G-6 E3-G2-15: the graph's `_on_entry_cancelled` is not asserted; only `esc` closes unchanged.
- G-7 R-E3-7: `E` on another board's lens row has no requirement; no test.
- G-8 KEYMAP ripple not named by §9: law guard `test_colour_budget_app.py` TC-203 `KEYBAR_BASE` (values above; the gantt-80 arrows overflow needs a ruling), `test_quick_add.py` TC-6175 (`len(KEYMAP) == 70`, key-bar snapshots), possibly `test_project_order_app.py:1170`; §9's own `test_status_line.py` needs incS3's `keybar`/`bindings` regenerated on the implemented tree. Left unchanged (not named by §9 or a ruling).
- G-9 E3-G2-20: the README row for `E` is the implementation pass's.
- G-10 E3-G2-10: LLR-5712.1/5 tests "latest follow-up = latest `at`, ties by stored order"; the requirement text does not pin it and the mirror takes the last stored — conductor to confirm.
- G-11: in the running app "no selection" exists only on a board with no visible task (`_select_first`); the pilot no-selection cases use such boards.
