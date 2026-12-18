# E4 mutant battery + canon case rows — incS1 (batch 2026-12-17-batch-02)

Runner: `.dev-flow/2026-12-17-batch-02/incS1/evidence/mutant_runner.py` (filled from
`/home/javierg/.claude/skills/dev-flow/scripts/mutant_runner_template.py`).
Transcript: `.dev-flow/2026-12-17-batch-02/incS1/evidence/e4-incS1-mutants.txt`.
Pristine scratch tree at `/home/javierg/.hermes/cache/scratch/tmp.RorNkSsjpf` (never this worktree);
interpreter `/home/javierg/github/taskboard/.venv/bin/python`; every pytest process ran with HOME and
XDG dirs pointed at the scratch folder; per-mutant timeout 300 s.

Baseline on the pristine scratch tree: `tests/test_when_strip.py` GREEN (23 passed),
`tests/test_when_strip_app.py` GREEN (24 passed), `tests/test_week_shift_app.py` GREEN (3 passed).
All 46 anchors validated before the battery (0 ANCHOR-MISSING).

## Battery table

| mutant | target | test file | verdict |
|---|---|---|---|
| NC-HLR-5651 | TC_6101 | tests/test_when_strip_app.py | KILLED |
| NC-HLR-5652 | TC_6103 | tests/test_when_strip_app.py | KILLED |
| NC-HLR-5653 | TC_6108 | tests/test_when_strip.py | KILLED |
| NC-HLR-5654 | TC_6117 | tests/test_when_strip.py | KILLED |
| NC-HLR-5655 | TC_6119 | tests/test_when_strip_app.py | KILLED |
| NC-HLR-5656 | TC_6124 | tests/test_week_shift_app.py | KILLED |
| NC-HLR-5657 | TC_6127 | tests/test_when_strip_app.py | KILLED |
| NC-HLR-5658 | TC_6132 | tests/test_when_strip.py | KILLED |
| NC-HLR-5659 | TC_6137 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5651.1 | TC_6101 | tests/test_when_strip.py | KILLED |
| NC-LLR-5651.2 | TC_6102 | tests/test_when_strip.py | KILLED |
| NC-LLR-5652.1 | TC_6103 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5652.2 | TC_6104 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5652.3 | TC_6105 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5653.1 | TC_6106 | tests/test_when_strip.py | KILLED |
| NC-LLR-5653.2 | TC_6107 | tests/test_when_strip.py | KILLED |
| NC-LLR-5653.3 | TC_6108 | tests/test_when_strip.py | KILLED |
| NC-LLR-5653.4 | TC_6109 | tests/test_when_strip.py | KILLED |
| NC-LLR-5653.5 | TC_6110 | tests/test_when_strip.py | KILLED |
| NC-LLR-5653.6 | TC_6111 | tests/test_when_strip.py | KILLED |
| NC-LLR-5653.7 | TC_6112 | tests/test_when_strip.py | KILLED |
| NC-LLR-5654.1 | TC_6113 | tests/test_when_strip.py | KILLED |
| NC-LLR-5654.2 | TC_6114 | tests/test_when_strip.py | KILLED |
| NC-LLR-5654.3 | TC_6115 | tests/test_when_strip.py | KILLED |
| NC-LLR-5654.4 | TC_6116 | tests/test_when_strip.py | KILLED |
| NC-LLR-5654.5 | TC_6117 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5654.6 | TC_6118 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5655.1 | TC_6119 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5655.2 | TC_6120 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5655.3 | TC_6121 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5655.4 | TC_6122 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5655.5 | TC_6123 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5656.1 | TC_6124 | tests/test_week_shift_app.py | KILLED |
| NC-LLR-5656.2 | TC_6125 | tests/test_week_shift_app.py | KILLED |
| NC-LLR-5656.3 | TC_6126 | tests/test_week_shift_app.py | KILLED |
| NC-LLR-5657.1 | TC_6127 | tests/test_when_strip.py | KILLED |
| NC-LLR-5657.2 | TC_6128 | tests/test_when_strip.py | KILLED |
| NC-LLR-5657.3 | TC_6129 | tests/test_when_strip.py | KILLED |
| NC-LLR-5657.4 | TC_6130 | tests/test_when_strip.py | KILLED |
| NC-LLR-5657.5 | TC_6131 | tests/test_when_strip.py | KILLED |
| NC-LLR-5658.1 | TC_6132 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5659.1 | TC_6133 | tests/test_when_strip_app.py | SURVIVED |
| NC-LLR-5659.2 | TC_6134 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5659.3 | TC_6135 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5659.4 | TC_6136 | tests/test_when_strip_app.py | KILLED |
| NC-LLR-5659.5 | TC_6137 | tests/test_when_strip_app.py | KILLED |

Counts: `KILLED=45  SURVIVED=1  TIMEOUT=0  NO-TESTS=0  mutants=46`
(kill count 45/46).

## Findings

- **SURVIVED — NC-LLR-5659.1, target TC-6133 (tests/test_when_strip_app.py):** the mutant removed
  the `_when_strip` guard from `TaskboardApp.check_action` and made `WhenStripInput._on_key`
  return early for printable keys (the NC's "let the app's d/w/W bindings act while the Input has
  focus"). `test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action` stayed GREEN (1 passed,
  23 deselected): the input still received `dwW`, no app action fired, and the strip/board stayed
  unchanged. Not fixed per the protocol; reported for ruling (check whether this NC's mutant needs
  a different fault, e.g. an `enter`/`details` or focus-traversal mutation, or whether TC-6133
  needs an additional assertion that catches a seat binding firing).
- No TIMEOUT and no NO-TESTS findings.

## Case rows added for the amended/reused canon requirements

Added to `.dev-flow/2026-12-17-batch-02/incS1/02-test-cases-S1.md`:

| case | example id | test name | full or partial |
|---|---|---|---|
| HLR-1103/1 | `echo.direct_due_today.plan` | `test_TC_6120_LLR_5655_2_enter_direct_today_due_and_start` | full |
| HLR-1103/2 | `toasts.clear_due` | `test_TC_6121_LLR_5655_3_enter_clear_due_and_start` | full |
| HLR-1103/3 | `AT-1103` | `test_AT_1103_undo_names_the_single_task` | full |
| HLR-5015/1 | `echo.due_fri.text` | `test_TC_6115_LLR_5654_3_ends_clause` | full |
| HLR-5015/2 | `echo.due_clear.text` | `test_TC_6115_LLR_5654_3_ends_clause` | full |
| HLR-5015/3 | `AT-5014` | `test_AT_5014_the_toast_through_keys` | full |
| HLR-5122/1 | `week.week_later.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| HLR-5122/2 | `AT-5121` | `test_AT_5121_the_keys_move_by_working_days` | full |
| HLR-604/1 | `echo.due_fri.moved` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| HLR-604/2 | `week.week_later.moved` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |
| HLR-604/3 | `week.week_earlier.moved` | `test_TC_6125_LLR_5656_2_W_moves_earlier_through_cascade` | full |
| LLR-604.2/1 | `toasts.due_fri_118` | `test_TC_6119_LLR_5655_1_enter_commits_cascade_due_and_start` | full |
| LLR-604.2/2 | `week.week_later.toast_118` | `test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade` | full |

These map the canon clauses to existing incS1 tests (and the shipped single-task undo / toast /
working-day tests) that verify them; no new test was needed.

## Final trace_check output

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md --base f33718e --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md
trace_check: 1 US, 51 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

Only the expected EVID line remains.
