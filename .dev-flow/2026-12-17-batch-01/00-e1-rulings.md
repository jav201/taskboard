# E1 rulings — batch 2026-12-17-batch-01 (conductor, Opus 5.5)

The drafts come from MiniMax-M4, run through Hermes with one disposable snapshot per increment. The
conductor ruled on every question at the end of each draft. **Accepted** means the draft's proposed
answer stands as written. **Changed** means the correction pass must apply the ruling.

## incT1 — tags on projects (39 requirements)

- **R-E1-1. Accepted Q1–Q9:**
  - a tag is 1–24 characters: Unicode letters, digits, `-` and `_`;
  - at most 8 tags per project;
  - commas and whitespace separate tags;
  - one leading `#` is dropped;
  - the in-use label counts non-archived projects, ordered by count, then by tag;
  - `team.json` sets tags on a new project only, and an existing project keeps its own;
  - tags are normalised on save;
  - an empty field clears the tags;
  - tags are a `Project.tags` field;
  - the label has no cap.
- **Backlog.** Team sync does not carry tag changes to an existing project. Revisit if the owner
  shares tagged boards.

## incT2 — project order (44 requirements)

- **R-E1-2. Accepted Q1.** The Lanes view keeps its pressure ranking, and the file order only breaks
  its ties.
  - The prototype page told the owner "uno para kanban, gantt y carriles". The conductor's page
    over-claimed for the Lanes view.
  - **This is reported to the owner at the batch end.** It is not a silent change.
- **R-E1-3. Accepted Q2–Q7:**
  - a priority or horizon grouping refuses with its message;
  - a move is allowed while one project is focused;
  - an archived project's card refuses;
  - the save is `save_atomic` with an in-memory rollback;
  - the undo notice text stands;
  - the base is `dc9f7ed`.
- **Merge order.** incT2 merges before incT3, and incT3 rebases on it.

## incT3 — the lens (45 requirements)

- **R-E1-4. Changed Q1, phases.**
  - Each source board's LAST phase maps to the open board's last phase, so a task that is done on
    its board is done in the lens.
  - Every other phase joins by exact name. A name the open board lacks is inserted before the open
    board's last phase, in composition order.
  - LLR-5623.1 is amended, and `examples.json` is recomputed with a board whose last phase is named
    `Shipped`.
- **R-E1-5. Changed Q4, where the lens lives.** The lens lives in the kanban and the gantt only, and
  `R` presents it (incT4).
  - Switching between the kanban and the gantt keeps the lens.
  - Switching to any other view (1, 2, 5–0) leaves the lens first: the open board is drawn again.
    Setup must never stage phases or settings on a composed board.
  - `B` and choosing another board drops the lens; `B` and `esc` returns to it.
- **R-E1-6. Changed Q8.** The refusal's `<title>` is `clip(title, 40)`, the app's rule for titles in
  messages.
- **R-E1-7. Pinned, from incT4 Q1.**
  - The lens label is the tuple `("<word> · <B> boards · <P> projects", "lens")`.
  - `<word>` is `# <tag>`, or `every board` for `* every board`.
  - `"lens"` is never a board colour.
- **R-E1-8. Pinned, from incT4 Q5. `LensBoard.path` is the open board's path.**
  - `LensBoard.save`, `save_atomic` and `_serialized` delegate to the open board, so any save path
    writes the open board's own content.
  - **New requirement:** after any lens session that edits an open-board row, the open board's file
    holds no row whose id carries an `<entry id>:` prefix and no project or task of another board.
    The threshold is 3/3.
  - **Negative control:** a `_serialized` that serialises the lens.
- **R-E1-9. Accepted Q2, Q3, Q5, Q6, Q7, Q9–Q12:**
  - board-wide commands act on the open board only;
  - other boards are read at `#` and again at `↵`;
  - `/` searches the lens;
  - an unreadable board is named in the picker;
  - the task editor and `L` list the open board only;
  - `K`/`J` guards come with incT2;
  - `%` opens and closes the milestone classes;
  - the head stays an interim one until incT4;
  - an unlisted (`--open`) board can still be the open board.
- **interfaces.md I-T3-1** is amended with R-E1-7 and R-E1-8.

## incT4 — the lens drawn and presented (41 requirements)

- **R-E1-10. Accepted Q2, Q3, Q4, Q6, Q7, Q8:**
  - origins are read per project;
  - views 1 and 2 of the presentation keep their header;
  - a modal that shows the chip shows the lens chip;
  - a tag is drawn whole, within incT1's 24-character bound;
  - the deck's lanes follow first appearance;
  - the Windows key record stands, with the digits as the fallback.
- **R-E1-11. Q1 and Q5 follow R-E1-7 and R-E1-8.**
  - The reports folder is the open board's folder, through `LensBoard.path`.
  - Nothing is written beside a synthetic file or in another board's folder.

## Windows (every increment)

- **R-E1-12. Key delivery.**
  - The draft records stand. They are taken from the Textual 8.2.8 Windows driver source, so they
    are not runtime evidence.
  - The Windows CI job and the owner's manual checklist are the evidence: `#` under AltGr, `%`,
    `K`/`J`, `shift+↑↓` and `shift+tab`.
  - A key that fails there keeps its letter fallback. The fallback is never removed.
