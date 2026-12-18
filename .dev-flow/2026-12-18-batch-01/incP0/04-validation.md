# Validation — incP0, the notice tray (batch 2026-12-18-batch-01, US-P0-1..3)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. Windows CI and the owner's manual Windows pass are pending (below).
- E3: 0 BLOCKER, 7 MAJOR, 12 MINOR (`e3-review.md`), 19/19 applied (`e3-corrections.md`). The
  conductor's E3 rulings on this increment: the counter is a cell span of the status line's own
  row, never a new row (R-E3-B8-3); the toast sits on the clock row, else the screen's last row,
  one toast row across the stack (R-E3-B8-4).
- E4: GREEN at the P0+P1 integration with no product change (rulings R-E4-B8-6..10 applied as
  test or doc edits). The P2+P3 integration found F-1: P0's two jump refusals spoke in the second
  person. The copy was changed in the product, LLR-5813.2 and the examples (R-E4-B8-25).
- E5: 1 MAJOR, fixed test first: E5-B8-1, the roadblocks were recounted on every repaint. They are
  now recounted only after the open board changes (`Board.writes` plus a held stamp; the 20 × 420
  cursor repaint went from 56.9 ms to 6.0 ms, against a 6.1 ms base). Three MINORs were raised to
  fix-now and done test first: E5-B8-4 (the jump compares board paths through `boards._key`),
  E5-B8-5 (no crash at 18 columns or fewer, new LLR-5810.8) and E5-B8-6 (`tray._pad` and the
  `PANEL_W` import removed).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base (tester) | `9cf0f6c` + the P0 tests, worktree `p0-test` | 264 failed, 1 skipped; law guards and re-baselined files on base: 24 failed, 125 passed | `evidence/e4-red-base.txt`, `evidence/e4-law-guards-base.txt`, `evidence/e4-rebaseline-base-run.txt`, `evidence/e4-rebaseline-diff.txt` |
