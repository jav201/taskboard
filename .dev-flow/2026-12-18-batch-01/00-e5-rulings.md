# E5 rulings — batch 2026-12-18-batch-01 (conductor, 2026-12-18)

Review: `e5-review.md`, 0 BLOCKER, 1 MAJOR, 6 MINOR. The verdict is BLOCK-UNTIL E5-B8-1.

## Fixed in this batch, test first (RED pasted, then GREEN)

- **E5-B8-1 (MAJOR, P0).** `refresh_view` recounts the roadblocks on every repaint. The recount
  runs only after the open board changes (LLR-5806.5): a write counter or a memo per project.
  - Threshold: a cursor repaint on the 20 × 420 fixture stays within 1 ms of the base repaint,
    best of 5.
  - Test: a spy on the recount shows 0 recounts across 20 cursor keys, and 1 after a write.
- **E5-B8-4 (MINOR, raised to fix-now, Windows first).** Board paths are compared through the
  registry's `_key`/`entry_for`, never by spelling.
  - This covers the Plan's draft key, `waiting_drafts` and the tray's jump target.
  - On Windows, `C:\…` versus `c:\…` and `/` versus `\` are the same board.
  - The test: a board opened by `--open` with a relative path and with a case-changed path, then
    a switch away and back. The draft is reached and the jump is not refused.
- **E5-B8-3 (MINOR, fix-now: data correctness).** `with_solo(line, False)` never changes a line's
  kind. A name that starts with `by` or `-` keeps its stage kind. The P1 helper must quote or
  guard it, as R-OWN-8-1's `~` does for the size.
- **E5-B8-5 (MINOR, fix-now: a crash).** At 18 columns or fewer the panel does not raise. It shows
  what fits, or nothing.
- **E5-B8-6 (MINOR, fix-now: simplicity).** Remove the dead code: `PANEL_W`, `tray._pad` and
  `LEGEND_*`. `read_plan` uses `_kind`.
- **R-E4-B8-26's four mutant test gaps:** LLR-5841.8, LLR-5843.5, LLR-5844.8 and LLR-5846.4. Each
  gets a test that is RED with its mutant and GREEN without.

## Backlog

- **E5-B8-2 → B8-4.** The Plan rebuilds its frame on every key: 12.8 ms, and 36 ms at 64 projects.
  Only the engine is debounced. It is within the 50 ms keystroke budget; it can be optimised
  later.
- **E5-B8-7 → B8-5.** The keep's undo writes through the shipped non-atomic `save()`, like every
  other undo, as LLR-5850.2 pins. Making it atomic is a change across all undos.
