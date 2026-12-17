# incD3 — E4 deviations and integration rulings

The implementer and tester are MiniMax-M4 (Hermes), each in its own worktree from `f993f0f`.
Integration is by merge (`9fbcc26`), and the integrator is Opus 5.5.

## The implementer's deviations (`evidence/e4-implementer-handback.md`)

All are accepted:
- `entry_for` writes `blocked_before` only for a waiting note's filing (R-E3-3: optional; TC-4583
  holds for a plain dump);
- `RailNote.wait` is added after incD1's `links`, with a default;
- an absent `blocked_before` stays absent, so shipped records are never rewritten.

Its finding is accepted too: `then_row`'s examples predated incD2's mixed list. The tests were
written to the tree as built, and they pass.

## Integration ruling

- **R-E4-2 — an archived task is gone for the dump's undo too** (R-E1-31, R-E3-5: incD2 owns every
  undo path).
  - incD2's `undo_append` already treated an archived target as gone. `_undo_open` and
    `_undo_other`, the dump's undo, still answered `changed`.
  - incD3's TC-5814 (archive) and AT-5527 found it: undoing a waiting note's filing after the task
    was archived.
  - Both paths now answer `gone`: the note goes back to the pad, with
    `<title> is gone — the note is back in the pad.`

## Result

The incD3 tests and the capture, append and store suites give 397 passed, 1 skipped. The RED on base
is in `evidence/e4-tester-handback.md`.
