# Batch end — 2026-12-17-batch-01 (variant A, batch 5: tags across boards, kanban project order)

**Status: built, reviewed and integrated with batch 6 on `integ/batch5-batch6` (`f4ef20b`). The
owner's decision is pending.**
- Branch `feat/ux-a-batch5-tags`, head `693a7e8`, base `3e5cfa0`.
- Batch 5 and batch 6 (`2026-12-17-batch-02`) ran in parallel and close together. One full battery,
  one trace_check and one review page cover both:
  `../2026-12-17-batch-02/review.html`, round `2026-12-17-batches-5-6`.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incT1 | tags on projects: the project form's `Tags` field with the tags in use on every board; normalised; stored only when non-empty | 2 B, 6 M, 6 m | 0 B, 0 M, 8 m | 44/44 | `incT1/04-validation.md` |
| incT2 | project order: `K`/`shift+↑` and `J`/`shift+↓` move the project in the file order; the kanban and the gantt follow; one undo entry; `present_rank` untouched | 1 B, 5 M, 7 m | 0 B, 0 M, 5 m | 44/44 | `incT2/04-validation.md` |
| incT3 | the lens: the `#` tag picker; every board's tagged projects in one kanban or gantt; other boards' rows read-only; `↵` opens a row on its own board; `esc` leaves; the milestone classes move to `%` | 4 B, 11 M, 7 m | 1 B, 1 M (both fixed test first), 3 m | 54/54 | `incT3/04-validation.md` |
| incT4 | the lens drawn and presented: the board chip on kanban bands, `▌` in the board's colour on gantt and presentation labels, the `# tag` chip, `R` and its HTML export naming each project's board | 0 B, 4 M, 7 m | 0 B, 1 M (fixed test first), 6 m | 50/50 | `incT4/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR.
- The E3 counts are `grep` counts of the severity words (`00-e3-rulings.md`).
- Mutants: 192/192 after the ruled re-runs. Each first pass is kept in its transcript
  (`inc*/evidence/e4-inc*-mutants.txt`):
  - incT1 had 2 survivors (LLR-5603.3, LLR-5605.1); TC-5910 and TC-5919 were strengthened.
  - incT3 had 1 survivor (LLR-5621.3); TC-5983 was strengthened.

E5 rulings (`00-e5-rulings.md`, fixes in `evidence/e5-fixes.md`, RED then GREEN):
- **R-E5-1** (E5-T3-1, BLOCKER): `L` is refused in a lens by every path, `TaskDetails`' own `L`
  included. The link writer refuses a predecessor that is not a task of the open board (TC-6026,
  TC-6027).
- **R-E5-2** (E5-T3-2): `I` (templates) is refused in a lens (TC-6028).
- **R-E5-3** (E5-T4-1): presentation curation is read-only in a lens: hide, show all, the hidden
  list, reorder (TC-6067).

Models:
- **Opus 5.5 (conductor):** ruled E1, E3, E5 and the batch end; re-ran the lints and the touched
  suites; committed the hand-backs; built the review page.
- **MiniMax-M4 (Hermes):** drafted the requirements and graphs, built and tested, reviewed at E3
  and E5, ran the mutants and the survivor re-runs, and wrote the E5 fixes (`c601bc8`). It also
  wrote the validation, the canon fold and the E2 extraction (`dabc9bf`, `a45fd8a`, `7cf3eb8`).
- **The integration with batch 6 and the corrective pass:** recorded in
  `../2026-12-17-batch-02/evidence/integ-batch5-batch6.md` and
  `../2026-12-17-batch-02/evidence/batch-end-fixes.md`.

## Integration with batch 6

`../2026-12-17-batch-02/evidence/integ-batch5-batch6.md`, merge base `3e5cfa0`:
- **Conflicts:** 10 hunks in `taskboard/app.py` and 2 in `tests/test_colour_budget_app.py`. Both
  key-bar snapshots were computed from the merged `KEYMAP`.
- **Cross-batch items (R-E3-4 of both batches):**
  - `d`, `w` and `W` are refused on another board's row and work on an open-board row (TC-6030,
    TC-6031).
  - `a` is refused in a lens (TC-6032).
  - The three guards were mutation-checked: with them removed, the three tests fail.
- **Batch 5 outcomes moved:** the project-order move and its undo now go to batch 6's status line
  through its one outcome seat.
- **Run:** the touched suites and law guards, 682 passed, 2 skipped.

## Full suite

The owner's test scope (2026-12-17, `00-e5-rulings.md`): the full battery runs once, after both
batches, on a merged tree.

- `../2026-12-17-batch-02/evidence/full-suite-integ56-first.txt`, on `9d1e99e`: **5265 passed,
  11 failed, 39 skipped** (33:54).
- **3 pre-existing:** TC-2409; `test_precommit_gate` (the git hook is unset locally); AT-4656, which
  fails on Linux only and passes on the Windows CI baseline.
- **8 are shipped tests that pinned behaviour the batches changed on purpose.** Each was placed by
  running it on the merge base and on each batch head. 2 come from batch 5 alone, 6 from batch 6
  alone, and none from the merge itself.
- **After the corrective pass:** the six affected files plus the law guards, 334 passed and
  2 skipped (Playwright is not installed).
- **The full battery was not re-run after the corrective pass.** The expected result is the three
  pre-existing failures.

## Corrective pass

`../2026-12-17-batch-02/evidence/batch-end-fixes.md`:
- 8 re-baselines, all on the test side; **no product code changed**.
- Each test was RED on the merged tree, then GREEN.

Batch 5's share:
- **TC-4321** (`tests/test_added_list.py`): in the gantt's global keys, `#` became `%` at index 11
  (LLR-5627.1).
