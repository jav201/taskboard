# Validation — incS1, the when strip on `d` and the week shift on `w`/`W` (batch 2026-12-17-batch-02, US-5651)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 2 BLOCKER and 7 MAJOR, all applied in the design (R-E3-1..4); 5 MINOR to E4 addenda.
- E4: NC-LLR-5659.1 survived the first battery (45/46); ruled and killed by a strengthened test
  in `03b9d51`, re-run battery 46/46.
- E5: 2 MAJOR, both fixed test first (R-E5-1 cascade save-failure rollback; R-E5-2 start-only
  milestone); 6 MINOR go to the backlog (R-E5-5).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `f33718e` (E3 tree) + incS1 tests, worktree `s1-test` | test, week-shift and re-baselined pins red for their reasons (23 + 24 + 3 new red) | `evidence/e4-test-handback.md` |
| E4 GREEN, integrated | `0a643c9` (worktree `s1-integ`) | 397 passed, 2 skipped | `evidence/e4-green-conductor.txt`, `evidence/e4-impl-handback.md`, `evidence/e4-integration.md` |
| E4 mutants | scratch copies of `89ff406` (`e4-incS1-mut`), 46 NCs | first run 45/46; survivor NC-LLR-5659.1 ruled and killed in `03b9d51`; battery 46/46 | `evidence/e4-incS1-mutants.txt`, `evidence/e4-mutants-handback.md`, `evidence/e4-survivors.md` |
| E5 fixes | worktree `b6-fix`, branch `e5-batch06-fix` (HEAD `1d12e6f` + fixes; committed `246a7a4`, merged `d806fb3`) | touched set + law guards 220 passed | `../evidence/e5-fixes.md` |
| E5 conductor re-run | worktree `b6-fix`, HEAD `1d12e6f` | 600 passed, 3 skipped | `../evidence/e5-green-conductor.txt` |
| captures | real app, `capture_batch6.py` | `d` strip live echo (pushes and `ends Dec 24 → Dec 31`), refused `blob` in place, `w` outcome on the status line | ../evidence/captures/when-strip-live-echo-*.png, when-strip-refused-*.png, week-shift-status-*.png (captured; committed with the batch evidence) |
| batch-end full suite | the final tree | pending — one combined run with batch 5 at the batch end | — |

Mutant score: 46/46.

## Not run

- **The full battery is pending.** Per the owner's rule (2026-12-17), the segmented tests ran
  only the touched suites and the law guards; ONE combined full battery with batch 5 runs at
  the batch end on the merged tree.
- **Windows Terminal / Windows CI runtime leg:** not run on this Linux host; key delivery and
  Windows-shaped input are recorded in the requirements and covered by the pilot tests.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md --base 3e5cfa0 --src taskboard
trace_check: 1 US, 53 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
