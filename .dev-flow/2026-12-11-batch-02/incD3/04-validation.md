# Validation — incD3, waiting notes with alt+w (batch 2026-12-11-batch-02)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 1 BLOCKER and 4 MAJOR, fixed in the design.
- E4: R-E4-2. An archived task is gone for the dump's undo too, an incD2 gap that incD3's tests
  caught.
- E5: 1 MAJOR, a documentation gap: the `then →` rows are written back as the pad draws them
  (R-E5-5). No code changed.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | the incD2 tree + the incD3 tests | the new tests red for their reason | `evidence/e4-tester-handback.md` |
| E4 GREEN, integrated | `f4c0bfe` | capture family 397 passed | `evidence/e4-implementer-handback.md` |
| E4 full suite | `f4c0bfe` | 4802 passed, 5 pre-existing | `evidence/full-suite-integrated.txt` |
| E4 mutants | scratch copies, 34 E1 negative controls | 34 killed | `evidence/e4-incD3-mutants.txt` |
| E5 documentation pass | `eef5916` | examples recomputed through `suggest_all` | `evidence/e5-doc-handback.md`, `evidence/e5-incD3-examples-rerun.txt` |
| captures | real app, `../evidence/capture_batch4.py` | the amber wait line in the pad; `⧗ waiting on Ana · …` and `then → add to: …` in the rail; `1 waiting` in the header | `../evidence/captures/pad-waiting-*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/full-suite-final.txt` |

Mutant score: 34/34.

## Backlog

The first-seen store's writer does not cap at 1,000 keys, nor bound a huge waiting pad. Its
reader already reads an over-cap store as empty, leniently.
