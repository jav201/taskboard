# Validation — incR0b, the 80×24 flaws and the tray's working days (batch 2026-12-18-batch-02, US-5901)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. Windows CI, the owner's manual Windows pass and the batch-end full battery are pending
(below).
- **Scope:** HLR-5907..HLR-5909 and HLR-5960..HLR-5961, 5 HLR + 29 LLR + 5 AT = 39 requirements
  (34 HLR/LLR for the trace).
  - Batch 8's three 80×24 notes: a 2-day stage drawn in one cell as `┣┫` (also the Plan's lone
    `╴`); the deadline chip whole under 100 columns (no `deadli…`); the help's Legend column whole
    at 80×24 (the columns stack).
  - R-OWN-9-2: a roadblock's days without follow-up count working days on its own board's
    calendar, written `<N>wd silent` (`0wd silent` is valid). The stage gantt and the LOG blocks
    show the same count.
  - Files: `views.py`, `plan_view.py`, `modals.py`, `tray.py` (at the cap of 4).
- **E3:** R0's review (`../incR0/e3-review.md`) held 0 BLOCKER, 8 MAJOR, 12 MINOR. R0b's share is
  6 MAJOR (E3-R0-1, shared with R0a; E3-R0-2, -3, -4, -7, -8) and 3 MINOR, all applied
  (`e3-corrections.md`). Rulings: R-OWN-9-2, R-E1-B9-1, R-E3-B9-3 (working days; amends
  LLR-5810.3 and LLR-5810.7), R-E3-B9-4 (the one-cell form only where one stage owns the row).
  Accepted: the stage gantt's follow-up cell grows from 19 to 21 cells under 100 columns, so
  `5wd` is never cut (LLR-5961.3).
- **E4:** GREEN at the R0a+R0b+R1 integration with no product change for R0b. The tester's
  findings were ruled before the merge (R-E4-B9-10): the 21-cell cell applies to every OPEN
  ROADBLOCKS row, followed or silent; AT-5961 on a board whose log starts at the roadblock;
  `wd.board_holiday` written into `examples.json` by the script, never typed.
- **E5:** `../e5-review-r0r1.md`: OK to advance, 0 BLOCKER, 0 MAJOR. R0b's MINORs, E5-B9-4 (the
  help modal re-types the milestone-class legend suffix) and E5-B9-5 (dead or defensive code,
  shared with R1), go to backlog B9-6. No E5 fix touched R0b's files; its suites re-ran GREEN
  after the E5 fix pass (group g5).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 tester RED on base | `b59f502` + R0b's tests, worktree `r0b-test` (committed `ea2125a`) | the three new files: 48 failed, 4 passed (the 4 are preservation arms); the re-baselined batch-7/8 tests RED on base, each naming its ruling; law guards on base 83 passed | `evidence/e4-test-red-base-new.txt`, `evidence/e4-test-red-base-rebaselines.txt`, `evidence/e4-test-law-guards-base.txt` |
