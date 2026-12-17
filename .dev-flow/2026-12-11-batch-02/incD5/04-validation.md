# Validation — incD5, the typed-date echo (batch 2026-12-11-batch-02)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 2 BLOCKER and 1 MAJOR, fixed in the design. R-E1-48 moved the echo to the dialog's key
  line (a deviation from the round-2 mock, where it sat under the field: the task dialog's date
  fields have no border to hold it).
- E4: merged with no integration failure.
- E5: 1 MAJOR, fixed test first (R-E5-8). The echo helpers now fail on a stray ` · off`.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | the incD4 tree + the incD5 tests | 26 red for their reason, 2 base pins green | `evidence/e4-test-handback.md` |
| E4 GREEN, integrated | `e88d155` | the dialog and capture suites 460 passed | `evidence/e4-impl-handback.md` |
| full suite after incD5 | `e88d155` | 4895 passed, 5 pre-existing, 39 skipped | `../evidence/full-suite-after-D5.txt` |
| E4 mutants | scratch copies, 24 E1 negative controls | 21 killed; the three calendar controls survived (E5-D5-1), then were killed after R-E5-8 in the ruled re-run: 24/24 | `evidence/e4-incD5-mutants.txt` |
| captures | real app, `../evidence/capture_batch4.py`, 196x62 and 80x24 | `start → Fri Dec 18` for `fri`; `start → not a date` in red for `next fri` | `../evidence/captures/task-dialog-echo*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/full-suite-final.txt` |

Mutant score: 24/24.

## Backlog

- E5-D5-2: a tone is sampled on one cell, not the segment.
- E5-D5-3: a non-string project id is stringified.
- E5-D5-4: `interfaces.md` names `task_calendar`.
