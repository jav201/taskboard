# 04 — Validation, incA1 (performance floor)

**Verdict: PASS.** No MAJOR or worse is open. The E5 review's MAJOR (R5-A1-1) is fixed and
its three MINORs are fixed or scheduled (`e5-rulings.md`, R-E5-1..4). One product change
came out of E5: one board render when the calendar date changes (LLR-5003.4, R-E5-2).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `ae43f24` + new tests | new tests fail | `.dev-flow/2026-12-08-batch-01/evidence/e4-incA1-red-on-base.txt` |
| E4 GREEN | `5f334d5` | pass | `.dev-flow/2026-12-08-batch-01/evidence/e4-incA1-green.txt` |
| E5 RED, LLR-5003.4 | `e7b2b82` + TC-5124 | 1 failed (0 renders after midnight) | `.dev-flow/2026-12-08-batch-01/evidence/e5-incA1-red.txt` |
| E5 GREEN, touched suites | E5 tree | 288 passed | `.dev-flow/2026-12-08-batch-01/evidence/e5-incA1-green.txt` |
| E5 law guards (13 suites) | E5 tree | 356 passed | `.dev-flow/2026-12-08-batch-01/evidence/e5-incA1-law-guards.txt` |

The integrator reran GREEN after one adjustment to the corrector's `_tick` edit: the date is
also recorded in `_tick` before `refresh_view`, because `refresh_view` returns early on a
screen with no board, and without it every tick after midnight would retry until the board
came back.

## Mutant score

- E4 battery: 21 killed, 0 survived
  (`.dev-flow/2026-12-08-batch-01/evidence/e4-incA1-mutants.txt`, runner
  `.dev-flow/2026-12-08-batch-01/evidence/mutant_runner_A1.py`).
- E5, R-E5-1: a `_strip` memo keyed on `len(markup)` only reds the rewritten AT-5005 on
  swimlanes, agenda, gantt and chainmap. The corrector ran it and the integrator reran it
  (`.dev-flow/2026-12-08-batch-01/evidence/e5-incA1-mutants.txt`). Total 22/22.

## Review verdicts

- E5 code and security review (MiniMax-M4, `e5-review.md`): 1 MAJOR, 3 MINOR, no security
  finding.
  - R5-A1-1, vacuous AT-5005: fixed; the test now compares the frame with the memos
    bypassed and with them warm; marked `partial`.
  - R5-A1-2, a frame left over from yesterday after midnight: fixed with LLR-5003.4 and
    TC-5124.
  - R5-A1-3, references to the deleted `_repaint_flow`: the census docstring is fixed;
    `REQUIREMENTS.md:105` is fixed in the batch-end canon fold.
  - R5-A1-4, AT-5003 swept only the kanban: now parametrized over gantt, lanes and kanban.
- The fix to `_tick` does not touch an interface, so it was not reviewed again.

## Captures

The frames don't change: the rewritten AT-5005 shows the memos leave every frame identical,
and the tick still renders frame 0. A still capture cannot show what incA1 changes visibly:
the frozen breathing and pulse glyphs (R-A1-6) and the one render at midnight. So no
captures are taken for incA1. The batch's real captures are under incA2.

## Not run

- The whole `tests/` tree: that is the batch end's job, after merging.
- A frozen `2050ec4` oracle of the ten frames: rejected in R-E5-1, because incA2 changes
  three of those frames on purpose.
- A real wait across midnight: the date is patched at the seams the renderers and `_tick`
  read (TC-5124).

## trace_check

```
trace_check: 1 US, 22 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
