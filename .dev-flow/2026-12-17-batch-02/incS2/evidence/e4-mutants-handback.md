# E4 mutant battery + canon case rows — incS2 (batch 2026-12-17-batch-02)

Runner: `.dev-flow/2026-12-17-batch-02/incS2/evidence/mutant_runner.py` (filled from
`/home/javierg/.claude/skills/dev-flow/scripts/mutant_runner_template.py`).
Transcript: `.dev-flow/2026-12-17-batch-02/incS2/evidence/e4-incS2-mutants.txt`.
Pristine scratch tree at `/home/javierg/.hermes/cache/scratch/e4-incS2-mut2-qdSaLY` (never this
worktree); interpreter `/home/javierg/github/taskboard/.venv/bin/python`; every pytest process
ran with HOME and XDG dirs pointed at the scratch folder; per-mutant timeout 300 s.

All 45 anchors validated against the pristine files before the battery (0 ANCHOR-MISSING).
Baseline on the pristine scratch tree: `tests/test_quick_add.py` GREEN (46 passed in 138.93 s).

## Battery table

| mutant | target | test file | verdict |
|---|---|---|---|
| NC-HLR-5661 | TC_6141 | tests/test_quick_add.py | KILLED |
| NC-HLR-5662 | TC_6148 | tests/test_quick_add.py | KILLED |
| NC-HLR-5663 | TC_6151 | tests/test_quick_add.py | KILLED |
| NC-HLR-5664 | TC_6154 | tests/test_quick_add.py | KILLED |
| NC-HLR-5665 | TC_6157 | tests/test_quick_add.py | KILLED |
| NC-HLR-5666 | TC_6159 | tests/test_quick_add.py | KILLED |
| NC-HLR-5667 | TC_6164 | tests/test_quick_add.py | KILLED |
| NC-HLR-5668 | TC_6167 | tests/test_quick_add.py | KILLED |
| NC-HLR-5669 | TC_6173 | tests/test_quick_add.py | KILLED |
| NC-LLR-5661.1 | TC_6141 | tests/test_quick_add.py | KILLED |
| NC-LLR-5661.2 | TC_6142 | tests/test_quick_add.py | KILLED |
| NC-LLR-5661.3 | TC_6143 | tests/test_quick_add.py | KILLED |
| NC-LLR-5661.4 | TC_6144 | tests/test_quick_add.py | KILLED |
| NC-LLR-5662.1 | TC_6145 | tests/test_quick_add.py | KILLED |
| NC-LLR-5662.2 | TC_6146 | tests/test_quick_add.py | KILLED |
| NC-LLR-5662.3 | TC_6147 | tests/test_quick_add.py | KILLED |
| NC-LLR-5662.4 | TC_6148 | tests/test_quick_add.py | KILLED |
| NC-LLR-5663.1 | TC_6149 | tests/test_quick_add.py | KILLED |
| NC-LLR-5663.2 | TC_6150 | tests/test_quick_add.py | KILLED |
| NC-LLR-5663.3 | TC_6151 | tests/test_quick_add.py | KILLED |
| NC-LLR-5663.4 | TC_6152 | tests/test_quick_add.py | KILLED |
| NC-LLR-5663.5 | TC_6176 | tests/test_quick_add.py | KILLED |
| NC-LLR-5664.1 | TC_6153 | tests/test_quick_add.py | KILLED |
| NC-LLR-5664.2 | TC_6154 | tests/test_quick_add.py | KILLED |
| NC-LLR-5664.3 | TC_6155 | tests/test_quick_add.py | KILLED |
| NC-LLR-5664.4 | TC_6156 | tests/test_quick_add.py | KILLED |
| NC-LLR-5665.1 | TC_6157 | tests/test_quick_add.py | KILLED |
| NC-LLR-5665.2 | TC_6158 | tests/test_quick_add.py | KILLED |
| NC-LLR-5666.1 | TC_6159 | tests/test_quick_add.py | KILLED |
| NC-LLR-5666.2 | TC_6160 | tests/test_quick_add.py | KILLED |
| NC-LLR-5666.3 | TC_6161 | tests/test_quick_add.py | KILLED |
| NC-LLR-5666.4 | TC_6162 | tests/test_quick_add.py | KILLED |
| NC-LLR-5666.5 | TC_6163 | tests/test_quick_add.py | KILLED |
| NC-LLR-5667.1 | TC_6164 | tests/test_quick_add.py | KILLED |
| NC-LLR-5667.2 | TC_6165 | tests/test_quick_add.py | KILLED |
| NC-LLR-5667.3 | TC_6166 | tests/test_quick_add.py | KILLED |
| NC-LLR-5668.1 | TC_6167 | tests/test_quick_add.py | KILLED |
| NC-LLR-5668.2 | TC_6168 | tests/test_quick_add.py | KILLED |
| NC-LLR-5668.3 | TC_6169 | tests/test_quick_add.py | KILLED |
| NC-LLR-5668.4 | TC_6170 | tests/test_quick_add.py | KILLED |
| NC-LLR-5668.5 | TC_6171 | tests/test_quick_add.py | KILLED |
| NC-LLR-5669.1 | TC_6172 | tests/test_quick_add.py | KILLED |
| NC-LLR-5669.2 | TC_6173 | tests/test_quick_add.py | KILLED |
| NC-LLR-5669.3 | TC_6174 | tests/test_quick_add.py | KILLED |
| NC-LLR-5669.4 | TC_6175 | tests/test_quick_add.py | KILLED |

