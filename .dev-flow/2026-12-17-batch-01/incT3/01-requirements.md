# Requirements — taskboard — incT3, the lens across boards (batch 2026-12-17-batch-01)

Commission: `.dev-flow/2026-12-17-batch-01/COMMISSION.md` (incT3, US-5603). Interfaces:
`.dev-flow/2026-12-17-batch-01/interfaces.md` (I-T1-1, I-T2-1, I-T3-1, I-T3-2, I-T4-1).
Prototype: variant A of `prototypes/tags/round.html`, `prototypes/tags/common.py` + `v_lens.py`,
captures in `prototypes/tags/shots/v_lens/` (`picker`, `kanban`, `gantt`, `refusal`, `jump`,
`every`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5603, HLR-5621..5629, LLR-5621.n..5629.n, AT-5621..5629, TC-5981..6016.
> - Base: `dc9f7ed` (the snapshot). Slice line numbers verified on this tree.
> - Every computed count, picker row, lens label, phase list, origin, refusal text, message and
>   freshness count is read from `incT3/examples/examples.json`, produced by
>   `incT3/examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the repository root, or from any
>   folder, with a throwaway HOME; the script imports the shipped `taskboard.models`,
>   `taskboard.views` and `taskboard.keymap`, builds the three-board fixture of
>   `prototypes/tags/common.py` and mirrors I-T1-1, I-T3-1 and the prototype's picker row and
>   lens composition). No computed value is typed by hand; fixed message literals are in the
>   Definitions.
> - The owner chose variant A, tags on projects only, one tag at a time, `#` for tags and
>   milestone classes moved to `%`.

## 1. Scope

**In:**
- `#` in the kanban or the gantt opens the tag picker: `* every board` first, then each tag of
  every active board by name; each row with its project count, open-task count and the boards
  it comes from; `↑↓` / `k j` move, `↵` filters, `esc` cancels; a board that is missing or
  unreadable is named and skipped, never a crash. One tag at a time.
- `↵` composes the lens (I-T3-1): the open board's tagged projects are the real objects, every
  other active board's tagged projects are copies with `<entry id>:<id>` ids; each task with
  its project; tasks without a project are not in the lens. Order: the open board first, then
  the registry order; each board's own project and task order inside. The phase join and the
  lens label (`Board.label`) the head names.
- While a lens is on: the open board's rows edit as usual and save only to the open board;
  every edit key on another board's row is refused with one exact message naming the row's
  board and saying `↵` opens it there; the task editor and the link picker offer only the open
  board's projects/tasks; `↵` on another board's row leaves the lens and opens that task on its
  board, selected (the shipped `app.open_on_board`); `esc` leaves the lens after search and
  focus (I-T3-2); switching views keeps the lens, choosing another board on the home drops it;
  the home's open-board card shows the open board, not the lens.
- `origin(lens, item)` (I-T3-1), and the guarantee that nothing in this increment writes
  another active board's file (no copy, backup, quarantine or temp file beside it).
- Freshness: other boards are re-read at `#` (rows) and again at `↵` (composition); the lens is
  a snapshot while it is on (no re-read on ordinary refresh, search, focus, view switch or
  tick); the lens is recomposed after an open-board project reorder (`K`/`J`, incT2).
- `%` opens the milestone classes; `%` (and `esc`) closes the marks manager; `#` is the tag
  picker in the kanban and the gantt, and no longer touches the marks manager. The palette
  (`;`) lists both as the fallback when a key does not arrive.
- Hostile inputs and Windows file access: tag values read only through I-T1-1
  (`models.project_tags`), another board's file missing / unreadable / `PermissionError` /
  non-object / too deep, registry paths on another drive (`G:\...`) read verbatim, every board
  name and task title painted literally.

**Not in (commission):**
- Board chips, the `▌` marks and the head chip's drawing (incT4).
- The presentation (`R`) and its HTML export naming each project's board (incT4).
- The project form's `Tags` field, tag normalisation and its hostile-input rules (incT1;
  I-T1-1 is the only reader here).
- `K`/`J` and `shift+↑↓` moving a project in the kanban (incT2; I-T2-1). incT3 only refuses
  them on another board's row and recomposes the lens after an open-board move. `K`/`J` are
  not on base `dc9f7ed`; they arrive with incT2, which lands first.
- The capture pad, the inbox, the agenda and the people view.
- On an open-board row, `↵` keeps its shipped details behaviour (canon `details`, HLR-001 /
  LLR-1001 family); incT3 changes `↵` only on another board's row.
- No new free-text input: the picker has no field, and `/` keeps the shipped search prompt.

**Definitions.**
- *Active board*: an entry of `registry.active()`; the open board is the one the app holds,
  even when it is unlisted (`--open`, `board_id` None, display name `boards.name_for(path)`).
  *Readable* means the file can be read and parses to a JSON object; *unreadable* covers a
  read error (`OSError`, including `PermissionError`) and a value that is not a JSON object or
  cannot be represented (nesting past the recursion limit).
- *Composition order*: the open board first, then the other active boards in registry order.
- *Tag*: a tag as `models.project_tags(project)` (I-T1-1) returns it; `<tag>` is that string.
  A project carries a tag when that tuple holds it. A board's unarchived projects are
  `not project.archived`.
- *Project count* of a picker row: the number of unarchived projects carrying the row's tag
  over the readable active boards; for `* every board`, every unarchived project of those
  boards. A project-less task is never counted.
- *Open-task count* of a picker row: the number of tasks of those counted projects that are
  neither archived nor in their board's last phase (`board.is_done(task)` false). A milestone
  is a task and counts by the same rule.
- *Picker row*: the cursor marker `▶ ` on the cursor row and `  ` otherwise; the *word* (`* every
  board`, or `# <tag>`) left-justified to 16 cells; `<N>` right-aligned to 2 cells, a space,
  `project` when N is 1 else `projects`, ` · `, `<M>` right-aligned to 2 cells, ` open`, three
  spaces; then the contributing boards, each `▌<name>` in the board's colour and separated by
  two spaces, in composition order, distinct, each holding at least one counted project.
  (`examples.json` `picker.lines_open_dev`, `picker.lines_open_ops`.)
- *Lens word*: `* every board` for the `*` choice, `# <tag>` for a tag.
- *Lens labels*: *B* is the number of boards that contribute at least one project to the lens,
  *P* the number of projects in the lens. The *lens label text* is
  `<lens word without the `* `> · <B> board|boards · <P> project|projects` (`every board` for
  the `*` choice; `board` and `project` when the count is 1). `Board.label` carries the pair
  `(<lens label text>, "lens")`. (`examples.json` `lenses.*.label`.)
- *Lens*: the composed `LensBoard` of I-T3-1, composed at `↵`; *a lens is on* while the app's
  board is that lens and the lens tag is set (None when off).
- *Origin*: the record of I-T3-1 — `Origin(board_id, board_name, board_colour, own:
  bool, original_id: str)`.
- *Edit keys*: the 17 actions of `examples.json` `edit_keys` — `e` edit, `d`/`delete` delete,
  `[` `phase_move(-1)`, `]` `phase_move(1)`, `!` `prio_cycle`, `b` `toggle_blocked`, `+`/`=`
  `due_bump(1)`, `-` `due_bump(-1)`, `x` `archive`, `t` `pin_toggle`, `T`
  `project_pin_toggle`, `M` `milestone_toggle`, `L` `link`, `O` `task_move_board`, `m`
  `cascade_mode`, and incT2's `K`/`shift+↑` `project_move(-1)` and `J`/`shift+↓`
  `project_move(1)`. Fifteen are on base `dc9f7ed`; the two incT2 keys join when incT2 lands.
- *Merged phases*: start with the open board's phases in order; then, for each other board in
  composition order and each of its phases in its own order, a name the list does not hold is
  inserted immediately before the list's last phase (the open board's last phase). Matching
  is by exact name. (`examples.json` `phase_merge.merged`.)
- *Refusal message (exact)*: `<title> lives on <board>. ↵ opens it there.` — `<title>` the
  selected task's title, `<board>` the row's board name, shown with markup off, no clipping
  (`examples.json` `refusal.text`).
