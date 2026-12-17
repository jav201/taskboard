# Requirements — taskboard — incT2, kanban project order (batch 2026-12-17-batch-01)

Ids: US-5602, HLR-5611..5619, LLR-5611.n..5619.n, AT-5611..5619, TC-5941..5975.
Base: `dc9f7ed` (the increment's base). Slice line numbers verified on this tree.
Commission: `.dev-flow/2026-12-17-batch-01/COMMISSION.md` (incT2); pinned interface
`interfaces.md` I-T2-1.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> Every computed order, notice, refusal outcome, archiving position, propagation sequence,
> resolved card, presentation order and key-seat row quoted below is read from
> `incT2/examples/examples.json`, produced by `examples/compute_examples.py` (run with
> `/home/javierg/github/taskboard/.venv/bin/python` from the repository root; the script
> imports the shipped `models`, `views`, `keymap` and `app` and mirrors the ruled move, I-T2-1, until
> `Board.move_project` ships). None is typed by hand. The fixture is the script's five-project
> board `p-portal` Portal Acme, `p-app` App móvil, `p-old` Legacy (archived), `p-ingest` Ingest
> de datos, `p-infra` Infra. The selection-scroll check uses the script's 26-project tall matrix
> fixture (`Project 01`..`Project 26`, `Task 01`..`Task 26`) at 80×24 (`selection.tall_80`).

## 1. Scope

**In:**
- `K`/`shift+up` moves the selected card's project one place up, and `J`/`shift+down` one place
  down, in the kanban view, by swapping places with the nearest preceding / following
  non-archived project in `board.projects` (I-T2-1, `Board.move_project`).
- Which task "the selected card" is and how its project is resolved: an open phase card, the
  high band, a done-rail title, a matrix row, a lanes card; the Inbox band and a missing
  project have none.
- Refusals with exact notices: at the top, at the bottom, Inbox, nothing selected, an archived
  project shown by `v`, and a non-project grouping; no file, undo entry, selection or view
  changes on a refusal.
- Group modes and focus: grouped/lanes by priority or horizon refuse; matrix allows; a focused
  project moves among the board's full non-archived order; search uses the real board order.
- Propagation: the kanban's grouped bands, matrix rows and lanes presentation, and the gantt
  project groups read the new `board.projects` order; every `present_rank` value stays
  unchanged, ranked presentation projects keep their rank order, and unranked projects keep the
  shipped board-order tie-break and therefore follow a move.
- One undo entry per move; `u` restores the previous order (including archived places and a
  board whose members changed since), saves atomically, and says so.
- The selection stays on the same task and the view keeps it drawn and scrolled into view,
  whenever the view draws that task; the shipped `_select_first` F-3 relocation still applies
  to a selection the view does not draw (a folded done-rail title).
- The key seat rows (`KEYMAP`), the kanban key bar and `?` map, the README key table and its
  `tests/test_readme.py` spelling re-baseline, the Windows key-delivery record (K/J guaranteed,
  shift+arrows secondary), atomic save and a failed-write rollback, hostile `project_id`
  handling and literal (40-cell clipped) project names in notices.

**Not in:**
- The lens and tags (incT1, incT3, incT4); in a lens, refusing `K`/`J` on another board's
  project is incT3's. No other board's file is read or written here.
- Any change to `present_rank` values, `set_present_order`, the presentation's keys or the
  relative order of ranked presentation projects; unranked projects' view 3 order follows the
  board order (`present_order` is not frozen when any visible project is unranked).
- The Lanes view's (view 1, `views.lanes_of`) pressure ranking: this increment does not change
  its sort; board order only breaks equal-pressure ties (see Questions).
- Any change to sorting (`s`), grouping (`g`), collapsing (`z`), focus (`F`), search (`/`), the
  archived toggle (`v`) or the milestone-class key (`#`).

**Definitions.**
- *Open board*: the board the app has open (`app.board`); it is the only board read or written.
- *Project order*: the order of entries in `board.projects` (the file order). *Move up* is
  delta −1; *move down* is delta +1. A `delta` other than −1 or +1 is a no-op (`False`, order
  unchanged).
- *Non-archived project*: a project whose `archived` flag is not true. `v` (show archived) shows
  archived tasks/projects in views; it does not add archived projects to the move universe.
- *Selected card*: the task `app.selected_task_id` names, whichever kanban presentation draws
  it: an open phase card, a card of the high band, a done-rail title, a matrix row's task or a
  lanes card. A milestone is never selectable in the kanban (LLR-603.1), so it is never the
  selected card.
- *The card's project*: the board project whose id equals the selected task's `project_id`
  (`board.project_by_id(task.project_id)`), or none when the task names no project or an id no
  project of the board holds (the Inbox band, `cards.inbox_task` and `cards.ghost_project_task`
  in `examples.json`).
- *Move universe*: the non-archived projects in `board.projects` order (`fixture.non_archived`);
  the fixture's archived Legacy is not in it and keeps its index 2
  (`archived_places.before`/`after_app_up`).
- *Refused move*: a move that changes nothing — `board.projects`, the board file, the undo
  stack, the selection and the view stay as they were; only the refusal notice (when one is
  listed) is shown. The out-of-kanban no-op and the presentation keys are silent and change
  nothing too.
- *Project-order undo entry*: one entry on the session undo stack holding the project ids in
  their pre-move `board.projects` order; one entry per successful move (I-T2-1's caller
  pushes it). `u` is the existing undo key.
- *`<project>`*: `views.clip(Project.name, 40)` — the stored `Project.name` of the moved or
  refused project, capped at 40 cells with a visible `…` when cut — shown literally
  (`markup=False`); `<reason>` is the write error's text (`str(exc)`) shown literally too.
- *Notices (exact; all with `markup=False`; the move, refusal and save-failure notices carry
  the title `Order`, the undo notice the title `Undo`):*
  - move outcome: `<project> moved up — the kanban and the gantt keep this order; the
    presentation's ranked projects keep their rank (K J there) · u undo`, and the same with
    `down` (`messages.outcome_up`, `messages.outcome_down`);
  - top refusal: `<project> is already first.` (`messages.top`);
  - bottom refusal: `<project> is already last.` (`messages.bottom`);
  - Inbox: `Inbox tasks have no project to move.` (`messages.inbox`);
  - nothing selected: `No card selected.` (`messages.none`);
  - archived project shown by `v`: `<project> is archived — an archived project keeps its
    place.` (`messages.archived`);
  - non-project grouping: `Project order moves in the project grouping — press g.`
    (`messages.group`);
  - undo of a project move: `Project order undone — the projects are back as they were.`
    (`messages.undo`);
  - save failure: `The project order could not be saved: <reason>.` (`messages.save_failed`
    with `reason = denied`).
- *Presentation order*: `models.present_order(board)` (view 3's order: projects with a
  `present_rank` first by rank, then the rest by board order). A move changes no
  `present_rank`, so ranked projects keep their rank order; unranked projects (the default)
  keep the shipped board-order tie-break and therefore follow a move (`present.unranked_*`).
  The order is not frozen whenever any visible project is unranked.

## 2. Source user story

- **US-5602.** As the owner, I move a project up or down in the kanban, and the gantt and the
  lanes follow, so that the projects I care about come first.

## 3. High-level requirements

### HLR-5611 — the project order moves in the kanban
- **Traceability:** US-5602 · I-T2-1 · `fixture.order`, `orders.*`, `archived_places.*`,
  `archived_pair.*`.
- **Statement:** The system shall move the selected card's project one place up or down in
  `board.projects` on `K`/`shift+up` or `J`/`shift+down` in the kanban, swapping it with the
  nearest preceding or following non-archived project while keeping every archived project's
  place.
- **Validation:** `test` — the move through the pilot at layer 0 (`Board.move_project`) and
  through the kanban keys; the saved file reloaded.
- **Numeric pass threshold:** all LLR-5611.n thresholds.
- **Acceptance test(s):** AT-5611.
- **Negative control:** swap with the previous/following entry of `board.projects` regardless
  of archived — `p-ingest` up would swap with `p-old` (`["p-portal","p-app","p-ingest",
  "p-old","p-infra"]`) instead of `orders.ingest_up_crosses_archived` → TC-5941 RED.

### HLR-5612 — the selected card's project
- **Traceability:** US-5602 · `cards.*`, `refusals.*`, `search.*`.
- **Statement:** The system shall resolve the selected card's project from its task in every
  kanban presentation, refuse an Inbox card and an empty selection with their notices, and use
  the full board order while a search filter is active.
- **Validation:** `test` — selection set on each card kind through the pilot; the refusal
  notices and the file untouched.
- **Numeric pass threshold:** all LLR-5612.n thresholds.
- **Acceptance test(s):** AT-5612.
- **Negative control:** resolve the project only for an open phase card — a high-band card or a
  done-rail title is refused or moves no project → TC-5944 RED.

### HLR-5613 — refusals at the two ends
- **Traceability:** US-5602 · `messages.top`, `messages.bottom`, `refusals.top`,
  `refusals.bottom`.
- **Statement:** The system shall refuse an upward move at the first non-archived project and
  a downward move at the last with their exact notices, leaving everything unchanged.
- **Validation:** `test` — `K`/`shift+up` on the first project and `J`/`shift+down` on the last
  through the pilot; the notices, the order, the file's bytes and the undo stack.
- **Numeric pass threshold:** all LLR-5613.n thresholds.
- **Acceptance test(s):** AT-5613.
- **Negative control:** wrap around at an end — `K` on the first project moves it to the bottom
  → TC-5948 RED.

### HLR-5614 — the new order is the board's project order
- **Traceability:** US-5602 · `propagation.*`, `present.*`, `present.unranked_*`.
- **Statement:** The system shall draw the kanban's grouped bands, matrix rows and lanes, and
  the gantt's project groups, in the new `board.projects` order, while leaving every
  `present_rank` value unchanged; ranked presentation projects keep their rank order and
  unranked projects keep the shipped board-order tie-break (and therefore follow a move).
- **Validation:** `test` — the view order from `kanban_order`, `gantt_plan`, `_kanban_matrix`
  and `_kanban_lanes` at layer 0, and the presentation order on the ranked and unranked
  fixtures; the pilot frames after a move.
- **Numeric pass threshold:** all LLR-5614.n thresholds.
- **Acceptance test(s):** AT-5614.
- **Negative control:** derive the presentation order from the moved board order for ranked
  projects — the ranked presentation projects reorder → TC-5954 RED.

### HLR-5615 — one undo entry per move
- **Traceability:** US-5602 · `undo.*`, `messages.undo`.
- **Statement:** The system shall record one project-order undo entry per successful move and,
  on `u`, restore the recorded order (skipping missing projects and keeping new ones after)
  and show the undo notice.
- **Validation:** `test` — moves and `u` through the pilot; the reloaded order; the stale
  member case at layer 0.
- **Numeric pass threshold:** all LLR-5615.n thresholds.
- **Acceptance test(s):** AT-5615.
- **Negative control:** push two entries per move — one `u` after two moves skips the
  intermediate order or requires two presses for one move → TC-5955 RED.

### HLR-5616 — the selection stays on the same task
- **Traceability:** US-5602 · `selection.*`, `selection.folded_80`, `selection.tall_80`.
- **Statement:** The system shall keep the moved task selected and drawn, scrolled into view,
  after a move or its undo whenever the view draws that task; a selection the view does not
  draw is relocated first by the shipped `_select_first` F-3 law (e.g. a folded done-rail title).
- **Validation:** `test` — the selected id, the drawn rows (`line_map`) and the viewport
  through the pilot on an open card, a done-rail title and the tall matrix fixture at 80×24.
- **Numeric pass threshold:** all LLR-5616.n thresholds.
- **Acceptance test(s):** AT-5616.
- **Negative control:** clear the selection or select the first task of the new top band after
  a move → TC-5959 RED.

### HLR-5617 — the keys are in the seat and on the screen
- **Traceability:** US-5602 · `keys.*` · Windows-first rule.
- **Statement:** The system shall bind `K`/`shift+up` and `J`/`shift+down` in the key seat as
  kanban-scoped project-order keys, list them in the kanban's key bar and `?` map only,
  document them in the README, guarantee the move through `K`/`J` alone on every platform,
  and leave the presentation's own `K`/`J` untouched.
- **Validation:** `test` — the raw `KEYMAP` rows, `bar_keys`/`palette_commands`,
  `fit_bar`/`key_bar_plain` at 196/194/118/80, the README key table (`tests/test_keymap.py`
  and `tests/test_readme.py`), pilot presses of `K`, `J`, `shift+up`, `shift+down`, and the
  presentation screen.
- **Numeric pass threshold:** all LLR-5617.n thresholds.
- **Acceptance test(s):** AT-5617.
- **Negative control:** bind only `shift+up`/`shift+down` and omit `K`/`J` — pressing `K` moves
  nothing → TC-5965 RED.

### HLR-5618 — durable save, failure and hostile ids
- **Traceability:** US-5602 · I-T2-1 · `hostile_ids.*`, `literal.*`, `saved.*`.
- **Statement:** The system shall write the board file atomically on a move and its undo,
  roll back and say so when the write fails, treat any unknown, archived or non-string project
  id as no move without raising, and paint every project name literally (clipped to 40 cells)
  in its notices.
- **Validation:** `test` — `write_atomic` spied and made to fail; `Board.move_project` over
  `hostile_ids`; the notifications captured from the pilot, including top/bottom/save-failed
  literal texts and the clipped long name.
- **Numeric pass threshold:** all LLR-5618.n thresholds.
- **Acceptance test(s):** AT-5618.
- **Negative control:** write with `Board.save()` in place of `Board.save_atomic()` — the
  atomic-writer spy records no call and a sabotaged `write_atomic` leaves the file changed →
  TC-5967 RED.

### HLR-5619 — grouping, focus and archived shown
- **Traceability:** US-5602 · `group_modes.*`, `focus.*`, `archived_shown.*`.
- **Statement:** The system shall refuse the move in a priority or horizon project-less
  grouping, allow it in the matrix presentation and when focused on one project, and under
  `v` move an active project while refusing an archived one.
- **Validation:** `test` — `g`/`tab` cycles and `F` focus through the pilot; the notices and
  the order at layer 0 and in the app.
- **Numeric pass threshold:** all LLR-5619.n thresholds.
- **Acceptance test(s):** AT-5619.
- **Negative control:** apply the project-grouping refusal to the matrix presentation — `K`
  in matrix on `p-app` does nothing → TC-5972 RED.

## 4. Low-level requirements

### 4.1 The move in `board.projects` (HLR-5611)

- **LLR-5611.1 — Event.** When `K` or `shift+up` is pressed in the kanban on a selected card
  whose project is non-archived and not the first non-archived project, the system shall swap
  that project's place in `board.projects` with the nearest preceding non-archived project.
  - Threshold: fixture `fixture.order`, selected task `fixture.selected_task` in `p-app` →
    `K` gives `orders.app_up`; `shift+up` gives `orders.app_up`; on `p-ingest` `K` crosses the
    archived `p-old` and gives `orders.ingest_up_crosses_archived`; 3/3 (`examples.json`).
  - *NC:* swap with the immediately preceding entry of `board.projects` regardless of
    archived → `p-ingest` up gives `["p-portal","p-app","p-ingest","p-old","p-infra"]`: RED.
    (TC-5941)
- **LLR-5611.2 — Event.** When `J` or `shift+down` is pressed in the kanban on a selected card
  whose project is non-archived and not the last non-archived project, the system shall swap
  that project's place in `board.projects` with the nearest following non-archived project.
  - Threshold: fixture, `p-app` → `J` gives `orders.app_down`; `shift+down` gives
    `orders.app_down`; on `p-portal` `J` gives `orders.portal_down`; 3/3.
  - *NC:* swap with the immediately following entry regardless of archived → `p-app` down
    swaps with `p-old` giving `["p-portal","p-old","p-app","p-ingest","p-infra"]`: RED.
    (TC-5942)
- **LLR-5611.3 — State.** While the board holds archived projects, the system shall keep every
  archived project at the same index in `board.projects` and in the same order relative to
  every other archived project after any move.
  - Threshold: `archived_places.before` = `{"p-old": 2}` equals
    `archived_places.after_app_up` = `{"p-old": 2}`; the two-archived fixture
    `archived_pair.before` → `archived_pair.after` keeps `archived_before` =
    `archived_after` = `{"a-1": 1, "a-2": 3}`; 2/2.
  - *NC:* rebuild `board.projects` as all non-archived projects and then the archived ones →
    `p-old` leaves index 2 (`{"p-old": 4}` for the 5-entry fixture): RED. (TC-5943)

### 4.2 The selected card's project (HLR-5612)

- **LLR-5612.1 — State.** While a task is selected in the kanban, the system shall resolve the
  card's project as the board project whose id equals the selected task's `project_id`,
  whatever draws the card — an open card, a high-band card, a done-rail title, a matrix row or
  a lanes card.
  - Threshold: `cards.open_card`, `cards.done_rail_title`, `cards.high_band_card`,
    `cards.matrix_row`, `cards.lanes_card` each resolve `p-app` or `p-portal` as
    `examples.json` records; `cards.archived_task_in_active_project` resolves `p-app`; 6/6.
  - *NC:* resolve the project only for an open phase card (refuse the high band or done rail)
    → the high-band card's `K`/`J` does nothing: RED. (TC-5944)
- **LLR-5612.2 — If** the selected task names no project or names a project id no project of
  the board holds, **then the system shall refuse the move with `Inbox tasks have no project to
  move.` and change nothing.**
  - Threshold: `cards.inbox_task.refusal` and `cards.ghost_project_task.refusal` equal
    `messages.inbox`; `refusals.inbox` and `refusals.missing` both have `ok: false`,
    `unchanged: true`; 2/2.
  - *NC:* treat the missing project as `None` and move nothing silently, or crash on no
    project → the notice is absent or the key raises: RED. (TC-5945)
- **LLR-5612.3 — If** no task is selected in the kanban, **then the system shall refuse the
  move with `No card selected.` and change nothing.**
  - Threshold: an empty kanban (no tasks) or `selected_task_id = None` → `K` shows
    `messages.none`, `orders.initial` unchanged; 1/1.
  - *NC:* select the first project's first task or move the first project when nothing is
    selected → order or selection changes: RED. (TC-5946)
- **LLR-5612.4 — State.** While a `/` search filter is active in the kanban, the system shall
  move the selected card's project within the open board's full non-archived project order,
  not the filtered project list.
  - Threshold: fixture query `inicio` (`search.query`): `search.filtered_projects_before` =
    `["p-app"]`, `search.real_order_before` = `orders.initial`; `K` on `p-app` gives
    `search.real_order_after` = `orders.app_up` while `search.filtered_projects_after` stays
    `["p-app"]`; 2/2.
  - *NC:* move inside the filtered project list (only `p-app`, so an end) → the real order
    stays `orders.initial`: RED. (TC-5947)

### 4.3 Refusals at the ends (HLR-5613)

- **LLR-5613.1 — If** the selected card's project is the first non-archived project and
  `K`/`shift+up` is pressed, **then the system shall show `<project> is already first.` and
  leave everything unchanged.**
  - Threshold: fixture selected card in `p-portal`, `K` → notice `messages.top`, and
    `refusals.top.ok` is false with `refusals.top.order` = `orders.initial`; 1/1.
  - *NC:* wrap the move to the bottom around the end → the order changes and no top notice is
    shown: RED. (TC-5948)
- **LLR-5613.2 — If** the selected card's project is the last non-archived project and
  `J`/`shift+down` is pressed, **then the system shall show `<project> is already last.` and
  leave everything unchanged.**
  - Threshold: fixture selected card in `p-infra`, `J` → notice `messages.bottom`, and
    `refusals.bottom.ok` is false with `refusals.bottom.order` = `orders.initial`; 1/1.
  - *NC:* wrap the move to the top around the end → the order changes and no bottom notice is
    shown: RED. (TC-5949)
- **LLR-5613.3 — State.** While a move is refused, the system shall leave `board.projects`,
  the board file, the undo stack, the selection and the view unchanged.
  - Threshold: each refusal in `refusals.*` (`top`, `bottom`, `inbox`, `missing`, `archived`,
    `archived_down`) shows `ok: false` and `unchanged: true`; through the pilot the board
    file's bytes, the file's modification stamp, the undo stack length and
    `selected_task_id` are identical before and after the key; 6/6.
  - *NC:* push an undo entry or save the board on a refused key → the stack length or file
    stamp changes: RED. (TC-5950)

### 4.4 The new order in the views (HLR-5614)

- **LLR-5614.1 — Event.** When a project move succeeds, the system shall draw the kanban's
  grouped project bands in the new `board.projects` order on the next repaint.
  - Threshold: `propagation.before.kanban_bands` =
    `["Portal Acme","App móvil","Ingest de datos","Infra","Inbox"]`; after `p-app` up,
    `propagation.after.kanban_bands` =
    `["App móvil","Portal Acme","Ingest de datos","Infra","Inbox"]`; 1/1.
  - *NC:* keep the pre-move band order (return the groups in `board.projects` order as they
    were before the move) → after the move the first two bands stay `Portal Acme, App móvil`:
    RED. (TC-5951)
- **LLR-5614.2 — Event.** When a project move succeeds, the system shall draw the gantt's
  project groups in the new `board.projects` order on the next repaint.
  - Threshold: `propagation.before.gantt_groups` =
    `["Portal Acme","App móvil","Ingest de datos","Infra","Inbox"]`;
    `propagation.after.gantt_groups` =
    `["App móvil","Portal Acme","Ingest de datos","Infra","Inbox"]`; 1/1.
  - *NC:* sort gantt groups by project name instead of board order → the order becomes
    `["App móvil","Infra","Ingest de datos","Portal Acme","Inbox"]`, not
    `propagation.after.gantt_groups`: RED. (TC-5952)
- **LLR-5614.3 — Event.** When a project move succeeds, the system shall draw the kanban's
  lanes presentation and matrix rows in the new `board.projects` order on the next repaint, as
  the actual renderers paint them at 118×30 (including the Inbox row and clipped lane/row
  labels).
  - Threshold: `propagation.after.kanban_lanes` =
    `["▐ APP MÓVIL","▐ PORTAL ACME","▐ INGEST DE DATOS","▐ INFRA","▐ INBOX"]`;
    `propagation.after.matrix_rows` = `["▐ App móvil","▐ Portal Acme","▐ Ingest de d…",
    "▐ Infra","▐ Inbox"]` (`propagation.before` holds the pre-move painted rows); 2/2.
  - *NC:* keep matrix rows in the pre-move order → `matrix_rows[0]` still `▐ Portal Acme`:
    RED. (TC-5953)
- **LLR-5614.4 — State.** While the board's project order changes, the system shall keep every
  project's `present_rank` value unchanged; ranked projects keep their rank order and unranked
  projects keep the shipped board-order tie-break and therefore follow a move.
  - Threshold: fixture with ranks (`present.ranks_before` = `{"p-portal": 2, "p-app": 1,
    "p-old": null, "p-ingest": 3, "p-infra": 0}`) after `p-app` up: `present.ranks_after`
    equals `present.ranks_before` and `present.order_after` equals `present.order_before` =
    `["p-infra","p-app","p-portal","p-ingest"]`, while `present.board_order_after` =
    `orders.app_up`; on the unranked fixture `present.unranked_ranks_after` equals
    `present.unranked_ranks_before` (all `null`) and `present.unranked_order_after` =
    `["p-app","p-portal","p-ingest","p-infra"]` follows `present.unranked_board_order_after`,
    unlike `present.unranked_order_before` = `["p-portal","p-app","p-ingest","p-infra"]`;
    4/4.
  - *NC:* recompute `present_rank` from the new board positions → `p-app`'s rank changes from
    1 to 0 and the ranked presentation's order no longer equals `present.order_before`: RED.
    (TC-5954)

### 4.5 Undo (HLR-5615)

- **LLR-5615.1 — Event.** When a project move succeeds, the system shall push exactly one
  project-order undo entry holding `board.projects` as it was before the move.
  - Threshold: `undo.initial` → `K` on `p-app` = `undo.after_first`; then `J` on `p-portal`
    = `undo.after_second`; one `u` gives `undo.one_undo` = `undo.after_first`; a second `u`
    gives `undo.two_undos` = `undo.initial`; 4/4.
  - *NC:* push two entries per move (or none) → one `u` lands on `undo.initial`/does nothing
    instead of `undo.one_undo`: RED. (TC-5955)
- **LLR-5615.2 — Event.** When `u` is pressed with a project-order undo entry at the top of the
  undo stack, the system shall restore `board.projects` to the entry's recorded order,
  including archived projects' places.
  - Threshold: `undo.one_undo` after one `u` (archived `p-old` back at index 2); the
    two-archived fixture `archived_pair.before` → move → `archived_pair.after` →
    `u` restores `archived_pair.before` (archived indices `{"a-1": 1, "a-2": 3}`); 2/2.
  - *NC:* restore the non-archived projects in order and append archived ones at the end →
    `p-old` is no longer at index 2: RED. (TC-5956)
- **LLR-5615.3 — If** the board's projects differ from those recorded in the project-order
  undo entry, **then the system shall restore the remaining recorded projects in their
  recorded order, followed by any project not recorded in its current order.** Restoring
  matches projects by identity/position (per-id queues of the objects, or an index permutation
  over the pre-undo list), never a `{p.id: p}` map, so duplicate project ids keep every object.
  - Threshold: `undo.stale.recorded` = `orders.initial`; after `p-app` up, `p-ingest` deleted
    and `p-new` appended, the board is `undo.stale.after_change` = `["p-app","p-portal",
    "p-old","p-infra","p-new"]`; `u` gives `undo.stale.restored` = `["p-portal","p-app",
    "p-old","p-infra","p-new"]`; on the duplicate-id board `undo.duplicate_ids` (recorded
    `["p-dup","p-2","p-dup","p-3"]`, `after_change` `["p-dup","p-dup","p-3","p-new"]`) `u`
    gives `restored` ids `["p-dup","p-dup","p-3","p-new"]` and `restored_names` =
    `["Dup A","Dup B","Three","New"]`; 2/2.
  - *NC:* build the restored list only from the recorded ids → `p-new` disappears from
    `board.projects`, or restore through a `{p.id: p}` map → the duplicate-id board loses
    `Dup A` (`["Dup B","Dup B","Three","New"]`): RED. (TC-5957)
- **LLR-5615.4 — Event.** When a project-order undo completes, the system shall show
  `Project order undone — the projects are back as they were.`
  - Threshold: `u` after a move → one notice with `messages.undo`, `markup=False`; the
    single-task notice `Undone — <task> is back as it was.` is absent; 1/1.
  - *NC:* fall through to the single-task undo notice (or show nothing) → the notice differs:
    RED. (TC-5958)

### 4.6 Selection and visibility (HLR-5616)

- **LLR-5616.1 — Event.** When a move or its undo succeeds, the system shall keep
  `selected_task_id` on the same task whenever the view draws that task; a selection the view
  does not draw is relocated by the shipped `_select_first` F-3 law (e.g. a folded done-rail
  title at 80×24).
  - Threshold: `selection.selected_task` = `t-app-done` (a done-rail title drawn at 118×30)
    before `p-app` up stays `selection.after` = `t-app-done`, with
    `selection.project_after` = `p-app`; an open card `t-app-1` stays selected on `K` and after
    `u`; at 80×24 the folded done-rail selection `t-app-done` moves to
    `selection.folded_80.selected_after` = `t-portal-high` at row 4 before any move; 3/3.
  - *NC:* clear the selection or select the first card of the top band after the move → the
    selected id differs: RED. (TC-5959)
- **LLR-5616.2 — Event.** When a move succeeds, the system shall keep the selected task drawn
  in the kanban and scrolled into view.
  - Threshold: on the 26-project tall matrix fixture at 80×24 (`selection.tall_80`), after
    `p-26` up `line_map[t-26]` is `row_after` = 27, at least the viewport height 22, with
    `scroll_offset.y` = `top_after` = 7 > 0 and the row inside `[7, 29)`; at 118×30 the open
    card `t-app-1` stays drawn and inside the viewport; 2/2.
  - *NC:* do not scroll after the move (reset the viewport to the top, `scroll_offset.y = 0`)
    → the selected row 27 lies outside the visible rows `[0, 22)`: RED. (TC-5960)

### 4.7 The key seat and discovery (HLR-5617)

- **LLR-5617.1 — Ubiquitous.** The system shall declare in the key seat the kanban-scoped row
  `keys="K,shift+up"`, `show="K"`, `action="project_move(-1)"`, `label="Proj↑"`,
  `views=("kanban",)`, `group="kanban"`, `bar=True`.
  - Threshold: the raw `keymap.KEYMAP` row equals `keys.up` (`examples.json`); 1/1.
  - *NC:* bind only `shift+up` (dropping `K` from `keys`) or show/label it differently →
    the raw row differs and `K` does not move: RED. (TC-5961)
- **LLR-5617.2 — Ubiquitous.** The system shall declare in the key seat the kanban-scoped row
  `keys="J,shift+down"`, `show="J"`, `action="project_move(1)"`, `label="Proj↓"`,
  `views=("kanban",)`, `group="kanban"`, `bar=True`.
  - Threshold: the raw `keymap.KEYMAP` row equals `keys.down` (`examples.json`); 1/1.
  - *NC:* bind only `shift+down` (dropping `J`) → the raw row differs and `J` does not move:
    RED. (TC-5962)
- **LLR-5617.3 — State.** While the kanban is shown, the system shall list `K Proj↑` and
  `J Proj↓` in the key bar's more layer and in the `?` map; in every other view it shall list
  neither.
  - Threshold: `bar_keys("kanban", "more")`, `palette_commands("kanban")` and the `?` help's
    kanban band hold both rows (`keys.bar.kanban_more_has_up`/`_down`,
    `keys.bar.kanban_palette_has_up`/`_down` true); `bar_keys(view, ...)` for `swimlanes`,
    `agenda`, `gantt` and `focus` hold neither (`keys.bar.gantt_more_has_neither` true); the
    primary kanban bar omits both (`keys.bar.kanban_primary_has_neither` true); at the normal
    widths `fit_bar(196/194/118, "kanban", "more")` and `key_bar_plain` show `K` and `J`
    (`keys.bar.widths["196"|"194"|"118"].shows_K`/`shows_J` true), and the 196, 194, 118 and 80
    outputs equal `keys.bar.widths` (at 80 the tail drops with `+22`); 4/4.
  - *NC:* scope the rows `views=("kanban","gantt")` → the gantt bar lists them: RED. (TC-5963)
- **LLR-5617.4 — Ubiquitous.** The system shall document both bindings in the README's key
  table with the seat's exact spellings `` `K,shift+up` `` and `` `J,shift+down` ``, and
  describe the kanban project-order move in the README.
  - Threshold: `tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat` and
    `tests/test_readme.py::test_TC_120_every_key_the_readme_documents_is_bound` both pass
    (with `tests/test_readme.py` `spelled` re-baselined to add `"K,shift+up": "K"` and
    `"J,shift+down": "J"`); the README lines hold both exact backticked spellings; 3/3.
  - *NC:* document only `K` and `J` without the seat's spelling `K,shift+up` → both shipped
    README-table tests fail: RED. (TC-5964)
- **LLR-5617.5 — State.** While the app runs on any platform, the system shall move the project
  on `K` or `J` alone, without requiring `shift+up` or `shift+down`.
  - Threshold: in the kanban, `K` moves up and `J` moves down through the pilot (the character
    events a terminal delivers, `events.Key("K","K")` / `events.Key("J","J")`); the same moves
    through `shift+up` / `shift+down` (`events.Key("shift+up", None)` /
    `events.Key("shift+down", None)`); 4/4.
  - *NC:* keep only the shift bindings, or make the action require an uppercase-modified event
    → `K`/`J` change nothing: RED. (TC-5965)
- **LLR-5617.6 — State.** While the presentation is open in view 3, the system shall keep
  `K`/`J` and `shift+up`/`shift+down` bound to the presentation's `reorder(-1)`/`reorder(1)`
  (`keys.presentation`: `shift+up,K` → `reorder(-1)`, `shift+down,J` → `reorder(1)`) and
  shall not change `board.projects`.
  - Threshold: `keys.presentation.up` = `{"keys":"shift+up,K","action":"reorder(-1)"}` and
    `keys.presentation.down` = `{"keys":"shift+down,J","action":"reorder(1)"}`; pressing `K`
    in view 3 moves the presentation order and saves `present_rank`, leaving
    `board.projects` unchanged; 2/2.
  - *NC:* route the presentation's `K` to `project_move(-1)` → `board.projects` changes in the
    presentation: RED. (TC-5966)

**Key delivery record (Windows first, Textual 8.2.8 from
`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual`).**

| Key | Reaches the app on Windows Terminal? | Evidence (Textual 8.2.8 source) | Fallback |
|---|---|---|---|
| `K` | Yes — guaranteed printable character | `drivers/windows_driver.py:90-106` starts `win32.EventMonitor`; `drivers/win32.py:176-179` enables `ENABLE_VIRTUAL_TERMINAL_INPUT`; `drivers/win32.py:268-278` collects `KEY_EVENT.uChar.UnicodeChar` on key-down (a Shift+k / Caps-K record has VirtualKeyCode ≠ 0 so it is not filtered); `_xterm_parser.py:454-466` turns the one alphanumeric character `K` into `events.Key("K", "K")`, which the seat's `K` binding matches. | `shift+up` is the secondary alias (not relied on) |
| `J` | Yes — guaranteed printable character | Same path: `UnicodeChar` `J` → `_xterm_parser.py:454-466` → `events.Key("J", "J")`, matched by the seat's `J` binding. | `shift+down` is the secondary alias (not relied on) |
| `shift+up` | Not guaranteed — secondary only | Textual defines `Keys.ShiftUp = "shift+up"` (`keys.py:105`) and maps the CSI/rxvt sequences `\x1b[1;2A` and `\x1b[a` to it (`_ansi_sequences.py:234,241`); the parser yields `Key("shift+up", None)` (verified with `XTermParser`). But the Windows driver reads raw console `UnicodeChar` records, not a POSIX byte stream, and `win32.py:273-277` drops records with a control state and `wVirtualKeyCode == 0`; the repo's own precedent pairs `shift+up/down` with `K`/`J` for terminals that drop shift+arrows (`keymap.PRESENT_KEYS:256-257`; `README.md:350`). No Windows-terminal test proves modifier+arrow delivery. | `K` |
| `shift+down` | Not guaranteed — secondary only | Same: `keys.py:106`, `_ansi_sequences.py:235,242`, `XTermParser` → `Key("shift+down", None)`; Windows input path as above. | `J` |

### 4.8 Durability, failure and hostile input (HLR-5618)

- **LLR-5618.1 — Event.** When a move or its undo succeeds, the system shall write the board
  file atomically (`models.write_atomic` semantics: a temporary file beside the resolved
  file, then a replace), so the file on disk holds either the previous bytes or the complete
  new board.
  - Threshold: a spy on `taskboard.models.write_atomic` records one call on a move and one
    on its undo; after `p-app` up and save, the reloaded order equals `saved.order` =
    `saved.reloaded_order` = `orders.app_up`; 3/3.
  - *NC:* call `Board.save()` in place of `Board.save_atomic()` → the atomic-writer spy records
    zero calls for the move: RED. (TC-5967)
- **LLR-5618.2 — If** the board file cannot be written when a move or its undo runs, **then
  the system shall restore the order in memory held before the key (matching the exact
  pre-key objects by identity/position, never a `{p.id: p}` map, so duplicate project ids keep
  every object), keep any undo entry the key consumed, and show `The project order could not
  be saved: <reason>.`**
  - Threshold: with `taskboard.models.write_atomic` raising `PermissionError("denied")`,
    `K` on `p-app` leaves `board.projects` = `orders.initial`, the file bytes unchanged, the
    stack length unchanged and shows `messages.save_failed` = `The project order could not be
    saved: denied.`; with an undo entry and the same failure, the board stays at
    `undo.after_first`, the entry stays on the stack and the same notice appears; on the
    duplicate-id board `undo.duplicate_ids` with an undo entry and the same failure, the board
    keeps `after_change` ids and `after_change_names` = `["Dup A","Dup B","Three","New"]` and
    the entry stays on the stack; 3/3.
  - *NC:* keep the swapped order in memory after the failure (or let the exception escape) →
    the order differs / the action raises instead of notifying, or roll the failed undo back
    through a `{p.id: p}` map → the duplicate-id board loses `Dup A`: RED. (TC-5968)
- **LLR-5618.3 — If** a move is requested with a project id that names no project, names an
  archived project, or is not a project id string, or with a delta other than −1 or +1,
  **then the system shall report no move and leave `board.projects` unchanged, never raising.**
  - Threshold: `hostile_ids` — `null`, `7`, `["x"]`, `{"x": 1}`, `"missing"` and `"p-old"` —
    each gives `ok: false`, `order` = `orders.initial`, `unchanged: true`;
    `refusals.archived_down` and `refusals.missing` likewise; `hostile_deltas` — `delta` `0`
    and `delta` `2` on `p-app` — each gives `ok: false`, `order` = `orders.initial`,
    `unchanged: true`; 10/10.
  - *NC:* index `board.projects` with the raw argument or test `archived` without checking the
    lookup → `7` or `["x"]` raises / mutates, or treat `delta` `2` as a move → `hostile_deltas`
    order changes: RED. (TC-5969)
- **LLR-5618.4 — Ubiquitous.** The system shall show a project's stored name literally
  (clipped to 40 cells with `views.clip`) in every project-order notice, never parsing markup.
  - Threshold: project named `[b]App[/b]` → outcome notice equals `literal.outcome`
    (`[b]App[/b] moved up — the kanban and the gantt keep this order; the presentation's ranked
    projects keep their rank (K J there) · u undo`); project `[b]Legacy[/b]` → archived
    refusal equals `literal.refusal` (`[b]Legacy[/b] is archived — an archived project keeps
    its place.`); top and bottom refusals equal `literal.top` and `literal.bottom`; a write
    error `[b]denied[/b]` gives `literal.save_failed`; the long name `literal.long_name` clips
    to `literal.clipped_name` (40 cells) and its top refusal equals `literal.long_top`; every
    notification passes `markup=False` and title `Order` (or `Undo` for undo); 6/6.
  - *NC:* notify with markup on (drop `markup=False`) → the bracket tags render as markup
    rather than the literal `[b]App[/b]`: RED. (TC-5970)

### 4.9 Grouping, focus and archived shown (HLR-5619)

- **LLR-5619.1 — If** the kanban groups by priority or horizon in the grouped or lanes
  presentation, **then the system shall refuse the move with `Project order moves in the
  project grouping — press g.` and change nothing.**
  - Threshold: `group_modes.grouped_priority`, `grouped_horizon`, `lanes_priority` and
    `lanes_horizon` each have `allowed: false` and `message` = `messages.group`; pressing `K`
    in grouped priority on `p-app` leaves `orders.initial`; 4/4.
  - *NC:* allow the move in grouped priority → `board.projects` changes while no project band
    is drawn: RED. (TC-5971)
- **LLR-5619.2 — State.** While the kanban is in the matrix presentation, the system shall
  move the selected card's project regardless of `kanban_group`, because matrix rows are
  projects.
  - Threshold: `group_modes.matrix_priority` has `presentation: "matrix"`, `group:
    "priority"`, `allowed: true`; cycle `g` to priority, `tab` to matrix, `K` on `p-app` →
    `orders.app_up` and the success notice `messages.outcome_up`; 2/2.
  - *NC:* apply the priority-group refusal to the matrix presentation too → `K` is refused and
    the order stays `orders.initial`: RED. (TC-5972)
- **LLR-5619.3 — State.** While the kanban is focused on one project (`F`), the system shall
  move the selected card's project one place among all non-archived projects of the board,
  not only the focused subset.
  - Threshold: `focus.focused_project` = `p-app`, selected `focus.selected_task` = `t-app-1`
    → `K` gives `focus.order_after_up` = `orders.app_up` and `focus.message` =
    `messages.outcome_up`; 1/1.
  - *NC:* move only within the focused subset (one project, an end) → the order stays
    `orders.initial`: RED. (TC-5973)
- **LLR-5619.4 — If** the selected card's project is archived (visible because `v` is on),
  **then the system shall refuse the move with `<project> is archived — an archived project
  keeps its place.` and change nothing.**
  - Threshold: selected task `t-old-1` of archived `p-old` with `v` on → notice
    `archived_shown.archived_refusal` = `messages.archived`, order `orders.initial`; both
    `refusals.archived` and `refusals.archived_down` unchanged; 2/2.
  - *NC:* move the archived project among the archived ones (or into the active order) → the
    order changes: RED. (TC-5974)
- **LLR-5619.5 — State.** While archived tasks are shown (`v`), the system shall move a
  selected card whose project is not archived among the non-archived projects, skipping every
  archived project, and keep archived projects' places.
  - Threshold: `archived_shown.show_archived` true, selected `t-app-1` in `p-app`, `J` →
    `archived_shown.order_after_down` =
    `["p-portal","p-ingest","p-old","p-app","p-infra"]` (skipping archived `p-old` at index 2)
    and `archived_shown.archived_positions` = `{"p-old": 2}`; 1/1.
  - *NC:* treat `v` as a blanket refusal, or count the archived `p-old` as the next neighbour
    → the order stays `orders.initial` or swaps with `p-old`: RED. (TC-5975)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over a board written to `tmp_path`
(the fixture from `examples/compute_examples.py`, with keys/ids as `examples.json`), pressing
the real keys; `tests/conftest.py` points `Path.home()` at a temporary folder. `K`/`J` are
pressed as `pilot.press("K")` / `pilot.press("J")`; the shift aliases as
`pilot.press("shift+up")` / `pilot.press("shift+down")`, which is the Textual key those names
produce from the terminal sequences recorded in the key-delivery table. Notifications are read
from `app.notify` (monkeypatched or the screen's toast list), with their `markup` argument.

- **AT-5611** — the move and the file. Fixture board on disk; view `4` (kanban, grouped
  project), select `t-app-1`; `K` → `board.projects` is `orders.app_up`, the file reloads to
  `orders.app_up`, and one notice reads `messages.outcome_up`; `J` → `orders.initial` and
  `messages.outcome_down`; `shift+up`/`shift+down` do the same; on `t-ingest-1` `K` gives
  `orders.ingest_up_crosses_archived` with `p-old` still at index 2; the two-archived fixture
  keeps `archived_pair.archived_after`.
  - Covers HLR-5611, LLR-5611.1, LLR-5611.2, LLR-5611.3.
- **AT-5612** — the selected card's project. Fixture on disk:
  - select the open card `t-app-1`, the high-band card `t-portal-high` (then `J`), the
    done-rail title `t-app-done` (then `K`), the matrix row (`tab` twice) and the lanes card
    (`tab`) — each moves its task's project as `cards.*` names and its notice names that
    project;
  - select the Inbox card `t-inbox` (and the ghost-project card `t-ghost`) → `K`/`J` shows
    `messages.inbox`, `orders.initial` unchanged; with no selection (empty board or
    `selected_task_id = None`) `K` shows `messages.none`, nothing changes;
  - with `/` filter `inicio` active, `K` on `t-app-1` gives `search.real_order_after` and the
    filter still shows the single filtered project `search.filtered_projects_after`.
  - Covers HLR-5612, LLR-5612.1, LLR-5612.2, LLR-5612.3, LLR-5612.4.
- **AT-5613** — the two ends. Fixture selected on `t-portal-1` (project first): `K` and
  `shift+up` show `messages.top`; on `t-infra-1` (project last): `J` and `shift+down` show
  `messages.bottom`; each key leaves the order `orders.initial`, the file bytes and its
  modification time unchanged, the undo stack length unchanged, and the selection where it
  was.
  - Covers HLR-5613, LLR-5613.1, LLR-5613.2, LLR-5613.3.
- **AT-5614** — the order propagates, ranked presentation projects keep rank and unranked
  projects follow the board order. Fixture with ranks;
  after `K` on `t-app-1`, the grouped kanban band rules read `propagation.after.kanban_bands`,
  the gantt (view `3`) groups read `propagation.after.gantt_groups`, `tab` to matrix and lanes
  reads the painted labels `propagation.after.matrix_rows` (including `▐ Inbox` and
  `▐ Ingest de d…`) and `propagation.after.kanban_lanes` (`▐ APP MÓVIL` … `▐ INBOX`); `R` then
  `3` shows the projects in `present.order_after` and the board file's `present_rank` values
  equal `present.ranks_after` = `present.ranks_before`; on the unranked fixture, `R` then `3`
  shows `present.unranked_order_after` following `present.unranked_board_order_after` while
  `present.unranked_ranks_after` stays equal to `present.unranked_ranks_before`.
  - Covers HLR-5614, LLR-5614.1, LLR-5614.2, LLR-5614.3, LLR-5614.4.
- **AT-5615** — one undo entry per move. Fixture; `K` on `p-app` (`undo.after_first`), then
  `J` on `p-portal` (`undo.after_second`); `u` → `undo.one_undo` with one notice
  `messages.undo`; `u` again → `undo.two_undos` = `orders.initial`; after a move, delete
  `p-ingest` and append `p-new` through the app's project delete (`P` → `d`, confirmed) and
  project add (`p` form) — neither an undo entry — then `u` → `undo.stale.restored`; the file
  on disk matches each restored order.
  - Covers HLR-5615, LLR-5615.1, LLR-5615.2, LLR-5615.3, LLR-5615.4.
- **AT-5616** — the selection stays. Fixture at 118×30: select `t-app-1`, `K` → `t-app-1`
  still selected, its title in the drawn kanban and its row inside the viewport; select the
  done-rail title `t-app-done` (drawn at 118×30), `K` → still `t-app-done` (`selection.after`);
  `u` → still selected; at 80×24 the folded done-rail title is relocated by F-3 to
  `selection.folded_80.selected_after` (`t-portal-high`, row 4) before any move; on the
  26-project tall matrix fixture at 80×24 (`selection.tall_80`), after `p-26` up
  `line_map[t-26]` is row 27 ≥ viewport height 22, `scroll_offset.y` = 7 > 0, and the row lies
  inside `[7, 29)`.
  - Covers HLR-5616, LLR-5616.1, LLR-5616.2.
- **AT-5617** — the keys and the maps. Raw `KEYMAP` rows equal `keys.up`/`keys.down`;
  `bar_keys("kanban","more")`, `palette_commands("kanban")` and the painted `?` kanban band
  hold `K Proj↑` and `J Proj↓`, while the other views' bars do not; `fit_bar`/`key_bar_plain`
  at 196/194/118/80 equal `keys.bar.widths` (`K` and `J` shown at 196, 194 and 118; at 80 the
  tail drops with `+22`); the README key table holds both exact spellings and both README
  oracles (`tests/test_keymap.py` and the re-baselined `tests/test_readme.py`) pass; `K`/`J`
  and `shift+up`/`shift+down` each move; `R` then `3` and `K` moves the presentation order
  (`keys.presentation`) without changing `board.projects`; in swimlanes/agenda/gantt/focus
  `K`/`J` change nothing and show no notice.
  - Covers HLR-5617, LLR-5617.1, LLR-5617.2, LLR-5617.3, LLR-5617.4, LLR-5617.5,
    LLR-5617.6.
- **AT-5618** — save, failure, hostile ids and literal names. Spy on
  `taskboard.models.write_atomic`: `K` and `u` each call it once and the reloaded order is
  `saved.reloaded_order`; then make it raise `PermissionError("denied")`: `K` leaves the order
  and file unchanged and shows `messages.save_failed` with title `Order` and `markup=False`,
  and an undo leaves its entry on the stack; with the fixture's hostile ids (`hostile_ids`) the
  method returns false and never raises; projects named `[b]App[/b]`, `[b]Legacy[/b]`,
  `[b]Portal[/b]` and `[b]Infra[/b]` produce `literal.outcome`, `literal.refusal`,
  `literal.top` and `literal.bottom`; a write error `[b]denied[/b]` produces
  `literal.save_failed`; the long name clips to `literal.clipped_name` (`literal.long_top`);
  every notification passes `markup=False` and title `Order` (or `Undo` for undo).
  - Covers HLR-5618, LLR-5618.1, LLR-5618.2, LLR-5618.3, LLR-5618.4.
- **AT-5619** — grouping, focus and `v`. Fixture: `g` to priority (and horizon), `K`/`J` show
  `messages.group` and change nothing; `tab` to matrix with `g` still priority, `K` moves
  `p-app` up (`orders.app_up`); `F` focuses `p-app`, `K` still gives `orders.app_up` and
  `messages.outcome_up`; `v` on with `t-app-1` selected, `J` gives
  `archived_shown.order_after_down` with `p-old` at index 2; `v` on with `t-old-1` selected,
  `K`/`J` show `messages.archived` and change nothing.
  - Covers HLR-5619, LLR-5619.1, LLR-5619.2, LLR-5619.3, LLR-5619.4, LLR-5619.5.

## 6. Slice of functions to change (verified at file:line on `dc9f7ed`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/models.py` | `Board.move_project(project_id, delta) -> bool` (new, beside `add_project` `models.py:1456`, after `visible_projects` `models.py:1339`) | I-T2-1: find the project among `board.projects` (unknown / archived / hostile id → `False`, unchanged, no raise); take the non-archived projects in file order; swap the found project's entry with the nearest preceding (`delta = -1`) or following (`delta = +1`) non-archived entry in `board.projects`; return `True`; archived entries never move and keep their indices; no save here | LLR-5611.1, LLR-5611.2, LLR-5611.3, LLR-5618.3 |
| 2 | `taskboard/app.py` | `TaskboardApp.action_project_move(delta)` (new, beside the kanban actions `action_kanban_sort` `app.py:5240` / `action_kanban_group` `app.py:5249`) | view guard (not `kanban` → silent no-op); grouping guard (grouped/lanes with `kanban_group` priority/horizon → `messages.group` warning with `markup=False`, title `Order`, nothing written; matrix allowed); resolve selected task/project (none → `messages.none`; no project/unknown → `messages.inbox`; archived project → `messages.archived`) with `markup=False`, title `Order`; `<project>` = `views.clip(name, 40)`; snapshot the pre-move project ids; call `self.board.move_project(pid, delta)` (False at the ends → `messages.top`/`messages.bottom` warning with `markup=False`, title `Order`, nothing written); push one `{"project_order": <ids>}` undo entry; save with `self.board.save_atomic()`; on `OSError` restore the pre-move ids, pop the entry, show `messages.save_failed` warning (`markup=False`, title `Order`) and return; `refresh_view()`; show the `messages.outcome_up`/`outcome_down` notice (`markup=False`, title `Order`) | LLR-5611.1–.3, LLR-5612.1–.4, LLR-5613.1–.3, LLR-5614.1–.4, LLR-5615.1, LLR-5616.1–.2, LLR-5617.5, LLR-5618.1–.4, LLR-5619.1–.5 |
| 3 | `taskboard/app.py` | `TaskboardApp.action_undo` (`app.py:4599`) | add a `"project_order"` branch before the single-task fall-through: pop the entry; apply its recorded ids to `self.board.projects` (recorded remaining in order, unrecorded after in current order, missing skipped); `save_atomic()`; on `OSError` restore the pre-undo order, re-append the entry, show `messages.save_failed` warning (`markup=False`, title `Order`) and return; `refresh_view()`; show `messages.undo` (`markup=False`, title `Undo`). The task, cascade, milestones, migration and templates branches are unchanged | LLR-5615.1–.4, LLR-5618.1, LLR-5618.2 |
| 4 | `taskboard/app.py` | `TaskboardApp.BOARD_ACTIONS` (`app.py:2884`) | add `"project_move"` (the kanban-scoped action's base name, as `s`/`g`/`z`/`F` and `u` are registered; only the four-seat tests read `BOARD_ACTIONS`, no production code consults it today and `check_action` does not use it) | LLR-5617.1, LLR-5617.2, LLR-5617.3 |
| 5 | `taskboard/keymap.py` | `KEYMAP` (`keymap.py:55`; kanban-only block after `z` `keymap.py:132`, before `F` at `:136`) | add `Key("K,shift+up", "K", "project_move(-1)", "Proj↑", views=("kanban",), group="kanban")` and `Key("J,shift+down", "J", "project_move(1)", "Proj↓", views=("kanban",), group="kanban")` (one row per direction; no new action shares a row; labels unique; the seat order puts them before the misc globals so `fit_bar(118, "kanban", "more")` shows both) | LLR-5617.1, LLR-5617.2, LLR-5617.3, LLR-5617.5 |
| 6 | `README.md` (docs, not a source file) + `tests/test_readme.py` (test re-baseline) | key table beside `s g z` (`README.md:176`), the kanban prose (`README.md` §Kanban), and `tests/test_readme.py:141-147` | add the row documenting the exact seat spellings `` `K,shift+up` `` / `` `J,shift+down` `` and one sentence that `K`/`J` move the selected card's project in the kanban, the gantt following, ranked presentation projects keeping their rank and unranked following the board order (`K`/`J` there); re-baseline `tests/test_readme.py`'s `spelled` map with `"K,shift+up": "K"` and `"J,shift+down": "J"` (or split comma spellings in that test) so both README oracles pass | LLR-5617.4 |

**Count:** 5 slice units in 3 source files (`models.py`, `app.py`, `keymap.py`) inside the
increment's budget of 4 source files, plus `README.md` (docs) and `tests/test_readme.py` (test
re-baseline). Unit 1 does not save; unit 2
saves atomically and guards every refusal; unit 3 restores the order and owns the undo notice.
No change is needed to `taskboard/views.py` (every kanban/gantt/lanes order seat already reads
`board.projects` through `_kanban_groups`/`kanban_order`/`gantt_plan`), to `models.present_order`
or `set_present_order`, to `models.write_atomic`/`Board.save_atomic`, to `TaskboardApp.__init__`,
`switch_board` (the existing undo-stack clear already drops project-order entries), `_select_first`
(the selected id stays in the nav columns; `refresh_view` scrolls it), or to `app_bindings`
(generated from `KEYMAP`). The shipped `tests/test_keymap.py` constraints kept: one row per
action (`test_no_two_shown_keys_share_an_action`), unique keys/shows/labels
(`test_the_seat_has_no_duplicate_keys_or_labels`), rows before the arrow block, every bar/README
surface derived from the raw seat, and the README table spelling; `tests/test_readme.py`'s key
spelling map is re-baselined as incT3 §8 does for its `%` spelling map.

This increment changes no other source file: `taskboard/modals.py` is incT1's tags slice (the
project form's Tags field), not incT2's; it appears in the integrated batch diff only through
incT1 and is not edited here.

## 7. Counts

9 HLR, 35 LLR, 9 AT, 35 TC (TC-5941..5975); 3 source files, 5 slice units, plus README (docs)
and `tests/test_readme.py` (test re-baseline).

## 8. Amended or superseded canon requirements

| Id | Disposition | Reason |
|---|---|---|
| HLR-2102 | amended (active) | Its “board order breaking ties” is now the user-orderable file order (`K`/`J` via `Board.move_project`); its clause “every other view shall keep the board's project order” now means that moved file order, while the `present_rank` values remain untouched by this increment and ranked presentation projects keep their rank (LLR-5614.4). |
| HLR-1103 / LLR-1103.1 | amended (active) | The session undo stack gains a non-task entry kind (`project_order`) restored by `action_undo`'s new branch with its own notice (`Project order undone — the projects are back as they were.`, LLR-5615.4); the single-task notice branch is unchanged. |
| HLR-109 / LLR-104.1 | amended (active) | The README key table must document the new kanban keys with the seat's exact spellings `K,shift+up` / `J,shift+down`, and the kanban prose must describe the project-order move (LLR-5617.4), to keep “describe the app as shipped” true; `tests/test_readme.py`'s spelling map is re-baselined with the README row. |
| HLR-104 | not amended (active) | Its “groups in board order” already reads `board.projects`, which is now the moved order (LLR-5614.2); no text change needed. |
| HLR-305 / LLR-305.1 / LLR-301.1 | not amended (active) | Kanban bands are still ordered by `_kanban_groups` over `board.projects`; the new order flows through unchanged (LLR-5614.1). |
| HLR-2105 / HLR-2405 / LLR-2105.1 | not amended (active) | Presentation view 3's `shift+↑/↓` and `K`/`J` keep their `present_order`/`set_present_order` behaviour (LLR-5617.6); the main-screen keys act in the kanban only. |
| HLR-603 / LLR-603.1 | not amended (active) | Milestones are never selectable kanban cards, so they are never the selected card; the new move resolves a real task's project (LLR-5612.1). |
| HLR-308 / LLR-308.1 | not amended (active) | The kanban `?` map derives from `KEYMAP`, so it lists `K`/`J` automatically (LLR-5617.3); the legend and help usage are unchanged. |
| HLR-1603 / LLR-1603.1 | not amended (active) | `HelpModal`'s key band reads `bar_keys`, so the kanban view's band gains the two rows with no edit to the modal (LLR-5617.3). |
| HLR-2304 / LLR-2304.1 | not amended (active) | Project archive/unarchive still repairs duplicate `present_rank`; this increment never edits `present_rank` (LLR-5614.4). |
| HLR-3105 / LLR-3105.1 | not amended (active) | The `H` report deck's board-then-project order reads the open board's `board.projects` order and therefore follows a move; no text change. |
| HLR-2202 / LLR-2202.1 | not amended (active) | `switch_board` already clears `_undo_stack`, so project-order entries do not survive a board switch; the start-up sequence is unchanged. |
| HLR-3005 | not amended (active) | Lanes/kanban/agenda/focus/keys/hints change only through the new kanban key rows and the moved `board.projects` order; no layout change (verified by TC-5950, TC-5959, AT-5617). |

Tests re-baselined with this increment (not edited at E3): `tests/test_readme.py:141-147` —
`spelled` gains `"K,shift+up": "K"` and `"J,shift+down": "J"` (or split comma spellings in that
test), so `test_TC_120_every_key_the_readme_documents_is_bound` accepts the exact seat spelling
LLR-5617.4 documents.

## 9. Questions for the conductor

1. **The Lanes view (view 1) does not sort by `board.projects`.** The commission (US-5602
   and “What the code holds today”) says “the gantt and the lanes follow” the file order. The
   kanban's lanes presentation and matrix rows *do* follow `board.projects`
   (`views._kanban_lanes`, `views._kanban_matrix`), but the Lanes view's lanes are ranked by
   pressure (`views.lanes_of`, `views.py:1014-1027`: resting, closed, late/worst/today/due
   pressure), with `board.projects` only as the stable tie-break. The increment's source budget
   excludes `views.py` and the owner's ask was “en kanban no puedo cambiar el orden de los
   proyectos”. **Proposed answer:** the requirements cover the kanban's grouped bands, matrix
   rows and lanes presentation, and the gantt (LLR-5614.1–.3); the Lanes view keeps its
   pressure ranking, with board order as its tie-break only. If the owner wants the Lanes view
   to use file order, that is a separate change to `views.lanes_of` (not in this slice) and
   the question should be returned before E2.
2. **Grouped/lanes by priority or horizon.** Settled in LLR-5619.1 as a refusal with
   `Project order moves in the project grouping — press g.` (matrix is allowed in LLR-5619.2).
   Confirm this is preferred over a silent no-op or an invisible move. **Proposed answer:** keep
   the refusal and the exact message.
3. **Focus on one project.** Settled in LLR-5619.3 as allowed, moving the focused project
   among the board's full non-archived order (the focus only narrows what is drawn; the toast
   reports the move). Confirm this is preferred over refusing while focused. **Proposed
   answer:** keep it allowed.
4. **`v` shown and the archived project.** Settled in LLR-5619.4/.5: an archived project's
   card is refused with `<project> is archived — an archived project keeps its place.`; an
   active project's card still moves, skipping archived projects, and archived projects keep
   their indices relative to each other (LLR-5611.3). Confirm this over refusing every key
   while `v` is on. **Proposed answer:** keep the per-project rule.
5. **Save failure handling.** The commission says “the save (atomic, like other moves)”. Most
   existing quick-key actions call `Board.save()` and do not catch `OSError`; this increment
   requires `save_atomic()` and, on failure, rollback in memory, keeping a consumed undo entry
   and the notice `The project order could not be saved: <reason>.` (LLR-5618.2). Confirm this
   extra failure handling is wanted (it is the failure-path requirement the method asks for).
   **Proposed answer:** keep it.
6. **The undo notice.** The commission asks for the outcome notice with `· u undo`; the undo
   notice itself is new here: `Project order undone — the projects are back as they were.`
   (LLR-5615.4, matching the milestones wording). Confirm the text. **Proposed answer:** keep
   it.
7. **Base id.** This increment's brief pins base `dc9f7ed`; `COMMISSION.md` names batch base
   `3e5cfa0`. The slice line numbers are verified on the snapshot tree given for incT2
   (`dc9f7ed`). **Proposed answer:** use `dc9f7ed` for this increment as the brief states and
   confirm the merge/rebase order against `3e5cfa0` at the batch integration.
