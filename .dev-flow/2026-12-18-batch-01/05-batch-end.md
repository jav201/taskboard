# Batch end — 2026-12-18-batch-01 (variant A, batch 8: the notice tray and the Plan)

**Status: built, reviewed and corrected on `feat/ux-a-batch8-plan` (`5ed8b40`). The full battery
and the owner's decision are pending.**
- The branch was opened at `fix/ci-b567` (`5b329ce`, PR #11) and has `main` merged in twice:
  `36253c4` (PR #12's README `## Keys` table, before the P0+P1 integration, R-E4-B8-5) and
  `5ed8b40` (PR #13's two Windows-flake test fixes, after E5).
- The batch base for the trace is `9cf0f6c` (E3 corrections applied, before any E4 code).
- One full battery, one trace_check and one review page cover the batch. The review page is not
  built yet.
- **Not pushed.** Nothing in this record changed git state.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incP0 | The notice tray: every `notify` kept for the session; the toast is one line on the clock row (else the screen's last row), one across the stack; the counter `▲ N without follow-up · N new  y notices` in a cell span of the status line's own row (no new row); `y` opens a panel on the right (56 columns from 120 up, the whole width below): roadblocks without follow-up, follow-ups due today, then outcomes and warnings newest first; `↵` jumps to the roadblock or task on any board and the panel stays open; refusals instead of crashes; batch 7's start notice folded into the start toast, the counter and the first group | 0 B, 7 M, 12 m | 0 B, 1 M (fixed test first), 3 m raised to fix-now | 80/80 applicable (first pass 73/83) | `incP0/04-validation.md` |
| incP1 | The Plan engine (`plan.py`, pure): the step grammar (`3`, `3d`, `2w`; `- task`; `! solo`; `\| alongside`; `by <day>`; a trailing `~`); the sizing ladder with its `~` source (median real working days of finished stages sharing a word, on any board; else the board's median; else 3); sequence and alongside; solo slots across the board; the deadline laid back, or planned from today with the missing working days; `plan_records`; `Stage.solo` stored and kept; bounded searches; `with_size`/`with_solo` | 0 B, 5 M, 10 m | 0 B, 0 M, 2 m raised to fix-now | 73/73 (first pass 72/73) | `incP1/04-validation.md` |
| incP2 | The Plan view: `p` on a stageless project from the kanban; typed lines on the left with each line's bar on its row, previewed 120 ms after the last key; header, read-back and PLAN summary; where each `~` comes from; the board's other projects in those weeks; `alt+1…6`, `alt+0`, `alt+s`; hostile text painted literally; the draft kept for the session | 0 B, 10 M, 11 m (with P3, before the split) | 0 B, 0 M, 4 m (3 fixed test first, 1 to backlog) | 54/54 applicable (first pass 50/57) | `incP2/04-validation.md` |
| incP3 | Keep: `ctrl+s` creates the stages and their tasks with one undo; the deadline becomes the project's due date only when it has none (R-OWN-8-2); refusals; New project moves to `Q`; quit asks while a Plan draft waits (R-OWN-8-3), the capture pad's write included (R-E4-B8-21) | from P2's review (R-E3-B8-1) | 0 B, 0 M, 1 m (to backlog) | 28/28 applicable (2 n/a) | `incP3/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR. The E3 counts are the tables of `00-e3-rulings.md`; the E5
counts are `e5-review.md`'s, by the increment each finding names (E5-B8-3, -4 and -6 name more
than one, and count in each; the review holds 1 MAJOR and 6 MINOR in all).

Mutants: **235 killed of 243**, after the mutfix pass and the E5 tests. The rest: 4 equivalent
(LLR-5808.3, LLR-5844.5, LLR-5845.6, LLR-5845.6b), 1 removed with its dead guard (LLR-5807.1)
and 3 n/a (LLR-5813.2c runs on windows-latest; LLR-5849.3 is withdrawn; LLR-5860.2 has no
minimal edit). First passes: P0+P1 145/156 (`evidence/e4-mutants-p0p1.md`), P2+P3 78/87
(`evidence/e4-mutants-p2p3.md`).
- **incP0:** 8 survivors. Six were killed by new tests in the mutfix pass
  (`evidence/e4-mutfix-p0p1.md`); LLR-5804.3a, first n/a, has a minimal edit after all and is
  killed. LLR-5807.1's guard was dead and is removed. LLR-5808.3 is equivalent: `check_action`
  gates a priority binding and a plain one alike.
- **incP1:** LLR-5826.1, called equivalent at first, is killed by TC-6748's new arm. LLR-5822.3,
  ruled equivalent at E4 (R-E4-B8-11), was killed by TC-6728; the ruling is withdrawn (R-E4-B8-19).
- **incP2:** four test gaps (LLR-5841.8, 5843.5, 5844.8, 5846.4) closed by E5 tests that are RED with
  each mutant. Equivalent: LLR-5844.5 (the planned project has no stage; 5844.5b is killed) and
  LLR-5845.6/.6b (priority keys never reach a pushed Plan on Textual 8.2.8).
- **incP3:** no survivor.
- **Stale anchors.** E5 changed `_tray_jump`, `read_plan`, `with_solo` and `action_plan`'s draft
  line. Ten runner anchors are stale (`evidence/e5-fixes.md`); refresh them before any re-run.

## Rulings

E1 (`00-e1-rulings.md`):
- **R-OWN-8-1:** the last number on a step line is its size; a trailing `~` or an explicit size
  keeps a number in the name (`Fase 2 ~`).
- **R-OWN-8-2:** on keep, the deadline becomes the project's due date only when it has none; the
  undo restores the empty date.
- **R-OWN-8-3:** while a Plan draft waits, `q` asks.
- **R-E1-B8-1:** outcomes go into the tray but do not raise `new`.
- **R-E1-B8-2:** the toast may cover the date, week and cities at 120 and 80 columns, never the time.
- **R-E1-B8-3:** `alt+7`–`alt+9` dropped (Windows Terminal types them).
- The interfaces I-P0-1..4, I-P1-1..6, IP-1..8.

E3 (`00-e3-rulings.md`):
- **R-E3-B8-1:** P2 split into P2 (the view) and P3 (keep), ids from P2's range.
- **R-E3-B8-2:** the README guards are kept; the rows go into `main`'s `## Keys` (PR #12).
- **R-E3-B8-3:** the counter is a cell span of the status line's row; the status bar stays 3 rows.
- **R-E3-B8-4:** the toast row placement, one toast row across the stack.
- **R-E3-B8-5:** P1 exports `with_size`/`with_solo`; P2 keeps no grammar of its own.
- **R-E3-B8-6:** the 120 ms idle debounce, the index built once per open, bounded searches; 50 ms
  and 200 ms thresholds.
- **R-E3-B8-7:** hostile stored dates are clamped or skipped, never raise.
- **R-E3-B8-8:** other boards through `read_board_quiet`, once per open; a FIFO is unreadable.
- **R-E3-B8-9:** a failed preview keeps the draft.
- Accepted deviations: the 520-working-day window; the bisection's monotonic assumption.

E4 (`00-e4-rulings.md`):
- **R-E4-B8-1..5:** the P2/P3 corrector's calls (the `views.py` hints, `_tick` and
  `read_board_quiet` lines, what a waiting draft is, `ctrl+s` split, the README rows).
- **R-E4-B8-6:** one census `EXEMPT` row for `TaskboardApp.notify`.
- **R-E4-B8-7:** the toolkit's toast crash on bad markup to backlog (B8-1).
- **R-E4-B8-8:** the `y notices` part narrows the status line; 13 re-baselines; B8-2.
- **R-E4-B8-9..12:** LLR-5813.1 on Python 3.14, the P0 tester's findings, LLR-5822.3 (withdrawn by
  R-E4-B8-19), the timing cases on windows-latest.
- **R-E4-B8-13:** the cue reads `Phase 2 ~` (English law).
- **R-E4-B8-14..18:** stale examples re-run, the glyph table, the overrun to today, the FIFO at
  start-up (B8-3), no build without `Q`.
- **R-E4-B8-19, -20:** the P0+P1 survivors to the mutfix pass.
- **R-E4-B8-21:** the capture pad no longer loses a waiting draft (product fix, test first).
- **R-E4-B8-22..24:** the `Q` key-count re-baselines, `help_global` after P0, one clock.
- **R-E4-B8-25:** P0's two jump refusals without the second person (`… is no longer a listed
  board. Nothing was opened.`).
- **R-E4-B8-26:** the P2+P3 survivors: four test gaps to E5, two equivalent.
- Integration runs: P0+P1 1,638 passed, 4 skipped (integrator), 777 passed, 1 skipped (conductor
  re-run); P2+P3 3,263 passed, 8 skipped, 1 failed (F-1, then R-E4-B8-25), 1,492 passed,
  4 skipped (conductor re-run, `36e0ba4`).

E5 (`00-e5-rulings.md`; fixes in `evidence/e5-fixes.md`, each RED then GREEN; 22 files GREEN):
- **E5-B8-1 (MAJOR, P0):** the roadblocks are recounted only after the open board changes; the
  20 × 420 cursor repaint went from 56.9 ms to 6.0 ms (base 6.1 ms).
- **E5-B8-4 (MINOR raised, P2 + P0):** board paths compared through `boards._key` (drafts,
  `waiting_drafts`, the tray's jump).
- **E5-B8-3 (MINOR raised, P1/P2):** `with_solo(line, False)` never changes a line's kind.
- **E5-B8-5 (MINOR raised, P0):** no crash at 18 columns or fewer (new LLR-5810.8).
- **E5-B8-6 (MINOR raised):** dead code removed (`PANEL_W`, `tray._pad`, `LEGEND_*`); `read_plan`
  uses `_kind` (new LLR-5820.15).
- **R-E4-B8-26's four mutant gaps**, test first.
- **To backlog:** E5-B8-2 (B8-4), E5-B8-7 (B8-5); the pass's own findings B8-6 and B8-7.

## Models

- **Opus 5.5 (conductor):** E0, the E1 to E5 rulings, the owner questions, the conductor re-runs,
  F-1's ruling, the commits.
- **Claude subagents, Opus:** E1+E2 (requirements, examples, graphs), the E3 reviews and
  corrections, the P0 and P1 testers, both integrations, the P0+P1 mutfix pass, the E5 review
  (`code-reviewer`) and the E5 fixes.
- **Claude subagents, Sonnet:** the P0 and P1 implementers and the P0+P1 mutant battery.
- **Not named in `steps.log`:** the P2 and P3 implementers and testers, and the P2+P3 mutant
  battery (their commits say Claude subagents; the model is not recorded).
- **The batch-end workers** (these validations, the E2 extraction, the canon fold, the captures):
  Claude subagents.

## Full suite

The full battery ran once, on the final tree `5ed8b40` (`main` merged in), as the owner set:
segmented runs during the batch, one full battery at its end.
- **Setup:** Linux, Python 3.14.10, 6 parallel groups, each with its own temp HOME.
- **Evidence:** `evidence/full-suite-batch8.txt`.
- **Result:** 6,406 passed, 43 skipped, 3 failed.
- **Failures:** all three already failed on Linux before this batch:
  - `test_boards_backlog_round.py::test_TC_2409_the_markers`;
  - `test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck`, which passes on
    the Windows CI;
  - `test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script`, which comes
    from this checkout's hook wiring.
- **No new failure,** so no corrective pass is needed. Skips are Windows-only arms and tests that
  need Playwright.

## Corrective passes

None yet at the batch end. Any failure of the full battery, or a finding of the real-terminal
captures (`evidence/alignment-check.md`, written by the capture worker), goes here as R-BE-n,
test first.

## E2 extraction

`evidence/batch-end-e2-extraction.md` (the tool's report: `evidence/batch-end-e2-diff-report.md`),
on a throwaway clone of `5ed8b40`, the four baseline graphs layered first and then graph-P0..P3
(a later node replaces an earlier one, so a per-increment order would put base-P3's text back over
P0's changed nodes): `marks=137 graph_nodes=149 calls=329 findings=122 parse_failures=0`.
Its rulings are numbered R-E2X-1..7, apart from the corrective passes.
- 2 removed by design (`toast_content_width`, `followup_notice_lines`), 10 not a function,
  64 pre-existing signatures (41 as on base, 23 new defs that omit annotations), 36 notation,
  9 info, 1 E4/E5-era change.
- **0 real drift.** The 9 behaviour deltas of the E4/E5 era (E-a to E-i: E5-B8-1/3/4/5/6,
  R-E4-B8-16/20/21/25) each implement an amended or new requirement with a RED-first test.
  E-h is the exception: it removes the dead guard of LLR-5807.1, so no RED was possible.
  `Board.writes` sits in no graph node.
- **R-E2X-7, the record fixes, accepted by the conductor and applied:** 8 places in incP0..P3's
  graphs (`_tray_read`, `_tray_jump`'s key and refusal wording, the draft key, `with_solo`,
  `stage_cells(closed=)`, `action_quit`, `render_swimlanes`'s output, `_show_toast`'s callable).
  The text is record only; no product changed. Each touched graph lints `not read=0` with its
  node, entity and edge counts unchanged. A check re-run of the extraction with the fixed graphs
  gives `findings=119` and still 0 drift. The optional base-text fixes (baseline-P0:74,
  baseline-P2:130) were not applied.

## Canon fold

`evidence/batch-end-canon-report.md`:
- **273 rows added** at the end of `REQUIREMENTS.md`: incP0 3 US + 13 HLR + 69 LLR, incP1 4 US +
  10 HLR + 72 LLR, incP2 3 US + 9 HLR + 55 LLR, incP3 5 HLR + 30 LLR. Each matches its file's
  Counts section (P0 and P1 by their E5 notes). LLR-5849.3 is folded as `withdrawn`, as the canon
  folds withdrawn ids.
- **US rows are folded, unlike batch 7** (the canon held only US-3001), per this batch-end brief.
  P3's two stories are P2's (the split), folded once under P2.
- **44 rows amended** (31 incP0, 5 incP1, 2 incP2, 6 incP3); LLR-5624.5 carries P2's `p` and P3's
  `Q` in one amendment. **6 superseded**, all by incP0's tray: LLR-5731.1, HLR-5732,
  LLR-5732.1, LLR-5732.2, LLR-5733.4, LLR-5733.5 (batch 7's start-notice box).
- **Three statements carry their E5 clause**, which E5 wrote only as a threshold: LLR-5806.5
  (E5-B8-1), LLR-5813.2 (E5-B8-4), LLR-5820.14 (E5-B8-3).
- **Left as they are, to backlog:** LLR-1603.2's measured rows (stale before this batch),
  LLR-401.1's «six sites the census declares», LLR-4503.1's «10 s» (the toolkit timeout; the
  painted row lasts 6 s). LLR-2202.2 was already in.

## trace_check

`evidence/batch-end-trace-check.txt`, on `5ed8b40` plus these uncommitted records, batch 8 alone
(`--base 9cf0f6c --src taskboard --canon REQUIREMENTS.md`; no `--fixes`: with no batch-end
correction yet, SLICE has no gap without one):

```
trace_check: 10 US, 270 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

- The 270 include the 8 canon ids that incP2's and incP3's amended-canon tables open rows with,
  which trace_check counts as defined there.
- trace_check reads only the first id of an amended-canon table row and misses rows opening
  `| **HLR-`. The fold read every id of those tables by eye.
- The captures are named outside backticks in the four `04-validation.md`, so EVID does not
  count them until they are committed. Re-run after any R-BE correction, with its record as
  `--fixes`.

## Windows

- **CI baseline:** the first `windows-latest` run (on `fca3a06`) failed only AT-2601 ×2, which
  also fails on Linux. Compare this batch against it.
- **This branch has not run on CI.** It is not pushed.
- **Windows-only arms skipped on Linux:** TC-6671's path-case arm, both TC-E5-B8-4 `[case]` arms,
  LLR-5842.8's timing arm (TC-6819), the Windows clipboard tests. R-E4-B8-12: if windows-latest
  fails the 50 ms keystroke case (31 ms on Linux), the fix is in the product.
- **Key delivery** was reasoned from Textual's parser and the requirements' §7 tables (P0, P2), not
  observed in Windows Terminal.
- **Proposed checklist for the review page:**
  1. `y` opens and closes the panel; `↑ ↓`, `↵` jumps to another board's roadblock, the panel stays open.
  2. A toast shows as one line on the clock row, and on a modal's last row when no clock row shows.
  3. The counter and `y notices` sit on the status line's row; the status bar keeps 3 rows.
  4. `p` on a stageless project in the kanban opens the Plan; typing previews the bars.
  5. `alt+1…6`, `alt+0`, `alt+s` change the line under the cursor (`alt+7`–`9` type characters, by design).
  6. `~` types on his layout (a dead key on some Spanish layouts, item (n) of P2's §7).
  7. `ctrl+s` keeps; `u` undoes the whole keep; the due date only when it was empty.
  8. `Q` opens New project; `q` with a waiting draft asks; with Caps Lock on, `q`/`Q` swap.
  9. A board on `G:\My Drive` opened with a different case or slashes is the same board (E5-B8-4).

## What the owner must know

- **The toast is one line on the clock row** and may cover the date, week and city clocks for 6 s
  at 120 and 80 columns, never the time (R-E1-B8-2). With no clock row (a modal), it sits on the
  screen's last row.
- **The counter takes no row.** Once the tray holds any notice, outcomes included, `y notices`
  shows and the status line's text gets narrower (R-E4-B8-8). Outcomes do not count as `new`.
- **Below 120 columns** the panel covers the width and closes before any board key acts. There is
  no `y` hint off the main screen, the Plan included.
- **`p` is Plan, New project is `Q`.** Quit asks while a Plan draft waits, also after the capture
  pad saves its text.
- **The deadline sets the due date only when the project has none**; the keep's outcome line says
  when it was left as it was.
- **Copy he has not seen, changed by law guards:** the cue reads `Phase 2 ~` (his typed `Fase 2 ~`
  still works); `~ from finished stages`, with no `your`; the jump refusals read `<name> is no
  longer a listed board. Nothing was opened.`
- **`alt+7`–`alt+9` are gone** (the key line reads `alt+1…6`).
- **`alt+s` off leaves `! by …` and `! - …` unchanged**: a solo stage with such a name has no
  spelling without its mark. He can edit the line.
- **Not in this batch:** re-planning a project that has stages, `from <day>`, three-point sizes,
  the Plan in the `#` lens, the tray and drafts across sessions, the mouse in the Plan.
- **Capture honesty:** the round's PNGs drifted because the rasteriser fell back to other fonts.
  This batch's captures put the real kitty frame next to the SVG (evidence/captures/INDEX.md and
  `evidence/alignment-check.md`, by the capture worker).
- **The public repo:** the `.dev-flow` records carry `/home/javierg/…` paths, like the earlier
  batches.

## Records in this branch

- **Batch-end records** were committed in 871af6a:
  - the R-E2X-7 graph edits;
  - the four `04-validation.md`;
  - the E2 extraction;
  - the canon fold;
  - the trace.
- **Captures and the kitty alignment check** were committed in c7254b1.
- **The review page** `review.html` (built by `evidence/build_review.py`) is committed with this
  record.

## Backlog

From the rulings:
- **B8-1 (R-E4-B8-7):** a `markup=True` notice whose markup does not parse crashes the toolkit's
  own toast render. Pre-existing; the census keeps every caller safe.
- **B8-2 (R-E4-B8-8):** LLR-5804.6's first-outcome edge: the ladder is measured before the `y`
  part shows, so the first outcome can be cut.
- **B8-3 (R-E4-B8-17):** `BoardsHome._load` → `peek_board` blocks on a FIFO registered before
  start. Pre-existing; Windows has no FIFOs in that form.
- **B8-4 (E5-B8-2):** the Plan rebuilds its frame on every key: 12.8 ms, 36 ms at 64 projects.
- **B8-5 (E5-B8-7):** the keep's undo writes through the non-atomic `save()`, like every undo.
- **B8-6:** `plan.schedule` raises on a solo slot at `date.min` when called directly; real data
  cannot reach it.
- **B8-7:** at 40×12 the Plan's bar rows wrap instead of being clipped (under the 80×24 floor).

From the validations and the records:
- **Stale mutant anchors:** LLR-5813.1, 5813.2a–c, 5820.9, 5820.10, 5820.14, 5821.15, 5847.2,
  5847.3 (and LLR-5807.1, gone with its code).
- **`incP1/examples/examples.json`** was spliced for E5-B8-3, not regenerated.
- **The six `partial` marks** (P1 ×2, P2 ×2, P3 ×2) were not re-derived at E5.
- **Synced drives:** other boards are read synchronously on `y`, at a switch and when the Plan
  opens; a board on a synced drive may block (E5 risk, not reproducible here).
- **The E3 deviations:** a solo slot beyond the 520-working-day window is not waited for; the
  bisection's monotonic assumption is checked, not proven.
- **The E5 reviewer's probes** left gitignored `__pycache__/` folders in the `e5/review` worktree;
  removing them needs `rm -rf`, which needs the owner's approval.
- **Optional base-text graph fixes** not covered by R-E2X-7: `incP0/graph-baseline-P0.cw.md:74`
  (`_open_board`'s guard) and `incP2/graph-baseline-P2.cw.md:130` (`render_swimlanes` reads
  `list`).
- **The canon's stale rows** (above): LLR-1603.2, LLR-401.1, LLR-4503.1.
- **Integrator flags on increment thresholds** (`evidence/e4-integ-p0p1.md` §2): LLR-5808.4 names
  only the README's `H` row, but § Presentation had the same sentence and was fixed too;
  LLR-5803.3's threshold "the toast's first column is `toast_start_column`" holds only when the
  row fills the room; LLR-5811.7's threshold says `a` hides the panel "under the task form", where
  `a` opens the add strip.

## Owner decision (2026-12-18, `evidence/owner-verdict.json`, exported from `review.html`)

- **P0, P1, P2, P3:** approved.
- **The 80×24 observations** (a lone `┫` for a 2-day stage, `deadli…`, the help's Legend column
  cut): «corrígelo en el lote 9». They are carried into batch 9.
- **Push:** push the batch-8 branch and merge to main.
- **Windows test:** not yet. The manual checklists of batches 4–8 run once, at the end.
- **The batch 5+6 open items:** the status line's reserved row, the `Week+`/`Week−` labels and the
  Lanes ordering stay as built («como está» for each).
- **Owner's note, a standing rule from now on.** Verbatim: «Recuerda siempre actualizar las
  leyendas (con binding ?) y también la paleta que aparecen con control+p ... me ha ayudado mucho
  a buscar comandos cuando los necesito, sólo que revisa bien como escribirlos o manejarlos porque
  tenemos bindings que aplican según la vista.»
  - Every new or moved key updates the `?` legends and the `ctrl+p` palette.
  - Each view-dependent binding is checked in the views where it applies.
  - Batch 9 starts with an audit of batch 8's `p`, `Q` and `y` in the palette and the legends.
