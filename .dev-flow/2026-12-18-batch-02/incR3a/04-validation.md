# Validation — incR3a, the postmortem view (batch 2026-12-18-batch-02, US-5906)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. Windows CI, the owner's manual Windows pass and the batch-end full battery are pending,
and one frozen key list (TC-6214) waits for the batch-end corrective pass (below).
- **Scope:** HLR-5970..HLR-5983, 14 HLR + 72 LLR + 14 AT = 86 requirements after E5 (LLR-5983.6
  added). The owner's variant A on the stage gantt's axis:
  - `r` opens a project's postmortem from the kanban, the gantt and the `P` list; an open project
    shows its numbers to today;
  - the seat, palette, `?` legend and README rows;
  - the frame at 196×62, 194×29 and 80×24;
  - the head and the legend row, and the seven sections, each with its own tab stop;
  - lists capped at 50 rows; `H` writes the project's workspace report and `o` opens it.
  - Files: `postmortem_view.py` (new), `app.py`, `keymap.py`, `modals.py`, the README row.
- **E3:** R3's review (`../incR3/e3-review.md`) held 0 BLOCKER, 8 MAJOR, 11 MINOR. R3a's share is
  7 MAJOR (E3-R3-2..8) and 8 MINOR, all applied (`e3-corrections.md`). Rulings: R-E1-B9-7..9
  (the split, the accepted deviations, ADDED AFTER THE START), R-E3-B9-17..21.
- **E4:** GREEN at the R3a+R3b integration.
  - The tester's findings were ruled before the merge (R-E4-B9-16 F1..F8).
  - As merged, 85 tests failed. Most were re-baselines and test-side fixes: R0a's palette oracle
    gained `r` once, in `palette_fixture.py`; the seat lists; the notify census went from 161 to
    164; the clock was frozen in TC-7421.
  - The tests now call the code's one `Ctx` (R-E4-B9-I8). The graph follows at the batch-end
    extraction.
  - Three product fixes:
    - the `P` list's title is one two-row label (`modals.py`);
    - the ruler's `◂ ▽ ▼` are not bold;
    - the repaint went from 298 ms to 44 / 63 ms (the guides once per paint, a task index).
  - R-E4-B9-16 F2, found through R3a's fixture and fixed test first in `views.py` (also on
    `main`): the FLOW view no longer raises on a `9999-12-31` history line.
- **E5:** `../e5-review-r23.md`: OK to advance, 0 BLOCKER, 0 MAJOR. Fixed test first in the E5
  fix pass:
  - E5-B9-7: a raising recompile at the date change keeps the postmortem and the app (new
    LLR-5983.6);
  - E5-B9-10, R3a's half: `_write_report` catches `UnicodeError` (LLR-5982.7 amended);
  - E5-B9-11, R3a's part: `_lit` comes from `plan_view`, and `Ctx` loses `today`;
  - R-E4-B9-17: the 30-column case, below.
  - E5-B9-8 goes to backlog B9-9.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 tester RED on base | `5af6595` + R3a's tests, worktree `r3a-test` (committed `f665447`) | 351 failed (`No module named 'taskboard.postmortem_view'` and the seat rows); the touched and law-guard suites' first run 51 failed, 171 passed (the seat re-baselines it then made) | `evidence/e4-tester-red-r3a.txt`, `evidence/guards-run1.txt`, `evidence/touching-run1.txt`, `evidence/e4-tester-notes-r3a.txt` |
