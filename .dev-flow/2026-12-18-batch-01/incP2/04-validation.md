# Validation — incP2, the Plan view (batch 2026-12-18-batch-01, US-P2-1..3)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. Windows CI (the timing arm and key delivery) and the owner's manual Windows pass are
pending.
- E3: one review of the P2 that existed then, 0 BLOCKER, 10 MAJOR, 11 MINOR (`e3-review.md`).
  R-E3-B8-1 split it into P2 (the view) and P3 (keep); 21/21 findings were applied across both
  (`e3-corrections.md`). The rulings on P2: a 120 ms idle debounce, the ladder's index built once
  per open (R-E3-B8-6); other boards read through `read_board_quiet` (R-E3-B8-8); a failed
  preview keeps the draft (R-E3-B8-9).
- E4: GREEN at the P2+P3 integration. Two copy changes made in the product, both for law guards
  that get no exemption: the cue reads `Phase 2 ~`, not `Fase 2 ~` (R-E4-B8-13, `test_english`),
  and `your` was dropped from the legend and the cues (E4-P23-5, `test_prism_laws`). The rows
  keep variant A's margins (E4-P23-1).
- E5: 0 MAJOR. E5-B8-2 (the frame is rebuilt on every key: 12.8 ms, 36 ms at 64 projects, inside
  the 50 ms budget) goes to backlog B8-4. Fixed test first: P2's half of E5-B8-4 (drafts keyed by
  `boards._key`, LLR-5847.3), P2's test of E5-B8-3 (`alt+s` keeps the stage kind), P2's share of
  E5-B8-6 (`LEGEND_*` removed), and the four mutant gaps of R-E4-B8-26.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base (tester) | `ecfb236` (P0+P1 integrated) + the P2 tests | 234 failed, 5 passed (the 5 intended no-change guards); 209 are the `taskboard.plan_view` import seam inside the test body | `evidence/e4-red-on-base.txt`, `evidence/e4-red-on-base-summary.txt` |
| E4 tester trace | the P2 tests (committed `b98bae8`) | 66 active requirements, CASE and TEST, 0 gaps | `evidence/e4-trace-check.txt` |
| E4 implementation | `ecfb236` + `plan_view.py`, `views.py`, `app.py`, `keymap.py` (committed `54a15c3`) | preview 20.5 ms on a 500-task board with 5,120 finished stages (threshold 100 ms); a 10-key burst gives 1 preview; on hand-back 4 law guards and the `p`-pressing suites were RED, pending R-E4-B8-13 and P3's `Q` | `evidence/e4-impl-timing.txt`, `evidence/e4-impl-law-guards.txt`, `evidence/e4-impl-existing-tests.txt`, `evidence/e4-impl-examples-diff.txt`, `evidence/e4-impl-harness` |
| E4 GREEN, P2+P3 integrated | `5ec0880` + edits (committed `54b9d6b`) | P2's new files 238 passed, 1 skipped; the integration 3,263 passed, 8 skipped, 1 failed (F-1, P0's copy, R-E4-B8-25) | `../evidence/e4-integ-p2p3.md` |
| conductor re-run | after the P2+P3 integration and the mutfix merge (`36e0ba4`) | 1,492 passed, 4 skipped | `../evidence/e4-conductor-rerun-p2p3.txt` |
| E4 mutants | scratch copies of `2ed129f` | first pass 50 killed, 7 survived (57 rows, 2 of them strengthened variants) | `../evidence/e4-mutants-p2p3.md`, `../evidence/e4-mutants-p2p3.json`, `../evidence/e4_mutants_p2p3.py` |
| E5 review | `2ed129f` | P2: E5-B8-2, -3, -4, -6, all MINOR; frame widths exact at 80×24, 120×30, 196×62 and 194×29; hostile typed text painted literally; a key and `esc` in one tick are both kept | `../e5-review.md`, `../00-e5-rulings.md` |
| E5 fixes | worktree `e5-fix` (committed `165ed3e`) | each RED first (the four gaps RED with the E4 runner's own mutant); final: `test_plan_view_app` 202 passed, 2 skipped (TC-6819's windows-latest arm, TC-E5-B8-4 `[case]`), `test_plan_view_units` 44 passed | `../evidence/e5-fixes.md` |
| captures | the Plan in kitty next to its SVG, written at this batch end by another worker | 196×62, 194×29, 80×24 | evidence/captures/INDEX.md (not yet committed: named outside backticks, so trace_check's EVID does not count it) |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

Mutant score: 54/54 applicable killed (first pass 50/57). The four test gaps (LLR-5841.8,
5843.5, 5844.8, 5846.4) were killed by E5 tests that are RED with the mutant. Three mutants are
equivalent: LLR-5844.5 (the planned project has no stage; the stronger 5844.5b is killed), and
LLR-5845.6 and 5845.6b (on Textual 8.2.8 the app's priority keys never reach a pushed Plan;
probe in the table). E5-B8-4 moved the anchors of LLR-5847.2 and 5847.3; refresh them before any
re-run.

## Not run

- **Windows.** CI has not run this branch: LLR-5842.8's windows-latest timing arm (TC-6819),
  TC-E5-B8-4 `[case]`, and key delivery of `alt+1…6`, `alt+0` and `alt+s` in Windows Terminal
  (`alt+7`–`alt+9` were dropped because Windows Terminal types them, R-E1-B8-3). The owner's
  manual Windows pass happens at the end of the batches.
- **The full battery**: one run at the batch end.
- **Synced drives**: the other boards are read synchronously when the Plan opens. A board on a
  synced drive may block it; this is not reproducible here (E5 risk).

## Open for the batch end

- Backlog B8-3 (a FIFO registered before start blocks the start-up home, pre-existing), B8-4
  (E5-B8-2), B8-7 (at 40×12 the bar rows wrap instead of being clipped; under the owner's 80×24
  floor).
- For the review page (owner-visible copy changed at E4): `Phase 2 ~`, `~ from finished stages`,
  the cues without `your`, and variant A's row margins.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP2/01-requirements.md" --base 9cf0f6c --src taskboard
trace_check: 3 US, 66 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```

No gap. The 66 include the 2 amended canon rows of this file's table. The run over the four
requirement files together:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/inc*/01-requirements.md" --base 9cf0f6c --src taskboard
trace_check: 10 US, 270 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