- *Missing/unreadable label (exact)*: `<name>: file missing` and `<name>: file unreadable`
  (`examples.json` `missing`, `unreadable`).
- *Picker frame (exact)*: head `Filter by tag · every board, one view`; key line `↑↓ move · ↵
  filter · esc cancel · tags are set in the project form (P → e)` (`examples.json`
  `picker.head`, `picker.keys_line`).
- *Search* and *focus*: the shipped `/` query (`app.search_query`) and the shipped `F` focused
  project (`app.focused_project_id`) in the kanban and gantt.

## 2. Source user story

- **US-5603.** As the owner, I filter the kanban or the gantt by one tag and see that tag's
  projects from every board, each marked with its board, so that related work on separate
  boards is seen in one view. I can still open any task on its own board in one key.

## 3. High-level requirements

### HLR-5621 — `#` opens the tag picker of every board
- **Traceability:** US-5603 · I-T3-1 · I-T3-2 · variant A.
- **Statement:** The system shall open the tag picker on `#` in the kanban and the gantt,
  listing `* every board` first and then each tag of every active board by name, each row with
  its project count, open-task count and boards, moved by `↑↓`/`k j`, chosen by `↵` and
  cancelled by `esc`.
- **Validation:** `test` — the picker through the pilot at layer 2; `tag_rows` at layer 0.
- **Numeric pass threshold:** all LLR-5621.n thresholds.
- **Acceptance test(s):** AT-5621.
- **Negative control:** ignore `#` in the kanban: no picker opens → TC-5981 RED.

### HLR-5622 — `↵` composes one tag's lens across every board
- **Traceability:** US-5603 · I-T3-1 · I-T1-1 · I-T2-1 · variant A.
- **Statement:** The system shall compose a lens for the chosen tag or `* every board` from the
  readable active boards' matching unarchived projects in composition order, the open board's
  objects real and the others' copies with `<entry id>:<id>` ids, each task with its project
  and tasks without a project left out, and recompose it after an open-board project move.
- **Validation:** `test` — `lens.compose` / `origin` at layer 0; the keys and the view through
  the pilot.
- **Numeric pass threshold:** all LLR-5622.n thresholds.
- **Acceptance test(s):** AT-5622, AT-5628.
- **Negative control:** prefix no ids on the copies: every foreign row keeps its bare id →
  TC-5989 RED.

### HLR-5623 — the lens joins phases and names itself in the head
- **Traceability:** US-5603 · I-T3-1 · I-T4-1.
- **Statement:** The system shall give the lens merged phases, carry the lens label with the
  tag word, board count and project count in `Board.label`, and open the view's head with that
  label so it names the tag or `every board`.
- **Validation:** `test` — `lens.compose` at layer 0; the head through the pilot.
- **Numeric pass threshold:** all LLR-5623.n thresholds.
- **Acceptance test(s):** AT-5623.
- **Negative control:** keep only the open board's phases: `Shipped` and `Idea` disappear →
  TC-5992 RED; omit the counts: the label differs from `lenses.acme.label` → TC-5993 RED.

### HLR-5624 — edits in a lens: the open board edits, another board refuses
- **Traceability:** US-5603 · US-5601 · I-T3-1 · I-T2-1.
- **Statement:** The system shall apply every edit key to an open-board row as shipped and
  save only the open board, limit the task editor's project choices and the link picker's
  candidates to the open board, and refuse every edit key on another board's row with the one
  exact message naming that board and saying `↵` opens it there.
- **Validation:** `test` — the keys through the pilot; the editor and link picker options.
- **Numeric pass threshold:** all LLR-5624.n thresholds.
- **Acceptance test(s):** AT-5624.
- **Negative control:** let `]` move the foreign copy's phase: no notice and the phase changes
  → TC-5994 RED.

### HLR-5625 — provenance, and nothing writes another board's file
- **Traceability:** US-5603 · I-T3-1 · commission rule "the open board only".
- **Statement:** The system shall report each lens project's and task's origin (board id,
  name, colour, own flag and original id), and while a lens is on shall write no other active
  board's file and create no file beside it.
- **Validation:** `test` — `lens.origin` at layer 0; files and directories inspected around a
  pilot session.
- **Numeric pass threshold:** all LLR-5625.n thresholds.
- **Acceptance test(s):** AT-5625.
- **Negative control:** save each source board when the lens saves: a foreign file changes →
  TC-5999 RED.

### HLR-5626 — `↵` opens another board's row there; `esc` leaves the lens in order
- **Traceability:** US-5603 · I-T3-2 · shipped `app.open_on_board`.
- **Statement:** The system shall, on `↵` over another board's row, leave the lens, open that
  row's board and select the task there through `open_on_board`; and on `esc` in a lens clear
  the search first, then the focus, and only then leave the lens and restore the open board.
- **Validation:** `test` — the keys through the pilot.
- **Numeric pass threshold:** all LLR-5626.n thresholds.
- **Acceptance test(s):** AT-5626.
- **Negative control:** keep the lens when jumping: `board_id` does not become `ops` / the
  lens label stays → TC-6000 RED.

### HLR-5627 — `#` is tags, `%` is the milestone classes
- **Traceability:** US-5603 · I-T3-2 · owner verdict round (`#` tags, `%` milestone classes) ·
  HLR-2606 amended.
- **Statement:** The system shall bind `#` to the tag picker in the kanban and the gantt and
  `%` to the marks manager there and everywhere (closing it with `%` and `esc`), keep the
  picker to its four key bindings with no text field, and list both commands in the palette
  and the `?` help as the fallback path.
- **Validation:** `test` — `keymap.KEYMAP` at layer 0; the keys through the pilot.
- **Numeric pass threshold:** all LLR-5627.n thresholds.
- **Acceptance test(s):** AT-5627.
- **Negative control:** leave `marks_manager` on `number_sign`: `%` does nothing → TC-6003
  RED and TC-6004 RED.

### HLR-5628 — when another board is read, and what a switch does
- **Traceability:** US-5603 · commission "freshness" and "switching boards or views".
- **Statement:** The system shall re-read the other active boards at `#` and again at `↵`, keep
  the lens a snapshot while it is on, keep the lens across view switches, drop it when the home
  opens another board, and draw the home's open-board card from the open board rather than
  from the lens.
- **Validation:** `test` — the keys through the pilot, with another board's file changed on
  disk between presses.
- **Numeric pass threshold:** all LLR-5628.n thresholds.
- **Acceptance test(s):** AT-5628.
- **Negative control:** cache the picker rows from the first `#`: the second `#` still reports
  3 acme projects instead of 4 → TC-6007 RED.

### HLR-5629 — hostile boards and Windows reads never crash or write
- **Traceability:** US-5603 · commission "Windows first" and "hostile input" · I-T1-1.
- **Statement:** The system shall name and skip a missing or unreadable active board, read its
  tags only through `models.project_tags`, read registry paths verbatim (another drive
  included), paint every board string literally, and write nothing beside another board while
  doing so.
- **Validation:** `test` — layer 0 with an injected reader and board files; the picker and lens
  through the pilot.
- **Numeric pass threshold:** all LLR-5629.n thresholds.
- **Acceptance test(s):** AT-5629.
- **Negative control:** let a `PermissionError` propagate on a foreign read: `#` crashes →
  TC-6013 RED.

## 4. Low-level requirements

### 4.1 The tag picker (HLR-5621)

- **LLR-5621.1 — Event.** When `#` is pressed on the main screen while the view is the kanban
  or the gantt, the system shall open the tag picker over the current view with its cursor on
  the row its initial rule names: the row of the tag the lens currently shows when a lens is
  on, else the first tag row when any tag exists, else `* every board`.
  - Threshold: open board Desarrollo with the fixture: `#` in the kanban and in the gantt
    opens the `TagPicker` screen (2/2); the initial cursor is `picker.initial_cursor` — no lens
    1, current `acme` 1, current `*` 0, current `globex` 2, no tags anywhere 0 (5/5).
  - *NC:* move the cursor to `* every board` on every open → the no-lens cursor is 0, not 1:
    RED. (TC-5981)
