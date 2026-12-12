# Validation — incD2, send a note to an existing task (batch 2026-12-11-batch-02)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 1 BLOCKER and 11 MAJOR, fixed in the design.
- E4: R-E4-1. The implementer had merged tasks into the shipped `suggest()`, which turned 17
  shipped tests red. `suggest()` stays project-only, and the pad uses `suggest_all()`.
- E5: 3 MAJOR, fixed test first (R-E5-2 colliding images moved under their new name, R-E5-3 the
  link rule before any write, R-E5-4 the atomic save).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 GREEN, integrated | `0e0d9eb` | 44 shipped capture tests re-baselined or given project-only notes, none a product defect | `evidence/e4-integration-handback.md` |
| E4 full suite | `0e0d9eb` | 4750 passed; 5 pre-existing plus TC-4517, the conductor's own over-strengthened assertion on a cut row, fixed (capture view 155 passed) | `evidence/full-suite-integrated.txt` |
| E4 mutants | scratch copies, the E1 negative controls | all killed; NC-5513.8 by a ruled re-run | `evidence/e4-incD2-mutants.txt` |
| E5 fix RED → GREEN | the fix branch, then the merge `f423298` | RED 5 new tests; GREEN 412 on its tree; the capture family 468 passed after the merge | `evidence/e5-fix-handback.md` |
| captures | real app, `../evidence/capture_batch4.py` | note 1 offers `add to: Question bank · Eval harness` first | `../evidence/captures/pad-add-to-task-*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/full-suite-final.txt` |

## What the owner must know

A note that matches an existing task offers `add to: <task>` first. `alt+d` appends to that
task; `alt+o` reaches the project.

## Not run

- A PNG of a real terminal window: the captures are headless SVG.
