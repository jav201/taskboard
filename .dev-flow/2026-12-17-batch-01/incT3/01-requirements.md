# Requirements — taskboard — incT3, the lens across boards (batch 2026-12-17-batch-01)

Commission: `.dev-flow/2026-12-17-batch-01/COMMISSION.md` (incT3, US-5603). Interfaces:
`.dev-flow/2026-12-17-batch-01/interfaces.md` (I-T1-1, I-T2-1, I-T3-1, I-T3-2, I-T4-1).
Prototype: variant A of `prototypes/tags/round.html`, `prototypes/tags/common.py` + `v_lens.py`,
captures in `prototypes/tags/shots/v_lens/` (`picker`, `kanban`, `gantt`, `refusal`, `jump`,
`every`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5603, HLR-5621..5629, LLR-5621.n..5629.n, AT-5621..5629, TC-5981..6028.
>   (E4 addenda E3-T3-16 and E3-T3-19 add LLR-5622.6/TC-6024 and LLR-5626.5/TC-6025;
>   E3-T3-17 pins the safe-reader seam `lens._read_board_path(path)`; E5 rulings R-E5-1/R-E5-2
>   add LLR-5624.7/.8 and TC-6026–TC-6028.)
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
>   milestone classes moved to `%`. E3 corrections (R-E3-2 lens refusals, R-E3-3 the `%` head
>   text moved to incT4, R-E3-4 merge order) are recorded in `incT3/e3-corrections.md`.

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
  board and saying `↵` opens it there (`<title>` is `clip(title, 40)`); the task editor and the
  link picker offer only the open board's projects/tasks; `↵` on another board's row leaves the
  lens and opens that task on its board, selected (the shipped `app.open_on_board`); `esc`
  leaves the lens after search and focus (I-T3-2); the lens lives in the kanban and the gantt
  only, switching between them keeps it, switching to any other view (1, 2, 5–0) leaves the
  lens first and draws the open board again, setup never stages phases or settings on a
  composed board, `B` and choosing another board drops the lens while `B` and `esc` returns
  to it; the home's open-board card shows the open board, not the lens.
- `origin(lens, item)` (I-T3-1), and the guarantee that nothing in this increment writes
  another active board's file (no copy, backup, quarantine or temp file beside it), and that
  the open board's file never receives another board's row or an `<entry id>:` prefix (through
  `LensBoard.path`, `save`, `save_atomic` and `_serialized` delegating to the open board).
- Freshness: other boards are re-read at `#` (rows) and again at `↵` (composition); the lens is
  a snapshot while it is on (no re-read on ordinary refresh, search, focus, kanban/gantt switch
  or tick); the lens is recomposed after an open-board project reorder (`K`/`J`, incT2).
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
- *Readable* means the file can be read and parses to a JSON object; *unreadable* covers a
  read error (`OSError`, including `PermissionError`) and a value that is not a JSON object or
  cannot be represented (nesting past the recursion limit).
- *Source state*: the `state` field of a `sources` tuple is `""` for a readable board,
  `"missing"` when its file does not exist and `"unreadable"` for any read/parse error or a
  value that is not a JSON object. `tag_notices(sources)` builds `<name>: file missing` /
  `<name>: file unreadable` for those two states in composition order.
- *Safe reader*: `lens._read_board_path(path)` is the module-level read-only loader seam. It
  receives the registry path string verbatim (never resolved or rewritten), reads and parses the
  file without `Board.load`/`peek_board` (no quarantine, no save, no file created beside it),
  and raises `FileNotFoundError` for a missing file or another exception (`OSError`,
  `PermissionError`, JSON/type error, `RecursionError`) when the value cannot be read as a JSON
  object. `sources` calls it for every non-open active board and maps `FileNotFoundError` to
  state `"missing"` and every other failure to state `"unreadable"`.
- *Unlisted open board*: when the open board is not in the registry (`board_id` None, `--open`),
  `sources` prepends it first as `(None, boards.name_for(path), "pink", app.board, "")`;
  `compose` treats entry id None as the open board (real objects, unprefixed ids), `origin`
  reports `board_id` None for its rows, the lens label counts it once, and foreign rows still
  carry their registry entry id.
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
  board`, or `# <tag>`) clipped to 16 cells with `…` as its last cell when longer and
  left-justified to 16 cells; `<N>` right-aligned to 2 cells, a space, `project` when N is 1
  else `projects`, ` · `, `<M>` right-aligned to 2 cells, ` open`, three spaces; then the
  contributing boards, each `▌<name>` in the board's colour and separated by two spaces, in
  composition order, distinct, each holding at least one counted project; the whole row is
  clipped to the view width with `…` as its last cell when it exceeds it and never wraps, and
  every piece is an explicit-style `Text` (no markup parser). (`examples.json`
  `picker.lines_open_dev`, `picker.lines_open_ops`, `picker.width_cases`.)
- *Lens word*: `* every board` for the `*` choice, `# <tag>` for a tag. The *lens title* of a
  notice while a lens is on is that word (`# <tag>`, or `every board` for `*`).
- *Layer keys*: the 13 *row edit keys* `e` edit, `d`/`delete` delete, `[` `phase_move(-1)`, `]`
  `phase_move(1)`, `!` `prio_cycle`, `b` `toggle_blocked`, `+`/`=` `due_bump(1)`, `-`
  `due_bump(-1)`, `x` `archive`, `t` `pin_toggle`, `T` `project_pin_toggle`, `M`
  `milestone_toggle`, `m` `cascade_mode`; and the 10 *board-wide keys* of `examples.json`
  `board_wide`: `a` `add_task` (verb `Add task`), `p` `add_project` (`New project`), `P`
  `manage_projects` (`Projects`), `f` `manage_phases` (`Phases`), `X` `purge_done`
  (`Purge done`), `O` `task_move_board` (`Move to board`), `L` `link` (`Link`), `I`
  `templates` (`Templates`), `K`/`shift+↑` `project_move(-1)` and `J`/`shift+↓`
  `project_move(1)` (`Project order`). `K`/`J` are not on base `dc9f7ed`; they arrive with
  incT2, which lands first (`I` joins the refused set under R-E5-2/LRR-5624.7).
- *Edit keys*: the 17 actions of `examples.json` `edit_keys`: the 13 row edit keys (thirteen on
  base) plus the four board-wide edit actions `L`, `O`, `K` and `J`.
- *Lens labels*: *B* is the number of boards that contribute at least one project to the lens,
  *P* the number of projects in the lens. The *lens label tuple* is
  `(<lens word without the `* `> · <B> board|boards · <P> project|projects, "lens")` (`every
  board` for the `*` choice; `board` and `project` when the count is 1; `"lens"` is never a
  board colour). `Board.label` carries that tuple as `(<lens label text>, "lens")`.
  (`examples.json` `lenses.*.label`, `lenses.*.label_colour`.)
- *Lens*: the composed `LensBoard` of I-T3-1, composed at `↵`; *a lens is on* while the app's
  board is that lens and the lens tag is set (None when off). The lens lives in the kanban and
  the gantt only (and `R` presents it, incT4); any other view (1, 2, 5–0) leaves it first.
  `LensBoard.path` is the open board's path; `save`, `save_atomic` and `_serialized` delegate
  to the open board.
- *Origin*: the record of I-T3-1 — `Origin(board_id, board_name, board_colour, own:
  bool, original_id: str)`.
- *Refusal message (row, exact)*: `<title> lives on <board>. ↵ opens it there.` — `<title>` is
  `clip(selected task's title, 40)`, the app's rule for titles in messages, `<board>` the row's
  board name, shown with markup off (`examples.json` `refusal.text`, `refusal.clipped_text`).
- *Board-wide refusal message (exact)*: `<Verb> works on one board — esc leaves the lens first.`
  — `<Verb>` is the fixed verb of `examples.json` `board_wide` per key, shown with markup off
  and title the lens title (`# <tag>` or `every board`);
  (`examples.json` `board_wide_refusal.*`).
- *Merged phases*: start with the open board's phases in order; each other board's last phase
  maps to the open board's last phase; then, for each other board in composition order and
  each of its phases in its own order, a phase name other than its last that the list does not
  hold is inserted immediately before the list's last phase (the open board's last phase).
  Matching is by exact name. (`examples.json` `phase_merge.merged`; a task in another board's
  last phase takes the open board's last phase, `phase_merge.task_phases`.)
- *Missing/unreadable label (exact)*: `<name>: file missing` and `<name>: file unreadable`
  (`examples.json` `missing`, `unreadable`), built from `sources` state per board in composition
  order into the picker's notice list (`examples.json` `notice_list`).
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
  its project count, open-task count and boards as explicit-style literal text fitted to
  194/118/80 columns without wrapping, moved by `↑↓`/`k j`, chosen by `↵` and cancelled by
  `esc`.
- **Validation:** `test` — the picker through the pilot at layer 2; `tag_rows` at layer 0.
- **Numeric pass threshold:** all LLR-5621.n thresholds.
- **Acceptance test(s):** AT-5621.
- **Negative control:** ignore `#` in the kanban: no picker opens → TC-5981 RED.

### HLR-5622 — `↵` composes one tag's lens across every board
- **Traceability:** US-5603 · I-T3-1 · I-T1-1 · I-T2-1 · variant A.
- **Statement:** The system shall compose a lens for the chosen tag or `* every board` from the
  readable active boards' matching unarchived projects in composition order, the open board's
  objects real and the others' copies with `<entry id>:<id>` ids, each task with its project
  and tasks without a project left out, and compose it again after any saved edit in the lens
  without re-reading another board.
- **Validation:** `test` — `lens.compose` / `origin` at layer 0; the keys and the view through
  the pilot.
- **Numeric pass threshold:** all LLR-5622.n thresholds.
- **Acceptance test(s):** AT-5622, AT-5628.
- **Negative control:** prefix no ids on the copies: every foreign row keeps its bare id →
  TC-5989 RED.

### HLR-5623 — the lens joins phases and names itself in the head
- **Traceability:** US-5603 · I-T3-1 · I-T4-1.
- **Statement:** The system shall give the lens merged phases (each board's last phase mapped
  to the open board's last phase, other names joined by name and new ones inserted before the
  open board's last phase), carry the lens label tuple with the tag word, board count and
  project count in `Board.label`, and open the view's head with that label so it names the tag
  or `every board`.
- **Validation:** `test` — `lens.compose` at layer 0; the head through the pilot.
- **Numeric pass threshold:** all LLR-5623.n thresholds.
- **Acceptance test(s):** AT-5623.
- **Negative control:** keep only the open board's phases: `Idea` disappears → TC-5992 RED;
  omit the counts: the label differs from `lenses.acme.label` → TC-5993 RED.

### HLR-5624 — edits in a lens: the open board edits, another board refuses
- **Traceability:** US-5603 · US-5601 · I-T3-1 · I-T2-1.
- **Statement:** The system shall apply every row edit key to an open-board row as shipped and
  save only the open board, read the task editor's project and phase lists, people, marks and
  settings from the open board, refuse every row edit key on another board's row with the one
  exact row message naming that board and saying `↵` opens it there, refuse every board-wide
  key on any row (including `L` inside the details modal and `I`/templates) with the exact
  board-wide message (title `# <tag>` or `every board`), refuse in every link write a
  predecessor that is not a task of the open board (a foreign `<entry id>:` id never reaches
  the open board's file), and undo only open-board entries while a lens is on.
- **Validation:** `test` — the keys through the pilot; the editor and link picker options.
- **Numeric pass threshold:** all LLR-5624.n thresholds.
- **Acceptance test(s):** AT-5624.
- **Negative control:** let `]` move the foreign copy's phase: no notice and the phase changes
  → TC-5994 RED.

### HLR-5625 — provenance, and nothing writes another board's file
- **Traceability:** US-5603 · I-T3-1 · commission rule "the open board only".
- **Statement:** The system shall report each lens project's and task's origin (board id,
  name, colour, own flag and original id), give `LensBoard` the open board's path with `save`,
  `save_atomic` and `_serialized` delegating to the open board, and while a lens is on shall
  write no other active board's file, create no file beside it, and keep the open board's file
  free of `<entry id>:`-prefixed ids and of every project or task of another board.
- **Validation:** `test` — `lens.origin` at layer 0; files and directories inspected around a
  pilot session.
- **Numeric pass threshold:** all LLR-5625.n thresholds.
- **Acceptance test(s):** AT-5625.
- **Negative control:** save each source board when the lens saves: a foreign file changes →
  TC-5999 RED; a `_serialized` that serialises the lens: a foreign id reaches the open board's
  file → TC-6017 RED.

### HLR-5626 — `↵` opens another board's row there; `esc` leaves the lens in order
- **Traceability:** US-5603 · I-T3-2 · shipped `app.open_on_board`.
- **Statement:** The system shall, on `↵` over another board's row, leave the lens, open that
  row's board and select the task there through `open_on_board`; and on `esc` in a lens clear
  the search first, then the focus, and only then leave the lens and restore the open board
  with the task selected before the lens (kept across re-entry from a lens).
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
  the lens a snapshot while it is on, keep the lens between the kanban and the gantt and when
  the home is cancelled with `esc`, leave it first when switching to any other view (1, 2, 5–0)
  and drop it when the home opens another board (the open board included), act on the real
  open board for the team-sync timer and the `H` report, and draw the home's open-board card
  from the open board rather than from the lens.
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
  or the gantt, and `check_action` lets `tag_lens` act only with no pushed screen on the stack
  (never over a modal, the home or the marks manager), the system shall open the tag picker
  over the current view with its cursor on the row its initial rule names: the row of the tag
  the lens currently shows when a lens is on, else the first tag row when any tag exists, else
  `* every board`.
  - Threshold: open board Desarrollo with the fixture: `#` in the kanban and in the gantt
    opens the `TagPicker` screen (2/2); the initial cursor is `picker.initial_cursor` — no lens
    1, current `acme` 1, current `*` 0, current `globex` 2, no tags anywhere 0 (5/5); behind the
    home, the tag picker or the marks manager `check_action('tag_lens')` is false and no picker
    opens (3/3).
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
  - Threshold: fixture open Desarrollo: the four rows equal the full `TagRow` shape
    `(tag, boards: tuple[(name, colour)], projects, open)` of `picker.rows_open_dev` (4/4) and
    their painted lines equal `picker.lines_open_dev` byte-for-byte (4/4); open Operación: the
    four rows equal `picker.rows_open_ops` (4/4) and lines `picker.lines_open_ops` (4/4); an
    archived tagged project is in no row (`tag_rows_archived`: acme 1 project, open 1) (1/1); no
    tags anywhere: the one row equals `picker.no_tag_rows[0]` and its line
    `picker.no_tag_lines[0]` (1/1). (`examples.json`; the lines are at 194 columns as the
    prototype's captures.)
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
- **LLR-5621.7 — State.** While the tag picker is open at 194, 118 or 80 columns, the system
  shall clip a long word to 16 cells and the whole row to the view width with `…` as its last
  cell (never wrapping), put the rows in a vertically scrolling body so the head and key line
  stay visible with many tags, keep the box at `max-width: 100%`, and paint every row, board
  name and notice as explicit-style `Text` pieces (no markup parser).
  - Threshold: the 24-character tag and two 60-character board names of `picker.width_cases`
    paint exactly `rows_194`, `rows_118` and `rows_80` at those widths, each line at most its
    width (3/3); a board with 12 tags gives `picker.many_rows_count` (13) rows inside the
    scroll body with head and key line still painted at 80×24 (1/1); the long-tag row's word
    field ends `…` and no `Text` piece is parsed as markup (1/1); 5/5.
  - *NC:* wrap a long row or feed board names through a markup string → the width case differs
    or `tests/test_markup_census.py` rejects it: RED. (TC-6018)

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
  is one of the lens's projects and no task without a project; a copied task in another board's
  last phase takes the open board's last phase, every other task keeps its stored phase, and
  each task keeps its archived state and follows the shipped visibility rules.
  - Threshold: `lenses.every.task_count` is 23 and its `task_ids` omit the project-less
    `t-inbox`; `lenses.acme.task_ids` holds all 11 tasks of the three acme projects, the done
    `t-mockups` included; a project carrying only `lanzamiento` contributes none of its tasks
    to the `acme` lens (`lenses.lanzamiento.task_ids` disjoint from `lenses.acme.task_ids`);
    with a board whose last phase is `Shipped`, its task maps to the open board's last phase
    (`phase_merge.task_phases.shipped` is `ship:t-shipped` `Done`; `phase_merge.task_phases.doing`
    stays `Doing`) (4/4).
  - *NC:* include every board task for `*` → the task count is 24 and `t-inbox` appears: RED.
    (TC-5990)
- **LLR-5622.5 — Event.** When an edit in a lens is saved (an own-row edit, delete, archive or
  undo, or an undo in the lens), the system shall compose the lens again from the lens's held
  source snapshot and the open board as it now stands, with the same tag and without re-reading
  another board's file: a row whose project no longer carries the tag leaves the lens, the
  label's tag word stays, and the selection moves to the nearest row in the same band, or to
  the first row when the band has no row.
  - Threshold: `acme` lens open on Desarrollo, select `t-sso` and save its edit to `p-app`
    (which does not carry `acme`): the lens task ids change from
    `recompose.before_task_ids` to `recompose.after_task_ids`, the removed row is
    `recompose.removed` (`t-sso`), the selection is `recompose.selection` (`t-carga`), the
    label stays `recompose.label` (`# acme · 3 boards · 3 projects`), and COM's and OPS's files
    stay byte-identical; 3/3.
  - *NC:* do not compose the lens again after the save → `t-sso` is still in the lens and the
    selection stays on the removed row: RED. (TC-5991)
- **LLR-5622.6 — State.** While the open board is unlisted (`--open`, `board_id` None), the
  system shall prepend it first to the sources with entry id None, display name
  `boards.name_for(path)` and colour `pink`, compose it as the open board with its real objects
  and unprefixed ids, count it once in the lens label and its boards, report its origin with
  `board_id` None, and keep foreign rows jumping by their registry entry id.
  - Threshold: an unlisted open board `unlisted` with one `acme` project and one listed foreign
    board with one `acme` project: `sources` starts with `(None, "unlisted", "pink", app.board,
    "")`; `compose` gives `unlisted.project_ids`, `unlisted.task_ids` and `unlisted.label`
    (`# acme · 2 boards · 2 projects`); `origin` gives `unlisted.origins.open` (`board_id` None,
    own true, original_id `p-u`) and `unlisted.origins.foreign` (`board_id` `listed`, own false,
    original_id `p-l`); `↵` on the foreign row jumps to the listed board and task
    `unlisted.jump.task_id`; 5/5.
  - *NC:* drop the unlisted board from `sources` or prefix its ids with `None:` → the lens is
    empty or the open ids read `None:p-u`: RED. (TC-6024)

### 4.3 Phases and the lens label (HLR-5623)

- **LLR-5623.1 — State.** While a lens is on, the system shall give the lens board the *merged
  phases*: the open board's phases in order; each other board's last phase maps to the open
  board's last phase; every other phase name of the other boards, in composition order and each
  board's order, that the list lacks is inserted immediately before the open board's last
  phase; and a task of another board in that board's last phase takes the open board's last
  phase.
  - Threshold: open phases `Backlog, Next, Doing, Review, Done` with other phase lists
    `Backlog, Doing, Shipped` and `Idea, Doing, Done` yield `phase_merge.merged` (`Backlog`,
    `Next`, `Doing`, `Review`, `Idea`, `Done` — `Shipped` maps to `Done`, `Idea` inserts before
    `Done`), a task in `Shipped` reads `Done` (`phase_merge.task_phases.shipped`) and a task in
    `Doing` stays `Doing`; the fixture's equal phase lists stay `lenses.acme.phases`; 2/2.
  - *NC:* keep only the open board's phases → `Idea` is absent: RED. (TC-5992)
- **LLR-5623.2 — State.** While a lens is on, the system shall carry the *lens label tuple* in
  `Board.label` as `(<lens label text>, "lens")`, so the view's head opens with that label
  naming the tag (`# <tag>`) or `every board` until the lens is left; `"lens"` is never a board
  colour.
  - Threshold: `Board.label` equals `lenses.acme.label` (`# acme · 3 boards · 3 projects`),
    `lenses.every.label` (`every board · 3 boards · 10 projects`), `lenses.solo.label`
    (`# acme · 1 board · 1 project`) and `lenses.archived.label`, each with colour
    `lenses.*.label_colour` (`"lens"`, never a board colour) (4/4); the painted kanban head and
    gantt head at 194 columns both hold the `acme` label text naming `# acme` (2/2). The chip's
    own drawing is incT4's (I-T4-1).
  - *NC:* leave the label as the open board's chip `(name, colour)` → the head does not hold
    `# acme`: RED. (TC-5993)
- **LLR-5623.3 — State.** While a lens is on and `_label_board` runs (including after a home
  rename or archive of another board), the system shall keep the lens label tuple on the lens
  board and apply the people and marks directories to both the lens board and the real open
  board, so the head still carries `# <tag> · ...` when the home returns with `esc`.
  - Threshold: `acme` lens open on Desarrollo: `B`, rename another board with `e` and save, or
    archive another board with `x`, then `esc` → the board is still the `acme` lens with
    `Board.label` equal `(lenses.acme.label, "lens")` (2/2); the lens board's `people` and
    `marks` are the app's directories and the real open board's too (1/1); 3/3.
  - *NC:* let `_label_board` overwrite `self.board.label` with the registry entry while the
    lens is on → the head loses `# acme` after `B` → RED. (TC-6019)

### 4.4 Editing in a lens (HLR-5624)

- **LLR-5624.1 — State.** While a lens is on and the selected row is on another board, the
  system shall refuse each of the 13 *row edit keys* with exactly the *refusal message (row)*
  (its `<title>` clipped with `clip(title, 40)`), changing no task, project or lens, writing no
  file, pushing no undo entry and keeping the lens.
  - Threshold: fixture `acme` lens open on Desarrollo, cursor on `ops:t-mesa`, each of the 13
    *row edit keys* (`row_edit_keys`, `row_edit_key_count` 13) pressed in turn: a snapshot of
    the lens board's copy state (task ids, phase, priority, blocked, pinned, archived, due,
    project_id, depends_on and project ids/pinned/archived/order, or the `full compose`
    result), the undo stack length and every board file are unchanged, and the notice text
    equals `refusal.text` (`Mesa de ayuda Acme lives on Operación. ↵ opens it there.`) each
    time; for a task whose title is `refusal.long_title` the notice equals
    `refusal.clipped_text` (the title cut with `clip(title, 40)`); 14/14 (13 base keys; K/J are
    board-wide keys, LLR-5624.5).
  - *NC:* let `]` move the copy's phase and notify nothing → the lens copy phase snapshot
    changes and no notice is shown: RED. (TC-5994)
- **LLR-5624.2 — Event.** When a *row edit key* is pressed while a lens is on and the selected
  row is on the open board, the system shall perform that key's shipped action on the open
  board's row, save only the open board, and compose the lens again (LLR-5622.5).
  - Threshold: fixture `acme` lens open on Desarrollo, cursor `t-sso`: each of the 13 base row
    edit keys produces its shipped effect on DEV (`]` moves Doing→Review and saves, `!` cycles
    priority, `b` toggles blocked, `+`/`-` move the due, `x` archives, `t` pins, `T` pins its
    project, `M` toggles milestone, `e` opens the editor, `d` deletes on confirm, `m` acts, `[`
    moves back) and every other active board's file remains byte-identical; 13/13.
  - *NC:* route `]` to a foreign copy or to a sentinel board → DEV's file does not hold the new
    phase: RED. (TC-5995)
- **LLR-5624.3 — State.** While a lens is on and the task editor opens for an open-board row,
  the system shall read from the open board — never from the lens — its project field's choices
  (only the open board's own projects and the Inbox choice), its phase field's choices and the
  new-task default phase, its people (mentions), marks (class choices) and calendar/settings;
  saving writes the phase through the open board's `set_task_phase`, so no phase absent from
  the open board can be stored.
  - Threshold: fixture `acme` lens open on Desarrollo, editor on `t-sso`: `#f-project`'s options
    are `(none · Inbox)` plus DEV's four project ids (`p-portal`, `p-app`, `p-ingest`,
    `p-infra`), with no `com:c-acme` or `ops:o-acme` (1/1); `#f-phase`'s options equal DEV's
    open-board phase list `phases` (not the lens's merged list) and people/marks equal the
    open board's (1/1); saving with `p-app` changes the task's project on DEV, removes `t-sso`
    from the `acme` lens per `recompose`, and leaves COM's and OPS's files byte-identical
    (1/1); 3/3.
  - *NC:* build the selects from the lens board's projects or merged phases → `com:c-acme` or
    a foreign phase is an option, or the open board stores a phase it lacks: RED. (TC-5996)
- **LLR-5624.4 — State.** While a lens is on and `L` is pressed on any row (in the kanban or
  the gantt) or inside the `TaskDetails` modal opened on an open-board row, the system shall
  refuse with the *board-wide refusal message* (`Link`), opening no `LinkPicker` and no
  `GanttLinkMode` and changing nothing; the shipped link picker/gantt link mode remain
  outside a lens and are never given the lens board (R-E5-1).
  - Threshold: fixture `acme` lens open on Desarrollo: `L` on `t-sso` in the kanban and in the
    gantt shows `board_wide_refusal.messages["L"]` (`Link works on one board — esc leaves the
    lens first.`), no `LinkPicker` or `GanttLinkMode` screen is pushed and files are
    byte-identical (2/2); `enter` on the own row `t-sso` opens `TaskDetails` and `L` inside it
    in the kanban and in the gantt shows the same exact message with title `# acme`, markup
    off, opens no `LinkPicker`/`GanttLinkMode` and leaves every board file byte-identical
    (2/2); 4/4.
  - *NC:* fill the picker from the lens board's tasks → `Renovación anual` or `Mesa de ayuda
    Acme` is listed or a link to a prefixed copy is made: RED. (TC-5997, TC-6026)
- **LLR-5624.5 — State.** While a lens is on, the system shall refuse every *board-wide key*
  (`a`, `p`, `P`, `f`, `X`, `O`, `L`, `I`, `K`/`shift+↑`, `J`/`shift+↓`) on any row, including
  an open-board row, with exactly the *board-wide refusal message* for its fixed verb, shown
  with markup off and title the lens title (`# <tag>` or `every board`), changing no task,
  project or lens, writing no file and keeping the lens.
  - Threshold: `acme` lens open on Desarrollo, each of the `board_wide_count` 10 key entries of
    `board_wide` pressed on an own row and on `ops:t-mesa`: the notice text equals
    `board_wide_refusal.messages[keys]` with title `board_wide_refusal.title` (`# acme`), no
    modal or picker opens, and the lens snapshot (task/project state), undo stack and every
    board file stay unchanged; 20/20 (and 10/10 for the `every board` title
    `board_wide_refusal.every_title`). (`examples.json`; TC-6020)
  - *NC:* let `O` open the move flow, `I` open the template picker, or `a` open the add form
    or `K`/`J` move the project in a lens → a modal opens, a file changes, or the lens order
    changes: RED.
- **LLR-5624.6 — Event.** When `u` (undo) is pressed while a lens is on, the system shall undo
  the most recent open-board entry on the real open board behind the lens (never on the lens
  board's copies), save only the open board, and compose the lens again (LLR-5622.5), leaving
  every other active board's file untouched.
  - Threshold: `acme` lens open on Desarrollo after an own-row `]` on `t-sso` (`lens_undo.before`
    `Doing` → `lens_undo.after_move` `Review`), `u` restores `t-sso` to `lens_undo.after_undo`
    (`Doing`) on DEV and in the lens, the undo stack shrinks by one and COM/OPS files are
    byte-identical; with no open-board entry the shipped `Nothing to undo.` notice shows and no
    file changes; 2/2.
  - *NC:* mutate the lens board's task/project lists on `u` → DEV's file keeps `Review` and the
    deleted/open-board entry is lost: RED. (TC-6021)
- **LLR-5624.7 — Event.** When `I` (templates) is pressed while a lens is on, the system shall
  refuse with exactly `Templates works on one board — esc leaves the lens first.` (markup off,
  title the lens title, `# <tag>` or `every board`), opening no `TemplatePicker`/`TemplateEditor`,
  changing no task, project or lens, writing no file and keeping the lens.
  - Threshold: `acme` lens open on Desarrollo, `I` on the own row `t-sso` and on the foreign
    row `ops:t-mesa`: the notice text equals the exact `Templates works on one board — esc
    leaves the lens first.` with title `# acme`, markup off, no `TemplatePicker` or
    `TemplateEditor` is pushed or on the stack, the lens snapshot and every board file stay
    unchanged and the lens stays on; 2/2. (`examples.json` `board_wide` `I` entry; TC-6028)
  - *NC:* open `TemplatePicker` on the lens board and let a template insert append to the lens
    and save the open board → a picker opens, tasks appear in the lens only and the open board
    file changes: RED.
- **LLR-5624.8 — State.** While a lens is on, the system shall refuse in every link write any
  predecessor id that is not a task of the open board (including a foreign copy carrying an
  `<entry id>:` id) with the *board-wide refusal message* (`Link`), so no foreign id can reach
  the open board's `depends_on` or its file, and returning False without mutating or saving.
  - Threshold: `acme` lens open on Desarrollo, `link_tasks` on own `t-sso` with the foreign
    copy `com:t-renov` as predecessor: it returns False, shows `board_wide_refusal.messages["L"]`
    with title `# acme`, markup off, leaves `t-sso.depends_on` unchanged, every board file
    byte-identical and the open board's serialized tasks free of `com:` ids in `depends_on`;
    4/4. (TC-6027)
  - *NC:* append `pred.id` and save through the lens so `com:t-renov` reaches DEV's file: RED.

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
  file, create no file beside it, and save only the open board — `LensBoard.path` is the open
  board's path and its `save`, `save_atomic` and `_serialized` delegate to the open board — on
  composition, refresh, refusal of row or board-wide keys (LLR-5624.1/.5), open-board edit,
  undo (LLR-5624.6), label change, team sync and leaving the lens.
  - Threshold: snapshot every non-open active board file's bytes and its folder's entries
    (names, sizes and mtimes); then enter the `acme` lens, move the cursor, press all 13 row
    edit keys on a foreign row, press the 9 board-wide keys on a foreign and on an own row,
    edit an own row (`]`, `!`, `x`), undo (`u`), run a search, focus a project and leave with
    `esc`: every non-open board file is byte-identical and no entry is added in its folder (no
    backup, quarantine, temporary or lens file); DEV's file changes only for the own-row saves
    and the undo; 2/2.
  - *NC:* save each source board when the lens saves → a foreign board's file changes (or a
    lens file appears beside it): RED. (TC-5999)
- **LLR-5625.3 — State.** While a lens is on and an open-board row is edited, the system shall
  save through `LensBoard.path` (the open board's path) and delegate `save`, `save_atomic` and
  `_serialized` to the open board, so the open board's file holds no row whose id carries an
  `<entry id>:` prefix and no project or task of another board.
  - Threshold: fixture `acme` lens on Desarrollo: `LensBoard.path` equals DEV's path and
    `_serialized` equals DEV's own serialization with no `com:`/`ops:` id or foreign project;
    after editing an own row (`]`) and saving through `save`, DEV's file holds no
    `<entry id>:`-prefixed id and no COM/OPS project or task; after `save_atomic`, same; 3/3.
  - *NC:* a `_serialized` that serialises the lens → a `com:`/`ops:` row or id reaches the
    open board's file: RED. (TC-6017)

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
  the app's board with its selection on the task selected before the lens
  (`_lens_prev_selection`, captured only on the no-lens → lens entry and kept on re-entry from
  a lens) when that task still exists, else on the task the shipped first-selection rule picks,
  restore the board's ordinary head label, clear the lens state, and write no file.
  - Threshold: on DEV selecting `t-sso`, enter the `acme` lens, select `ops:t-mesa`, `esc` →
    board DEV, `selected_task_id` `t-sso`, no lens label, DEV's file bytes unchanged (1/1); a
    second run selecting own `t-pdf` in the lens, deleting it (`d`, confirm) and `esc` → the
    selection is DEV's shipped first task and `t-pdf` is gone from DEV's file (1/1); 2/2.
  - *NC:* leave `selected_task_id` on the foreign id `ops:t-mesa` → it is not a DEV task: RED.
    (TC-6002)
- **LLR-5626.4 — State.** While a lens is on, the system shall keep the original real open board
  (`_lens_home_board`) and the original pre-lens selection (`_lens_prev_selection`) when `#` is
  pressed again and another tag chosen (re-entry preserves them rather than overwriting them
  with the foreign row selected), reset the search and focus and select the first visible lens
  row on a fresh or re-entered lens (or no selection on an empty lens), and clear the saved
  selection and home board on leave or board switch.
  - Threshold: DEV selects `t-sso`, `acme` lens on, select foreign `ops:t-mesa`, `#`, choose
    `* every board`, `esc` → board DEV, `_lens_home_board` is DEV, selection `t-sso`, no lens
    label (1/1); entering an empty tag lens leaves `selected_task_id` None and `esc` returns
    to DEV with `t-sso` (1/1); 2/2.
  - *NC:* overwrite `_lens_prev_selection` on re-entry with the foreign selected id → leaving
    leaves no valid DEV selection: RED. (TC-6022)
- **LLR-5626.5 — If** `↵` is pressed on another board's row while a lens is on and the target
  board's file is missing or unreadable at that moment (or its switch rolls back on a failed
  link migration), **then the system shall keep the lens, its board, label and selection as
  they were and show a notice with the exact missing/unreadable label (`<name>: file missing`
  or `<name>: file unreadable`) with markup off, writing no file; a rollback restores the lens
  state and label.**
  - Threshold: `acme` lens on Desarrollo, cursor `ops:t-mesa`: remove Operación's file and
    press `↵` → the lens is still on (`lens_tag` `"acme"`, `Board.label`
    `(lenses.acme.label, "lens")`), `selected_task_id` `ops:t-mesa` unchanged and the notice
    equals `jump_failure.missing` (`Operación: file missing`); make Operación invalid JSON and
    press `↵` → the same with `jump_failure.unreadable` (`Operación: file unreadable`); a
    failing link migration on the target board rolls back to the same lens state and label
    and writes no other board's file; 3/3.
  - *NC:* leave the lens before checking the target board → the lens label is lost and the
    foreign row is gone: RED. (TC-6025)

### 4.7 Keys `#` and `%` (HLR-5627)

- **LLR-5627.1 — State.** The system shall bind `#` as `number_sign` to action `tag_lens`, show
  `#`, label `Tags`, primary true, group `kanban`, live in the kanban and gantt views on the
  bar; bind `%` as `percent_sign` to action `marks_manager`, show `%`, label `Milestone
  classes`, group `misc`, no views scope, not on the bar; bind `number_sign` to no other
  action; and let `check_action` allow `tag_lens` only when the screen stack has depth 1 (never
  behind home, the marks manager, a modal or any pushed screen) while keeping `marks_manager`
  allowed on the home.
  - Threshold: the two `keymap.KEYMAP` entries equal those fields; `palette_commands` strings
    equal `palette.tag_lens` (`# Tags`) and `palette.marks_manager` (`% Milestone classes`);
    the kanban and gantt key bars at 194×29 hold `#`; `check_action('tag_lens')` is true on the
    main screen and false behind `BoardsHome`, `MarksManager`, `TagPicker` or any pushed
    screen (4/4); 8/8.
  - *NC:* leave `marks_manager` on `number_sign` and add `tag_lens` on another key → the seat
    assertions fail: RED; or route `tag_lens` through the global-keys `ModalScreen` branch →
    true behind the home/marks manager: RED. (TC-6003)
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
  palette of the kanban and the gantt (choosing each opening its screen) and in the `?` help —
  `% Milestone classes` on the global line and `# Tags` in the per-view Keys band of the kanban
  and the gantt.
  - Threshold: layer 0 `palette_commands("kanban")` and `palette_commands("gantt")` hold
    `("#", "Tags", "tag_lens")` and `("%", "Milestone classes", "marks_manager")` (2/2);
    choosing each through the palette opens its screen (2/2); the `?` modal's global line holds
    `palette.help_global` (`% Milestone classes`) (2/2) and its per-view Keys band in kanban
    and gantt holds `palette.help_view_keys` (`# Tags`) (2/2); 8/8.
  - *NC:* scope `tag_lens` out of `palette_commands` (or drop its seat entry) → the palette
    lacks `# Tags` and the fallback cannot be reached by `;`: RED; or demand `# Tags` on the
    global `bar=False` line → contradicts LLR-5627.1's bar seat: RED. (TC-6006)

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
  while the lens is on no ordinary refresh, search, focus change, kanban/gantt switch or tick
  re-reads another board's file.
  - Threshold: open the picker, write the extra `acme` tag into COM's `c-q1` on disk while the
    picker is open, press `↵` on `acme` → the lens has `freshness.after_tag_acme.lens_projects`
    (four projects) and label `freshness.after_tag_acme.lens_label`
    (`# acme · 3 boards · 4 projects`) (1/1); then write an extra `acme` tag into OPS's
    `o-guardias` while the lens is on, move the cursor, refresh and switch between the kanban
    and the gantt → the lens still has the four projects and the same label (1/1); leave and
    enter `acme` by `#`/`↵` again → the lens has
    `freshness.after_second_change.lens_projects` (five projects) and label
    `# acme · 3 boards · 5 projects` (1/1); 3/3.
  - *NC:* compose from the picker's cached rows → the first lens misses `com:c-q1`; or
    re-read on refresh/kanban-gantt switch → the lens changes mid-session: RED. (TC-6008)
- **LLR-5628.3 — State.** While a lens is on, the system shall keep the lens when switching
  between the kanban and the gantt and when the home is opened and cancelled with `esc`;
  switching to any other view (1, 2, 5–0) shall leave the lens first and draw the open board
  again, and setup shall never stage phases or settings on a composed board.
  - Threshold: `acme` lens on DEV: pressing `4` (kanban) and `3` (gantt) keeps the `acme` lens
    label in both (`lenses.acme.label`) (1/1); `B` then `esc` → board DEV with the `acme` lens
    label still on (1/1); pressing `1`, `2`, `5`, `6`, `7`, `8`, `9`, `0` each leaves the lens
    first: the open board DEV is drawn with its ordinary label and no lens label, and no view
    setup stages phases or settings on the composed lens board (1/1); 3/3.
  - *NC:* drop the lens on a kanban/gantt switch → the `acme` lens label is gone after `4`/`3`:
    RED; or keep the lens into view `1`/`0` → the lens label appears in lanes/setup: RED.
    (TC-6009)
- **LLR-5628.4 — State.** While a lens is on and the home (`B`) is shown, the system shall draw
  the open board's card from the open board's own projects and tasks, not from the lens.
  - Threshold: fixture `acme` lens (3 projects) on Desarrollo (4 projects): `B` → the open
    card's counts row reads `4 projects` (and DEV's own summary), not `3 projects`; 1/1.
  - *NC:* read `app.board` (the lens) for the open card → the card reads `3 projects`: RED.
    (TC-6010)
- **LLR-5628.5 — Event.** When the home opens a board while a lens is on — another board or
  the currently open board itself — the system shall open that board as the real open board
  with no lens (the currently open one included: it drops the lens and shows the board); if the
  board's link migration fails and the switch rolls back, the rollback snapshot shall also
  keep `lens_tag`, `_lens_home_board`, `_lens_prev_selection` and the lens snapshot, restoring
  the lens board with its lens state and label intact.
  - Threshold: `acme` lens on DEV, `B`, choosing COM (`↵`) → `board_id` `com`, no lens label,
    and the `com` board's own projects show (1/1); `acme` lens on DEV, `B`, choosing DEV (`↵`) →
    board DEV, no lens label, DEV is the real open board (1/1); with a failing migration on the
    target board, the rollback restores DEV's `acme` lens board with `lens_tag` `"acme"`,
    `_lens_home_board` DEV and `(lenses.acme.label, "lens")` (1/1); 3/3.
  - *NC:* clear lens state before `_open_board()` and keep it on rollback → app holds a composed
    board as a real board with no lens protections, or choosing DEV from the home leaves the
    lens active: RED. (TC-6011)
- **LLR-5628.6 — State.** While a lens is on, the system shall run the team-sync timer and the
  `H` report on the real open board behind the lens (`_lens_home_board`), never on the lens
  board: the report's boards list and selected/focused project use the open board, its reports
  folder is the open board's, and team sync syncs/applies config to the open board only,
  writing no other board's file.
  - Threshold: `acme` lens on DEV with team sync and an `H` report: the sync pass receives DEV
    (not the 3-project lens), the report's open board entry is DEV and its folder is DEV's
    `reports/`, every non-DEV board file and folder stays unchanged; 2/2.
  - *NC:* let the sync pass or report read `self.board` (the lens) → the report/deck lists 3
    projects or team sync writes the lens: RED. (TC-6023)

### 4.9 Hostile boards, Windows reads, literal text (HLR-5629)

- **LLR-5629.1 — If an active board's file is missing, then the system shall name it `<name>:
  file missing` in the tag picker after the rows, built from the `sources` state per board in
  composition order into the picker's notice list (`tag_notices(sources) -> list[str]` passed to
  `TagPicker.notices`), skip it in the rows and in the lens, and open the picker and the lens
  without crashing.**
  - Threshold: fixture with Operación's file removed: the picker's notice list equals the
    `missing` line (`Operación: file missing`), its rows' boards exclude Operación, and the
    `acme` lens has two boards and `ops:o-acme` absent (2/2); with Comercial unreadable and
    Operación missing the notice list equals `notice_list` in composition order (1/1); 3/3.
  - *NC:* raise or skip silently (no notice-list producer) → no such line is painted: RED.
    (TC-6012)
- **LLR-5629.2 — If reading an active board's file raises `PermissionError` or another `OSError`,
  or its content is not a JSON object or cannot be read within the loader's nesting limit,
  then the system shall name it `<name>: file unreadable` in the tag picker (and in a warning
  notice with the same text if it becomes unreadable when `↵` composes), built from the
  `sources` state in composition order into the same notice list, skip it in rows and lens,
  write no file beside it, and not crash.**
  - Threshold: fixture with Comercial's file as (a) invalid JSON `{bad`, (b) a JSON array,
    (c) nested beyond the recursion limit, (d) a read raising `PermissionError` (locked file
    on Windows, `chmod 000` or the injected module-level seam `lens._read_board_path` raising
    `PermissionError` at layer 0 on POSIX): each picker paints the line `unreadable`
    (`Comercial: file unreadable`), rows skip Comercial, Comercial's folder gains no entry,
    the app does not crash (4/4); making Comercial unreadable after the picker opened and
    pressing `↵` opens the lens from the remaining boards and shows the notice
    `Comercial: file unreadable` (1/1); 5/5. The default `_read_board_path` is read-only: it
    never calls `Board.load`/`peek_board`, quarantines nothing and creates no file beside the
    board (1/1); 6/6.
  - *NC:* let `PermissionError` propagate, or leave the notice strings unformatted so no
    `sources → tag_notices → TagPicker.notices` producer exists → `#` or `↵` raises or shows no
    line: RED. (TC-6013)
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
  - Threshold: layer 0 with the injected seam `lens._read_board_path(path)` (monkeypatched to
    a spy returning a Board) and an active entry whose path is `G:\boards\ops\board.json`:
    the reader is called with exactly that string (1/1); an entry whose path is
    `g:\Boards\ops\..\ops\board.json` is passed as stored (1/1); 2/2.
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
    rows equal the full `TagRow` shape of `picker.rows_open_dev`, the painted lines equal
    `picker.lines_open_dev`, the cursor is on the `acme` row;
  - at 194/118/80 columns the long tag/board fixture paints `picker.width_cases` without
    wrapping, and 12 tags stay in a scrolling body with head/key line visible at 80×24;
  - `↓`, `j`, `↑`, `k` move and clamp; `esc` closes it with no lens and no file changed;
  - `#` behind the home, the picker or the marks manager does nothing;
  - `#`, choose `acme` with `↵` → the `acme` lens is on; `#`, choose `* every board` → the
    `every board` lens is on.
  - Covers HLR-5621, LLR-5621.1–.7.
- **AT-5622** — the composed lens. Fixture open on Desarrollo; `#`, `↵` on `acme`:
  - projects equal `lenses.acme.project_ids`, tasks equal `lenses.acme.task_ids`; `p-portal`
    and `t-sso` are DEV's own objects, `com:c-acme` and `com:t-renov` are not COM's;
  - `com:t-anexo`'s dependency is `com:t-renov`;
  - `#`, `↵` on `* every board` → `lenses.every.project_ids` and `lenses.every.task_ids`
    (23 tasks, no `t-inbox`);
  - open Operación and repeat `acme` → `lenses.acme_open_ops.project_ids` (open board first);
  - an unlisted `--open` board with one listed foreign board gives `unlisted.project_ids`,
    `unlisted.task_ids` and `unlisted.label`, its origin `board_id` None and the foreign row
    jumping to the listed board by its registry id.
  - Covers HLR-5622, LLR-5622.1–.6.
- **AT-5623** — the label and the phases. On the `acme` lens:
  - `Board.label` is `(lenses.acme.label, "lens")`; the kanban and gantt heads at 194 columns
    hold the text naming `# acme`; the `*` and one-project fixtures give
    `lenses.every.label` and `lenses.solo.label`;
  - `B`, rename/archive another board, `esc` keeps the `acme` lens label and directories;
  - with one other board's phases `Backlog, Doing, Shipped` the lens phases equal
    `phase_merge.merged` (`Idea` before `Done`, `Shipped` mapped to `Done`) and a `Shipped`
    task reads `phase_merge.task_phases.shipped` (`Done`).
  - Covers HLR-5623, LLR-5623.1, LLR-5623.2, LLR-5623.3.
- **AT-5624** — editing in a lens. `acme` lens on Desarrollo:
  - select `ops:t-mesa`; each of the 13 row edit keys leaves the lens copy snapshot, undo stack
    and files unchanged and shows `refusal.text` (or `refusal.clipped_text` for
    `refusal.long_title`);
  - on an own row and on `ops:t-mesa`, each of the 10 board-wide keys (`a,p,P,f,X,O,L,I,K,J`)
    shows its `board_wide_refusal.messages` line with title `# acme`, opens no modal/picker
    and changes nothing (in the gantt `L` opens no `GanttLinkMode`); `I` opens no
    `TemplatePicker`;
  - `enter` on the own row `t-sso` opens `TaskDetails`; `L` inside it in the kanban and the
    gantt shows `board_wide_refusal.messages["L"]` and opens no `LinkPicker`; a link write with
    the foreign copy `com:t-renov` is refused and no foreign id reaches DEV's file;
  - select `t-sso`; `]` moves Doing→Review and saves DEV only, `!` cycles its priority, `d`
    deletes it after confirm, `u` undoes only the open board's entry and recomposes, all other
    boards' files byte-identical;
  - `e` on `t-sso`: `#f-project` offers only Inbox + DEV's four projects and `#f-phase`
    offers DEV's phases only, people/marks are DEV's; save to `p-app` writes DEV only and
    recomposes the lens to `recompose.after_task_ids` with selection `recompose.selection`.
  - Covers HLR-5624, LLR-5624.1–.8, LLR-5622.5.
- **AT-5625** — origin and no foreign writes. On the `acme` lens:
  - `origin` returns `origins.open_project`, `origins.foreign_project`, `origins.foreign_task`,
    `origins.open_task`, and `None` outside the lens;
  - `LensBoard.path` is DEV's path; `_serialized`, `save` and `save_atomic` delegate to DEV:
    after an own-row edit DEV's file holds no `<entry id>:`-prefixed id and no COM/OPS project
    or task;
  - before and after entering, moving, refusing all foreign row and board-wide keys, editing
    own rows, undoing, searching, focusing and leaving, every non-open board file is
    byte-identical and no new entry appears in its folder.
  - Covers HLR-5625, LLR-5625.1, LLR-5625.2, LLR-5625.3.
- **AT-5626** — jump and leave. `acme` lens on Desarrollo:
  - select `ops:t-mesa`, `↵` → lens off, board Operación, task `t-mesa` selected;
  - set a search query and a focus; `esc` clears search, second `esc` clears focus, third
    leaves the lens; the lens label is present after the first two;
  - leaving restores DEV and the previously selected task (`t-sso`), and after deleting the
    selected own task in the lens leaves the shipped first selection;
  - `#` re-entry from inside a lens keeps the original home board and pre-lens selection;
    an empty lens has no selection and leaves back to DEV on `t-sso`;
  - when the target board's file disappears or becomes unreadable between compose and `↵`,
    the lens stays with its label/selection and the notice is `jump_failure.missing` or
    `jump_failure.unreadable` (a failed migration rolls the lens back too).
  - Covers HLR-5626, LLR-5626.1–.5.
- **AT-5627** — the keys. On the main screen:
  - `keymap.KEYMAP` holds the `#` and `%` entries exactly; the kanban and gantt bars hold
    `#`; `#` is inert behind home, a modal, the picker or the marks manager;
  - `%` from the home opens the marks manager, `%` and `esc` close it, `#` does not close it;
  - in the picker `x`, `a`, `[`, `]`, space, `q`, `B`, `/` change nothing;
  - the palette in the kanban and gantt lists `# Tags` and `% Milestone classes` and choosing
    each opens its screen; `?` lists `% Milestone classes` on its global line and `# Tags` in
    the kanban/gantt per-view Keys band.
  - Covers HLR-5627, LLR-5627.1–.4.
- **AT-5628** — freshness and switching.
  - `#` shows `freshness.before`; write an extra `acme` tag to COM's `c-q1`, `esc`, `#` again
    → `freshness.after_tag_acme` row;
  - open the picker, write the tag before `↵` → the lens equals
    `freshness.after_tag_acme.lens_projects` and label; write another `acme` tag to OPS while
    the lens is on, refresh and switch between the kanban and gantt → unchanged; leave and
    re-enter → five projects;
  - views 4 and 3 (kanban/gantt) keep the lens; views 1, 2, 5–0 leave the lens first and draw
    DEV again (setup stages nothing on the lens board); `B` + `esc` keeps it; the home's open
    card shows DEV's 4 projects; `B` + COM and `B` + DEV each open the board with no lens; a
    failed switch rolls the lens state back; the team-sync pass and `H` report use DEV, not
    the lens.
  - Covers HLR-5628, LLR-5628.1–.6.
- **AT-5629** — hostile and Windows reads.
  - remove Operación's file: picker notice list shows `missing` and skips it; `↵` opens the
    lens without it;
  - make Comercial invalid JSON, then an array, then too deep, then unreadable
    (`PermissionError`): each shows `unreadable`, skips it, adds no file in its folder; the
    same shown as a notice when it changes between `#` and `↵`; the notice list for Comercial
    unreadable + Operación missing equals `notice_list`;
  - `tags` as `7`, `"acme"`, `null`, `{}`: only `* every board`, no crash;
  - layer 0 injects `G:\boards\ops\board.json` and sees the exact string at the reader;
  - a board `[Ops]` and task `[x] Mesa`: picker shows literal `▌[Ops]`, refusal equals
    `refusal.brackets_text`, no markup parsed.
  - Covers HLR-5629, LLR-5629.1–.5.

## 6. Slice of functions to change (verified at file:line on `dc9f7ed`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | lens.py | `TagRow` (new) | new: `TagRow(tag, boards: tuple[(name, colour)], projects, open)` (I-T3-1) | LLR-5621.3 |
| 2 | lens.py | `tag_rows(sources)` (new) | new: rows `* every board` first then tags by code point; unarchived projects; open tasks; boards `(name, colour)` pairs in composition order (I-T3-1) | LLR-5621.3, LLR-5629.1–.3 |
| 3 | lens.py | `sources(app)` / `_read_board_path(path)` (new) | new: active boards in composition order; unlisted open board prepended with entry id None; open board real; other boards read verbatim through the read-only `_read_board_path(path)` seam (`read_text` + `json.loads`, never `Board.load`/`peek_board`, no quarantine/save) with `OSError`/`PermissionError`/JSON/type/non-object/deep caught, never writing beside them; returns per-board `state` used by notices | LLR-5622.1, LLR-5622.6, LLR-5628.1, LLR-5629.1, LLR-5629.2, LLR-5629.4 |
| 4 | lens.py | `LensBoard` (new) | new: `Board` subclass; `path` is the open board's path; `save`/`save_atomic`/`_serialized` delegate to the open board; own-row list mutations reach it; board-wide mutations never called (keys refused, undo/team/report use the home board) | LLR-5622.2, LLR-5625.2, LLR-5625.3 |
| 5 | lens.py | `compose(sources, open_board_id, tag)` (new) | new: real own objects, copies with `<entry id>:` ids, project_id/depends_on remap, tasks without project excluded, merged phases (I-T3-1) | LLR-5622.1–.4, LLR-5623.1, LLR-5628.2 |
| 6 | lens.py | `origin(lens, item)` (new) | new: `Origin` for a lens project/task, None outside (I-T3-1) | LLR-5625.1 |
| 7 | lens.py | `lens_label(tag, boards, projects)` (new) | new: `<lens word> · <B> board(s) · <P> project(s)` and colour `"lens"` | LLR-5623.2 |
| 8 | modals.py | `TagPicker` (new) | new: `ModalScreen[str \| None]`; head, key line, rows, cursor, `esc`/`up,k`/`down,j`/`enter` priority bindings, no text field; explicit-style `Text` rows clipped to width with `…`, never wrapping, vertical scroll body, box `max-width: 100%`; accepts notice list | LLR-5621.1–.7, LLR-5627.3, LLR-5629.1–.3, LLR-5629.5 |
| 9 | modals.py | `TaskModal.compose` (`1017`) | in a lens, `#f-project` options, `#f-phase` options/default and people/marks/settings come from the open board, never the lens's projects or merged phases | LLR-5624.3 |
| 10 | modals.py | `LinkPicker.__init__` (`1978`) | no lens change: `L` is refused in a lens before this picker or `GanttLinkMode` opens; outside a lens it receives the real open board | LLR-5624.4 |
| 11 | keymap.py | `KEYMAP` (`55`) | move `marks_manager` to `percent_sign`/`%`; add `Key("number_sign", "#", "tag_lens", "Tags", primary=True, views=("kanban", "gantt"), group="kanban")` after `search` (`138`) | LLR-5627.1, LLR-5627.4 |
| 12 | app.py | `TaskboardApp.__init__` (`2816`) | lens state (`lens_tag`, `_lens_home_board`, `_lens_prev_selection`, `_lens_sources`, real-board access) | LLR-5622.1, LLR-5626.3, LLR-5626.4 |
| 13 | app.py | `TaskboardApp.check_action` (`2894`) | `tag_lens` has its own guard: false whenever `len(self.screen_stack) > 1` (any pushed screen, modal or Screen, including home and marks manager); `marks_manager` stays allowed on the home | LLR-5627.1, LLR-5621.1 |
| 14 | app.py | `MarksManager.BINDINGS` (`1284`) | close on `escape,percent_sign`; `#` leaves the manager open and opens no picker | LLR-5627.2 |
| 15 | app.py | `BoardsHome._load` (`745`) | the open board's card reads the open board, not the lens | LLR-5628.4 |
| 16 | app.py | `switch_board` (`3155`) | include `lens_tag`, `_lens_home_board`, `_lens_prev_selection`, `_lens_sources` in the rollback snapshot (or clear only after `_open_board()` succeeds); choosing the current open board from the home while a lens is on drops the lens and shows the board | LLR-5628.5, LLR-5626.1, LLR-5626.4 |
| 16a | app.py | `TaskboardApp.action_view` (`4780`) | leave the lens first when the target view is not kanban/gantt; kanban↔gantt keep it; setup never stages phases/settings on a composed board | LLR-5628.3 |
| 17 | app.py | `TaskboardApp.action_tag_lens` (new, near `3049`) | new: build rows and notices from sources, push `TagPicker` with the current lens tag and `notices` | LLR-5621.1, LLR-5627.1, LLR-5629.1, LLR-5629.2 |
| 18 | app.py | `TaskboardApp._on_tag` (new) | new: picker result → compose lens or keep state on cancel | LLR-5621.5, LLR-5621.6 |
| 19 | app.py | `TaskboardApp.enter_lens` (new) | new: read boards at `↵`, store `_lens_sources`, compose, set label; capture `_lens_prev_selection`/`_lens_home_board` only on no-lens → lens (kept on re-entry); reset search/focus and select first row or None on empty lens; warn unreadable at compose | LLR-5622.1, LLR-5623.2, LLR-5628.2, LLR-5626.4 |
| 20 | app.py | `TaskboardApp.leave_lens` (new) | new: restore open board, `_lens_prev_selection` if still on open board else `_select_first`, ordinary label; clear lens state and snapshot; write nothing | LLR-5625.2, LLR-5626.3, LLR-5626.4 |
| 21 | app.py | `TaskboardApp._foreign_refusal` (new) | new: selected row's `origin` own false → notify exact row refusal (13 row edit keys), return True | LLR-5624.1, LLR-5629.5 |
| 22 | app.py | `TaskboardApp.action_phase_move` (`4001`) | foreign guard before the move; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 23 | app.py | `TaskboardApp.action_prio_cycle` (`4077`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 24 | app.py | `TaskboardApp.action_milestone_toggle` (`4087`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 25 | app.py | `TaskboardApp.action_toggle_blocked` (`4151`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 26 | app.py | `TaskboardApp.action_link` (`4164`) | in a lens, `_board_wide_refusal("Link")` first on any row (kanban and gantt link mode included), before `LinkPicker`/`GanttLinkMode`; outside a lens shipped | LLR-5624.4, LLR-5624.5 |
| 27 | app.py | `TaskboardApp.action_task_move_board` (`4247`) | in a lens, `_board_wide_refusal("Move to board")` first on any row; outside a lens shipped | LLR-5624.5 |
| 28 | app.py | `TaskboardApp.action_due_bump` (`4363`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 29 | app.py | `TaskboardApp.action_cascade_mode` (`4509`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 30 | app.py | `TaskboardApp.action_pin_toggle` (`5213`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 31 | app.py | `TaskboardApp.action_project_pin_toggle` (`5223`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 32 | app.py | `TaskboardApp.action_focus_exit` (`5303`) | lens: clear search, then focus, then leave the lens (I-T3-2) | LLR-5626.2, LLR-5626.3 |
| 33 | app.py | `TaskboardApp.action_details` (`5363`) | foreign row: check the target board is readable before leaving (else keep the lens and show `jump_failure.missing`/`unreadable`), then leave lens and `open_on_board(origin.board_id, origin.original_id)`; a failed switch rollback restores the lens | LLR-5626.1, LLR-5626.5 |
| 34 | app.py | `TaskboardApp.action_edit` (`5374`) | foreign guard; own row editor reads projects/phases/people/marks/settings from the open board; saved edit routes phase through open board and recomposes the lens | LLR-5624.1–.3, LLR-5622.5 |
| 35 | app.py | `TaskboardApp.action_delete` (`5489`) | foreign guard before the confirm; own delete removes from the open board and recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 36 | app.py | `TaskboardApp.action_archive` (`5506`) | foreign guard; own-row save recomposes the lens | LLR-5624.1, LLR-5624.2, LLR-5622.5 |
| 37 | app.py | incT2's `action_project_move` (not on this base) | in a lens, `_board_wide_refusal("Project order")` first on any row; outside a lens shipped | LLR-5624.5 |
| 38 | app.py | `TaskboardApp.refresh_view` (`4701`) / `_select_first` (`3843`) | keep the lens board as `self.board`; no foreign re-read; selection on lens rows | LLR-5622.2, LLR-5628.2, LLR-5626.3 |
| 39 | lens.py | `tag_notices(sources)` (new) | new: formats `<name>: file missing` / `<name>: file unreadable` from `sources` state in composition order into the picker notice list | LLR-5629.1, LLR-5629.2 |
| 40 | app.py | `TaskboardApp._label_board` (`2962`) | while a lens is on, keep the lens label tuple and apply people/marks to lens and home board | LLR-5623.2, LLR-5623.3 |
| 41 | app.py | `TaskboardApp._board_wide_refusal` (new) | new: in a lens notify the exact board-wide message for a fixed verb (markup off, title lens title), return True; else False | LLR-5624.4, LLR-5624.5, LLR-5629.5 |
| 42 | app.py | `TaskboardApp.recompose_lens` (new) | new: compose lens again from `_lens_sources` snapshot + current open board, same tag, no foreign re-read; drop rows, keep label word, selection nearest same band else first | LLR-5622.5, LLR-5623.2 |
| 43 | app.py | `TaskboardApp.action_add_task` (`5342`) | in a lens, `_board_wide_refusal("Add task")` first; outside a lens shipped | LLR-5624.5 |
| 44 | app.py | `TaskboardApp.action_add_project` (near 5608) | in a lens, `_board_wide_refusal("New project")` first | LLR-5624.5 |
| 45 | app.py | `TaskboardApp.action_manage_projects` (`5625`) | in a lens, `_board_wide_refusal("Projects")` first | LLR-5624.5 |
| 46 | app.py | `TaskboardApp.action_manage_phases` (`5628`) | in a lens, `_board_wide_refusal("Phases")` first | LLR-5624.5 |
| 47 | app.py | `TaskboardApp.action_purge_done` (`5459`) | in a lens, `_board_wide_refusal("Purge done")` first | LLR-5624.5 |
| 48 | app.py | `TaskboardApp.action_undo` (`4599`) | in a lens, undo only open-board entries on `_lens_home_board`, save open board only and recompose the lens | LLR-5624.6, LLR-5622.5, LLR-5625.2 |
| 49 | app.py | `TaskboardApp.action_report_export` (`3592`) | while a lens is on, use the real open board behind the lens for the boards list, selected/focused project and reports folder | LLR-5628.6 |
| 50 | app.py | `TaskboardApp._run_team_sync` / `_team_sync_tick` (`3415`/`3422`) | while a lens is on, sync/apply config on the real open board behind the lens, not the lens | LLR-5628.6, LLR-5625.2 |
| 51 | app.py | `TaskboardApp.action_templates` (`3888`) | in a lens, `_board_wide_refusal("Templates")` first on any row before `present_project_id`/`TemplatePicker`; outside a lens shipped (R-E5-2) | LLR-5624.5, LLR-5624.7 |
| 52 | app.py / modals.py | `TaskboardApp.open_link_picker` (`4438`) / `_on_link_picked` (`4442`) / `link_tasks` (`4465`) and `TaskDetails.action_link` (`3620`) | refuse `L` inside `TaskDetails` in a lens with `_board_wide_refusal("Link")`; `open_link_picker`/`_on_link_picked` resolve `_real_board()`; `link_tasks` refuses a predecessor id that is not a task of the open board and writes nothing (R-E5-1) | LLR-5624.4, LLR-5624.8 |

**Count:** 53 slice units in 4 source files (`lens.py` new, `modals.py`, `keymap.py`,
`app.py`), at the cap of 4. Unit 37 is incT2's code, not on the base; its guard lands with
incT3 after incT2 (commission: incT2 lands first). Unit 10 is a verification (no lens change;
`L` is refused before it). Units 51–52 added for the E5 rulings R-E5-1/R-E5-2. `views.py` is not touched: the head uses `Board.label` through the
shipped `_head`/`board_chip`; the lens chip's drawing is incT4's (I-T4-1); the manager head
`# Milestone classes` and `?` help `# manage the classes` stay in `views.py` here and move to
`%` in incT4 (R-E3-3; see `e3-corrections.md`). No change to `models.py` (tags are read through
I-T1-1), to `boards.py` (the safe read lives in `lens.py`, the registry itself is unchanged),
or to `taskboard.tcss` (the picker reuses the modal backdrop/id rules of the shipped modals and
keeps its scrolling/width CSS in `modals.py`'s `DEFAULT_CSS`).

## 7. Counts

9 HLR (HLR-5621..5629), 47 LLR, 9 AT (AT-5621..5629), 48 TC (TC-5981..6028); 4 source files,
53 slice units (one, unit 37, on incT2's base after it lands; unit 16a added for R-E1-5; units
39–50 added for the E3 corrections; E4 addenda add LLR-5622.6/TC-6024 and LLR-5626.5/TC-6025
and pin the `_read_board_path` seam in unit 3; E5 rulings R-E5-1/R-E5-2 add LLR-5624.7/.8 and
TC-6026–TC-6028, and units 51–52).

## 8. Amended or superseded canon requirements

| canon row | change | reason |
|---|---|---|
| **HLR-2606** | "`#`" → "`%`" for opening the marks manager on the main screen or the home; "`#` shall close it too" → "`%` shall close it too". Every other clause stands. | I-T3-2, owner verdict: `#` is the tag picker (LLR-5627.1); the manager moves to `%` (LLR-5627.1, LLR-5627.2). |
| **LLR-2606.1** | `Key("number_sign", "#", "marks_manager", …)` → `Key("percent_sign", "%", "marks_manager", …)`; `MarksManager.BINDINGS` `escape,number_sign` → `escape,percent_sign`. The rest (global, off the bar, `render_marks`, `?`/palette listing, `check_action` holding) stands in incT3; the manager head `# Milestone classes` and `?` help `# manage the classes` in `views.py` stay `#` here and move to `%` in incT4 (R-E3-3; named as moved from this canon row). | Same. The `?`/palette listing is re-asserted for `% Milestone classes` in LLR-5627.4. |
| **HLR-2706** | "the marks manager opens (`#`)" → "the marks manager opens (`%`)". | Same key move; the directory re-read itself is unchanged. |
| **HLR-2203** / **LLR-2203.1** | `Board.label`'s pair gains the lens form `(<word> · <B> board(s) · <P> project(s)`, `"lens"`) while a lens is on (`"lens"` is never a board colour); the head of a view in a lens opens with that label (naming the tag or `every board`); the lens chip's drawing is incT4's (I-T4-1), and until then the shipped `board_chip` paints the label text as the chip's name (unknown colour `"lens"` → violet, cut to 24 cells). Ordinary board chips are unchanged. | I-T3-1, LLR-5623.2; the owner's variant A splits incT3 (what the label says) from incT4 (how the chip is drawn). |
| **LLR-2607.2** (README clause) | the README key documentation names `%` for the milestone classes and `#` for the tag picker in the kanban/gantt, not `#` for the manager. | Same key move; the docs test pins the keys. |

Canon rows that **stay** as shipped and constrain this increment: HLR-2203/LLR-2203.1 ordinary
chip, HLR-2402/HLR-2408 (presentation chip; incT4), HLR-601/LLR-601.2 (milestone keys),
HLR-2401/LLR-2401.2 (`board_lanes`/`open_on_board` shape), LLR-2202.1 (`switch_board`),
HLR-005/LLR-005.1 (details), HLR-008/LLR-007.1 (`_select_first` focus rule), and
LLR-2608.2 (`/#cls` in the `/` search query is typed text, not the `#` key; unchanged).

Tests that pin the old `#` and are re-baselined with this increment (not edited by E1/E3):
`tests/test_marks_manager.py:252-262` (seat assertion) and its `number_sign` presses
(`:276`, `:312`, `:333`, `:355`, `:373`, `:389-395`, `:417`, `:431`, `:446`, `:475`),
`tests/test_directory_refresh.py:192`, `tests/test_legend.py:623` (`marks_manager` entry),
`:730`, `:769`, `:789`, `tests/test_modal_keys.py:434` and the `INVENTORY` row for `TagPicker`
(`tests/test_modal_keys.py:266-290`; no buttons, four priority keys), `tests/test_keymap.py:424`
(`number_sign` spelling map gains `percent_sign`),
`tests/milestone_row_fixture.py:275` (`hide_class` presses `percent_sign`),
`README.md:183` (key table gains `# Tags` and `% Milestone classes`),
`tests/test_readme.py:142` (README key spelling map, if the README documents `%`).
`tests/test_marks_manager.py:284` (`# Milestone classes` in painted) and
`tests/test_legend.py:621-622` (`# manage the classes`) stay green in incT3 because
`views.py` is untouched; their `%` change belongs to incT4 (R-E3-3).

**Merge order (R-E3-4).** incT1 and incT2 build in parallel; incT3 rebases on both; incT4
rebases on incT3. The parallel batch 6 (`2026-12-17-batch-02`) turns `d` into the when strip,
adds `w`/`W`, and makes `a` open the add strip: whichever batch merges second adds the other
batch's new edit keys to the lens refusals (`d`, `w`, `W` allowed on an open-board row and
refused on another board's row with the row refusal message; `a` refused in a lens with the
board-wide message), with its own TC at the second merge.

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
| `#` in the marks manager | not bound (only `esc`/`%` close) | The `#` key is still `tag_lens` in the seat but `check_action`/the manager's own priority bindings keep it inert on the manager (it has no modal). The manager head in `views.render_marks` still reads `# Milestone classes` in incT3; incT4 owns the `%` head text (R-E3-3). | `%` or `esc` close it |

On the Linux/kitty → herdr path with a latam layout the same printable characters arrive as
UTF-8 (`#`, `%`, `k`, `j`) and the kitty protocol reports `number_sign`/`percent_sign` names
the same way; the arrows and `esc`/`↵` are unchanged. No new key depends on Shift or Alt
modifiers that a terminal might intercept; `#` and `%` are plain characters once composed by
the layout.

The Windows CI job (`windows-latest`) and the owner's manual checklist are the evidence for
these delivery records; a key that fails there keeps its letter fallback, never removed
(R-E1-12).

## 10. Questions for the conductor

None — every draft question was answered in `00-e1-rulings.md` (R-E1-4 to R-E1-9); the E3
rulings R-E3-2, R-E3-3 and R-E3-4 are applied above and recorded in `incT3/e3-corrections.md`.