- **LLR-5621.2 — State.** While the tag picker is open, the system shall draw its head as
  `Filter by tag · every board, one view` and its key line as `↑↓ move · ↵ filter · esc cancel
  · tags are set in the project form (P → e)`.
  - Threshold: the painted head and key line equal `picker.head` and `picker.keys_line`
    (`examples.json`); 2/2.
  - *NC:* drop the subtitle `· every board, one view` from the head → the head differs: RED.
    (TC-5982)
- **LLR-5621.3 — State.** While the tag picker is open, the system shall draw one row for `* every
  board` first and then one row per tag of the readable active boards in ascending code-point
  order of `<tag>`, each exactly as a *picker row* with its *project count*, *open-task count*
  and contributing boards in composition order.
  - Threshold: fixture open Desarrollo: the four rows equal `picker.lines_open_dev` (4/4);
    open Operación: the four rows equal `picker.lines_open_ops` (4/4); an archived tagged
    project is in no row (`tag_rows_archived`: acme 1 project, open 1) (1/1); no tags
    anywhere: the one row equals `picker.no_tag_lines[0]` (1/1). (`examples.json`; the
    rows are at 194 columns as the prototype's captures.)
  - *NC:* sort tags by board instead of by name → the row order differs from
    `lines_open_dev`; or put `* every board` last → RED. (TC-5983)
- **LLR-5621.4 — Event.** When `↑`, `k`, `↓` or `j` is pressed while the tag picker is open, the
  system shall move the cursor one row down (`↓`/`j`) or up (`↑`/`k`), clamp at the first and
  last rows, and redraw the `▶ ` marker on the new cursor row only.
  - Threshold: four rows, cursor starting at 1: `↓` → 2, `j` → 3, `↓` again stays 3, `↑` → 2,
    `k` → 1, `k` → 0, `↑` stays 0; the marker is on the cursor row and nowhere else; 8/8.
  - *NC:* wrap past the last row (3 → 0) → the clamp assertion fails: RED. (TC-5984)
- **LLR-5621.5 — Event.** When `↵` is pressed while the tag picker is open, the system shall
  close the picker and hand the cursor row's choice to the app (`<tag>`, or `*` for `* every
  board`) as one single tag's filter.
  - Threshold: cursor on `# acme` then `↵` yields `"acme"` (and a lens of 3 projects per
    `lenses.acme`); cursor on `* every board` then `↵` yields `"*"` (lens per `lenses.every`,
    10 projects); 2/2.
  - *NC:* return `None` for `↵` → the picker closes with no lens label: RED. (TC-5985)
- **LLR-5621.6 — Event.** When `esc` is pressed while the tag picker is open, the system shall
  close the picker, keep the app's board, view, lens tag and lens label as they were before
  `#`, and write no file.
  - Threshold: from the open board with no lens, `#` then `esc` → the main view is back, no
    lens label, DEV's file bytes unchanged (1/1); from an `acme` lens, `#`, move two rows,
    `esc` → the `acme` lens label and rows unchanged, every board file byte-identical (1/1);
    2/2.
  - *NC:* let `esc` choose the cursor row (the prototype's `action_choose` reachable by
    escape) → the lens changes: RED. (TC-5986)

### 4.2 Composing the lens (HLR-5622)

- **LLR-5622.1 — Event.** When the app receives a choice from the tag picker, the system shall
  compose the lens from the readable active boards' unarchived projects carrying the chosen tag
  (every unarchived project for `*`), in composition order, each board's own project order and
  each board's own task order.
  - Threshold: fixture open Desarrollo: `acme` lens projects equal `lenses.acme.project_ids`
    (`p-portal`, `com:c-acme`, `ops:o-acme`) and `*` equal `lenses.every.project_ids`;
    open Operación: `acme` lens projects equal `lenses.acme_open_ops.project_ids` (`o-acme` —
    the open board first, unprefixed — then `dev:p-portal`, `com:c-acme`); 3/3.
  - *NC:* compose in registry order without putting the open board first → open Operación
    yields `dev:p-portal` first: RED. (TC-5987)
- **LLR-5622.2 — State.** While a lens is on, the system shall keep the open board's projects and
  tasks as the open board's own objects and hold every other active board's projects and tasks
  as copies.
  - Threshold: on the fixture `acme` lens open on Desarrollo: the lens project `p-portal` is
    DEV's project object (`is`) and its task `t-sso` is DEV's task object; the lens project
    `com:c-acme` is not COM's project object and `com:t-renov` is not COM's task object;
    4/4.
  - *NC:* copy every project including the open board's → `p-portal` identity fails: RED.
    (TC-5988)
- **LLR-5622.3 — State.** While a lens is on, the system shall give each copied project and task
  the id `<entry id>:<original id>`, set each copied task's `project_id` to its copied
  project's id, remap each dependency id `x` of a copied task to `<entry id>:<x>`, and leave the
  open board's project and task ids unchanged.
  - Threshold: `lenses.acme.project_ids` and `lenses.acme.task_ids` exactly; copied task
    `com:t-anexo` has `depends_on` `["com:t-renov"]` (`remapped_dep`); open board ids have no
    prefix; 3/3.
  - *NC:* leave the copied tasks' ids unprefixed (`t-renov`) → `lenses.acme.task_ids` differs:
    RED. (TC-5989)
- **LLR-5622.4 — State.** While a lens is on, the system shall include every task whose project
  is one of the lens's projects and no task without a project; each task keeps its stored phase
  and archived state and follows the shipped visibility rules.
  - Threshold: `lenses.every.task_count` is 23 and its `task_ids` omit the project-less
    `t-inbox`; `lenses.acme.task_ids` holds all 11 tasks of the three acme projects, the done
    `t-mockups` included; a project carrying only `lanzamiento` contributes none of its tasks
    to the `acme` lens (`lenses.lanzamiento.task_ids` disjoint from `lenses.acme.task_ids`);
    3/3.
  - *NC:* include every board task for `*` → the task count is 24 and `t-inbox` appears: RED.
    (TC-5990)
- **LLR-5622.5 — Event.** When `K`/`shift+↑` or `J`/`shift+↓` moves the selected project of the
  open board while a lens is on, the system shall recompose the lens so the open board's
  projects follow the open board's new order, leaving the other boards' rows, the lens tag and
  the lens label's tag word unchanged.
  - Threshold: on the `*` lens open on Desarrollo, moving `App móvil` up one place changes the
    lens projects' first four from `recompose.before` to `recompose.after_swap`; the foreign
    projects' order and the label `every board · 3 boards · 10 projects` are unchanged; 2/2.
  - *NC:* do not recompose on the move → `p-portal` is still first: RED. (TC-5991)

### 4.3 Phases and the lens label (HLR-5623)

- **LLR-5623.1 — State.** While a lens is on, the system shall give the lens board the *merged
  phases*: the open board's phases in order, then each phase name of the other boards in
  composition order and each board's order that the list lacks, inserted immediately before
  the open board's last phase.
  - Threshold: open phases `Backlog, Next, Doing, Review, Done` with other phase lists
    `Backlog, Doing, Shipped` and `Idea, Doing, Done` yield `phase_merge.merged` (`Backlog`,
    `Next`, `Doing`, `Review`, `Shipped`, `Idea`, `Done`); the fixture's equal phase lists
    stay `lenses.acme.phases`; 2/2.
  - *NC:* keep only the open board's phases → `Shipped` and `Idea` are absent: RED. (TC-5992)
- **LLR-5623.2 — State.** While a lens is on, the system shall carry the *lens label text* in
  `Board.label` as `(<text>, "lens")`, so the view's head opens with that label naming the tag
  (`# <tag>`) or `every board` until the lens is left.
  - Threshold: `Board.label` equals `lenses.acme.label` (`# acme · 3 boards · 3 projects`),
    `lenses.every.label` (`every board · 3 boards · 10 projects`), `lenses.solo.label`
    (`# acme · 1 board · 1 project`) and `lenses.archived.label`, each with colour `"lens"`
    (4/4); the painted kanban head and gantt head at 194 columns both hold the `acme` label
    text naming `# acme` (2/2). The chip's own drawing is incT4's (I-T4-1).
  - *NC:* leave the label as the open board's chip `(name, colour)` → the head does not hold
    `# acme`: RED. (TC-5993)

### 4.4 Editing in a lens (HLR-5624)