- **TC-4415** (`tests/test_capture_view.py`): the marks manager's opener `#` became `%`
  (LLR-5627.2).

The findings F-1 to F-3 come from batch 6's changes and are in its record.

## E2 extraction

`evidence/batch-end-e2-extraction.md`: `marks=82 graph_nodes=91 calls=169 findings=95
parse_failures=0`.
- R-BE-1: 9 not-a-function nodes. This is the marker's limit.
- R-BE-2: 0 container-name findings.
- R-BE-3: 69 pre-existing signatures and module conventions.
- R-BE-4: 17 notation differences.
- R-BE-5: **0 real drift.**

The worker proposed every class as accepted, and the record was merged at `2487015`. The E5 fix
behaviours postdate the incT3/incT4 graphs and only add refusals.

## Canon fold

`evidence/batch-end-canon-report.md`:
- **190 rows added:** 44 incT1, 44 incT2, 56 incT3, 46 incT4.
- **31 rows amended**, among them:
  - HLR-2102: the file order is user-orderable;
  - HLR-1103 and LLR-1103.1: the project-order undo;
  - HLR-2606: `#` became `%` for the marks manager;
  - HLR-109 and LLR-104.1: the README's kanban keys;
  - HLR-4654 and LLR-4654.1: the base-deck identity holds while no lens is open.
- **0 superseded.**
- At the integration, HLR-1103 and LLR-1103.1, amended by both batches, were combined (`9d1e99e`).

## trace_check

`../2026-12-17-batch-02/evidence/batch-end-trace-check.txt`, on `f4ef20b`. Both batches were
checked together with `--base 3e5cfa0 --src taskboard --fixes .dev-flow/2026-12-17-batch-02/evidence/batch-end-fixes.md --canon
REQUIREMENTS.md`:

```
trace_check: 7 US, 390 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## Windows

- **CI baseline:** `evidence/ci-windows-baseline.md`, `main` `fca3a06`, run 50101233572.
  - ubuntu: 4 failed, 4901 passed, 39 skipped.
  - windows: 2 failed (AT-2601 ×2), 4908 passed, 34 skipped.
  - TC-2409 and AT-4656 pass on Windows.
- **The integration branch has not run on CI.** It is not pushed.
- **The owner's manual checklist** is on the review page: 13 steps covering `#`, `↵`, `%`, `K`/`J`
  and `shift+↑↓` (this batch), and `d`, `w`/`W`, `a`, `⇥`, a multi-line paste and `Delete`
  (batch 6).

## What the owner must know

- **The lanes view (`1`) still ranks by pressure.** The file order only breaks ties there. The tags
  round page promised "kanban, gantt and lanes"; the conductor owns that error. The form asks
  whether the lanes should follow the file order too.
- **`#` is tags; the milestone classes moved to `%`.**
- **In a lens, other boards' rows are read-only.** An edit key names where the row lives, and `↵`
  opens it there. These board-wide actions are refused with
  `<Verb> works on one board — esc leaves the lens first.`:
  - `a`, `p`, `P`, `f`, `X`, `O`, `L`, `I`, `K`/`J`;
  - in a lens presentation, hide and reorder.

  `d`, `w` and `W` work on open-board rows.
