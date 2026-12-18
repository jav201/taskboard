# Validation — incG4, the follow-up notice at start and the entries in `R` (batch 2026-12-17-batch-03, US-5704)

**Verdict: validated at every planned level.** No BLOCKER or MAJOR from E3 or E5 is open.
**One new finding from the real-app captures is open for a ruling (F-CAP-2, below).**
- E3: 2 BLOCKER and 5 MAJOR, all applied in the design (R-E3-1). The notice reads the other
  boards without writing anything (R-E3-4). 7 MINOR to E4 addenda.
- At integration (R-E4-2):
  - the `e`/`E` row of `PRESENT_KEYS` landed in `keymap.py`, so incG4 has 4 source files;
  - archived projects are not counted;
  - view 3's LOG block shortens before projects are cut.
- E4: first mutant pass 42/45, plus a test that was RED on purpose (F-4: a hidden task's entry
  leaked into the `x` deck). The second fix round handled all four:
  - **F-1 (LLR-5733.5).** TC-6431 strengthened with a wide-glyph line.
  - **F-2 (LLR-5737.3).** TC-6446 spies on the deck dict. The mutant was re-anchored on the
    fixed line.
  - **F-3 (LLR-5738.3).** A product gap, done test first: `report_deck.render` flattens project
    names through `report_html.flat`.
  - **F-4 (LLR-4502.1).** A product defect, done test first: a hidden task's entries leave the
    `x` deck and the LOG block.
- E5: 0 BLOCKER, 0 MAJOR, 3 MINOR:
  - **R-E5-7.** A MINOR raised to a fix: a registry path that is not a regular file is named
    unreadable and never opened, so a FIFO cannot hang the start (new LLR-5733.6).
  - **R-E5-8.** LLR-5733.1's threshold was amended: the notice's own read writes nothing.
  - The rest go to the backlog (R-E5-9). The `x` deck shows entries by default, as the owner
    ruled.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `597412a` (incG1 + incG2 merged) + incG4 tests, worktree `g4-test` | new files 75 failed, 1 passed (`test_LLR_5737_3_the_H_deck_dict_carries_no_entries`, a no-change guard); re-baselined tests 50 failed, 8 passed (rows whose amended wording equals the shipped one); law guards 73 passed | `evidence/e4-test-handback.md` |
| E4 implementation | `597412a` + `app.py`, `views.py`, `report_deck.py`, worktree `g4-impl` | examples 104/104, 72/72 + 72/72, 19/19, 39/39 held (16 with the `PRESENT_KEYS` row simulated in memory; the row was outside the brief, BLOCKER raised, R-E4-2) | `evidence/e4-impl-handback.md` |
| E4 GREEN, integrated with incG3 | `80e1b17` + integration fixes, the `e E` row included (worktree `g34-integ`; committed `ed42860`, merged `21bfde0`) | integrator: first run 47 failed (16 of them incG4's keys), final 6 failed, 1099 passed (none incG4's); conductor re-run 655 passed | `../incG3/evidence/e4-integration.md`, `evidence/e4-green-conductor.txt` |
| E4 mutants | scratch copies of `21bfde0` (`g4-mut`), 45 NCs | first pass 42/45; F-4 test RED on purpose (`c0a7b01`, not merged until fixed) | `evidence/e4-incG4-mutants.txt`, `evidence/e4-mutants-handback.md` |
| E5 review | commit `21ed360` (the review file is not merged into this tree) | 0 BLOCKER, 0 MAJOR, 3 MINOR | read with `git show 21ed360` |
| E5 fixes | worktree `b7-fix`, branch `e5-batch07-fix` (HEAD `774e125` + fixes; committed `d83bcdd`, merged `576981d`) | R-E5-7: TC-6466 RED (the read opened the FIFO and blocked), then `test_followup_notice.py` 22 passed; touched set and law guards 487 passed | `../evidence/e5-fixes.md` |
| E5 second fix round (mutant rulings, F-4) | worktree `b7-mutfix`, branch `e5-batch07-mutfix` (base `59a4174`; committed `2e63241`, merged `85d68c4`), driver `evidence/e5-ruled-rerun.py` | F-3/F-4: 3 RED, then 8 passed; ruled re-run 3/3 KILLED, and again 3/3 on the final code after the TC-3104 import correction; touched set and law guards 448 passed; the deck and presentation suites outside the set 261 passed, 7 skipped (Playwright not installed) | `evidence/e4-incG4-mutants.txt` (two `ruled re-run` sections), `../evidence/e5-mutfixes.md` |
| captures | real app, `capture_batch7.py`, worktree `b7-val` at `85d68c4` | see below | ../evidence/captures/start-notice-*.png, present-entries-shown-*.png, present-entries-hidden-*.png (written at this batch end, not yet committed: named outside backticks so trace_check's EVID counts them once they are) |
| batch-end full suite | the batch tree | pending — one run at the batch end | — |

Mutant score: 45/45 (first pass 42/45).

### What the captures assert

- **start-notice** at 196×62, 194×29 and 80×24. The fixture copy adds one roadblock with no
  owner on App móvil. Leaving the boards home gives ONE warning toast, painted, plain text:
  - the title `3 roadblocks without follow-up`;
  - the lines in lane order: «El proveedor…» `@maria · 2d`, «Falta el ícono de la app»
    `sin responsable · 2d`, then Operación's «Falta acceso VPN…» `@luis · 3d` (another board);
  - the footer `3 opens the gantt · # every board shows them all`.
- **present-entries-shown** at 196×62 and 194×29. `R` on Portal Acme, view 1:
  - under the separator, the LOG rule, then five entry rows in date order (`Nov 16  ● Kickoff…
    · Descubrimiento` …), then `… +7 more entries`;
  - the key line offers `e entries`.
- **present-entries-hidden.** After `e`:
  - no LOG rule, no entry row and no reserved row; the frame above is unchanged and the briefs
    follow the separator;
  - the board file's bytes are unchanged.
- **UX note for the owner, not a defect against the requirements.** The LOG rows put the date
  unpadded (`Nov 16  ●`, `Dec 2  ✓`), so the glyph column moves by one cell between dates. This
  is the requirement's format (`examples.json`).

## F-CAP-2 — the start notice's lines wrap in the painted toast (open, for a ruling)

- **What the capture shows.** Every cut line of the notice takes two rows. Its last word
  fragment and the `…` land alone on the second row (`·…`, `m…`, `Soport…`). At 80×24 even the
  footer wraps.
- **Cause.** LLR-5733.5's content width is `min(60, w // 2) - 2` (`toast.content_width`: 58 at
  196/194, 38 at 80). The painted warning toast holds fewer cells: its `border-left: outer`
  takes one, and at 80 columns the rack's `max-width: 50 %` gives a 39-cell toast.
