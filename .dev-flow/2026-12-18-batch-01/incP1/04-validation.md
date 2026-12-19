# Validation — incP1, the Plan engine (batch 2026-12-18-batch-01, US-P1-1..4)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. The Windows timing check (R-E4-B8-12) is pending on CI.
- E3: 0 BLOCKER, 5 MAJOR, 10 MINOR (`e3-review.md`), 15/15 applied (`e3-corrections.md`): the
  trailing `~` escape (R-OWN-8-1), records as stored dicts, hostile stored dates clamped or skipped
  (R-E3-B8-7), bounded searches (R-E3-B8-6: a bisection over at most 520 working days), and the
  line helpers `with_size`/`with_solo` that P2 calls (R-E3-B8-5).
- E4: GREEN at the P0+P1 integration with no change to `plan.py` or `models.py`. The tester's
  oracle check called LLR-5822.3's control equivalent (R-E4-B8-11); the battery killed it with
  TC-6728, and the ruling was withdrawn (R-E4-B8-19).
- E5: 0 MAJOR. Two MINORs raised to fix-now, done test first: E5-B8-3 (`with_solo(line, False)`
  never changes a line's kind, LLR-5820.14 amended) and P1's share of E5-B8-6 (`read_plan` decides
  the kind through the one `_kind`, new LLR-5820.15).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base (tester) | `9cf0f6c` + the P1 tests | 142 failed, 8 passed (`taskboard.plan` absent; `Stage.solo` absent) | `evidence/e4-tester-red-base.txt` |
| E4 oracle check (tester) | a throwaway stand-in: base + the examples' mirror as `plan.py` | 150 passed on the stand-in; 76 one-place mutants, 75 RED, 1 called equivalent (withdrawn later, R-E4-B8-19); `schedule_late` 48.3 ms against 200 ms | `evidence/e4-tester-oracle-check.txt` |
| E4 tester trace | the P1 tests | 81 active requirements, CASE and TEST, 0 gaps | `evidence/e4-tester-trace-check.txt` |
| E4 implementation | `9cf0f6c` + `plan.py`, `models.py` (committed `e5705eb`) | the examples re-run with `taskboard.plan` in place of the mirror equal the oracle; the diff holds only the base-tree loader facts the new `solo` key changes; `read_plan` on 100,000 lines 0.172 s (limit 1.0); `schedule` 32 steps, 200 slots 0.022 s (limit 0.2); one keystroke (32 `size_of` × 5,000 finished stages + `schedule`) 0.026 s (limit 0.05); existing suites 178 passed, 1 failed (`test_english` on `plan.STOP_WORDS`, exempted at integration per the E1 law-guard ruling) | `evidence/examples-diff.txt`, `evidence/examples.plan.json`, `evidence/run_with_plan.py`, `evidence/e4-timing.txt`, `evidence/time_plan.py`, `evidence/e4-existing-tests.txt`, `evidence/e4-english.txt` |
| E4 GREEN, P0+P1 integrated | `ecfb236` + edits (committed `2f76bed`) | P1's four new files 141 passed; whole integration 1,638 passed, 4 skipped; conductor re-run 777 passed, 1 skipped | `../evidence/e4-integ-p0p1.md`, `../evidence/e4-conductor-rerun-p0p1.txt` |
| E4 GREEN after P2+P3 | `54b9d6b` + mutfix merge `a0a8ebf` | P0/P1 new files 183 passed; conductor re-run 1,492 passed, 4 skipped | `../evidence/e4-integ-p2p3.md`, `../evidence/e4-conductor-rerun-p2p3.txt` |
| E4 mutants | scratch copies of `2f76bed` | first pass 72 killed, 1 survived (LLR-5826.1) of 73 | `../evidence/e4-mutants-p0p1.md`, `../evidence/e4-mutants-p0p1.json` |
| E4 mutfix | branch `e4/mutfix-p01` (`52e2b6b`) | LLR-5826.1 killed by `test_tc_6748_the_search_window_counts_back_from_the_limit` (the first pass's "equivalent" was wrong) | `../evidence/e4-mutfix-p0p1.md`, `../evidence/e4-mutfix-p0p1.json` |
| E5 review | `2ed129f` | P1: E5-B8-3 and a share of E5-B8-6, both MINOR; the engine fuzz (3,000 random plans, 0 violations) and the hostile-dates probe passed | `../e5-review.md`, `../00-e5-rulings.md` |
| E5 fixes | worktree `e5-fix` (committed `165ed3e`) | RED first (`('! by hand 2', 'by hand 2')`; `['Diseño'] == ['Diseño', '- Mockups', 'by fri']`); final: `test_plan_grammar` 51, `test_plan_ladder` 22, `test_plan_schedule` 60, `test_stage_solo` 11 passed | `../evidence/e5-fixes.md` |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

Mutant score: 73/73 (first pass 72/73). E5 changed `read_plan` and `with_solo`, so the anchors of
LLR-5820.9, 5820.10, 5821.15 and 5820.14 are stale until refreshed (`e5-fixes.md`). None was
re-run after E5. The E5 tests are RED with the old code instead.

## Not run

- **Windows timings.** The 50 ms keystroke case (31 ms on Linux) and the 200 ms bound case run on
  windows-latest only through CI, which has not run this branch (R-E4-B8-12). If Windows fails
  it, the fix is in the product; the threshold is not relaxed.
- **The full battery**: one run at the batch end (the owner's rule).
- **P1 has no screen**, so it has no captures. Its output shows in P2's Plan captures (evidence/captures/INDEX.md,
  written at this batch end, not yet committed).

## Open for the batch end

- Backlog B8-6: `plan.schedule` raises on a solo slot at `date.min` when it is called directly.
  Real data cannot reach it (`busy_solo` skips stages out of reach).
- Accepted deviations (E3): a solo slot held beyond the 520-working-day window is not waited for;
  the bisection assumes the layout's end grows with its start (checked on 402 cases and kept as
  a mutant control, not proven).
- `examples.json` was spliced for E5-B8-3, not regenerated. A full re-run on this tree rewrites
  four base-tree facts, because the loader now keeps `solo`.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP1/01-requirements.md" --base 9cf0f6c --src taskboard
SLICE  taskboard/plan_view.py changed since 9cf0f6c and no requirement file names it
SLICE  taskboard/ribbon.py changed since 9cf0f6c and no requirement file names it
SLICE  taskboard/tray.py changed since 9cf0f6c and no requirement file names it
trace_check: 4 US, 82 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 3 gap(s)
```

The three SLICE lines name files of sibling increments: `ribbon.py` and `tray.py` (incP0),
`plan_view.py` (incP2). They are not P1 gaps. The run over the four requirement files together:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/inc*/01-requirements.md" --base 9cf0f6c --src taskboard
trace_check: 10 US, 270 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
