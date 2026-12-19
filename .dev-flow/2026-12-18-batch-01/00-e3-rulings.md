# E3 rulings — batch 2026-12-18-batch-01 (conductor, 2026-12-18)

Three reviews, one round each:
- `incP0/e3-review.md`: 0 BLOCKER, 7 MAJOR, 12 MINOR.
- `incP1/e3-review.md`: 0 BLOCKER, 5 MAJOR, 10 MINOR.
- `incP2/e3-review.md`: 0 BLOCKER, 10 MAJOR, 11 MINOR.

**Default ruling:** every finding is accepted with the reviewer's proposed ruling, except where a
ruling below changes it. MAJOR findings are corrected in the requirements, the graph, the test cases
and the examples before E4. MINOR findings are corrected where the edit is small, otherwise they go
to E4 as addenda in the increment's `e3-corrections.md`.

## Conductor rulings

- **R-E3-B8-1, P2 is split, as the commission's rule requires.** With the owner's answers, P2
  reaches about 87 requirements.
  - **P2, the view:** `p` opens the Plan, the live preview, the "where each ~ comes from" and
    "board in those weeks" blocks, the alt chords, and the draft kept for the session.
    - Files: `plan_view.py` (new), `views.py`, `app.py` (`action_plan`, `plan_drafts`),
      `keymap.py` (`p` → Plan).
  - **P3, keep:**
    - `ctrl+s` keep, with one undo that removes exactly what was added;
    - R-OWN-8-2, the deadline becomes the project's due date only when the project has none, and
      the undo restores the empty due date;
    - R-OWN-8-3, the quit confirmation while a draft waits;
    - New project moves to `Q`, and every in-app string that says `p` adds a project changes with
      it.
    - Files: `app.py` (`keep_plan`, the `plan` undo branch, the quit), `modals.py` (the strings and
      the quit confirm), `keymap.py` (`Q`), `plan_view.py` (the `ctrl+s` hook).
  - The P3 ids are taken from P2's range: HLR-5848..5850 move to P3, and new ids start at
    HLR-5860 / AT-5860 / TC-6900.
  - P3's records live in `incP3/`. The corrector moves the rows and leaves a pointer in `incP2/`.
  - The owner is told of the split.
- **R-E3-B8-2, README (E3-P2-3; the same applies to P0's `y` row).** The guards are not
  re-baselined.
  - PR #12 restores the `## Keys` table on `main`, in the owner's chosen form («Completar el README
    nuevo»).
  - Batch 8 merges `main` in after PR #12 lands. P0's `y` row and P3's `p`/`Q` rows go in that
    table, and LLR-5851.3 points there.
- **R-E3-B8-3, the counter takes no row (E3-P0-4).** The reviewer's separate `#counter` widget is
  accepted only as a cell span on the status line's own row: a horizontal split of that row, with
  `#statusline` keeping its id and its text. The status bar stays 3 rows. This keeps the 66 exact
  status-line reads valid and the owner's «sin quitar el espacio».
- **R-E3-B8-4, where the toast row goes (E3-P0-1).**
  - On a screen with a clock row, the toast goes on the clock row.
  - On a screen without one, it goes on the screen's last row: the key line, or a modal's empty
    zone, as the reviewer's probe found.
  - It is never over content, and only one toast row shows across the screen stack (E3-P0-2).
- **R-E3-B8-5, P1 exports the line helpers (E3-P1-5).**
  - `plan.py` exports `with_size(line, days | None) -> str`. `None` writes the trailing `~` when
    the name would otherwise end in a number (R-OWN-8-1).
  - It also exports `with_solo(line, on: bool) -> str`.
  - P2's `alt+<n>`, `alt+0` and `alt+s` call these helpers and keep no grammar of their own. This
    is I-P1-7, owned by P1.
- **R-E3-B8-6, the cost per keystroke (E3-P1-4, the P2 timing finding).**
  - The preview recomputes after the last keystroke has been idle for 120 ms, never more than once
    per idle.
  - The sizing ladder's index of finished stages is built once when the Plan opens, and again only
    when a board changes on disk.
  - P1 bounds its searches:
    - the fit search is a bounded bisection over start days, at most 520 working days;
    - the late branch has the same bound.
  - The thresholds:
    - 32 steps against 5,000 finished stages, with the index already built: at most 50 ms in
      `size_of`/`schedule` together;
    - the worst bound case: at most 200 ms.
  - E4 measures both on the CI's windows-latest as well as on Linux.
- **R-E3-B8-7, hostile stored dates (E3-P1-3).** The engine clamps or skips any stored date it
  cannot add to (from `0001-01-01` to `9999-12-31`) and never raises. A stage with such a date is
  not learned from and does not block a solo slot. The canon is LLR-5729.4.
- **R-E3-B8-8, other boards are read through incG4's `read_board_quiet` (E3-P2-10).** P0 and P2
  read them the same way. Each file is read at most once per open, and a FIFO or other non-regular
  path counts as unreadable (LLR-2202.2).
- **R-E3-B8-9, the repaint never loses a draft (P2, `latest_start=None`).** A preview failure shows
  `plan preview failed: <reason>` on the Plan's outcome line and keeps the text. The draft is held
  before the repaint.

## Order of the correctors

1. **P0 and P1 run in parallel now.**
2. **P2 and P3 run after P1.** They rebuild their `compute_examples.py` against P1's corrected
   requirements and its mirror of the engine. P1's `plan.py` does not exist yet, so the scripts
   mirror P1's rules and switch to `taskboard.plan` when it exists.

## For the review page (things the owner has not seen; P0's corrector)

- The toast sits on a modal's last row when no clock row shows.
- Below 120 columns, the tray panel closes before any board key acts.
- There is no `y` hint off the main screen, the Plan included.

## Accepted deviations (P1's corrector)

- **The 520-working-day search window.** A solo slot held beyond it, which takes a stored stage
  about 2 years long, is not waited for, and the plan starts today. That data is hostile
  (stages over 260 working days are not learned from either). It is accepted and recorded, with no
  requirement added.
- **The bisection assumes the layout's end grows with its start.** That is checked on 402 cases,
  not proven. E4's mutant battery keeps a control on it.
