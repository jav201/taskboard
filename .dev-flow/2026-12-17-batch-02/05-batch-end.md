# Batch end — 2026-12-17-batch-02 (variant A, batch 6: when strip, quick add, one status line)

**Status: built, reviewed and integrated with batch 5 on `integ/batch5-batch6` (`f4ef20b`). The
owner's decision is pending.**
- Branch `feat/ux-a-batch6-strips`, base `3e5cfa0`. Its head `7b39eb8` also carries the PLAN-A
  batch 9 note.
- Batch 6 and batch 5 (`2026-12-17-batch-01`) ran in parallel and close together. One full battery,
  one trace_check and one review page cover both: `review.html`, built by
  `evidence/build_review.py`, round `2026-12-17-batches-5-6`.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incS1 | the when strip on `d` (live echo of the date, the pushes and `ends A → B`; a refusal in place; `none` clears; commit through the cascade; one undo entry) and the week shift on `w`/`W`; `Delete` keeps deleting | 2 B, 7 M, 5 m | 0 B, 2 M (fixed test first), 6 m | 46/46 | `incS1/04-validation.md` |
| incS2 | quick add on `a`: a title and an optional trailing date word; lands in the focused project, else the selected task's project, else Inbox, in the first phase; `⇥` opens the prefilled form; undoable | 1 B, 7 M, 9 m | 0 B, 3 M (2 fixed test first, 1 examples recomputed), 4 m | 45/45 | `incS2/04-validation.md` |
| incS3 | one status line under the clock for move outcomes and their `· u undo`; refusals and warnings stay notices; a reserved row | 1 B, 5 M, 8 m | 0 B, 1 M (fixed test first), 6 m | 45/45 | `incS3/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR.
- The E3 counts are `grep` counts of the severity words (`00-e3-rulings.md`).
- Mutants: 136/136 after the ruled re-run. incS1's first pass had one survivor (NC-LLR-5659.1);
  TC-6133 now asserts that the `d`/`w`/`W` seat actions are refused while the strip is mounted.
  Each first pass is kept in its transcript (`inc*/evidence/e4-inc*-mutants.txt`).

E5 rulings (`00-e5-rulings.md`; fixes in `evidence/e5-fixes.md`, RED then GREEN):
- **R-E5-1. A failed board save on the batch's new paths** (E5-S1-1, E5-S2-1, E5-S2-2, E5-S3-1).
  Each path rolls back the board and the undo stack and warns:
  - the strip's cascade commit: LLR-5655.6, TC-6140;
  - the add strip's commit: LLR-5664.5, TC-6178;
  - the created-task undo: LLR-5667.4, TC-6179;
  - the other undo branches: LLR-5678.4, TC-6220.
- **R-E5-2. A start-only milestone's one date is its due** (E5-S1-2): LLR-5656.4, TC-6177.
- **R-E5-3. incS2's key-bar examples** (E5-S2-3) were recomputed from the tree (TC-6175).
- **R-E5-4. The `full`/`partial` re-marks:**
  - S1: 39 rows became `partial`;
  - S2: 13 rows became `partial`;
  - S3: 6 rows became `partial`, and the mis-mapped `HLR-5678/5` was corrected.
- **Run:** the conductor re-ran the touched suites, 600 passed (`246a7a4`).

R-E2-1 and R-E2-2 (`00-e2-rulings.md`):
- `clean_line` reads a pasted CR, LF or CRLF as a space, for every strip.
- `echo_add` and `TaskModal` take the optional project arguments.

Models:
- **Opus 5.5 (conductor):** ruled E1, E2, E3, E5 and the batch end; re-ran the lints and the touched
  suites; committed the hand-backs; built the review page.
- **MiniMax-M4 (Hermes):** drafted the requirements and graphs, built and tested, reviewed at E3
  and E5, and ran the mutants and the survivor re-run. It also wrote the validation, the canon fold
  and the E2 extraction (`621c43d`, `014f385`, `a06dbad`).
- **The integration with batch 5 and the corrective pass:** recorded in
  `evidence/integ-batch5-batch6.md` and `evidence/batch-end-fixes.md`.

## Integration with batch 5

`evidence/integ-batch5-batch6.md` (merge base `3e5cfa0`):
- **Conflicts:** 10 hunks in `taskboard/app.py` and 2 in `tests/test_colour_budget_app.py`. The
  snapshots were computed from the merged `KEYMAP`, which has 70 rows.
- **Cross-batch items:**
  - `d`, `w` and `W` are refused on another board's row and work on an open-board row (TC-6030,
    TC-6031).
  - `a` is refused in a lens (TC-6032).
  - Batch 5's project-order outcome and its undo go through this batch's one outcome seat.
- **Run:** the touched suites and law guards, 682 passed, 2 skipped.

## Full suite

The owner's scope, verbatim: «tests segmentados sólo por cambios… cuando terminemos los cambios
corremos la batería completa».

- `evidence/full-suite-integ56-first.txt`, on `9d1e99e`, both batches merged: **5265 passed,
  11 failed, 39 skipped** (33:54).
- **3 pre-existing:** TC-2409; `test_precommit_gate` (the git hook is unset locally); AT-4656, which
  fails on Linux only and passes on the Windows CI baseline.
- **8 shipped tests pinned behaviour the batches changed on purpose:** 6 from this batch alone,
  2 from batch 5 alone.
- **After the corrective pass:** the six affected files plus the law guards, 334 passed and
  2 skipped (Playwright is not installed).
- **The full battery was not re-run after the corrective pass.** The expected result is the three
  pre-existing failures.

## Corrective pass

`evidence/batch-end-fixes.md`:
- 8 re-baselines, all on the test side; **no product code changed**.
- Each was executed on the merge base and on both batch heads to place it, RED on the merged tree,
  then GREEN.

This batch's share:
- **AT-802, AT-801c** (`tests/test_chainmap_app.py`): the reserved status-line row costs one board
  row. The tests now measure `#statusline` and grow the terminal by it (HLR-5671, LLR-5671.3,
  R-E1-7).