| E4 tester trace | the same | 85 active requirements, CASE and TEST, 0 gaps | `evidence/e4-tester-trace-r3a.txt` |
| E4 implementation | `postmortem_view.py`, `app.py`, `keymap.py`, `modals.py` (committed `d744261`) | 15 oracle frames, 0 diffs; paint at most 0.051 s (hostile, 196×62); the variants check 0 bad; the flows check is a printed walk (open, tick, `o`). `check_screen` shows 3 diffs, all from its input: it fed R2's full 135 lines (15 skipped), while the frames assume the 120 the tests use (tester's note D2) | `evidence/check_frames.out`, `evidence/check_perf.out`, `evidence/check_flows.out`, `evidence/check_variants.out`, `evidence/check_screen.out` |
| E4 GREEN, R3a+R3b integrated | `fde9c8e` + the integrator's edits (committed `98a76d0`) | 90 files: as merged 85 failed, 3,479 passed; final 3,566 passed, 60 skipped, 2 failed (AT-4656 and TC-2409, both failing on `main` 6c7221d); TC-7464 open 655 ms (bound 1 s), TC-7465 repaint 45 / 64 ms (bound 150 ms); conductor re-run 755 passed, 25 skipped | `../evidence/e4-integ-r3.md`, `../evidence/e4-integ-r3-runs.txt`, `../evidence/e4-integ-r3-red.txt`, `../evidence/e4-conductor-rerun-r3.txt` |
| E4 mutants | scratch copies of `98a76d0` | R3a: 85 rows (75 own mutants, 10 HLR rows that copy an LLR's edit), 84 killed, 1 survived (LLR-5973.6); GREEN control 411 passed, 21 skipped | `../evidence/e4-mutants-r3.md`, `../evidence/e4-mutants-r3.json`, `../evidence/e4-mutants-r3.firstpass.json`, `../evidence/e4-mutants-r3-green.txt` |
| E5 review | `98a76d0` (branch `e5/review-r23`) | 0 BLOCKER, 0 MAJOR, 6 MINOR (E5-B9-7, -8, -10, -11 touch R3a); OK to advance | `../e5-review-r23.md`, `../00-e5-rulings.md` |
| E5 fix pass | worktree `e5fix-b9` at `3fa1ed4` (committed `09a2e4a`) | each test RED, then GREEN; g3 `test_postmortem_view_app.py` 310 passed; g4 (view units, report, page) 108 passed, 21 skipped (browser); law guards 103 passed | `../evidence/e5-fixes.md` |
| captures | real app in kitty and SVG, written at this batch end by another worker | the postmortem at 196×62, 194×29 and 80×24; `r` on the `P` list; the palette row | evidence/captures/INDEX.md (written at the batch end; named outside backticks, so trace_check's EVID does not count it until committed) |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

**Mutant score: 85/85 killed** (the 85 rows; 75/75 own mutants). LLR-5973.6 survived the battery:
the `max(10, …)` clamp acts only under 36 columns. The E5 fix pass added TC-7424/3 at 30×12, which
kills the runner's exact mutant (`e5-fixes.md`), and corrected the NC text. LLR-5970.8's first-pass
survivor was the runner's own weak mutant, corrected and killed by TC-7407. **Stale anchor:**
E5-B9-11 replaced `views._stage_cut` with `plan_view._lit`, so LLR-5981.5's anchor matches 0 times
on HEAD (checked with the runner's own anchor rule). The battery was not re-run after E5.

## Not run

- **Windows.** CI (`windows-latest`) has not run this branch.
  - The TIMING of TC-7464 and TC-7465 is read there (B9-8 / B9-9).
  - The glyphs `⇥ ⇧⇥ ◂ ▸ ▽ ▼` have not been seen in Windows Terminal.
  - Both are rows of the owner's Windows pass.
- **The real terminal** is the capture worker's.
- **The full battery.** Only the touched suites and the law guards ran. One full battery runs at
  the batch end.

## Open for the batch end

- **R-E5-B9-2:** `test_status_line.py` TC-6214, a frozen seat snapshot, misses the `r Postmortem`
  row. It passes on `main` and fails on this branch (`e5-fixes.md`). It is re-baselined in the
  batch-end corrective pass.
- **The record-only graph update R-E4-B9-I8:** the section builders take one `Ctx`, and
  `stage_right`'s order (the batch-end E2 extraction).
- **The owner sees:**
  - the deviations of R-E1-B9-8;
  - the ruler's `▽ ▼` without bold;
  - the `P` list's two-row title;
  - the open's cost: 655 ms of the 1 s bound on Linux, 1.9 s at five times the records (B9-9).
- **Backlog:** B9-8 (F8, the read and compile on the big board) and B9-9 (E5-B9-8: a worker
  thread, or a read cached by size and modification time, if Windows CI fails the bound).

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-02/incR3a/01-requirements.md" --base d6d9681 --src taskboard
SLICE  taskboard/__main__.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/report_workspace.py changed since d6d9681 and no requirement file names it
trace_check: 1 US, 86 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
```

The 2 SLICE lines name files of sibling increments, changed since `d6d9681` and named by their own requirement files. They are not incR3a gaps:
- `__main__.py`: R3b (`postmortem=False` at the CLI, R-E3-B9-22; E5-B9-10);
- `report_workspace.py`: R3b.

`--base d6d9681` is the conductor's rule for R2 and R3 (`00-e3-rulings.md`): R0a, R0b and R1 were integrated there.

The run over the six increments' requirement files together, at the batch base:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-18-batch-02/inc{R0a,R0b,R1,R2,R3a,R3b}/01-requirements.md --base 6c7221d --src taskboard
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```

The glob `inc*/01-requirements.md` also matches `incR0/` and `incR3/`, the pointer files of the two E3 splits, which define no requirement and have no `04-validation.md`; so the six files are listed.
