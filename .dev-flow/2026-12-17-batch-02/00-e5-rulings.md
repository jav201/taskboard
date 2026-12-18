# E5 rulings — batch 2026-12-17-batch-02 (conductor, Opus 5.5)

Three MiniMax-M4 reviewers ran in parallel on the integrated batch, one per increment. The reviews
are in `inc*/e5-review.md`.

| inc | BLOCKER | MAJOR | MINOR |
|---|---|---|---|
| S1 | 0 | 2 | 6 |
| S2 | 0 | 3 | 4 |
| S3 | 0 | 1 | 6 |

## R-E5-1. A failed board save on the batch's new paths

Findings: E5-S1-1, E5-S2-1, E5-S2-2, E5-S3-1.

- **The paths:**
  - the strip's cascade commit;
  - the add strip's commit;
  - the created-task undo;
  - the other undo branches this batch added or changed.
- **Each path catches the save's `OSError` (`PermissionError` included):**
  - it restores the board in memory as it was before the key;
  - it leaves the undo stack as it was before the key;
  - it shows a warning notice (`notify`, severity warning, markup off) naming the reason;
  - it never raises out of an input handler.
- **The wording** follows incS1's direct-set rollback (E3-S1-14). Reuse its text.
- **Tests first:** one test per path, with `Board.save` monkeypatched to raise `PermissionError`. It is
  RED before the fix and GREEN after.
- **Why:** Windows comes first. A board file another window holds, or a synced folder, can refuse a
  write.

## R-E5-2. A milestone with only a start stored (E5-S1-2)

The reviewer's proposed fix is accepted:
- A milestone's one date is its due.
- `w`/`W` and a due word never report a move that did not happen.
- They never invent a second date.

The fix is test first.

## R-E5-3. Stale key-bar examples (E5-S2-3)

- incS2's `examples.json` key-bar snapshots are recomputed from the real tree by its
  `compute_examples.py`, never typed.
- The tests that read them must be GREEN.

## R-E5-4. The `full`/`partial` re-check

- The reviewers' re-marks are applied to `02-test-cases-S1/S2/S3.md`:
  - S1: 39 rows to `partial`, 2 spurious rows removed, and 1 example id corrected;
  - S2: 13 rows to `partial` and 1 example id corrected;
  - S3: 6 rows to `partial` and 1 row mis-mapped (HLR-5678/5).
- A `partial` mark is recorded and is not a failure.

## R-E5-5. MINOR findings

Every MINOR goes to the backlog, listed in `05-batch-end.md` at the batch end.

## Test scope (the owner, 2026-12-17)

> «tests segmentados sólo por cambios… cuando terminemos los cambios corremos la batería completa»

- The fixes run only the touched suites and the law guards.
- The full battery runs once, after batches 5 and 6 are both done, on a tree that merges them.