- **AT-1603 [80x24]** (`tests/test_help_keys.py`): `W   Week earlier` widens the gantt Keys band
  from 4 to 3 columns. The test now walks the scrolled body and asserts the global line in every
  frame (LLR-5651.1, LLR-5651.2).
- **AT-4601 [80x24], AT-4602** (`tests/test_milestone_row_at.py`): the same lost row. The board is
  read above `#statusbar`, and the scene runs on a frame grown by the status line.
- **TC-3117** (`tests/test_report_export_app.py`): `del Del` and `d Due` move the first width where
  `H Report` fits from 207 to 216. That width is now computed, with its boundary pinned.

Findings for the owner:
- **F-1:** at 80×24 the gantt `?` Keys band needs a scroll, because `W   Week earlier` is its widest
  cell. A probe that patched `KEYMAP` in memory only showed that `Week+`/`Week−` (in the style of
  `Phase+`/`Phase−`) give 4 columns again. The label is pinned by LLR-5651.2, so this is an owner
  ruling.
- **F-2:** the reserved row is visible:
  - at 194×29 the board has 26 rows instead of 27;
  - at 80×24 MR-F's gantt folds `Docs & handover`;
  - the chain map drops API Platform's chain at 80×24, and Data Warehouse at 118×32.

  R-E1-7 flagged this for the owner. The alternative is to share the clock row.
- **F-3 (pre-existing):** growing the terminal by one row does not repaint the board until the next
  `refresh_view`.

## E2 extraction

`evidence/batch-end-e2-extraction.md`: `marks=47 graph_nodes=56 calls=63 findings=28
parse_failures=0`.
- R-BE-1: 9 not-a-function nodes.
- R-BE-2: 7 pre-existing signatures.
- R-BE-3: 9 notation differences.
- 1 info finding: 10 nodes were replaced by a later graph.
- **R-BE-5, the two "REAL DRIFT" lines, ruled not drift.** `_commit_when` and `_apply_cascade`
  return `bool` where the E2 graphs wrote `None`. The return value is the E5 save-failure signal
  (R-E5-1, LLR-5655.6); the strip stays open and the rollback runs. No behaviour the graphs promised
  is missing.

## Canon fold

`evidence/batch-end-canon-report.md`:
- **141 rows added:** 48 incS1, 47 incS2, 46 incS3.
- **25 unique rows amended**, among them:
  - HLR-604: the strip's Enter and `w`/`W` join the cascade, and the move outcome goes to the
    status line;
  - LLR-4301.2: `a` opens the add strip;
  - LLR-5015.5: the outcome room is the status line's.
- **0 superseded.**
- At the integration, both batches' rows were kept (batch 5 then batch 6), and HLR-1103 and
  LLR-1103.1 were combined (`9d1e99e`).

## trace_check

`evidence/batch-end-trace-check.txt`, on `f4ef20b`. Both batches were checked together with
`--base 3e5cfa0 --src taskboard --fixes evidence/batch-end-fixes.md --canon REQUIREMENTS.md`:

```
trace_check: 7 US, 390 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## Windows

- **CI baseline:** `../2026-12-17-batch-01/evidence/ci-windows-baseline.md`, `main` `fca3a06`.
  - ubuntu: 4 failed, 4901 passed, 39 skipped.
  - windows: 2 failed (AT-2601 ×2), 4908 passed, 34 skipped.
- **The integration branch has not run on CI.** It is not pushed.
- **R-E1-8:** the key records come from the Textual 8.2.8 Windows driver source, so they are not
  runtime evidence. The CI job and the owner's checklist are the evidence.
- **The checklist** is on `review.html`, 13 steps. This batch's steps:
  - `d`, `fri`, Enter: the status line shows the outcome, and `u` undoes it;
  - `w`/`W`;
  - `a` with `jan 11`;
  - `a` then `⇥`;
  - a multi-line paste into the strip;
  - `Delete` with its confirmation.

## What the owner must know

- **The status line keeps a reserved row** (F-2). The alternative is to share the clock row: no
  board row is lost, and an outcome gets about 120 cells at his widths. The form asks which.
- **`Week later` / `Week earlier` force a scroll in `?` at 80×24** (F-1). The proposal is
  `Week+`/`Week−`; the form asks.
- **`d` no longer deletes.** Delete is `Delete`, shown `del`, with its confirmation. `d` is the
  when strip.
- **In a lens** (batch 5), `d`, `w` and `W` work on open-board rows and are refused on another
  board's rows. `a` is refused.
- **AT-4656** fails on Linux only. It was left alone because it passes on the Windows CI.
- **The public repo:** the `.dev-flow` records carry `/home/javierg/…` paths, like the earlier
  batches.
- **Seen in the captures while building the review page** (not reviewed by anyone else): after
  Enter closes the strip, the two rows it held stay blank under the board
  (`evidence/captures/status-outcome-194x29.png`, at both 194×29 and 196×62). After `u` the board
  fills them (`status-after-undo-*.png`). It looks like the F-3 family: the board widget does not
  regrow until a `refresh_view`. This was not tested and needs a ruling.

## Backlog

MINOR findings, per R-E5-5. Items that R-E5-4's re-marks already resolved are marked.
- **E5-S1-3:** typed strip text is cleaned per key chunk only. `clean_line` is not applied to the
  value, so typed outer and repeated spaces stay. Pasted and committed text is cleaned.
- **E5-S1-4:** the echo's push clause breaks due ties by `plan.moved` insertion order, not board
  order.
- **E5-S1-5:** the echo line does not clean `\n`/`\t` in board titles.
- **E5-S1-6:** the E3-S1-14 addendum (the direct/clear save failure) was in the code and the tests
  but not in the requirements, graph or slice. Mostly resolved: R-E5-1's LLR-5655.6 now states the
  cascade, direct and clear save failure, and its case rows replaced the two spurious `E3-S1-14`
  rows. The E2 graph still predates it (see R-BE-5).
- **E5-S1-7:** the strip tests' "no outcome" assertions read only `app._notifications`, which no
  longer receives outcomes after incS3.
- **E5-S1-8:** every case row was marked `full`. Resolved by R-E5-4 (39 rows `partial`).
- **E5-S2-4:** the in-place empty refusal is cleared by a resize or any `refresh_view`.
- **E5-S2-5:** AT-5664's prose names the Inbox example for the selected-`Portal` arm.
- **E5-S2-6:** typed whitespace runs are not collapsed in the strip value (same root as E5-S1-3).
- **E5-S2-7:** AT-2601 ×2 fail on that worktree. This is pre-existing: the `home` fixture does not
  freeze `taskboard.models`' clock, so `auto_archive_done` fires a popover. It also fails on the CI
  baseline, but not in this batch end's full run.
- **E5-S3-2:** `_cascade_toast` measures the raw title before `format_outcome` cleans it.
- **E5-S3-3:** `format_outcome` at content widths 1 to 8 returns a 9-cell line, wider than the line.
- **E5-S3-4, E5-S3-5:** case marks overclaimed. Resolved by R-E5-4 (`partial`).
- **E5-S3-6:** TC-6211's quick-add arm calls `_outcome` directly, with no quick-add and no `u`. The
  row is now `partial`, and the test gap stays.
- **E5-S3-7:** the `HLR-5678/5` mapping error. Resolved by R-E5-4.

Not from E5:
- The blank rows left by a closed strip (above).
- F-3, the board not repainting on a one-row grow (pre-existing).
- From PLAN-A: A7 (capture without a bucket), left out of this batch, goes to the backlog once
  checked (COMMISSION).

## Owner decision

**Pending.** `review.html`, round `2026-12-17-batches-5-6`. The form exports one text block and
one JSON line with `round` and `batch`. It asks for:
- incS1 to incS3 (and incT1 to incT4), each «Aprobado / Objeción (notas)»;
- the lanes order;
- the status line: the reserved row or sharing the clock row;
- the `Week+`/`Week−` labels;
- the Windows checklist result;
- the push: push the integration branch and merge to main / push the branch only, then test on
  Windows / not yet.

No push has been made.


## Owner decision (2026-12-18)

- **Push and merge approved** through batch 7's review page (`2026-12-17-batch-03/evidence/owner-verdict.json`):
  «push de la rama del lote 7 (incluye 5 y 6) y merge a main».
- This batch's own page (`2026-12-17-batch-02/review.html`) was not exported. Its items stay as built
  until the owner rules on them:
  - per-increment approval;
  - the status line's reserved row;
  - `Week+`/`Week−`;
  - the Lanes ordering.
- The Windows test is deferred to the end («probar hasta finalizar»).


## Owner decision on the open items (2026-12-18, through batch 8's review page)

- The status line's reserved row, the `Week+`/`Week−` labels and the Lanes ordering stay as
  built («como está» for each). Recorded in `2026-12-18-batch-01/evidence/owner-verdict.json`.
