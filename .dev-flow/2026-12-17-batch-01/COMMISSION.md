# Commission — batch 2026-12-17-batch-01 (variant A, batch 5: tags across boards, kanban project order)

**Status: approved by the owner on 2026-12-17.**
- Increments: «Aprobado así», incT1 → incT2 → incT3 → incT4.
- This batch runs in parallel with batch 6 (`2026-12-17-batch-02`): «Sí, en paralelo».
- Windows first: «CI Windows + checklist».
  - A `windows-latest` job joins CI.
  - The owner runs a manual checklist on his Windows machine at the batch end.
  - His note, verbatim: «Recuerda que la prioridad por ahora es windows.»

## Sources

- **The owner's ask, verbatim** (2026-12-11):
  > «he hecho boards distintos para separar tareas pero a veces esos boards tienen que ver con ellos
  > mismos... y cuando veo todo o presento es imposible traer información de otros lados... creo
  > que más bien necesito etiquetas para filtrar en las vistas de reporte o de gantt o de kanban...
  > eso y que en kanban no puedo cambiar el orden de los proyectos.»
- **The prototype round:** `prototypes/tags/round.html`, with captures in `prototypes/tags/shots/`.
  The prototype modules are `prototypes/tags/common.py`, `v_lens.py` and `v_tagboard.py`; they are
  throwaway and untracked. The verdict is in `evidence/owner-verdict-round.json`:
  - **A**, the lens;
  - tags on **projects only**;
  - **one tag at a time**;
  - **one project order** for the kanban, the gantt and the lanes;
  - `#` is tags and the milestone classes move to `%`;
  - build as batch 5.

## Branch and base

- **Branch:** `feat/ux-a-batch5-tags`.
- **Base:** `3e5cfa0`, which is `main` with batch 4 merged.
- **Parallel lane:** batch 6 on `feat/ux-a-batch6-strips`. Both batches change `app.py` and
  `keymap.py`. Builds merge one after the other, and the second batch rebases on the first.

## What the code holds today (read on `bb819cb`, the same files on `3e5cfa0`)

- **One open board.** One board is open and editable. Other boards are read with
  `boards.peek_board` and never saved. The agenda `A`, the added list `N`, the people view and the
  pad's suggester all read every board this way (`app.board_lanes`).
- **Kanban project order** is `board.projects`, the file order (`views._kanban_groups`,
  `views.kanban_plan`). No key changes it. The gantt and the lanes read the same order.
- **The presentation keeps its own order** in `Project.present_rank`. `K`/`J` and `shift+↑↓` move a
  project in its view 3 (`models.present_order`, `models.set_present_order`).
- **No `tags` field on Project.** `Project.from_dict` keeps an unknown key in `extra`, so a `tags`
  key already survives a load and save.
- **Keys:**
  - `#` (`number_sign`) opens the milestone-class directory (`marks_manager`);
  - `K`, `J`, `shift+up`, `shift+down` and `%` are free on the main screen;
  - `F` focuses one project and `/` searches, both in the kanban and the gantt;
  - `esc` (`focus_exit`) clears the search, then the focus.

## Stories

- **US-5601.** As the owner, I tag a project (for example `acme`), so that projects on different
  boards that belong together can be found together.
- **US-5602.** As the owner, I move a project up or down in the kanban, and the gantt and the lanes
  follow, so that the projects I care about come first.
- **US-5603.** As the owner, I filter the kanban or the gantt by one tag and see that tag's projects
  from every board, each marked with its board, so that related work on separate boards is seen in
  one view. I can still open any task on its own board in one key.
- **US-5604.** As the owner, I present (`R`) what the tag shows and export it to HTML, so that I can
  present related work from several boards together.

## Increments (approved order)

| inc | story | what | source files (≤ 4) |
|---|---|---|---|
| incT1 | US-5601 | **Tags on projects.** The project form's `Tags` field with the tags in use on every board. Save: written only when non-empty. Normalisation and hostile input (type, count, length, control characters, case, duplicates, separators). | `models.py`, `modals.py`, `app.py` |
| incT2 | US-5602 | **Project order.** `K`/`shift+↑` and `J`/`shift+↓` in the kanban move the selected card's project in the file order. The gantt and the lanes follow. One undo entry, a toast, refusals at the ends and on the Inbox band. The presentation keeps `present_rank`. | `models.py`, `app.py`, `keymap.py` |
| incT3 | US-5603 | **The lens.** `#` in the kanban or the gantt opens the tag picker: `* every board` and each tag, with its boards and counts. `↵` composes the lens: the open board's rows are its real objects, the other boards' rows are read-only copies. An edit key on another board's row says where the row lives. `↵` opens that task on its own board. `esc` leaves the lens. The milestone classes move to `%`. A missing or unreadable board is named, never a crash. | new `lens.py`, `modals.py`, `keymap.py`, `app.py` |
| incT4 | US-5603, US-5604 | **The lens drawn and presented.** The board chip on each kanban band, the `▌` in the board's colour on gantt and presentation labels, and the tag chip where the board chip sits. `R` presents the lens, and its HTML export names each project's board. | `views.py`, `app.py`, `report_deck.py` (or the module the export lives in) |

## Rules every increment carries

- **Windows first.**
  - Every key is checked for delivery on Windows Terminal through Textual 8.2.8 and recorded. `K`/`J`
    are the letters every terminal passes; `shift+↑↓` is a second binding, never the only one.
  - A board file that another window is replacing can fail to open on Windows (`PermissionError`).
    The lens names that board as unreadable and goes on.
  - Board paths in the registry may sit on another drive (`G:\…`). They are read as given.
- **Hostile input.** Every outside input gets `If` requirements: tags in a board file, the
  registry, another board's file, the user's typed text.
- **The open board only.** Nothing in this batch writes another board's file.

## Interfaces

See `interfaces.md`.