- **LLR-5624.1 — State.** While a lens is on and the selected row is on another board, the
  system shall refuse each of the 17 *edit keys* with exactly the *refusal message*, changing
  no task, project or lens, writing no file, pushing no undo entry and keeping the lens.
  - Threshold: fixture `acme` lens open on Desarrollo, cursor on `ops:t-mesa`, each of the 17
    *edit keys* pressed in turn: the lens board and every board file byte-identical, the undo
    stack length unchanged, and the notice text equals `refusal.text` (`Mesa de ayuda Acme
    lives on Operación. ↵ opens it there.`) each time; 17/17 (15/15 on base before incT2's two
    keys land).
  - *NC:* let `]` move the copy's phase and notify nothing → no notice and
    `ops:t-mesa`'s copy phase changed: RED. (TC-5994)
- **LLR-5624.2 — Event.** When an *edit key* is pressed while a lens is on and the selected row
  is on the open board, the system shall perform that key's shipped action on the open board's
  row and save only the open board.
  - Threshold: fixture `acme` lens open on Desarrollo, cursor `t-sso`: each of the 15 base edit
    keys produces its shipped effect on DEV (`]` moves Doing→Review and saves, `!` cycles
    priority, `b` toggles blocked, `+`/`-` move the due, `x` archives, `t` pins, `T` pins its
    project, `M` toggles milestone, `L` opens the picker, `O` opens the move target, `e`
    opens the editor, `d` deletes on confirm, `m` acts, `[` moves back) and every other active
    board's file remains byte-identical; 15/15, and 17/17 once incT2's `K`/`J` land.
  - *NC:* route `]` to a foreign copy or to a sentinel board → DEV's file does not hold the new
    phase: RED. (TC-5995)
- **LLR-5624.3 — State.** While a lens is on and the task editor opens for an open-board row or
  a new task, the system shall offer in its project field only the open board's own projects
  and the Inbox choice.
  - Threshold: fixture `acme` lens open on Desarrollo, editor on `t-sso`: `#f-project`'s options
    are `(none · Inbox)` plus DEV's four project ids (`p-portal`, `p-app`, `p-ingest`,
    `p-infra`), with no `com:c-acme` or `ops:o-acme` (1/1); saving with `p-app` changes the
    task's project on DEV and leaves COM's and OPS's files byte-identical (1/1); 2/2.
  - *NC:* build the select from the lens board's projects → `com:c-acme` is an option: RED.
    (TC-5996)
- **LLR-5624.4 — State.** While a lens is on and `L` opens the link picker on an open-board row,
  the system shall list only the open board's tasks as candidates.
  - Threshold: fixture `acme` lens open on Desarrollo, `L` on `t-sso`: no candidate id or
    second line names a foreign task (`com:t-renov`, `ops:t-mesa` absent) and every candidate
    is a DEV task (e.g. `Pantalla de inicio` may appear); 2/2.
  - *NC:* fill the picker from the lens board's tasks → `Renovación anual` is listed: RED.
    (TC-5997)

### 4.5 Origin and the no-foreign-write guarantee (HLR-5625)

- **LLR-5625.1 — State.** The system shall return, for any project or task of a lens, an
  *Origin* holding that row's active board id, name and colour, `own` true only for the open
  board's row and `original_id` the id without the `<entry id>:` prefix, and None outside a
  lens or for an item not in it.
  - Threshold: fixture `acme` lens open on Desarrollo: `origins.open_project`
    (`dev`, `Desarrollo`, `sky`, true, `p-portal`), `origins.foreign_project` (`com`,
    `Comercial`, `lime`, false, `c-acme`), `origins.foreign_task` (`ops`, `Operación`,
    `violet`, false, `t-mesa`), `origins.open_task` (`dev`, `Desarrollo`, `sky`, true,
    `t-sso`) and `origins.outside` None; 5/5 (`examples.json`).
  - *NC:* return the prefixed id as `original_id` → `com:c-acme` instead of `c-acme`: RED.
    (TC-5998)
- **LLR-5625.2 — State.** While a lens is on, the system shall write no other active board's
  file, create no file beside it, and save only the open board (through the lens board's
  `save` and `save_atomic`) on composition, refresh, refusal, open-board edit, label change
  and leaving the lens.
  - Threshold: snapshot every non-open active board file's bytes and its folder's entries
    (names, sizes and mtimes); then enter the `acme` lens, move the cursor, press all 17
    *edit keys* on a foreign row, edit an own row (`]`, `!`, `x`), run a search, focus a
    project and leave with `esc`: every non-open board file is byte-identical and no entry is
    added in its folder (no backup, quarantine, temporary or lens file); DEV's file changes
    only for the own-row saves; 2/2.
  - *NC:* save each source board when the lens saves → a foreign board's file changes (or a
    lens file appears beside it): RED. (TC-5999)

### 4.6 Jumping and leaving (HLR-5626)

- **LLR-5626.1 — Event.** When `↵` is pressed on another board's row while a lens is on, the
  system shall leave the lens, open that row's board as the open board and select the row's
  task there through the shipped `open_on_board`.
  - Threshold: fixture `acme` lens open on Desarrollo, cursor `ops:t-mesa`, `↵` → the lens is
    off (no lens label), `board_id` is `jump.board_id` (`ops`) and `selected_task_id` is
    `jump.task_id` (`t-mesa`); on `com:t-renov`, `↵` → `board_id` `com` and selected
    `t-renov`; 2/2.
  - *NC:* keep the lens while switching → `board_id` is not `ops` and the lens label remains:
    RED. (TC-6000)
- **LLR-5626.2 — Event.** When `esc` is pressed while a lens is on in the kanban or gantt, the
  system shall clear an active search query first, else clear an active project focus next,
  and only with neither leave the lens.
  - Threshold: `acme` lens with search query `sso` and focus `p-portal` set: first `esc` clears
    the search and keeps the lens and focus; second clears the focus and keeps the lens; third
    leaves the lens; 3/3.
  - *NC:* leave the lens immediately on `esc` → the first press loses the lens label: RED.
    (TC-6001)
- **LLR-5626.3 — Event.** When `esc` leaves a lens, the system shall restore the open board as
  the app's board with its selection on the task selected before the lens when that task still
  exists, else on the task the shipped first-selection rule picks, restore the board's ordinary
  head label, and write no file.
  - Threshold: on DEV selecting `t-sso`, enter the `acme` lens, select `ops:t-mesa`, `esc` →
    board DEV, `selected_task_id` `t-sso`, no lens label, DEV's file bytes unchanged (1/1); a
    second run selecting own `t-pdf` in the lens, deleting it (`d`, confirm) and `esc` →
    the selection is DEV's shipped first task and `t-pdf` is gone from DEV's file (1/1); 2/2.
  - *NC:* leave `selected_task_id` on the foreign id `ops:t-mesa` → it is not a DEV task: RED.
    (TC-6002)

### 4.7 Keys `#` and `%` (HLR-5627)

- **LLR-5627.1 — State.** The system shall bind `#` as `number_sign` to action `tag_lens`, show
  `#`, label `Tags`, primary true, group `kanban`, live in the kanban and gantt views on the
  bar; bind `%` as `percent_sign` to action `marks_manager`, show `%`, label `Milestone
  classes`, group `misc`, no views scope, not on the bar; and bind `number_sign` to no other
  action.
  - Threshold: the two `keymap.KEYMAP` entries equal those fields; `palette_commands` strings
    equal `palette.tag_lens` (`# Tags`) and `palette.marks_manager` (`% Milestone classes`);
    the kanban and gantt key bars at 194×29 hold `#`; 4/4.
  - *NC:* leave `marks_manager` on `number_sign` and add `tag_lens` on another key → the seat
    assertions fail: RED. (TC-6003)
- **LLR-5627.2 — Ubiquitous.** The system shall map `%` to opening the marks manager from the
  main screen or the home, `%` and `esc` to closing it while it is open, and `#` to leaving it
  open.
  - Threshold: `%` on the home opens the `MarksManager` screen; `%` closes it; `esc` closes
    it; `#` while it is open leaves it open and opens no tag picker; 4/4.
  - *NC:* bind the close to `number_sign` only → `%` does not close it: RED. (TC-6004)