Counts: `KILLED=45  SURVIVED=0  TIMEOUT=0  NO-TESTS=0  mutants=45`
(kill count 45/45).

## Findings

- No SURVIVED, no TIMEOUT and no NO-TESTS verdicts; every target test went RED on its mutant
  and GREEN on the pristine scratch tree.
- First-pass baseline found 3 stale outcome-toast assertions in `tests/test_quick_add.py`
  (`TC-6156`, `TC-6165`, `AT-5667`) after this integrated worktree's incS3 merge moved
  `_outcome` to the `say_outcome` status line: they failed on `_notice(...)` with no
  notification. Updated those assertions to read `#statusline` (added `_status(app)` helper)
  so the pristine baseline is GREEN; the mutant targets still fail on their own mutation
  assertions (`_assert_outcome` / board/file checks).
- Added `test_LLR_2503_2_tab_modal_keeps_the_people_directory` in `tests/test_quick_add.py`
  (temp HOME via the suite seam; lazy `taskboard.strip` access) to verify the amended
  LLR-2503.2 clause that `TaskModal` opened from the add strip's `⇥` receives `self.people`.
- Scope note: this worktree's HEAD includes the merged incS3 `taskboard/ribbon.py` change;
  incS2 requirements scope now names `taskboard/ribbon.py` as an incS3 file outside incS2 so
  the SLICE check does not attribute it to incS2. No incS2 source file was edited for the
  battery (all mutations ran only in the scratch tree).

## Case rows added for the amended canon requirements

Added to `.dev-flow/2026-12-17-batch-02/incS2/02-test-cases-S2.md` (the existing
`LLR-4301.2/1` and `LLR-2503.2/1` rows from integration remain):

| case | example id | test name | full or partial |
|---|---|---|---|
| LLR-4301.2/2 | `TC-4302` | `test_TC_4302_a_task_added_in_the_editor_is_stamped` | full |
| LLR-2503.2/2 | `AT-2503` | `test_AT_2503_at_an_enter_writes_the_handle_and_the_preview_the_name` | full |
| LLR-2503.2/3 | `task_defaults`, `prefill` | `test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line` | full |
| LLR-2503.2/4 | `people directory` | `test_LLR_2503_2_tab_modal_keeps_the_people_directory` | full |

These map the amended clauses (created stamp through the editor, TaskModal optional prefill
keywords / defaults, people passed for `e` and the add strip's `⇥`) to the tests that verify
them.

## Final trace_check output

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md --base 0b09a31 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md
trace_check: 1 US, 56 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

Only the expected EVID line remains (exit 1).
