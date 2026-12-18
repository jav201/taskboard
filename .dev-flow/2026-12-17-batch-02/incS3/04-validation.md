# Validation — incS3, one status line (batch 2026-12-17-batch-02, US-5653)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 1 BLOCKER and 5 MAJOR, fixed in the design (R-E3-1..4); 8 MINOR to E4 addenda.
- E4: 45 new tests GREEN on the integrated tree, with the re-baselined outcome assertions
  reading the status line (no open finding for incS3).
- E5: 1 MAJOR, fixed test first (R-E5-1 undo-branches save-failure rollback, shared `fail_save`
  across every `action_undo` branch); 6 MINOR. The E5 re-marks changed 6 rows to `partial` and
  corrected one mis-mapped row (HLR-5678/5) (R-E5-4).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | post-incS1 `0a643c9` + incS3 tests, worktree `s3-test` | 45 new tests red; named re-baselined outcome assertions red (`#statusline` missing) | `evidence/e4-test-handback.md` |
| E4 GREEN, integrated | `fb46b8a` (worktree `s3-integ`) | 638 passed, 1 skipped | `evidence/e4-green-conductor.txt`, `evidence/e4-impl-handback.md`, `evidence/e4-integration.md` |
| E4 mutants | scratch copies (`e4-incS3-mut`), 45 NCs | 45/45 killed | `evidence/e4-incS3-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E5 fixes | worktree `b6-fix`, branch `e5-batch06-fix` (HEAD `1d12e6f` + fixes; committed `246a7a4`, merged `d806fb3`) | touched set + law guards 220 passed | `../evidence/e5-fixes.md` |
| E5 conductor re-run | worktree `b6-fix`, HEAD `1d12e6f` | 600 passed, 3 skipped | `../evidence/e5-green-conductor.txt` |
| captures | real app, `capture_batch6.py` | status line after an outcome (` · u undo`) and after `u` (`Undone — Write notes is back as it was.`); week-shift and add outcomes on the same line | ../evidence/captures/status-outcome-*.png, status-after-undo-*.png, week-shift-status-*.png, add-strip-echo-*.png (captured; committed with the batch evidence) |
| batch-end full suite | the final tree | pending — one combined run with batch 5 at the batch end | — |

Mutant score: 45/45.

## Not run

- **The full battery is pending.** Per the owner's rule (2026-12-17), the segmented tests ran
  only the touched suites and the law guards; ONE combined full battery with batch 5 runs at
  the batch end on the merged tree.
- **Windows Terminal / Windows CI runtime leg:** not run on this Linux host; wide-glyph and
  control-character one-row laws are exercised platform-independently in the tests.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-02/incS3/01-requirements.md --base 3e5cfa0 --src taskboard
trace_check: 1 US, 63 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