- **Measured** with `Toast.content_size` on the real app (`run_test(notifications=True)`):
  57 cells at 196×62, 55 at 118×30, 36 at 80×24. The tests pass because they check the
  computed string, not the paint, and the pilot turns toasts off by default.
- **Proposed severity:** MINOR. Nothing is lost, but the cut the requirement asks for never
  shows. The fix amends LLR-5733.5's threshold to the painted width and its examples.
- **The capture script prints it on every run** and does not assert it:
  ```
  FINDING start-notice 196x62: lines up to 58 cells, painted toast content 57 cells -> each cut line wraps
  FINDING start-notice 194x29: lines up to 58 cells, painted toast content 57 cells -> each cut line wraps
  FINDING start-notice 80x24: lines up to 38 cells, painted toast content 36 cells -> each cut line wraps
  ```

## Not run

- **The full battery is pending.** Per the owner's rule, the segmented runs took only the
  touched suites and the law guards. ONE full battery runs on the batch tree and is recorded at
  the batch end.
- **Windows Terminal:** not run on this Linux host. `e`/`E` in `R` through Textual's parser on
  the Windows driver's path is covered by TC-6454. The FIFO part of TC-6466 runs only where
  `os.mkfifo` exists. The real terminal is on the owner's manual checklist.

## Open for the batch end

- F-CAP-2 above.
- From `../evidence/e5-mutfixes.md`:
  - the conductor is asked to confirm the `report_html.flat` route, which keeps the deck's
    imports within `report_html` (TC-3104);
  - **a new finding that needs a ruling:** view 3's project header row (and, read but not
    probed, view 1/2's title) paints a raw project name, so a TAB/LF name splits the row;
  - F-4's fix moved three first-pass anchors (`IN_ORDER`, `DATA_ROWS`, `EXPORT_SCOPE`). Re-anchor
    them before any full re-run of `evidence/mutant_runner.py`;
  - H's deck now flattens the project name too, by design;
  - "hidden" means `show_in_present` off or a hidden class's milestone. The lens match by
    `Origin.original_id` is covered by reasoning only.
- From `../evidence/e5-fixes.md`:
  - incG4's graph does not carry LLR-5733.6, so a re-lint is owed;
  - the shipped `peek_board`'s FIFO twin and its `.corrupt` write (R-E3-4, R-E5-8) go to
    `05-batch-end.md`.
- The E5 review file (`21ed360`) is not merged into this tree.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 5f49908 --src taskboard
trace_check: 1 US, 62 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
