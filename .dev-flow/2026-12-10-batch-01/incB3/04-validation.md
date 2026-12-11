# Validation — incB3, working days (batch 2026-12-10-batch-01)

**Verdict: validated.** One MAJOR was found at E5 and fixed in the increment, test first.
No BLOCKER or MAJOR is open. Four MINOR findings are recorded:
- two were fixed in the documents;
- two go to the backlog.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `9acd43b` + the incB3 tests | 17 failed, 7 skipped (no working-day functions on base) | the tester's hand-back; re-shown by the mutant battery |
| E4 GREEN, full suite | integrated incB3 worktree | 4541 passed, 37 skipped, 12 failed. After the integration fixes R-E4-10..12, the 12 failures' files plus the touched suites gave 534 passed, 5 failed, all five failing on the base on this Linux machine | `.dev-flow/2026-12-10-batch-01/incB3/evidence/e4-incB3-green.txt` |
| probe, the ` wd` unit's two cells | integrated incB3 worktree | the gantt emptiness bound holds with the base-length unit | `.dev-flow/2026-12-10-batch-01/incB3/evidence/probe_wd_len.txt` |
| E4 mutants | `7874f65`, twenty E1 negative controls | 20 killed, 0 survived, 0 timeout | `.dev-flow/2026-12-10-batch-01/incB3/evidence/e4-incB3-mutants.txt` |
| E5 law guards + incB3 and move-message suites | batch tree `6c2fdf7` | 411 passed | `.dev-flow/2026-12-10-batch-01/incB3/evidence/e5-incB3-law-guards.txt` |
| captures | real app, `capture.py`, 196x62 | gantt (`ends … · 4 wd spare`), kanban, the move message `(+1 wd)` with the working-day notice | `.dev-flow/2026-12-10-batch-01/incB3/evidence/captures/` |

Mutant score: 20/20.

## Reviews

- E3 (DeepSeek v4 Pro via Hermes): 0 BLOCKER, 3 MAJOR, 5 MINOR, ruled R-E3-7..14.
  - The move message is in `wd`.
  - AT-5122 is computed.
  - The `task_calendar` and `project_calendar` seam is pinned.
- E4 integration (`e4-deviations.md`, R-E4-5..12):
  - the incB1 base frames are kept and the gap is masked;
  - two new tests were fixed (the milestone is selected on the gantt; fixture F's today
    is frozen);
  - the open notice reaches every app test;
  - the gantt emptiness bound goes from 29.5 to 29.6 for the ` wd` unit's two cells;
  - the pinned frames are regenerated with the date frozen and their diffs checked;
  - R-E4-7, to report to the owner: in a push mode the calendar overlap of an
    already-overlapping pair can grow, while its working-day overlap is kept.
- E5 (DeepSeek v4 Pro via Hermes, one pass, `e5-review.md`): 0 BLOCKER, 1 MAJOR, 4 MINOR.
  - E5-B3-1, MAJOR, fixed: the start-only lead printed the calendar delta `(+3d)`.
    - It now prints `plan.lead_wd` as `(+1 wd)`.
    - New test `test_TC_5293_a_start_only_lead_reads_working_days`, RED before the fix
      (`▌s starts Dec 14 (+3d)`) and GREEN after.
    - Not an interface change, so no re-review.
  - E5-B3-2, backlog: the working-day walk is linear in the span. A hand-edited board
    holding year 1 and year 9999 dates takes about 3 s on one key. It terminates.
  - E5-B3-3, backlog: under `together`, a fully undated downstream task gets a no-op entry
    in the plan. That costs an atomic write and a dead undo record.
  - E5-B3-4, fixed: AT-5123 names keys `3`, `4`, `6`, since `1` is the lanes view.
  - E5-B3-5, fixed: TC-618's RED note names the calendar-day shift.

## Not run

- The full suite after the E5 fix: it runs at the batch end. The fix touched one f-string
  in `_cascade_toast`, and the move-message suites were rerun.

## trace_check

Run with incB1's and incB2's requirements too, since they are merged into one tree.

```
trace_check: 3 US, 56 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