| E4 tester GREEN on a mirror | the E3 examples' rules patched into the base in `/tmp` (not the implementation) | 282 passed, 2 skipped; 82 passed; 63 passed | `evidence/e4-test-green-mirror.txt`, `evidence/e4-test-validation-mirror-a.py.txt`, `evidence/e4-test-validation-mirror-b.py.txt` |
| E4 tester trace | the same | 34 active requirements, CASE and TEST, 0 gaps | `evidence/e4-test-trace-check.txt` |
| E4 implementation | `b59f502` + the four files (committed `e1b3941`) | 91 examples held, 0 did not hold; 0.014 ms per roadblock (bound 1 ms); the implementer's runs of the shipped suites that draw these rows | `evidence/check_examples.out`, `evidence/check_examples.py`, `evidence/existing/`, `evidence/shadow/` |
| E4 GREEN, R0a+R0b+R1 integrated | `80296f3` + the integrator's edits (committed `3783606`) | 73 files: 2,924 passed, 7 skipped, 1 failed (AT-4656, pre-existing); conductor re-run 1,028 passed, 4 skipped | `../evidence/e4-integ-r0r1.md`, `../evidence/e4-integ-r0r1-runs.txt`, `../evidence/e4-conductor-rerun-r0r1.txt` |
| E4 mutants, first pass | scratch copies of `3783606` | R0b: 29 mutants, 27 killed, 2 survived (LLR-5909.5, LLR-5960.8) | `../evidence/e4-mutants-b9.md`, `../evidence/e4-mutants-b9.json` |
| E4 mutfix (R-E4-B9-11/12) | branch `e4/mutfix-b9` from `3b80702` (committed `dbcfb91`) | LLR-5960.8 killed by `test_tc_7067_recount_with_the_panel_open`; LLR-5909.5 killed under TC-7038 and AT-5909 (not equivalent; R-E4-B9-11's "equivalent" withdrawn by R-E4-B9-12) | `../evidence/e4-mutfix-b9.md`, `../evidence/e4-mutants-b9-rerun.json` |
| E5 review | `dbcfb91` (branch `e5/review-b9`) | 0 BLOCKER, 0 MAJOR, 5 MINOR (2 touch R0b); OK to advance | `../e5-review-r0r1.md`, `../00-e5-rulings.md` |
| E5 fix pass (other increments) | worktree `e5fix-b9` at `3fa1ed4` (committed `09a2e4a`) | g5 (`test_stage_one_cell`, `test_r0_80x24_app`, `test_roadblock_workdays`, the palette files, FLOW, report): 297 passed, 1 skipped; law guards 103 passed | `../evidence/e5-fixes.md` |
| captures | real app in kitty and SVG, written at this batch end by another worker | the one-cell stage, the deadline chip and the stacked help at 80×24; `wd silent` in the tray | evidence/captures/INDEX.md (written at the batch end; named outside backticks, so trace_check's EVID does not count it until committed) |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

**Mutant score: 29/29 killed** (first pass 27/29). LLR-5909.5 first survived because the runner
gave it TC-7042's selection (the data guard: every Example at most 69 cells). At 80×24 in the
chainmap the Example line, not the Legend, forces the stack, and the same edit fails
`test_tc_7038_stacked_when_narrow[80x24]` and `test_at_5909_the_legend_column`. Every R0b anchor
matches once on HEAD (checked with the runner's own anchor rule).

## Not run

- **Windows.** CI (`windows-latest`) has not run this branch. The glyphs `┣┫` and the stacked help
  were not seen in Windows Terminal; that is a row of the owner's Windows pass.
- **The real terminal** is the capture worker's (kitty next to the SVG, evidence/captures/INDEX.md).
- **The full battery.** Only the touched suites and the law guards ran. One full battery runs at
  the batch end.

## Open for the batch end

- **B9-2, the owner's question:** the open age `since…·Nd`, the `strip.py` echo and the RETRO
  facts still count calendar days. His choice («Hábiles en ambos») named the tray and the
  postmortem; full working-day consistency is offered to him.
- **B9-3 (backlog):** in the lens, another board's roadblock is counted on the open board's
  calendar. The fix needs `lens.py`, a fifth file.
- **Canon fold, done at the batch end** (evidence/batch-end-canon-report.md):
  - R0b's 35 rows are added, US-5960 included.
  - 11 canon rows are amended in place, among them LLR-5810.3 and LLR-5810.7 in working days
    (R-E3-B9-3), and LLR-5841.2, LLR-5722.2 and LLR-5722.3.
  - The mutfix test has its case row, LLR-5960.8/2.
- **Backlog:** B9-6 (E5-B9-4, E5-B9-5).

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-02/incR0b/01-requirements.md" --base 6c7221d --src taskboard
SLICE  taskboard/__main__.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/boards.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/history.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/plan.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/postmortem.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/postmortem_view.py changed since 6c7221d and no requirement file names it
SLICE  taskboard/report_workspace.py changed since 6c7221d and no requirement file names it
trace_check: 2 US, 34 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 7 gap(s)
```

The 7 SLICE lines name files of sibling increments, changed since `6c7221d` and named by their own requirement files. They are not incR0b gaps:
- `__main__.py`: R3b (`postmortem=False` at the CLI, R-E3-B9-22; E5-B9-10);
- `boards.py`: R1 (moves between boards);
- `history.py`: R1;
- `plan.py`: R2 (`plan.stage_days` public);
- `postmortem.py`: R2;
- `postmortem_view.py`: R3a;
- `report_workspace.py`: R3b.

The run over the six increments' requirement files together, at the batch base:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-18-batch-02/inc{R0a,R0b,R1,R2,R3a,R3b}/01-requirements.md --base 6c7221d --src taskboard
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```

The glob `inc*/01-requirements.md` also matches `incR0/` and `incR3/`, the pointer files of the two E3 splits, which define no requirement and have no `04-validation.md`; so the six files are listed.
