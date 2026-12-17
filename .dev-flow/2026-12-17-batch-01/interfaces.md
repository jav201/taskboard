# Shared interfaces — batch 2026-12-17-batch-01 (pinned by the conductor before E1)

An increment may PROPOSE a change here in its E1/E2 output; it never changes an interface alone.

## I-T1-1 · `models.project_tags(project) -> tuple[str, ...]` (incT1; read by incT3, incT4)
- The project's tags, normalised, in stored order, no duplicates; `()` when none or unreadable.
- Total: never raises on any `extra["tags"]` / field value a board file can hold.

## I-T1-2 · the stored shape (incT1)
- Board file: a project's `"tags": ["acme", "lanzamiento"]`, written only when non-empty, so a
  board with no tags keeps its bytes. incT1 decides whether `tags` becomes a `Project` field or
  stays in `extra` behind I-T1-1; either way I-T1-1 is the only reader other modules use.

## I-T2-1 · `Board.move_project(project_id, delta) -> bool` (incT2)
- In memory, the caller saves. Moves the project among the VISIBLE (not archived) projects by
  `delta` (-1 up, +1 down) by swapping places in `board.projects`; False when it cannot move (an
  end, unknown id, archived). Archived projects keep their places relative to each other.

## I-T3-1 · `lens.py` (incT3; read by incT4)
- `TagRow(tag: str | None, boards: tuple[(name, colour)], projects: int, open: int)` — one picker
  row; `tag=None` is `* every board`.
- `tag_rows(app_or_sources) -> list[TagRow]` — `* every board` first, then tags by name.
- `LensBoard(Board)` and `compose(sources, open_board_id, tag) -> LensBoard`:
  - `sources` = `(entry_id, name, colour, board | None, state)` per active board, the open board
    as the app holds it (the shape of `app.board_lanes`).
  - The open board's projects and tasks are the SAME objects; another board's are copies whose
    ids are `"<entry id>:<original id>"` (dependencies remapped the same way).
  - `LensBoard.save()` saves the open board only; nothing writes another board's file.
- `origin(lens, item) -> Origin | None` for a project or a task of the lens:
  `Origin(board_id, board_name, board_colour, own: bool, original_id: str)`. None outside a lens.
- The lens label (what `Board.label` carries): the tag word and the counts; incT4 draws it.

## I-T3-2 · keys (incT3)
- `#` (`number_sign`) → the tag picker (kanban, gantt). `%` (`percent_sign`) → `marks_manager`.
- `esc` in a lens with no search and no focus leaves the lens (after search, then focus).

## I-T4-1 · drawing (incT4)
- `views` reads `lens.origin` only; no other module learns about board chips.

## Amendments after E1 (00-e1-rulings.md)
- I-T3-1 + R-E1-7: the lens label is `("<word> · <B> boards · <P> projects", "lens")`, `<word>` =
  `# <tag>` or `every board`.
- I-T3-1 + R-E1-8: `LensBoard.path` is the open board's path; `save`, `save_atomic` and
  `_serialized` delegate to the open board.
- I-T3-1 + R-E1-4: phases — each board's last phase maps to the open board's last phase; others by
  name, unknown names before the open board's last phase.
- I-T3-2 + R-E1-5: the lens lives in the kanban and the gantt (and `R`); any other view leaves it.
