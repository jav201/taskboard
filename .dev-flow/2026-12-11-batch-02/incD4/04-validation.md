# Validation — incD4, the recent block and the visual pass (batch 2026-12-11-batch-02)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 8 MAJOR, fixed in the design.
- E4: the integration pass classified 26 failures as 19 A (intended text changes), 3 B, 2 D,
  with no product defect. The number of exact equalities went from 17 to 19; none was weakened.
- E5: 1 MAJOR, fixed test first (R-E5-6). E5-D4-2 was fixed too, because it spoofs a filing line
  (R-E5-7).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | the incD3 tree + the incD4 tests | the new tests red for their reason | `evidence/e4-test-handback.md` |
| E4 GREEN, integrated | `2ac8f7d` | capture family 528 passed, 1 skipped | `evidence/e4-integration-handback.md` |
| full suite after incD5 | `e88d155` | 4895 passed, 5 pre-existing, 39 skipped | `../evidence/full-suite-after-D5.txt` |
| E4 mutants | scratch copies, 39 E1 negative controls | 38 killed; NC-5536.8 survived (TC-5850's pad held no pen colour), then killed by TC-5850b in the ruled re-run: 39/39 | `evidence/e4-incD4-mutants.txt` |
| E5 fix RED → GREEN | `e88d155` + TC-5860/TC-5827c, then `b659e30` | RED 2; GREEN, incD4 suites 64 passed; TC-5827b turns RED on the mutant `_one_line → value[:48]` | `../00-e5-rulings.md` |
| captures | real app, `../evidence/capture_batch4.py`, 196x62 and 194x29 | `CAPTURE  4 notes · 2 to file · 1 waiting · 1 loose`; the `recent` block; bold titles, underlined URLs, the amber wait line | `../evidence/captures/pad-*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/full-suite-final.txt` |

Mutant score: 39/39.

## Backlog

- E5-D4-7: a blank stored `title` or `project` draws an empty middle. Only a hand-edited store
  reaches it.