| E4 tester trace | the same | 81 active requirements, CASE and TEST, 0 gaps | `evidence/e4-trace-check-tester.txt` |
| E4 implementation | `9cf0f6c` + `tray.py`, `app.py`, `ribbon.py`, `keymap.py`, branch `e4/p0-impl` (committed `29d39b4`) | the examples held (245 pure checks, 0 did not hold); the panel repaints in 24 ms at 1,006 lines; on hand-back 2 law guards and 14 readers were RED, pending rulings R-E4-B8-6 and R-E4-B8-8 | `evidence/e4-pure-run.txt`, `evidence/e4-screens-run.txt`, `evidence/e4-jumps-run.txt`, `evidence/e4-more-run.txt`, `evidence/e4-timing-run.txt`, `evidence/e4-followup-run.txt`, `evidence/e4-guards-run.txt`, `evidence/e4-readers-run.txt` |
| E4 GREEN, P0+P1 integrated | `ecfb236` + the integrator's edits (committed `2f76bed`) | 1,638 passed, 4 skipped (integrator); 777 passed, 1 skipped (conductor re-run) | `../evidence/e4-integ-p0p1.md`, `../evidence/e4-conductor-rerun-p0p1.txt` |
| E4 GREEN, P2+P3 integrated | `5ec0880` + edits (committed `54b9d6b`, mutfix merged `a0a8ebf`) | 3,263 passed, 8 skipped, 1 failed (F-1, P0's copy, fixed by R-E4-B8-25); conductor re-run 1,492 passed, 4 skipped (`36e0ba4`) | `../evidence/e4-integ-p2p3.md`, `../evidence/e4-conductor-rerun-p2p3.txt` |
| E4 mutants | scratch copies of `2f76bed` | first pass 73 killed, 8 survived, 2 n/a (83 mutants) | `../evidence/e4-mutants-p0p1.md`, `../evidence/e4-mutants-p0p1.json` |
| E4 mutfix (R-E4-B8-20) | branch `e4/mutfix-p01` from `ce919ea` (committed `52e2b6b`) | 7 new tests (15 nodes), RED with each mutant; the dead guard of LLR-5807.1 removed; LLR-5808.3 shown equivalent; re-run below | `../evidence/e4-mutfix-p0p1.md`, `../evidence/e4-mutfix-p0p1.json`, `../evidence/probe_5807_1.py`, `../evidence/probe_5808_3.py` |
| E5 review | `2ed129f` (branch `e5/review`) | 0 BLOCKER, 1 MAJOR (E5-B8-1), 6 MINOR; verdict BLOCK-UNTIL E5-B8-1 | `../e5-review.md`, `../00-e5-rulings.md` |
| E5 fixes | worktree `e5-fix` at `e307469` (committed `165ed3e`) | each RED first; final: `test_tray_app` 237 passed, 2 skipped (Windows arms), `test_tray_keys` 18, `test_tray_model` 27, the nine law guards and `test_followup_notice` passed | `../evidence/e5-fixes.md` |
| captures | real app in kitty and SVG, written at this batch end by another worker | the tray panel, the counter and the one-line toast | evidence/captures/INDEX.md (not yet committed: named outside backticks, so trace_check's EVID does not count it) |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

Mutant score: 80/80 applicable killed (first pass 73/83). Of the other three, LLR-5808.3 is
equivalent (`check_action` gates a priority and a plain binding alike, `probe_5808_3.py`),
LLR-5807.1's mutant has no anchor because its dead guard was removed, and LLR-5813.2c is n/a on
Linux (its killer runs on windows-latest). Three first-pass analyses ("equivalent", "dead") were
wrong, and the mutfix tests show it. E5-B8-4 changed `_tray_jump`: the anchors of LLR-5813.1 and
LLR-5813.2a–c are stale until they are refreshed (`e5-fixes.md`), and none was re-run after E5.

## Not run

- **Windows.** CI (`windows-latest`) has not run this branch. The Windows-only arms are skipped on
  Linux: TC-6671's path-case arm and TC-E5-B8-4 `[case]`. Key delivery of `y` and `↵` in Windows
  Terminal was reasoned from Textual's parser, not observed. The owner's manual Windows pass
  happens at the end of the batches.
- **The full battery.** Only the touched suites and the law guards ran (the owner's rule). One full
  battery runs on the batch tree at the batch end.
- **The merge of `main` after E5** (`5ed8b40`: PR #13 edits `when_strip_fixture.py`,
  `test_week_shift_app.py` and `test_when_strip_app.py`, which P0 had re-baselined with `p0_cut`)
  came after the last recorded run. The batch-end battery covers it.

## Open for the batch end

- Backlog from the rulings: B8-1 (a `markup=True` notice that does not parse crashes the toolkit's
  own toast, pre-existing, R-E4-B8-7), B8-2 (the first outcome's ladder is measured before the `y`
  part shows, R-E4-B8-8), B8-3 (a FIFO registered before start blocks the start-up home,
  pre-existing, R-E4-B8-17).
- Integrator flags for the canon fold (`e4-integ-p0p1.md` §2): LLR-5808.4 names only the `H` row,
  but the README's § Presentation carried the same false sentence and was fixed too; LLR-5803.3's
  "first column" threshold holds only when the row fills the room; LLR-5811.7 says "under the task
  form" where `a` opens the add strip.
- The E5 reviewer's risk: reads of a board on a synced drive are synchronous on `y` and at a switch.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP0/01-requirements.md" --base 9cf0f6c --src taskboard
SLICE  taskboard/plan.py changed since 9cf0f6c and no requirement file names it
SLICE  taskboard/plan_view.py changed since 9cf0f6c and no requirement file names it
SLICE  taskboard/views.py changed since 9cf0f6c and no requirement file names it
trace_check: 3 US, 82 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 3 gap(s)
```

The three SLICE lines name files of sibling increments: `plan.py` (incP1), `plan_view.py` and
`views.py` (incP2). They are not P0 gaps. The run over the four requirement files together:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/inc*/01-requirements.md" --base 9cf0f6c --src taskboard
trace_check: 10 US, 270 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