- **LLR-5627.3 — State.** While the tag picker is open, the system shall bind only `escape` →
  cancel, `up,k` → move up, `down,j` → move down and `enter` → choose (all priority), hold no
  text field, and change nothing in the picker, its cursor, the lens or any file for any other
  key.
  - Threshold: pressing `x`, `a`, `[`, `]`, space, `q`, `B` and `/` in the open picker leaves
    the `TagPicker` screen up, its rows and cursor unchanged and every board file
    byte-identical; 8/8.
  - *NC:* mount a filter input that receives printable keys → `x` changes the rows or closes
    the picker: RED. (TC-6005)
- **LLR-5627.4 — Ubiquitous.** The system shall list `# Tags` and `% Milestone classes` in the
  palette of the kanban and the gantt (choosing each opening its screen) and in the `?` help.
  - Threshold: layer 0 `palette_commands("kanban")` and `palette_commands("gantt")` hold
    `("#", "Tags", "tag_lens")` and `("%", "Milestone classes", "marks_manager")` (2/2);
    choosing each through the palette opens its screen (2/2); the `?` modal's global line
    holds both `palette.tag_lens` and `palette.marks_manager` (2/2); 6/6.
  - *NC:* scope `tag_lens` out of `palette_commands` (or drop its seat entry) → the palette
    lacks `# Tags` and the fallback cannot be reached by `;`: RED. (TC-6006)

### 4.8 Freshness and switching (HLR-5628)

- **LLR-5628.1 — Event.** When `#` is pressed, the system shall read every other active board's
  file at that press to build the rows, not from an earlier read.
  - Threshold: fixture open on Desarrollo: first `#` shows `acme` at `freshness.before`
    (`3 projects · 10 open`); write an extra `acme` tag into COM's `c-q1` on disk, `esc`, then
    `#` again → the `acme` row shows `freshness.after_tag_acme` (`4 projects · 12 open`);
    1/1 (plus the before value in the same run).
  - *NC:* cache the rows from the first `#` → the second `#` still shows 3 projects: RED.
    (TC-6007)
- **LLR-5628.2 — Event.** When the picker returns a choice, the system shall read the other
  active boards again at `↵` and compose the lens from the files as they stand then, so that
  while the lens is on no ordinary refresh, search, focus change, view switch or tick re-reads
  another board's file.
  - Threshold: open the picker, write the extra `acme` tag into COM's `c-q1` on disk while the
    picker is open, press `↵` on `acme` → the lens has `freshness.after_tag_acme.lens_projects`
    (four projects) and label `freshness.after_tag_acme.lens_label`
    (`# acme · 3 boards · 4 projects`) (1/1); then write an extra `acme` tag into OPS's
    `o-guardias` while the lens is on, move the cursor, refresh and switch views → the lens
    still has the four projects and the same label (1/1); leave and enter `acme` by `#`/`↵`
    again → the lens has `freshness.after_second_change.lens_projects` (five projects) and label
    `# acme · 3 boards · 5 projects` (1/1); 3/3.
  - *NC:* compose from the picker's cached rows → the first lens misses `com:c-q1`; or
    re-read on refresh → the lens changes mid-session: RED. (TC-6008)
- **LLR-5628.3 — State.** While a lens is on, the system shall keep the lens across view
  switches and across the home opened and cancelled with `esc`, each view drawing the lens
  board.
  - Threshold: `acme` lens on DEV: pressing `3`, `1`, `4` shows the `acme` lens label in each
    (1/1); `B` then `esc` → board DEV with the `acme` lens label still on (1/1); 2/2.
  - *NC:* drop the lens on a view change → the `acme` lens label is gone after `3`: RED.
    (TC-6009)
- **LLR-5628.4 — State.** While a lens is on and the home (`B`) is shown, the system shall draw
  the open board's card from the open board's own projects and tasks, not from the lens.
  - Threshold: fixture `acme` lens (3 projects) on Desarrollo (4 projects): `B` → the open
    card's counts row reads `4 projects` (and DEV's own summary), not `3 projects`; 1/1.
  - *NC:* read `app.board` (the lens) for the open card → the card reads `3 projects`: RED.
    (TC-6010)
- **LLR-5628.5 — Event.** When the home opens another board while a lens is on, the system
  shall open that board as the open board with no lens.
  - Threshold: `acme` lens on DEV, `B`, choosing COM (`↵`) → `board_id` `com`, no lens label,
    and the `com` board's own projects show; 1/1.
  - *NC:* keep the lens when COM opens → the `# acme` label appears on COM: RED. (TC-6011)

### 4.9 Hostile boards, Windows reads, literal text (HLR-5629)

