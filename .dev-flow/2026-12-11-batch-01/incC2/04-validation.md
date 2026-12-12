# Validation — incC2, the counters setting (batch 2026-12-11-batch-01)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 4 MAJOR, fixed in the design.
- E4: one design gap found by an AT, fixed (R-E4-1).
- E5: 2 MAJOR, fixed test first (R-E5-1, R-E5-2).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `5242e7f` + the incC2 tests | 16 failed for their reason, 4 regression guards green, 5 skipped | `evidence/e4-tester-handback.md` |
| E4 GREEN, integrated | `bb3a9e5`: incC2, incC1, and the suites whose seams changed signature | 484 passed | `e4-deviations.md` |
| E4 full suite | `bb3a9e5` before R-E4-3 | 4629 passed, 10 failed: 5 pre-existing, and 5 fixed in the increment (R-E4-3, the TC-2203 Setup re-baseline) | `evidence/full-suite-integrated.txt` |
| E4 mutants | scratch copies of `bb3a9e5`, 21 E1 negative controls | 21 killed | `evidence/e4-incC2-mutants.txt` |
| E5 fix RED → GREEN | the pre-fix `views.py`/`app.py` in a scratch copy, then `d03ad91` | RED 3 (TC-5576..5578); GREEN 1309 passed, 1 pre-existing (AT-4656) | the fix hand-back, `steps.log` |
| captures | real app, `../evidence/capture_batch3.py`, 196x62 and 118x30 | the kanban in `workdays_holidays` (`wd`) and in calendar days | `../evidence/captures/kanban-wd-*.png`, `kanban-calendar-*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/batch-end-full-suite.txt` |

Mutant score: 21/21.

## Reviews

- **E3** (DeepSeek v4 Pro, `e3-review.md`): 0 BLOCKER, 4 MAJOR, 2 MINOR. The rulings are in
  `../00-e3-rulings.md`:
  - `counter_days` takes a task or a project;
  - a project's due passes `project_id` (R-E3-6);
  - `↵` goes through `action_setup_edit`;
  - every caller that threads the board is named.
- **E4 integration** (`e4-deviations.md`):
  - R-E4-1: the kanban card's age (`_card_meta`), a counter R-E1-9 had missed, found by AT-5412.
  - R-E4-2 and R-E4-3: the new parameters are optional, so old callers keep calendar days.
  - AT-5402 was updated for R-E1-25, and the TC-5553 test defect was fixed.
- **E5** (DeepSeek v4 Pro, `e5-review.md`): 0 BLOCKER, 2 MAJOR, 1 MINOR.
  - R-E5-1: `milestone_mark`'s late chip and the milestone toast follow the unit.
  - R-E5-2: the swimlanes' `pressure_chip`, `_grid_c_hub` and lead tail follow the unit.
  - E5-C2-3: a false sentence in the conductor's R-E4-1 note was corrected.
- The E5 fix was started by DeepSeek. DeepSeek's account ran out of credit mid-pass, and MiniMax-M4
  resumed from the partial work. The conductor merged it (`31333dc`) and resolved one record
  conflict.

## Not run

- A PNG of a real terminal window. The captures are headless SVG through rsvg-convert.
- The reports (`report*.py`): by R-E1-9, as the owner confirmed, they stay in calendar days.

## trace_check

Run jointly with incC1 and incC3. The final run is pasted in `../05-batch-end.md`.
