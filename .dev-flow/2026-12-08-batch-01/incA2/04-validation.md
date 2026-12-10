# 04 — Validation, incA2 (plan finish as a fact)

**Verdict: PASS.** No MAJOR or worse is open. The E5 review found 2 BLOCKER, 2 MAJOR and
3 MINOR; all are ruled in `e5-rulings.md` (R-E5-5..11). The two BLOCKERs were integration
gaps, not product defects:
- two re-baselined frames were never committed;
- four pinned tests were left out of the E4 GREEN run.

E5 changed no product code.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 first run | `65d7bf0` before correction | 12 failed | `.dev-flow/2026-12-08-batch-01/evidence/e4-incA2-first-run.txt` |
| E4 GREEN (16 suites) | `65d7bf0` working tree | 683 passed, 2 skipped | `.dev-flow/2026-12-08-batch-01/evidence/e4-incA2-green.txt` |
| E5 reproduction of the review | `f06ca4e` | 9 failed: 4 from incA2, 5 also failing on `ae43f24` | this record, R-E5-6 |
| E5 GREEN, every suite that renders a view (20) | E5 tree | 877 passed, 1 failed (AT-4656, fails on the base too) | `.dev-flow/2026-12-08-batch-01/evidence/e5-incA2-green.txt` |
| E5 integrator rerun (5 suites, including the 4 that failed) | E5 tree | 195 passed | this record |
| E5 law guards (13 suites) | E5 tree | 353 passed | `.dev-flow/2026-12-08-batch-01/evidence/e5-incA2-law-guards.txt` |
| E5 law guards, wider colour set | `f06ca4e` | 451 passed | `.dev-flow/2026-12-08-batch-01/evidence/e5-law-guards.txt` |

Five tests fail on this Linux machine independently of the batch: they fail the same way on
`ae43f24` (the batch base) and on `e7b2b82`, and they are left alone:
- `test_TC_2409_the_markers`
- `test_AT_2601_a_class_is_created_and_survives` ×2
- `test_the_hook_wired_in_this_repo_points_at_the_script`
- `test_AT_4656_the_x_deck_is_the_base_deck`

## Mutant score

37 killed, 0 survived (`.dev-flow/2026-12-08-batch-01/evidence/e4-incA2-mutants.txt`, runner
`.dev-flow/2026-12-08-batch-01/evidence/mutant_runner_A2.py`). The new tests were not run
RED against a separate base checkout. The battery shows they can fail, and the E4 first run
shows 12 failing before the product was corrected.

## Review verdicts

E5 code and security review (MiniMax-M4, `e5-review.md`): FAIL before the rulings, no
security finding.
- R5-A2-1 BLOCKER, frames not committed: fixed; both C-2b frames are in the E5 commit.
- R5-A2-2 BLOCKER, 4 pinned tests not re-baselined: fixed.
  - The link-frame golden is regenerated; the diff touches only project rows, by ┤ and
    `ends`.
  - TC-2203 extends the MR-a exemption to kanban and chain map. The header rows still
    equal the capture.
- R5-A2-3 MAJOR, ● wins over ◆ on a shared cell: the requirement, AT and graph now say so;
  three rows are `partial`.
- R5-A2-4 MAJOR, the chain-map band head sheds `open not linked` at 118 and 80: recorded.
  At 196 and 194 no fact is lost. HLR-801 is amended in the canon fold. Owner review item.
- R5-A2-5 MINOR, the toast arm: fixed (TC-5184 and AT-5016 include a real `_cascade_toast`).
- R5-A2-6 MINOR, `→ no due` cannot happen: the requirement calls it a renderer contract;
  the row is `partial`.
- R5-A2-7 MINOR, the §6 inventory: corrected.

## Captures

These are real captures taken with the app's own frame, at 196x62, 194x29 and 118x30, of the
gantt, kanban, chain map, legend and move toast, plus before-frames at 196x62. The index is
`.dev-flow/2026-12-08-batch-01/evidence/captures/index.json`, made by
`.dev-flow/2026-12-08-batch-01/evidence/capture_batch1.py`. The integrator viewed them: each
project row reads `ends <date> · <gap>` with its ┤ cap, and the toast reads
`ends Jan 8 → Jan 9`.

## Not run

- The whole `tests/` tree: that is the batch end's job, after merging with incA1.
- RED on a separate base checkout: see Mutant score.

## trace_check

```
trace_check: 1 US, 37 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
