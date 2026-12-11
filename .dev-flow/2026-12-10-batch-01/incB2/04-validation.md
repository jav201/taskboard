# Validation — incB2, date words with refusal (batch 2026-12-10-batch-01)

**Verdict: validated.** No BLOCKER or MAJOR is open. Four MINOR findings are recorded:
- two were fixed in the case table;
- two go to the backlog.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `f3d2c0c` + the incB2 tests | 7 dialog tests failed; 52 layer-0 tests skipped (no `dates` module on base) | `.dev-flow/2026-12-10-batch-01/incB2/evidence/e4-incB2-red.txt` |
| E4 GREEN | `e4-incB2-impl` + tests, the 44 files that open the dialogs or scan all source | 1987 passed, 5 skipped, 2 failed: `test_marks_manager` AT-2601 ×2, which also fail on the base and on `main`'s CI | `.dev-flow/2026-12-10-batch-01/incB2/evidence/e4-incB2-green.txt` |
| E4 mutants | `42aeee1`, seventeen E1 negative controls | first pass: 16 killed, 1 survived (LLR-5112.6). Ruled: the test was fixed, the valid re-run killed it, so 17/17. One void re-run block is recorded in the transcript | `.dev-flow/2026-12-10-batch-01/incB2/evidence/e4-incB2-mutants.txt` |
| E5 law guards + new tests | batch tree `7cae367` (incB1 + incB2) | 429 passed | `.dev-flow/2026-12-10-batch-01/evidence/e5-law-guards-B1-B2.txt` |

Mutant score: 17/17 after the ruled fix.

## Reviews

- E3 (DeepSeek v4 Pro via Hermes): 0 BLOCKER, 3 MAJOR, 3 MINOR, ruled R-E3-1..6.
  - The grammar conforms to the verdicted engine, with 0 disagreements over 47 examples.
  - The reader is calendar-free.
  - Team sync is out of scope (backlog).
  - The 20-year bound; the notice is plain text.
- E4 survivor: TC-5246 saved with the focus already on the refused field, so removing the
  refocus could not fail it. Fixed: the title is focused first.
- E5 (DeepSeek v4 Pro via Hermes, one pass, `e5-review.md`): 0 BLOCKER, 0 MAJOR, 4 MINOR.
  - E5-B2-1, backlog: the short notice keys on category Cc only. A refused text of up to
    32 characters holding a format character (U+202E, U+200B) is echoed in the full
    notice. Every such text is already refused (LLR-5112.5).
  - E5-B2-2, backlog: the calendar picker can page past the 20-year bound, and the save
    then refuses the picked date.
  - E5-B2-3, fixed: the case row LLR-5112.8/5 names the right test.
  - E5-B2-4, fixed: AT-5111 is marked partial. Its "rest of the board unchanged" clause
    rests on the existing golden-frame suites.

## Not run

- Real captures: incB2 adds no visible chrome (R-E1-4). Its only visible output is the
  refusal notice, which TC-5242 asserts as text.
- The full suite: it runs at the batch end.

## trace_check

Run with incB1's requirements too, since both are merged into one tree.

```
trace_check: 2 US, 30 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
