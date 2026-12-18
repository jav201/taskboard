# E5 rulings — batch 2026-12-17-batch-03 (conductor, Opus 5.5)

Two Claude reviewers ran, each covering two increments (MiniMax was out of credit). The reviews
are in `inc*/e5-review.md`.

| inc | BLOCKER | MAJOR | MINOR |
|---|---|---|---|
| G1 | 0 | 2 | 5 |
| G2 | 0 | 1 | 5 |
| G3 | 0 | 2 | 3 |
| G4 | 0 | 0 | 3 |

Every fix below is **test first**: a test that is RED on HEAD, then the fix, then the test GREEN.

## R-E5-1. E5-G1-1: TC-6338 and AT-5709 are RED at HEAD

- LLR-5709.1 and HLR-5709 are amended:
  - every view except the gantt renders the same with and without stages;
  - the gantt draws incG3's stage gantt for a staged project;
  - a board with no stages draws the shipped gantt byte for byte.
- The two tests are re-baselined to that wording.

## R-E5-2. E5-G1-2: text typed while the stage list is empty is lost silently

- While the stage list is empty, the stage fields are disabled (read-only) and show the hint
  `alt+n adds a stage`. Nothing typed is ever dropped.
- A new LLR under HLR-5708 or HLR-5706 carries it, with its threshold and NC.

## R-E5-3. E5-G2-1: an entry never replaces a stored log

- A new entry is appended to the stored list and never replaces it.
- With the log at or over the 1,000-entry cap (LLR-5717.7), a new entry is refused with the cap
  message, and nothing is written.
- `u` restores exactly the previous stored value, over-cap lists included.

## R-E5-4. Kind words are exact (G2 MINOR, raised to a fix)

- A kind is one of these, followed by `:`:
  - the single letters `b`, `n`, `t`, `r`;
  - the full Spanish words `bloqueo`, `nota`, `tarea`, `resuelto`;
  - the full English words `roadblock`, `note`, `task`, `resolved`.
- Any other colon-ended word stays text. `Re: llamada` and `No: hay acuerdo` are notes.
- **Why:** resolving a roadblock by accident loses tracking, which is the job of this batch.

## R-E5-5. E5-G3-1: an extreme stored date crashes the gantt

- The stage gantt's axis math clamps every stored date to the representable range. It never
  raises: `0001-01-01` and `9999-12-31` are tested in a stage's start, end and closed, and in an
  entry's `at`.
- The shipped gantt's same pre-existing class, on a task's date, goes to the backlog. It is named
  in `05-batch-end.md`.

## R-E5-6. E5-G3-2: a selection made outside the row walk is lost in the stage mode

- `jump_to` and the other external selectors set `stage_sel` to the task's row before the mirror
  runs. These are:
  - `↵` on another board's lens row;
  - the agenda and the list `↵`;
  - undo's reselect.
- `jump_to` never reports "is not drawn" for a task the stage gantt draws.

## R-E5-7. E5-G4-1: a registry path that is not a regular file (MINOR, raised to a fix)

- The no-write reader names such a path as unreadable and goes on. It never opens it, so a FIFO
  can never hang the start.

## R-E5-8. E5-G4-2: LLR-5733.1's threshold over-claims

- The text is amended: the notice's own read writes nothing.
- A start through the home can still write the shipped `peek_board`'s `.corrupt` backup beside a
  board that is already corrupt (R-E3-4, backlog).

## R-E5-9. MINOR findings

Every other MINOR goes to the backlog, listed in `05-batch-end.md`. They include:
- a `t:` with a past date;
- the stage editor below the fold at 118×30;
- `E`'s key-bar shed (the owner sees it on the review page);
- the `x` deck including entries by default (the owner's ruling: shown by default).