- **The `.corrupt` backup.** Reading other boards with `peek_board` writes a `<board>.json.corrupt`
  backup beside a board that is already corrupt. The agenda `A` and the added list `N` read this
  way. This is pre-existing, protective behaviour, and it goes to the backlog.
  - The conductor's brief also named the lens. The page builder checked this with a throwaway file
    (a valid JSON dict nested too deep for `clean_strings`): `boards.peek_board` wrote
    `nested.json.corrupt`, and `lens._read_board_path` raised and wrote nothing.
  - The page says the lens's own reader writes nothing.
- **The public repo:** the `.dev-flow` records carry `/home/javierg/…` paths, like the earlier
  batches.
- **Seen in the captures while building the review page** (not reviewed by anyone else):
  - In the lens presentation's key line, the chip's ` 3 boards · 3 projects ` is painted `#8b98a5`
    on the chip's `#2dd4bf` background, which is barely legible.
  - The cause is probably `views.board_chip_text`'s lens branch. `Text(..., style="bold #0d1117 on
    #2dd4bf")` sets the base style, so the appended `rest` inherits the background. The markup
    `board_chip` used by the kanban and gantt heads closes the tag and paints correctly.
  - This was not tested and needs a ruling.

## Backlog

MINOR findings, per R-E5-4:
- **E5-T1-1:** stale R-E4-1 remnants: the `LLR-5608.1/2` case row and the TC-5928/TC-5929
  docstrings still claim "keymap key list unchanged".
- **E5-T1-2:** `project_tags`' contract contradicts itself for a non-`Project`, against the legacy
  `extra["tags"]` reading.
- **E5-T1-3:** LLR-5601.2's threshold arm count is wrong.
- **E5-T1-4:** no test pins the save-time guard on a legacy `extra["tags"]`.
- **E5-T1-5:** the unlisted open-board (`--open`) path of `tags_in_use` is not tested.
- **E5-T1-6:** two callers pass `self.board`, not the real open board, to `tags_in_use`.
- **E5-T1-7:** the case mark `LLR-5604.4/2` overclaims `full`.
- **E5-T1-8:** the case mark of LLR-5608.1 and HLR-5608 overclaims. It renders one board, not the
  three-board fixture.
- **E5-T2-1:** `Board.move_project` accepts non-integer deltas equal to ±1 (`1.0`, `True`).
- **E5-T2-2:** AT-5612 reverses the kanban presentation's `tab` cycle (matrix is one `tab`, lanes
  two).
- **E5-T2-3:** interface I-T2-1 was never amended with the E3-T2-13 delta contract.
- **E5-T2-4:** the single-move undo example is misstated in LLR-5615.2 and the proto graph.
- **E5-T2-5:** two `incT2/02-test-cases-T2.md` rows name a check that the named test does not assert.
- **E5-T3-3:** the tag picker pads the word field by code points, not cells. A wide tag misaligns.
- **E5-T3-4:** `origin()` falls back to the other item kind.
- **E5-T3-5:** `tag_rows` de-duplicates contributing boards by name, not by entry.
- **E5-T4-2:** `board_chip` mispaints a trailing backslash.
- **E5-T4-3:** E3-T4-8 curation went beyond the graph. This is moot: R-E5-3 removed that code.
- **E5-T4-4:** the E3-T4-11 graph addendum was not applied (`_band_rule`, `_hint`, `origin`).
- **E5-T4-5:** TC-6066 is weaker than LLR-5631.8: a tautological `▌` check, and colours compared as
  sets.
- **E5-T4-6:** TC-6054's live-app deck arm is missing, and its comment misleads.
- **E5-T4-7:** the export key path of a foreign project in views 1 and 2 has no test.

Not from E5:
- The `.corrupt` backup written by `peek_board` readers (above).
- The lens presentation chip's contrast (above).

## Owner decision

**Pending.** The review page is `../2026-12-17-batch-02/review.html`. Its form exports one text
block and one JSON line with `round`/`batch` `2026-12-17-batches-5-6`. It asks for:
- incT1 to incT4 (and incS1 to incS3), each «Aprobado / Objeción (notas)»;
- the lanes order;
- the status line's row;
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
