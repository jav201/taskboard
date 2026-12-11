# Validation — incB4, national holidays per board (batch 2026-12-10-batch-01)

**Verdict: validated.** Three MAJOR findings at E5 were fixed in the increment, test first.
No BLOCKER or MAJOR is open. Four MINOR findings are recorded:
- one was fixed;
- three go to the backlog.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `7874f65` + the incB4 tests | 16 failed, 3 passed, 1 skipped (`national_holidays` absent on base) | the tester's hand-back |
| E4 GREEN, full suite | integrated incB4 worktree | 4561 passed, 39 skipped, 12 failed. After R-E4-16, the 12 failures' files plus the incB4 suites gave 456 passed, 5 failed, all five failing on the base on this Linux machine | `.dev-flow/2026-12-10-batch-01/incB4/evidence/e4-incB4-green.txt` |
| E4 mutants | `c5a6053`, sixteen E1 negative controls | 16 killed, 0 survived, 0 timeout | `.dev-flow/2026-12-10-batch-01/incB4/evidence/e4-incB4-mutants.txt` |
| E5 fixes, test first | `e5-incB4-fix` | each fix RED, then GREEN; the 2031 harness shows the frozen-today fixtures hold | `.dev-flow/2026-12-10-batch-01/incB4/evidence/e5-incB4-fixes-handback.md` |
| E5 law guards + incB3 and incB4 suites | `e5-incB4-fix` tree | 656 passed | `.dev-flow/2026-12-10-batch-01/incB4/evidence/e5-incB4-law-guards.txt` |
| captures | real app, `capture.py`, 196x62 | the gantt with the default holidays shaded (Dec 25, Jan 1, Jan 18, Feb 1, Feb 15) and the notice | `.dev-flow/2026-12-10-batch-01/incB4/evidence/captures/` |

Mutant score: 16/16. The three E5 fixes add LLR-5133.7..9, each RED before its fix (see the
hand-back).

## Reviews

- E3 (DeepSeek v4 Pro via Hermes): 0 BLOCKER, 1 MAJOR, 4 MINOR, ruled R-E3-15..19.
  - Today is read through the frozen `models.date` seam.
  - The import is lazy and the cache key is normalized.
- E4 integration (`e4-deviations.md`, R-E4-13..16):
  - the notice names the countries in full, because the second-person law reads `US` as
    "us";
  - the incB3 oracles carry the default holidays;
  - the frames and the golden were regenerated, and each diff checked to be the holiday
    effect only.
- E5 (DeepSeek v4 Pro via Hermes, one pass, `e5-review.md`): 0 BLOCKER, 3 MAJOR, 4 MINOR.
  - E5-B4-1, MAJOR, fixed (LLR-5133.7): an `add`/`drop` entry is read only when it is
    exactly `YYYY-MM-DD`. A one-megabyte string costs a constant regex scan, and Python's
    looser forms (`20270128`) are refused.
  - E5-B4-2, MAJOR, fixed (LLR-5133.8, .9): with no country the package is never imported.
    If it cannot be loaded, the board counts weekends only and the app warns once per
    session: `Holidays are off: the holidays package could not be loaded`.
  - E5-B4-3, MAJOR, fixed: `test_gantt_polish.py` and `test_kanban_readable.py` freeze
    `models.date` at their fixture's TODAY (R-E3-15). Under a harness that forces the year
    2031 their holiday-dependent tests hold.
  - E5-B4-4, backlog: the holiday caches are unbounded across boards. That is one small
    frozenset per distinct setting and year.
  - E5-B4-5, backlog: the `countries` > 10 arm of LLR-5133.5 has no test. Its case row is
    to be marked partial.
  - E5-B4-6, backlog: TC-5336's stated control ("iterate a string") cannot fire. The test
    still catches a whole-string read.
  - E5-B4-7, by design: `weekend` is written but not read until incB5 (R-E1-7).

## Not run

- The full suite after the E5 fixes: it runs at the batch end.

## trace_check

Run with the other three increments' requirements, since all four are merged into one tree.

```
CASE   LLR-5133.8 has no test case LLR-5133.8/<n>
CASE   LLR-5133.9 has no test case LLR-5133.9/<n>
trace_check: 4 US, 80 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 3 gap(s)
```