- **LLR-5629.1 — If an active board's file is missing, then the system shall name it `<name>:
  file missing` in the tag picker after the rows, skip it in the rows and in the lens, and open
  the picker and the lens without crashing.**
  - Threshold: fixture with Operación's file removed: the picker holds the line `missing`
    (`Operación: file missing`), its rows' boards exclude Operación, and the `acme` lens has
    two boards and `ops:o-acme` absent; 2/2.
  - *NC:* raise or skip silently → no such line is painted: RED. (TC-6012)
- **LLR-5629.2 — If reading an active board's file raises `PermissionError` or another `OSError`,
  or its content is not a JSON object or cannot be read within the loader's nesting limit,
  then the system shall name it `<name>: file unreadable` in the tag picker (and in a warning
  notice with the same text if it becomes unreadable when `↵` composes), skip it in rows and
  lens, write no file beside it, and not crash.**
  - Threshold: fixture with Comercial's file as (a) invalid JSON `{bad`, (b) a JSON array,
    (c) nested beyond the recursion limit, (d) a read raising `PermissionError` (locked file
    on Windows, `chmod 000` or an injected reader at layer 0 on POSIX): each picker paints the
    line `unreadable` (`Comercial: file unreadable`), rows skip Comercial, Comercial's folder
    gains no entry, the app does not crash (4/4); making Comercial unreadable after the picker
    opened and pressing `↵` opens the lens from the remaining boards and shows the notice
    `Comercial: file unreadable` (1/1); 5/5.
  - *NC:* let `PermissionError` propagate → `#` or `↵` raises: RED. (TC-6013)
- **LLR-5629.3 — If a project's stored `tags` value is not a list of strings or is otherwise
  unreadable, then the system shall read its tags only through `models.project_tags` (I-T1-1),
  include no row and no tagged lens row for a value that yields none, and never raise.**
  - Threshold: `hostile_tags` — stored values `7`, `"acme"`, `null` and `{}` each read as no
    tags: the picker opens with only the `* every board` row (`row_count` 1) and that row still
    counts the project (1 project · 1 open), no crash; 4/4.
  - *NC:* iterate `project.extra["tags"]` directly → the integer raises `TypeError`: RED.
    (TC-6014)
- **LLR-5629.4 — State.** The system shall read each other active board from the path the
  registry stores, verbatim — a Windows path on another drive such as
  `G:\boards\ops\board.json` included — without resolving it against the current directory or
  rewriting its drive.
  - Threshold: layer 0 with an injected reader and an active entry whose path is
    `G:\boards\ops\board.json`: the reader is called with exactly that string (1/1); an entry
    whose path is `g:\Boards\ops\..\ops\board.json` is passed as stored (1/1); 2/2.
  - *NC:* call `Path(path).resolve()` before opening → on POSIX the string gains the current
    directory; on Windows the case/`..` is rewritten: RED. (TC-6015)
- **LLR-5629.5 — Ubiquitous.** The system shall paint every tag, board name and task title in
  the picker, the lens label, the head and the refusal notice as literal text, never parsed as
  markup, with the refusal notice shown with markup off.
  - Threshold: a fixture board named `[Ops]` and a task titled `[x] Mesa` on it: the picker row
    holds the literal `▌[Ops]`; the refusal notice equals `refusal.brackets_text` (`[x] Mesa
    lives on [Ops]. ↵ opens it there.`) and renders literally, with no markup parsed; the lens
    label/head with a tag/board holding brackets likewise literal; 2/2.
  - *NC:* feed the title through a markup parser → `[x]` is consumed or restyled: RED.
    (TC-6016)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over the three-board fixture of
`prototypes/tags/common.py` (Desarrollo / Comercial / Operación with `acme`, `lanzamiento`,
`globex`) in `tmp_path`, pressing the real keys. The handler behind `#` and `%` is posted as
Textual key names (`number_sign`, `percent_sign`), the way the Windows and POSIX drivers map
the typed characters (see §9). Expected rows, counts, labels and messages are read from
`examples.json`.

- **AT-5621** — the tag picker. Open the kanban on Desarrollo, press `#`:
  - the `TagPicker` is up, its head and key line read `picker.head` / `picker.keys_line`, its
    rows equal `picker.lines_open_dev`, the cursor is on the `acme` row;
  - `↓`, `j`, `↑`, `k` move and clamp; `esc` closes it with no lens and no file changed;
  - `#`, choose `acme` with `↵` → the `acme` lens is on; `#`, choose `* every board` → the
    `every board` lens is on.
  - Covers HLR-5621, LLR-5621.1–.6.
- **AT-5622** — the composed lens. Fixture open on Desarrollo; `#`, `↵` on `acme`:
  - projects equal `lenses.acme.project_ids`, tasks equal `lenses.acme.task_ids`; `p-portal`
    and `t-sso` are DEV's own objects, `com:c-acme` and `com:t-renov` are not COM's;
  - `com:t-anexo`'s dependency is `com:t-renov`;
  - `#`, `↵` on `* every board` → `lenses.every.project_ids` and `lenses.every.task_ids`
    (23 tasks, no `t-inbox`);
  - open Operación and repeat `acme` → `lenses.acme_open_ops.project_ids` (open board first).
  - Covers HLR-5622, LLR-5622.1–.4.
- **AT-5623** — the label and the phases. On the `acme` lens:
  - `Board.label` is `(lenses.acme.label, "lens")`; the kanban and gantt heads at 194 columns
    hold the text naming `# acme`; the `*` and one-project fixtures give
    `lenses.every.label` and `lenses.solo.label`;
  - with one other board's phases `Backlog, Doing, Shipped` the lens phases equal
    `phase_merge.merged`.
  - Covers HLR-5623, LLR-5623.1, LLR-5623.2.
- **AT-5624** — editing in a lens. `acme` lens on Desarrollo:
  - select `ops:t-mesa`; each of the 17 edit keys (15 on base + incT2's `K`/`J` once they
    land) leaves the lens and files byte-identical and shows `refusal.text`;
  - select `t-sso`; `]` moves Doing→Review and saves DEV only, `!` cycles its priority, `d`
    deletes it after confirm, all other boards' files byte-identical;
  - `e` on `t-sso`: `#f-project` offers only Inbox + DEV's four projects; save to `p-app`
    writes DEV only;
  - `L` on `t-sso`: candidates are DEV tasks only.
  - Covers HLR-5624, LLR-5624.1–.4.
- **AT-5625** — origin and no foreign writes. On the `acme` lens:
  - `origin` returns `origins.open_project`, `origins.foreign_project`, `origins.foreign_task`,
    `origins.open_task`, and `None` outside the lens;
  - before and after entering, moving, refusing all foreign edit keys, editing own rows,
    searching, focusing and leaving, every non-open board file is byte-identical and no new
    entry appears in its folder.
  - Covers HLR-5625, LLR-5625.1, LLR-5625.2.
- **AT-5626** — jump and leave. `acme` lens on Desarrollo:
  - select `ops:t-mesa`, `↵` → lens off, board Operación, task `t-mesa` selected;
  - set a search query and a focus; `esc` clears search, second `esc` clears focus, third
    leaves the lens; the lens label is present after the first two;
  - leaving restores DEV and the previously selected task (`t-sso`), and after deleting the
    selected own task in the lens leaves the shipped first selection.
  - Covers HLR-5626, LLR-5626.1–.3.
- **AT-5627** — the keys. On the main screen:
  - `keymap.KEYMAP` holds the `#` and `%` entries exactly; the kanban and gantt bars hold
    `#`;
  - `%` from the home opens the marks manager, `%` and `esc` close it, `#` does not close it;
  - in the picker `x`, `a`, `[`, `]`, space, `q`, `B`, `/` change nothing;
  - the palette in the kanban and gantt lists `# Tags` and `% Milestone classes` and choosing
    each opens its screen; `?` lists both.
  - Covers HLR-5627, LLR-5627.1–.4.
- **AT-5628** — freshness and switching.
  - `#` shows `freshness.before`; write an extra `acme` tag to COM's `c-q1`, `esc`, `#` again
    → `freshness.after_tag_acme` row;
  - open the picker, write the tag before `↵` → the lens equals
    `freshness.after_tag_acme.lens_projects` and label; write another `acme` tag to OPS while
    the lens is on, refresh and switch views → unchanged; leave and re-enter → five projects;
  - views 3/1/4 keep the lens; `B` + `esc` keeps it; the home's open card shows DEV's 4
    projects; `B` + COM opens COM with no lens; moving `App móvil` up with `K` recomposes the
    lens to `recompose.after_swap`.
  - Covers HLR-5628, LLR-5628.1–.5, LLR-5622.5.
- **AT-5629** — hostile and Windows reads.
  - remove Operación's file: picker shows `missing` and skips it; `↵` opens the lens without
    it;
  - make Comercial invalid JSON, then an array, then too deep, then unreadable
    (`PermissionError`): each shows `unreadable`, skips it, adds no file in its folder; the
    same shown as a notice when it changes between `#` and `↵`;
  - `tags` as `7`, `"acme"`, `null`, `{}`: only `* every board`, no crash;
  - layer 0 injects `G:\boards\ops\board.json` and sees the exact string at the reader;
  - a board `[Ops]` and task `[x] Mesa`: picker shows literal `▌[Ops]`, refusal equals
    `refusal.brackets_text`, no markup parsed.
  - Covers HLR-5629, LLR-5629.1–.5.

## 6. Slice of functions to change (verified at file:line on `dc9f7ed`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | lens.py | `TagRow` (new) | new: `TagRow(tag, boards, projects, open)` (I-T3-1) | LLR-5621.3 |
| 2 | lens.py | `tag_rows(sources)` (new) | new: rows `* every board` first then tags by code point; unarchived projects; open tasks; boards in composition order (I-T3-1) | LLR-5621.3, LLR-5629.1–.3 |
| 3 | lens.py | `sources(app)` / safe reader (new) | new: active boards in composition order; open board real; other boards read verbatim with `OSError`/`PermissionError`/non-object/deep caught, never writing beside them | LLR-5622.1, LLR-5628.1, LLR-5629.1, LLR-5629.2, LLR-5629.4 |
| 4 | lens.py | `LensBoard` (new) | new: `Board` subclass; `save`/`save_atomic` write the open board only | LLR-5622.2, LLR-5625.2 |
| 5 | lens.py | `compose(sources, open_board_id, tag)` (new) | new: real own objects, copies with `<entry id>:` ids, project_id/depends_on remap, tasks without project excluded, merged phases (I-T3-1) | LLR-5622.1–.4, LLR-5623.1, LLR-5628.2 |
| 6 | lens.py | `origin(lens, item)` (new) | new: `Origin` for a lens project/task, None outside (I-T3-1) | LLR-5625.1 |
| 7 | lens.py | `lens_label(tag, boards, projects)` (new) | new: `<lens word> · <B> board(s) · <P> project(s)` and colour `"lens"` | LLR-5623.2 |
| 8 | modals.py | `TagPicker` (new) | new: `ModalScreen[str \| None]`; head, key line, rows, cursor, `esc`/`up,k`/`down,j`/`enter` priority bindings, no text field | LLR-5621.1–.6, LLR-5627.3, LLR-5629.1–.3, LLR-5629.5 |
| 9 | modals.py | `TaskModal.compose` (`1017`) | in a lens, `#f-project` options are the open board's projects + Inbox | LLR-5624.3 |
| 10 | modals.py | `LinkPicker.__init__` (`1978`) | in a lens, candidates are the open board's tasks only | LLR-5624.4 |
| 11 | keymap.py | `KEYMAP` (`55`) | move `marks_manager` to `percent_sign`/`%`; add `Key("number_sign", "#", "tag_lens", "Tags", primary=True, views=("kanban", "gantt"), group="kanban")` after `search` (`138`) | LLR-5627.1, LLR-5627.4 |
| 12 | app.py | `TaskboardApp.__init__` (`2816`) | lens state (`lens_tag`, `_lens_home_board`, real-board access) | LLR-5622.1, LLR-5626.3 |
| 13 | app.py | `TaskboardApp.check_action` (`2894`) | `tag_lens` acts only with no modal over the main screen (like the global keys), never behind a modal/home | LLR-5627.1, LLR-5621.1 |
| 14 | app.py | `MarksManager.BINDINGS` (`1284`) | close on `escape,percent_sign` | LLR-5627.2 |
| 15 | app.py | `BoardsHome._load` (`745`) | the open board's card reads the open board, not the lens | LLR-5628.4 |
| 16 | app.py | `switch_board` (`3155`) | choosing another board clears the lens state and opens that board without a lens | LLR-5628.5, LLR-5626.1 |
| 17 | app.py | `TaskboardApp.action_tag_lens` (new, near `3049`) | new: build rows from sources, push `TagPicker` with the current lens tag | LLR-5621.1, LLR-5627.1 |
| 18 | app.py | `TaskboardApp._on_tag` (new) | new: picker result → compose lens or keep state on cancel | LLR-5621.5, LLR-5621.6 |
| 19 | app.py | `TaskboardApp.enter_lens` (new) | new: read boards at `↵`, compose, set label, reset focus/selection per rules | LLR-5622.1, LLR-5623.2, LLR-5628.2 |
| 20 | app.py | `TaskboardApp.leave_lens` (new) | new: restore open board, selection, ordinary label; write nothing | LLR-5625.2, LLR-5626.3 |
| 21 | app.py | `TaskboardApp._foreign_refusal` (new) | new: selected row's `origin` own false → notify exact refusal, return True | LLR-5624.1, LLR-5629.5 |
| 22 | app.py | `TaskboardApp.action_phase_move` (`4001`) | foreign guard before the move | LLR-5624.1, LLR-5624.2 |
| 23 | app.py | `TaskboardApp.action_prio_cycle` (`4077`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 24 | app.py | `TaskboardApp.action_milestone_toggle` (`4087`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 25 | app.py | `TaskboardApp.action_toggle_blocked` (`4151`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 26 | app.py | `TaskboardApp.action_link` (`4164`) | foreign guard; own row opens the own-board picker | LLR-5624.1, LLR-5624.4 |
| 27 | app.py | `TaskboardApp.action_task_move_board` (`4247`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 28 | app.py | `TaskboardApp.action_due_bump` (`4363`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 29 | app.py | `TaskboardApp.action_cascade_mode` (`4509`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 30 | app.py | `TaskboardApp.action_pin_toggle` (`5213`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 31 | app.py | `TaskboardApp.action_project_pin_toggle` (`5223`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 32 | app.py | `TaskboardApp.action_focus_exit` (`5303`) | lens: clear search, then focus, then leave the lens (I-T3-2) | LLR-5626.2, LLR-5626.3 |
| 33 | app.py | `TaskboardApp.action_details` (`5363`) | foreign row: leave lens and `open_on_board(origin.board_id, origin.original_id)` | LLR-5626.1 |
| 34 | app.py | `TaskboardApp.action_edit` (`5374`) | foreign guard; own row editor over the open board's projects | LLR-5624.1–.3 |
| 35 | app.py | `TaskboardApp.action_delete` (`5489`) | foreign guard before the confirm; own delete removes from the open board | LLR-5624.1, LLR-5624.2 |
| 36 | app.py | `TaskboardApp.action_archive` (`5506`) | foreign guard | LLR-5624.1, LLR-5624.2 |
| 37 | app.py | incT2's `action_project_move` (not on this base) | foreign guard for `K`/`J`; recompose lens after an own-board move | LLR-5624.1, LLR-5622.5 |
| 38 | app.py | `TaskboardApp.refresh_view` (`4701`) / `_select_first` (`3843`) | keep the lens board as `self.board`; no foreign re-read; selection on lens rows | LLR-5622.2, LLR-5628.2, LLR-5626.3 |

**Count:** 38 slice units in 4 source files (`lens.py` new, `modals.py`, `keymap.py`,
`app.py`), at the cap of 4. Unit 37 is incT2's code, not on the base; its guard lands with
incT3 after incT2 (commission: incT2 lands first). `views.py` is not touched: the head uses
`Board.label` through the shipped `_head`/`board_chip`; the lens chip's drawing is incT4's
(I-T4-1). No change to `models.py` (tags are read through I-T1-1), to `boards.py` (the safe
read lives in `lens.py`, the registry itself is unchanged), or to `taskboard.tcss` (the
picker reuses the modal backdrop/id rules of the shipped modals; a CSS rule, if needed, is
`modals.py`'s `DEFAULT_CSS`).

## 7. Counts

9 HLR (HLR-5621..5629), 36 LLR, 9 AT (AT-5621..5629), 36 TC (TC-5981..6016); 4 source files,
38 slice units (one, unit 37, on incT2's base after it lands).

## 8. Amended or superseded canon requirements

| canon row | change | reason |
|---|---|---|
| **HLR-2606** | "`#`" → "`%`" for opening the marks manager on the main screen or the home; "`#` shall close it too" → "`%` shall close it too". Every other clause stands. | I-T3-2, owner verdict: `#` is the tag picker (LLR-5627.1); the manager moves to `%` (LLR-5627.1, LLR-5627.2). |
| **LLR-2606.1** | `Key("number_sign", "#", "marks_manager", …)` → `Key("percent_sign", "%", "marks_manager", …)`; `MarksManager.BINDINGS` `escape,number_sign` → `escape,percent_sign`. The rest (global, off the bar, `render_marks`, `?`/palette listing, `check_action` holding) stands. | Same. The `?`/palette listing is re-asserted for `% Milestone classes` in LLR-5627.4. |
| **HLR-2706** | "the marks manager opens (`#`)" → "the marks manager opens (`%`)". | Same key move; the directory re-read itself is unchanged. |
| **HLR-2203** / **LLR-2203.1** | `Board.label`'s pair gains the lens form `(<lens label text>, "lens")` while a lens is on; the head of a view in a lens opens with that label (naming the tag or `every board`); the lens chip's drawing is incT4's (I-T4-1), and until then the shipped `board_chip` paints the label text as the chip's name (unknown colour `"lens"` → violet, cut to 24 cells). Ordinary board chips are unchanged. | I-T3-1, LLR-5623.2; the owner's variant A splits incT3 (what the label says) from incT4 (how the chip is drawn). |
| **LLR-2607.2** (README clause) | the README key documentation names `%` for the milestone classes and `#` for the tag picker in the kanban/gantt, not `#` for the manager. | Same key move; the docs test pins the keys. |

Canon rows that **stay** as shipped and constrain this increment: HLR-2203/LLR-2203.1 ordinary
chip, HLR-2402/HLR-2408 (presentation chip; incT4), HLR-601/LLR-601.2 (milestone keys),
HLR-2401/LLR-2401.2 (`board_lanes`/`open_on_board` shape), LLR-2202.1 (`switch_board`),
HLR-005/LLR-005.1 (details), HLR-008/LLR-007.1 (`_select_first` focus rule), and
LLR-2608.2 (`/#cls` in the `/` search query is typed text, not the `#` key; unchanged).

Tests that pin the old `#` and are re-baselined with this increment (not edited by E1):
`tests/test_marks_manager.py:252-262` (seat assertion) and its `number_sign` presses
(`:276`, `:312`, `:333`, `:355`, `:373`, `:389-395`, `:417`, `:431`, `:446`, `:475`),
`tests/test_directory_refresh.py:192`, `tests/test_legend.py:623` (`marks_manager` entry),
`:730`, `:769`, `:789`, `tests/test_modal_keys.py:434`, `tests/test_keymap.py:424`
(`number_sign` spelling map gains `percent_sign`), `tests/test_readme.py:142` (README key
spelling map, if the README documents `%`).

## 9. Key delivery record (Windows first)

Interpreter read: `/home/javierg/github/taskboard/.venv/bin/python`; Textual 8.2.8 at
`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual`.

| key | Textual binding | reaches the app on Windows Terminal? evidence | fallback |
|---|---|---|---|
| `#` | `number_sign` (`tag_lens`, kanban/gantt) | **Yes.** `WindowsDriver`/`win32.EventMonitor` reads each `KEY_EVENT`'s `uChar.UnicodeChar` (`textual/drivers/win32.py:271`) and feeds it to `XTermParser` (`:289`); on a Spanish/latam layout `#` is AltGr+3 and the console reports U+0023 as the UnicodeChar of the `3` key-down (the `dwControlKeyState`/`wVirtualKeyCode == 0` filter at `:273-276` drops modifier-only events, not the `3` event). `XTermParser` maps a printable character through `keys._character_to_key` (`textual/keys.py:341-355`), which returns `number_sign` for `#` (`KEY_TO_UNICODE_NAME` `:222`; verified in the venv: `_character_to_key("#") == "number_sign"`). | palette `;` → `# Tags` in kanban/gantt (LLR-5627.4) |
| `%` | `percent_sign` (`marks_manager`, global) | **Yes.** Shift+5 on the latam/Spanish layout yields U+0025; same `UnicodeChar` → `XTermParser` path; `_character_to_key("%") == "percent_sign"` (`keys.py:224`, `:341-355`); verified in the venv. | palette `;` → `% Milestone classes` (LLR-5627.4) |
| `↑`/`↓` | `up`/`down` (picker priority bindings; also the main-screen arrows) | **Yes.** ANSI cursor sequences (`ESC [ A`/`ESC [ B`) parsed by `XTermParser`; the same path the shipped arrows use. | `k`/`j` in the picker |
| `k`/`j` | `k`/`j` (`up,k`/`down,j` in the picker and main screen) | **Yes.** Plain printable characters through `uChar.UnicodeChar`; letters every terminal passes (commission rule). | arrow keys `↑`/`↓` (always bound) |
| `↵` | `enter` (picker/confirm) | **Yes.** U+000D through `UnicodeChar`; `XTermParser` maps to `enter` (alias of `ctrl+m`, `keys.py`). | none needed; the picker's `↵` is the only choose key |
| `esc` | `escape` (picker, marks manager, focus_exit) | **Yes.** `ESC` (U+001B) through `UnicodeChar`; shipped key on every screen. | none needed |
| `#` in the marks manager | not bound (only `esc`/`%` close) | The `#` key is still `tag_lens` in the seat but `check_action`/the manager's own priority bindings keep it inert on the manager (it has no modal). | `%` or `esc` close it |

On the Linux/kitty → herdr path with a latam layout the same printable characters arrive as
UTF-8 (`#`, `%`, `k`, `j`) and the kitty protocol reports `number_sign`/`percent_sign` names
the same way; the arrows and `esc`/`↵` are unchanged. No new key depends on Shift or Alt
modifiers that a terminal might intercept; `#` and `%` are plain characters once composed by
the layout.

## 10. Questions for the conductor

Every question carries the proposed answer this draft encodes; none is a silent guess.

1. **Phases of boards with different phase lists.** The round proposed "by name, a phase the
   open board lacks goes before the last phase". Encoded in LLR-5623.1: open board's phases
   first, then new names from the other boards in composition order, inserted before the open
   board's last phase, exact-name matching. Consequence: a foreign board whose last phase is
   named `Shipped` gets a `Shipped` phase before `Done`, so those tasks are not `done` in the
   lens (`is_done` is last phase `Done`). Alternative: map every board's last phase to the
   open board's last phase (so `Shipped` tasks count as done). **Proposed:** keep LLR-5623.1 as
   written (by name, as the round said); confirm or rule for the mapping.
2. **Board-wide commands while a lens is on.** The edit-key list has rows; these commands do
   not: `a` add task, `p` new project, `P` projects, `f` phases, `X` purge done, `u` undo,
   `O` move-to-board on an own row, `R` present. **Proposed:** `a` adds a task to the open
   board only with `#f-project` offering the open board's projects (no foreign project id
   written into the open board); `p`/`P`/`f`/`X` act on the open board only and save only it
   (same as outside a lens); `O` on an own row keeps its shipped move (by its own design it
   writes the target board; that is the shipped `O`, not a lens write); `R` is incT4's.
   Should any of them instead be refused in a lens? Confirm or rule.
3. **Freshness.** Encoded: other boards are read at each `#` (rows) and again at `↵`
   (composition); while the lens is on they are not re-read on refresh, search, focus, view
   switch or the team sync tick; leaving and re-entering reads them again. **Proposed:** keep
   this; the team sync tick refreshes the open board only and does not recompose a lens.
   Confirm.
4. **Switching boards and views with a lens on.** Encoded: view switches (1–0) keep the lens
   (the new view draws the lens board); `B` then choosing another board drops the lens and
   opens that board; `B` then `esc` returns to the lens; the home's open-board card reads the
   open board, not the lens; `#` while a lens is on reopens the picker with its cursor on the
   current tag's row. **Proposed:** keep as encoded. Confirm, in particular whether switching
   to a view without `esc`'s `focus_exit` binding (lanes, agenda, …) should keep the lens
   until the user returns to the kanban/gantt (as encoded) or drop it.
5. **`/` search in a lens.** Encoded: `/` stays available in the kanban/gantt over the lens
   board (the shipped search filters the lens rows); `esc` clears the search, then the focus,
   then leaves the lens (LLR-5626.2). **Proposed:** keep as encoded; the search prompt's typed
   text is the shipped one (no new free-text input in incT3). Confirm.
6. **Where a missing/unreadable board is named.** Encoded: in the picker as a line after the
   rows (`<name>: file missing` / `<name>: file unreadable`), and as a warning notice with the
   same text if it becomes unreadable between `#` and `↵` (LLR-5629.1/.2); it is skipped from
   rows and lens. **Proposed:** keep this wording and place (the prototype showed no line).
   Confirm the place and wording.
7. **`L` and `e` on an open-board row in a lens.** Encoded: the task editor's project field
   offers only the open board's projects + Inbox (LLR-5624.3), and the link picker lists only
   the open board's tasks (LLR-5624.4); linking to a foreign row is still refused by the edit
   guard (`L` is an edit key on a foreign row). **Proposed:** keep; cross-board links are not
   created by incT3.
8. **Refusal message title length.** Encoded: `<title>` is the selected task's full title, raw
   with markup off, no clipping (as the prototype). If the owner wants the app's 40-cell clip,
   the message becomes `clip(title, 40)`; `examples.json` would be recomputed. **Proposed:**
   keep the full title raw; confirm.
9. **The `K`/`J` guard on this base.** `K`/`J` are incT2's keys and are not in `dc9f7ed`'s
   `KEYMAP` (examples `edit_keys` marks them `base: false`). Encoded: the refusal guard covers
   them when incT2 lands (slice unit 37), and the threshold is 15/15 on the base, 17/17 after
   incT2. **Proposed:** merge order incT2 → incT3 as the commission states; confirm the
   conductor will have incT3 rebase on incT2 and carry the two extra guards.
10. **`%` closing the marks manager; `#` not closing it.** Encoded: HLR-2606/LLR-2606.1
    amended to `%` open and `%`/`esc` close; `#` inside the manager is inert. **Proposed:** keep
    (a symmetric key pair: `#` tags, `%` classes, each closing/opening its own screen where
    applicable). Confirm.
11. **The intermediate head of a lens before incT4.** Encoded: `Board.label` is
    `(<lens label text>, "lens")`; in incT3 the shipped `board_chip` paints that text cut to 24
    cells (colour `"lens"` falls to violet), so `# acme · 3 boards · 3 projects` shows as
    `# acme · 3 boards · 3 pro…` at 194 columns; incT4 replaces the drawing (`views` reads
    `lens.origin` only). **Proposed:** accept this intermediate head (it still names the tag)
    and let incT4 draw the full chip; confirm.
12. **Unlisted open board (`--open`).** Encoded: the unlisted open board is the open board of
    the lens (included first in composition and rows; entry id None; display name
    `boards.name_for(path)`), and other active boards are still read from the registry.
    **Proposed:** keep; confirm.
