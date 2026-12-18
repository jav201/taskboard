# Validation — incS2, quick add on `a` (batch 2026-12-17-batch-02, US-5652)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 1 BLOCKER and 7 MAJOR, fixed in the design (R-E3-1..4); 9 MINOR to E4 addenda.
- E4: nothing open for incS2; the one integrated failure outside its slice
  (`test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0|size1]`) was
  reproduced on the base tree and is pre-existing.
- E5: 3 MAJOR, all fixed test first (R-E5-1 add-strip commit and created-task undo save-failure
  rollback; R-E5-3 stale key-bar examples recomputed from the real tree); 4 MINOR.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | post-incS1 `0a643c9` + incS2 tests, worktree `s2-test` | 42 failed, 3 passed; re-baselined `AT-2407` 2 failed | `evidence/e4-test-handback.md` |
| E4 GREEN, integrated | `e93f813` (worktree `s2-integ`) | 819 passed, 2 skipped, 2 failed (`AT-2601`, pre-existing on base `0b09a31`) | `evidence/e4-green-conductor.txt`, `evidence/e4-impl-handback.md`, `evidence/e4-integration.md` |
| E4 mutants | scratch copies (`e4-incS2-mut`), 45 NCs | 45/45 killed | `evidence/e4-incS2-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E5 fixes | worktree `b6-fix`, branch `e5-batch06-fix` (HEAD `1d12e6f` + fixes; committed `246a7a4`, merged `d806fb3`) | touched set + law guards 220 passed | `../evidence/e5-fixes.md` |
| E5 conductor re-run | worktree `b6-fix`, HEAD `1d12e6f` | 600 passed, 3 skipped | `../evidence/e5-green-conductor.txt` |
| captures | real app, `capture_batch6.py` | `a` add strip with `in Client A portal · Backlog · due Dec 18`; its outcome and `u` on the status line | ../evidence/captures/add-strip-echo-*.png, status-outcome-*.png, status-after-undo-*.png (captured; committed with the batch evidence) |
| batch-end full suite | the final tree | pending — one combined run with batch 5 at the batch end | — |

Mutant score: 45/45.

## Not run

- **The full battery is pending.** Per the owner's rule (2026-12-17), the segmented tests ran
  only the touched suites and the law guards; ONE combined full battery with batch 5 runs at
  the batch end on the merged tree.
- **Windows Terminal / Windows CI runtime leg:** not run on this Linux host; key delivery
  (`a`, `⇥`, `esc`) and Windows-shaped input are recorded in the requirements and covered by
  the pilot tests.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md --base 3e5cfa0 --src taskboard
trace_check: 1 US, 58 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
