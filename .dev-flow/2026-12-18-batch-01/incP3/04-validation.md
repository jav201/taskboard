# Validation — incP3, keep (batch 2026-12-18-batch-01, US-P2-2, US-P2-3)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. Windows CI and the owner's manual Windows pass are pending.
- E3: P3 was cut out of P2 after the review (R-E3-B8-1). Its findings come from P2's review
  (`../incP2/e3-review.md`) and were applied by the same corrector (`e3-corrections.md`): 34
  requirements, LLR-5849.3 withdrawn (a 33rd stage is a P1 problem line, E3-P2-7). The owner's
  answers are in it: the deadline becomes the project's due date only when the project has none
  (R-OWN-8-2), and quit asks while a Plan draft waits (R-OWN-8-3).
- E4: GREEN at the P2+P3 integration. One product defect was found by the P3 tester and fixed
  test first: from the capture view, an unsaved pad was written and the app quit at once, losing
  a waiting Plan draft (R-E4-B8-21; RED 2/2, then GREEN; LLR-5860.2 and .6 amended). The README's
  `p` and `Q` rows went into `main`'s `## Keys` table (R-E4-B8-5).
- E5: 0 MAJOR. E5-B8-7 (the keep's undo writes through the shipped non-atomic `save()`, as
  LLR-5850.2 pins, like every other undo) goes to backlog B8-5. E5-B8-4's fix re-keyed P3's
  `keep_plan` draft and the keep's undo through `boards._key`; P3's suites stayed GREEN.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base (tester) | `ecfb236` + the P3 tests, worktree `e4/p3-test` (committed `73c7479`) | 75 failed | `evidence/e4-red-base.txt` |
| E4 tester stand-in | a throwaway minimal P2+P3 under `/tmp/p3standin` (not the implementation) | the 75 nodes pass; 26 negative controls as mutants, all KILLED | `evidence/e4-standin-green.txt`, `evidence/e4-standin-mutants.txt`, `evidence/e4_tester_mutants.py`, `evidence/e4_tester_standin_patch.py` |
| E4 `p`→`Q` re-baselines (tester) | base and stand-in | base 102 failed, 640 passed, 3 skipped (`Q` unbound); the re-baselined suites run on the stand-in | `evidence/e4-rebaselines.txt` |
| E4 tester trace | the P3 tests | 41 active requirements, CASE and TEST, 0 gaps | `evidence/e4-trace-check.txt` |
| E4 implementation | `app.py`, `modals.py`, `keymap.py`, `plan_view.py` (committed `5cd0d29`) | smoke: `PlanView` opens, `waiting ['Portal Globex']`, `q` shows `A plan draft waits for Portal Globex — quit anyway?`; on hand-back 3 law guards were RED (census, README `Q` row, `test_english`), closed at integration | `evidence/smoke.py`, `evidence/smoke-output.txt`, `evidence/law-guards.txt` |
| E4 GREEN, P2+P3 integrated | `5ec0880` + edits (committed `54b9d6b`) | P3's new files 76 passed; the integration 3,263 passed, 8 skipped, 1 failed (F-1, P0's copy, R-E4-B8-25); R-E4-B8-21 RED then GREEN | `../evidence/e4-integ-p2p3.md` |
| conductor re-run | `36e0ba4` | 1,492 passed, 4 skipped | `../evidence/e4-conductor-rerun-p2p3.txt` |
| E4 mutants | scratch copies of `2ed129f` | 28 killed, 2 n/a (30 rows) | `../evidence/e4-mutants-p2p3.md`, `../evidence/e4-mutants-p2p3.json` |
| E5 review | `2ed129f` | P3: E5-B8-7, MINOR; data safety: the keep writes once through `save_atomic`, the undo restores the open board's bytes exactly, other boards untouched | `../e5-review.md`, `../00-e5-rulings.md` |
| E5 fixes | worktree `e5-fix` (committed `165ed3e`) | no P3 finding fixed; after E5-B8-4's re-keying `test_plan_keep_app` 50, `test_plan_keep_units` 9 and `test_plan_quit_app` 17 passed | `../evidence/e5-fixes.md` |
| captures | the keep outcome and the quit question in kitty, written at this batch end by another worker | — | evidence/captures/INDEX.md (not yet committed: named outside backticks, so trace_check's EVID does not count it) |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

Mutant score: 28/28 applicable killed (first pass, no re-run needed). The two n/a rows:
LLR-5849.3 is withdrawn, and LLR-5860.2 has no minimal edit (`q` and `ctrl+q` both end in the one
`App.action_quit`; TC-6904/6905 press both).

## Not run

- **Windows.** CI has not run this branch. Key delivery of `ctrl+s`, `Q` and `q` with Caps Lock in
  Windows Terminal was reasoned from Textual's parser, not observed. The owner's manual Windows
  pass happens at the end of the batches.
- **The full battery**: one run at the batch end.

## Open for the batch end

- Backlog B8-5 (E5-B8-7, an atomic undo is a change across all undos).
- For the review page: the deadline sets the project's due date only when it has none, and the
  keep's outcome line says so when it does not (R-OWN-8-2); the quit question also follows the
  capture pad's write (R-E4-B8-21); New project is `Q` (Caps Lock swaps `q` and `Q`, the reason
  for the quit question).

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP3/01-requirements.md" --base 9cf0f6c --src taskboard
trace_check: 2 US, 41 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```

No gap. The 41 include the 7 amended canon rows of this file's table; LLR-5849.3 is the
withdrawn id. The run over the four requirement files together:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/inc*/01-requirements.md" --base 9cf0f6c --src taskboard
trace_check: 10 US, 270 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
