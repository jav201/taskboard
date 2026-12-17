# Code-Wire prototype — incT3 (lens.py new, modals.py, keymap.py, app.py) — the lens across boards

Only the differences from `graph-baseline-T3.cw.md`: the new `lens.py` contracts, `TagPicker`, the
new lens app methods, and the changed nodes and edges. Every computed count, picker row, lens
label, phase list, origin, refusal text, message and freshness value comes from
`incT3/examples/examples.json`, produced by `incT3/examples/compute_examples.py` with the rulings
R-E1-4 (last phase maps to the open board's last phase), R-E1-5 (lens lives in kanban/gantt only;
any other view leaves it first; `B`+board drops it, `B`+`esc` returns), R-E1-6 (`clip(title, 40)`
in the refusal), R-E1-7 (label tuple `(<word> · <B> board(s) · <P> project(s)`, `"lens"`)) and
R-E1-8 (`LensBoard.path`/`save`/`save_atomic`/`_serialized` delegate; open board file never holds
a foreign row or `<entry id>:` id). TODAY Thursday 2026-12-17. Interfaces I-T1-1, I-T2-1, I-T3-1,
I-T3-2 and I-T4-1 are honoured exactly; no interface change is proposed.

## Nodes

TagRow
req: HLR-5621, LLR-5621.3
in: str? tag; tuple[tuple[str, str], ...] boards; int projects; int open
out: TagRow row
func: NEW: one picker row; `tag=None` is `* every board`; `boards` are `(name, colour)` pairs in composition order; `projects` and `open` are the row counts
module: taskboard/lens.py
examples: (TC-5983) tag `None` boards Desarrollo, Comercial, Operación projects `10` open `22` → row equals `picker.rows_open_dev[0]` (`10` projects, `22` open, boards Desarrollo, Comercial, Operación)
examples: (TC-5983) tag `acme` boards Desarrollo, Comercial, Operación projects `3` open `10` → row equals `picker.rows_open_dev[1]`

tag_rows
req: HLR-5621, HLR-5629, LLR-5621.3, LLR-5629.1, LLR-5629.2, LLR-5629.3
in: object app_or_sources
out: list[TagRow] rows
func: NEW: one row for `* every board` first, then one per tag of readable active boards in ascending code-point order; unarchived projects only; open = not archived and not the board's last phase (`is_done` false); boards distinct in composition order and only boards holding a counted project; missing/unreadable boards skipped and named; tags read only through `models.project_tags`
module: taskboard/lens.py
examples: (TC-5983) fixture open Desarrollo → rows equal `picker.rows_open_dev` (`* every board` `10` projects `22` open, then `acme`, `globex`, `lanzamiento`); open Operación → `picker.rows_open_ops` (`* every board` boards Operación, Desarrollo, Comercial)
examples: (TC-5983) one archived tagged project → `tag_rows_archived` (`acme` projects `1`, open `1`); no tags anywhere → `picker.no_tag_rows` (`row_count` `1`)
examples: (TC-6014) stored tags `7`, `"acme"`, `null`, `{}` → each yields `tags` `[]` and `row_count` `1` (`hostile_tags`)
examples: (TC-6012) Operación's file missing → its row contribution is skipped and the label is `missing` (`Operación: file missing`)
examples: (TC-6013) Comercial's file unreadable → skipped and the label is `unreadable` (`Comercial: file unreadable`)

sources
req: HLR-5622, HLR-5628, HLR-5629, LLR-5622.1, LLR-5628.1, LLR-5629.1, LLR-5629.2, LLR-5629.4
in: TaskboardApp app
out: list[tuple] sources
func: NEW: returns `(entry_id, name, colour, board | None, state)` per active board in composition order (open board first, its real object; other boards in registry order); other boards are read at each call from the registry path verbatim, never resolved/rewritten, with `OSError`/`PermissionError`/non-object/too-deep caught as `missing`/`unreadable`, and nothing written or created beside them
module: taskboard/lens.py
examples: (TC-5987) app open on Operación, registry dev com ops → source order `ops`, `dev`, `com` (matches `lenses.acme_open_ops.boards`), ops board the app's own object
examples: (TC-6015) active entry path `G:\boards\ops\board.json` → reader receives exactly `G:\boards\ops\board.json`; path `g:\Boards\ops\..\ops\board.json` is passed as stored
examples: (TC-6012) Operación file removed → source state `missing`, label `missing`, no file written beside it
examples: (TC-6013) Comercial invalid JSON, JSON array, too-deep or `PermissionError` → source state `unreadable`, label `unreadable`, no file added in Comercial's folder and no crash

LensBoard
req: HLR-5622, HLR-5625, LLR-5622.2, LLR-5625.2, LLR-5625.3
in: Board open_board; list[Origin] origins; str? tag
out: LensBoard board
func: NEW: `Board` subclass holding the lens's projects/tasks (own objects real, foreign copies) and origins; `path` is the open board's path; `label` carries the lens label tuple; own-row list mutations (`add_task`, `delete_task`, `delete_project`) reach the open board; never writes another board
module: taskboard/lens.py
examples: (TC-5999) acme lens on Desarrollo → `LensBoard.path` equals DEV's path; the open board's own project `p-portal` is the DEV object (`is`), `com:c-acme` is a copy
examples: (TC-6017) after editing an own row in the lens → DEV's file holds no `<entry id>:`-prefixed id and no `com:c-acme` or `ops:o-acme` row

LensBoard._serialized
req: HLR-5625, LLR-5625.2, LLR-5625.3
in: LensBoard self
out: str text
func: NEW/CHANGED: delegates to the open board's `_serialized`, so the text is the open board's own rows only (no foreign project/task, no prefixed id)
module: taskboard/lens.py
examples: (TC-6017) acme lens on Desarrollo → `_serialized` equals DEV's own serialization; no `com:`/`ops:` id and no `com:c-acme`/`ops:o-acme` project
examples: (NC TC-6017) a `_serialized` that serialises the lens → `com:c-acme` reaches the open board's file (RED)

LensBoard.save
req: HLR-5625, LLR-5625.2, LLR-5625.3
in: LensBoard self
out: None
func: NEW/CHANGED: delegates to the open board's `save`, writing the open board's path and content only
module: taskboard/lens.py
examples: (TC-6017) acme lens on Desarrollo, own row `t-sso` phase moved `]` → DEV's file gains the new phase; no `com:`/`ops:` row or id written, COM and OPS files byte-identical

LensBoard.save_atomic
req: HLR-5625, LLR-5625.2, LLR-5625.3
in: LensBoard self
out: None
func: NEW/CHANGED: delegates to the open board's `save_atomic`, writing the open board's path and content only
module: taskboard/lens.py
examples: (TC-6017) acme lens on Desarrollo, own row edited and `save_atomic` called → DEV's file holds the edit and no `<entry id>:` id; COM and OPS folders gain no entry

compose
req: HLR-5622, HLR-5623, HLR-5628, LLR-5622.1, LLR-5622.2, LLR-5622.3, LLR-5622.4, LLR-5623.1, LLR-5623.2, LLR-5628.2
in: list[tuple] sources; str open_board_id; str? tag
out: LensBoard lens
func: NEW: composes the lens from readable sources' unarchived projects carrying `tag` (all unarchived for `None`) in composition order preserving each board's project and task order; open board's projects/tasks are the same objects, others copies with ids `<entry id>:<original id>`; copied task `project_id`/`depends_on` remapped; tasks without a project excluded; a copied task in its board's last phase takes the open board's last phase; merged phases map each board's last phase to the open board's last and insert other unknown names immediately before it; lens label computed from contributing boards and projects
module: taskboard/lens.py
examples: (TC-5987) open Desarrollo tag `acme` → project_ids `lenses.acme.project_ids` (`p-portal`, `com:c-acme`, `ops:o-acme`), task_ids `lenses.acme.task_ids` (11 tasks), boards `dev`, `com`, `ops`; open Operación → `lenses.acme_open_ops.project_ids` (`o-acme`, `dev:p-portal`, `com:c-acme`)
examples: (TC-5988) acme lens on Desarrollo → `p-portal` and `t-sso` are DEV's objects (`is`), `com:c-acme` and `com:t-renov` are not COM's objects
examples: (TC-5989) copied task `com:t-anexo` → `depends_on` `remapped_dep.depends_on` (`com:t-renov`); open board ids have no prefix
examples: (TC-5990) `*` lens → `lenses.every.task_count` `23`, ids omit `t-inbox`; acme lens includes `t-mockups`; `lanzamiento` task_ids `lenses.lanzamiento.task_ids` disjoint from `lenses.acme.task_ids`
examples: (TC-5992) open phases `Backlog, Next, Doing, Review, Done` with others `Backlog, Doing, Shipped` and `Idea, Doing, Done` → phases `phase_merge.merged` (`Backlog`, `Next`, `Doing`, `Review`, `Idea`, `Done`); `Shipped` task `ship:t-shipped` reads `Done` (`phase_merge.task_phases.shipped`), `ship:t-doing` stays `Doing`; equal fixture lists stay `lenses.acme.phases`
examples: (TC-6008) COM's `c-q1` gains `acme` before `↵` → lens projects `freshness.after_tag_acme.lens_projects` (4) and label `freshness.after_tag_acme.lens_label` (`# acme · 3 boards · 4 projects`)
examples: (TC-5991) after DEV project swap → fresh compose gives `recompose.after_swap` (`p-app` first); foreign order and label `lenses.every.label` unchanged

origin
req: HLR-5625, LLR-5625.1
in: LensBoard lens; object item
out: Origin? origin
func: NEW: returns `Origin(board_id, board_name, board_colour, own, original_id)` for a project or task in the lens; `own` true only for the open board; `original_id` is the id without `<entry id>:`; `None` outside a lens or for an item not in it
module: taskboard/lens.py
examples: (TC-5998) acme lens on Desarrollo → open project `origins.open_project` (`dev`, `Desarrollo`, `sky`, `True`, `p-portal`), foreign project `origins.foreign_project` (`com`, `Comercial`, `lime`, `False`, `c-acme`), foreign task `origins.foreign_task` (`ops`, `Operación`, `violet`, `False`, `t-mesa`), open task `origins.open_task` (`dev`, `Desarrollo`, `sky`, `True`, `t-sso`); outside → `origins.outside` `None`

lens_label
req: HLR-5623, LLR-5623.2
in: str? tag; int boards; int projects
out: tuple(str text, str colour) label
func: NEW: returns `(<word> · <B> board|boards · <P> project|projects, "lens")`, `<word>` is `# <tag>` or `every board` for `None`, singular at 1, colour `"lens"` never a board colour
module: taskboard/lens.py
examples: (TC-5993) tag `acme` boards `3` projects `3` → `lenses.acme.label` (`# acme · 3 boards · 3 projects`) and colour `lenses.acme.label_colour` (`lens`); tag `None` → `lenses.every.label` (`every board · 3 boards · 10 projects`); solo → `lenses.solo.label` (`# acme · 1 board · 1 project`); archived fixture → `lenses.archived.label`

TagPicker
req: HLR-5621, HLR-5627, HLR-5629, LLR-5621.1, LLR-5621.2, LLR-5621.3, LLR-5621.4, LLR-5621.5, LLR-5621.6, LLR-5627.3, LLR-5629.1, LLR-5629.2, LLR-5629.3, LLR-5629.5
in: list[TagRow] rows; str? current; list[str] notices
out: None
func: NEW: ModalScreen[str | None] over the current view; paints head `Filter by tag · every board, one view`, key line `↑↓ move · ↵ filter · esc cancel · tags are set in the project form (P → e)`, one picker row per TagRow with cursor `▶ ` marker, then missing/unreadable lines after the rows; initial cursor is the row of `current` when a lens is on, else first tag row, else `* every board`; `↑`/`k`/`↓`/`j` move and clamp, `↵` closes returning `<tag>` or `*`, `esc` closes returning `None`; all painted text literal (no markup); no text field
module: taskboard/modals.py
examples: (TC-5981) fixture open Desarrollo, no lens → cursor `picker.initial_cursor.no_lens` `1` (`acme` row); current `acme` → `current_acme` `1`; current `*` → `current_every` `0`; current `globex` → `current_globex` `2`; no tags → `no_tags` `0`
examples: (TC-5982) painted head and key line → `picker.head` (`Filter by tag · every board, one view`) and `picker.keys_line` (`↑↓ move · ↵ filter · esc cancel · tags are set in the project form (P → e)`)
examples: (TC-5983) open Desarrollo rows → `picker.lines_open_dev`; open Operación → `picker.lines_open_ops`; no tags → `picker.no_tag_lines[0]` (`▶ * every board    1 project ·  1 open   ▌No tags`)
examples: (TC-5984) four rows cursor `1`, `↓` → `2`, `j` → `3`, `↓` stays `3`, `↑` → `2`, `k` → `1`, `k` → `0`, `↑` stays `0`; marker only on cursor row
examples: (TC-5985) cursor `# acme`, `↵` → returns `"acme"` (lens `lenses.acme` `3` projects); cursor `* every board`, `↵` → returns `"*"` (lens `lenses.every` `10` projects)
examples: (TC-5986) `esc` → returns `None`, board/view/lens tag/label and every board file unchanged; from acme lens `#`, two moves, `esc` → label `lenses.acme.label` unchanged
examples: (TC-6012) Operación file missing → paints `missing` (`Operación: file missing`) after the rows and skips it; (TC-6013) Comercial unreadable → paints `unreadable` (`Comercial: file unreadable`)
examples: (TC-6014) hostile tags `7`, `"acme"`, `null`, `{}` → only `* every board` row (`row_count` `1`); (TC-6016) board `[Ops]` task `[x] Mesa` → row holds literal `▌[Ops]`, refusal `refusal.brackets_text` literal

TagPicker.BINDINGS
req: HLR-5621, HLR-5627, LLR-5621.4, LLR-5621.5, LLR-5621.6, LLR-5627.3
in: none
out: list bindings
func: NEW: only priority bindings `escape` → cancel, `up,k` → move up, `down,j` → move down, `enter` → choose; no text field; any other key changes nothing in the picker, cursor, lens or files
module: taskboard/modals.py
examples: (TC-6005) picker open, press `x`, `a`, `[`, `]`, space, `q`, `B`, `/` → TagPicker stays up, rows and cursor unchanged, every board file byte-identical (8/8)
examples: (TC-5984) bindings list → `escape`, `up,k`, `down,j`, `enter`, all priority, no other entry

TaskModal.compose
req: HLR-5624, LLR-5624.3
in: TaskModal self
out: ComposeResult view
func: CHANGED: while a lens is on, `#f-project`'s options are Inbox `(none · Inbox)` plus the open board's own projects only (no `com:`/`ops:` copy); saving with an open-board project writes the open board only
module: taskboard/modals.py
examples: (TC-5996) acme lens on Desarrollo, editor on `t-sso` → `#f-project` options `(none · Inbox)` plus DEV's four project ids (`p-portal`, `p-app`, `p-ingest`, `p-infra`; the `lenses.every.project_ids` first four), with no `com:c-acme` or `ops:o-acme`; save `p-app` writes DEV only, COM and OPS byte-identical

LinkPicker.__init__
req: HLR-5624, LLR-5624.4
in: LinkPicker self; Board board; Task waiter
out: None
func: CHANGED: while a lens is on, builds candidates only from the open board's tasks (own board passed/used), never from foreign lens copies
module: taskboard/modals.py
examples: (TC-5997) acme lens on Desarrollo, `L` on `t-sso` → no candidate names `com:t-renov` or `ops:t-mesa` (`lenses.acme.task_ids` foreign entries absent); every candidate is a DEV task (e.g. `Pantalla de inicio` may appear)

KEYMAP
req: HLR-5627, LLR-5627.1, LLR-5627.4
in: none
out: tuple[Key] seat
func: CHANGED: `marks_manager` moves to `percent_sign`/`%` (label `Milestone classes`, group `misc`, no views scope, not on the bar); adds `number_sign`/`#` `tag_lens` label `Tags` primary `True` views `("kanban", "gantt")` group `kanban` after `search`; `number_sign` bound to no other action
module: taskboard/keymap.py
examples: (TC-6003) seat `number_sign` → show `#`, label `Tags`, action `tag_lens`, views `kanban`,`gantt` (`palette.tag_lens_views`), primary `True`, group `kanban`; `percent_sign` → show `%`, label `Milestone classes`, action `marks_manager`, group `misc`, no views scope, not on the bar
examples: (TC-6006) `palette_commands("kanban")` and `palette_commands("gantt")` hold `(#, Tags, tag_lens)` and `(%, Milestone classes, marks_manager)` → strings `palette.tag_lens` (`# Tags`) and `palette.marks_manager` (`% Milestone classes`); `?` lists both

TaskboardApp.__init__
req: HLR-5622, HLR-5625, HLR-5626, LLR-5622.1, LLR-5625.2, LLR-5626.3
in: TaskboardApp self; str | Path | None board_path = None; float team_sync_interval = 1800.0; Registry | None registry = None
out: None
func: CHANGED: adds lens state `lens_tag` (`None` when off), `_lens_home_board` (the real open board kept while the lens is the app's board) and real-board access; existing session state unchanged
module: taskboard/app.py
examples: (AT-5622) fresh app on DEV → `lens_tag` `None`; after `#` then `↵` on `acme` → `lens_tag` `"acme"`, `board.label` `(lenses.acme.label, "lens")`, `_lens_home_board` is DEV; after `esc` DEV is `board` again with previous selection `t-sso`

TaskboardApp.check_action
req: HLR-5627, HLR-5621, LLR-5627.1, LLR-5621.1
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool | None
func: CHANGED: adds `tag_lens` to the actions that act only on the main screen with no modal over it (like the global keys), never behind a modal or the home; other guards stay as shipped
module: taskboard/app.py
examples: (TC-5981) `tag_lens` on the main screen in kanban/gantt → `True`; with TagPicker, another modal or BoardsHome on the stack → `False`; `marks_manager` acts on main screen/home with no modal

MarksManager.BINDINGS
req: HLR-5627, LLR-5627.2
in: none
out: list bindings
func: CHANGED: closing bindings are `escape,percent_sign`; `number_sign` no longer closes it; other bindings (`up,k`, `down,j`, `space`, `n`, `e`) stay
module: taskboard/app.py
examples: (TC-6004) `%` on the home opens `MarksManager`; `%` closes it; `esc` closes it; `#` while it is open leaves it open and opens no tag picker (4/4)

BoardsHome._load
req: HLR-5628, LLR-5628.4
in: BoardsHome self
out: None
func: CHANGED: the open-board entry is loaded from the real open board (`_lens_home_board` / the open board behind the lens), not from `app.board` when that is a lens; other entries keep `peek_board`
module: taskboard/app.py
examples: (TC-6010) acme lens (`project_count` `3`) on Desarrollo (4 projects) → home's open card counts row reads `4 projects` and DEV's own summary, not `3 projects`

TaskboardApp.switch_board
req: HLR-5628, HLR-5626, LLR-5628.5, LLR-5626.1
in: TaskboardApp self; str bid
out: None
func: CHANGED: choosing another board clears lens state (`lens_tag` `None`, home-board reference cleared, lens label replaced by the new board's ordinary label) and opens that board without a lens; `B` + `esc` does not call it and returns to the lens
module: taskboard/app.py
examples: (TC-6011) acme lens on DEV, `B`, choose COM (`↵`) → `board_id` `com`, no lens label, COM's own projects show
examples: (TC-6000) acme lens on DEV, cursor `ops:t-mesa`, `↵` → lens off, `board_id` `jump.board_id` (`ops`) and `selected_task_id` `jump.task_id` (`t-mesa`)

TaskboardApp.action_tag_lens
req: HLR-5621, HLR-5628, LLR-5621.1, LLR-5628.1
in: TaskboardApp self
out: None
func: NEW: reads every other active board at the press through `sources`/`tag_rows`, builds rows, pushes `TagPicker` with the current lens tag as cursor seed; only in kanban/gantt
module: taskboard/app.py
examples: (TC-5981) DEV, kanban or gantt, `#` → `TagPicker` up (2/2), initial cursor per `picker.initial_cursor` (`no_lens` `1`, `current_acme` `1`, `current_every` `0`, `current_globex` `2`, `no_tags` `0`)
examples: (TC-6007) first `#` shows `acme` row at `freshness.before` (`3` projects, `10` open); COM's `c-q1` gains `acme` on disk, `esc`, `#` again → `acme` row at `freshness.after_tag_acme` (`4` projects, `12` open)

TaskboardApp._on_tag
req: HLR-5621, HLR-5622, LLR-5621.5, LLR-5621.6, LLR-5628.2
in: TaskboardApp self; str? choice
out: None
func: NEW: picker result `"<tag>"` or `"*"` closes and calls `enter_lens`; `None` on cancel keeps board, view, lens tag and lens label exactly as before `#` and writes no file
module: taskboard/app.py
examples: (TC-5985) cursor `# acme`, `↵` → choice `"acme"`, lens `lenses.acme` `3` projects; cursor `* every board`, `↵` → choice `"*"`, lens `lenses.every` `10` projects
examples: (TC-5986) no lens, `#` then `esc` → main view back, no lens label, DEV bytes unchanged; from acme lens `#`, two moves, `esc` → lens label `lenses.acme.label` unchanged and every board file byte-identical

TaskboardApp.enter_lens
req: HLR-5622, HLR-5623, HLR-5628, LLR-5622.1, LLR-5622.2, LLR-5622.3, LLR-5622.4, LLR-5623.1, LLR-5623.2, LLR-5628.2
in: TaskboardApp self; str? tag
out: None
func: NEW: reads the other active boards again at `↵` through `sources`, composes the lens through `compose`, sets `lens_tag` and `Board.label` through `lens_label`, keeps the real open board in `_lens_home_board`, makes the lens `self.board`, resets focus/selection per the lens rules, and notices a board that became unreadable (`<name>: file unreadable`) while composing from the remaining boards
module: taskboard/app.py
examples: (TC-6008) picker open, COM's `c-q1` gains `acme` before `↵` → lens projects `freshness.after_tag_acme.lens_projects` (4) and label `freshness.after_tag_acme.lens_label` (`# acme · 3 boards · 4 projects`); change OPS while lens on, move/refresh/switch kanban↔gantt → same four and label; leave and re-enter → `freshness.after_second_change.lens_projects` (5) and label `# acme · 3 boards · 5 projects`
examples: (TC-5993) acme lens on DEV → `Board.label` equals `(lenses.acme.label, "lens")` (`# acme · 3 boards · 3 projects`); `*` → `(lenses.every.label, "lens")`; solo → `(lenses.solo.label, "lens")`
examples: (TC-6013) Comercial becomes unreadable after the picker opened, `↵` → lens opens from remaining boards and warning notice reads `unreadable` (`Comercial: file unreadable`)

TaskboardApp.leave_lens
req: HLR-5625, HLR-5626, LLR-5625.2, LLR-5626.3
in: TaskboardApp self
out: None
func: NEW: restores `_lens_home_board` as `self.board`, clears `lens_tag`/lens state, restores the ordinary head label, puts selection on the task selected before the lens when it still exists else the shipped first-selection rule, and writes no file
module: taskboard/app.py
examples: (TC-6002) DEV selected `t-sso`, enter acme lens, select `ops:t-mesa`, `esc` → board DEV, `selected_task_id` `t-sso`, no lens label, DEV bytes unchanged
examples: (TC-6002) in the lens select own `t-pdf`, delete (`d`, confirm), `esc` → selection is DEV's shipped first task and `t-pdf` is gone from DEV's file

TaskboardApp._foreign_refusal
req: HLR-5624, HLR-5629, LLR-5624.1, LLR-5629.5
in: TaskboardApp self
out: bool refused
func: NEW: when a lens is on and the selected row's `origin` has `own` false, shows the exact refusal `<clip(title, 40)> lives on <board>. ↵ opens it there.` with markup off as literal text and returns `True`; otherwise returns `False`; changes no task/project/lens, writes no file and pushes no undo entry
module: taskboard/app.py
examples: (TC-5994) acme lens on DEV, cursor `ops:t-mesa` → refused `True`, notice `refusal.text` (`Mesa de ayuda Acme lives on Operación. ↵ opens it there.`), phase unchanged, undo stack unchanged
examples: (TC-5994) task title `refusal.long_title` → notice `refusal.clipped_text` (`Mesa de ayuda Acme con un título que pa… lives on Operación. ↵ opens it there.`); (TC-6016) `[x] Mesa` on board `[Ops]` → notice `refusal.brackets_text` (`[x] Mesa lives on [Ops]. ↵ opens it there.`) literal

TaskboardApp.action_phase_move
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self; int delta
out: None
func: CHANGED: `_foreign_refusal()` first (foreign row refused, no move/undo/save); on an own row `[`/`]` keeps the shipped clamped phase move, undo push, DEV save and refresh
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `]` → `refusal.text`, copy phase unchanged, lens/files byte-identical, undo length unchanged; (TC-5995) own `t-sso`, `]` → phase Doing→Review on DEV, DEV saved only, COM/OPS byte-identical

TaskboardApp.action_prio_cycle
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `!` cycles the task's priority on DEV and saves only DEV
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `!` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `!` → priority cycles and DEV saved only

TaskboardApp.action_milestone_toggle
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `M` toggles milestone through `set_milestone`, saves DEV only
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `M` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `M` → milestone toggles on DEV, DEV saved only

TaskboardApp.action_toggle_blocked
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `b` toggles blocked on DEV, saves DEV only
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `b` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `b` → `blocked` toggles on DEV, DEV saved only

TaskboardApp.action_link
req: HLR-5624, LLR-5624.1, LLR-5624.2, LLR-5624.4
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `L` opens the link picker over the open board's tasks only (gantt link mode included)
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `L` → `refusal.text`, unchanged; (TC-5997) own `t-sso`, `L` → candidates DEV tasks only, no `com:t-renov`/`ops:t-mesa`

TaskboardApp.action_task_move_board
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `O` keeps the shipped move-to-board flow
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `O` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `O` → opens the move target as shipped

TaskboardApp.action_due_bump
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self; int delta
out: None
func: CHANGED: `_foreign_refusal()` first; own row `+`/`=`/`-` keeps the shipped working-day cascade move on DEV
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `+` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `+` → due moves one working day, DEV saved only

TaskboardApp.action_cascade_mode
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `m` keeps the shipped re-apply/refusal behaviour on DEV
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `m` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `m` → acts as shipped, DEV saved only

TaskboardApp.action_pin_toggle
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `t` pins/unpins the task on DEV
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `t` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `t` → `pinned` flips on DEV, DEV saved only

TaskboardApp.action_project_pin_toggle
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `T` pins/unpins its project on DEV
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `T` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `T` → `p-portal` `pinned` flips on DEV, DEV saved only

TaskboardApp.action_edit
req: HLR-5624, LLR-5624.1, LLR-5624.2, LLR-5624.3
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `e` opens the editor with `#f-project` offering only Inbox plus DEV's projects (TaskModal.compose) and saves DEV only
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `e` → `refusal.text`, no editor; (TC-5996) own `t-sso`, `e` → options `(none · Inbox)` plus `p-portal`, `p-app`, `p-ingest`, `p-infra`, no `com:c-acme`/`ops:o-acme`; save `p-app` writes DEV only

TaskboardApp.action_delete
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` before the confirm; own row `d` deletes on confirm from DEV, saves DEV only
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `d` → `refusal.text`, no confirm, unchanged; (TC-5995) own `t-sso`, `d` + confirm → removed from DEV, DEV saved only; (TC-6002) own `t-pdf` deleted in lens, `esc` → gone from DEV's file

TaskboardApp.action_archive
req: HLR-5624, LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: CHANGED: `_foreign_refusal()` first; own row `x` keeps the shipped archive/unarchive on DEV, saves DEV only
module: taskboard/app.py
examples: (TC-5994) foreign `ops:t-mesa`, `x` → `refusal.text`, unchanged; (TC-5995) own `t-sso`, `x` → `archived` toggles on DEV, DEV saved only

TaskboardApp.action_project_move
req: HLR-5622, HLR-5624, LLR-5622.5, LLR-5624.1
in: TaskboardApp self; int delta
out: None
func: CHANGED (incT2's code, lands before incT3): `_foreign_refusal()` first for `K`/`J`/`shift+↑↓`; after moving an open-board project while a lens is on, recomposes the lens from the new open-board order keeping the lens tag, the label's tag word and the foreign boards' order
module: taskboard/app.py
examples: (TC-5991) `*` lens on DEV, `K` moves `App móvil` up → lens projects first four `recompose.after_swap` (`p-app`, `p-portal`, `p-ingest`, `p-infra`) from `recompose.before`; foreign order and label `lenses.every.label` (`every board · 3 boards · 10 projects`) unchanged
examples: (TC-5994) foreign `ops:t-mesa`, `K` → `refusal.text`, unchanged

TaskboardApp.action_focus_exit
req: HLR-5626, LLR-5626.2, LLR-5626.3
in: TaskboardApp self
out: None
func: CHANGED: `esc` in a lens in kanban/gantt clears an active search first, else clears an active project focus, and only with neither calls `leave_lens` to restore the open board; setup/non-kanban behaviour stays
module: taskboard/app.py
examples: (TC-6001) acme lens with search `sso` and focus `p-portal`: first `esc` clears search and keeps lens (`lenses.acme.label`) and focus; second clears focus and keeps lens; third leaves the lens (3/3)
examples: (TC-6002) lens leave restores DEV and previous selection `t-sso`; no file written

TaskboardApp.action_details
req: HLR-5626, LLR-5626.1
in: TaskboardApp self
out: None
func: CHANGED: `↵` on a foreign row leaves the lens and calls the shipped `open_on_board(origin.board_id, origin.original_id)` with the task selected there; `↵` on an own row keeps the shipped details behaviour on the open board
module: taskboard/app.py
examples: (TC-6000) acme lens on DEV, cursor `ops:t-mesa`, `↵` → lens off (no lens label), `board_id` `jump.board_id` (`ops`), `selected_task_id` `jump.task_id` (`t-mesa`); on `com:t-renov` → `board_id` `com`, `selected_task_id` `t-renov`
examples: (AT-5624) own row `t-sso`, `↵` → shipped details view, lens kept

TaskboardApp.action_view
req: HLR-5628, LLR-5628.3, LLR-5628.2
in: TaskboardApp self; str mode
out: None
func: CHANGED: when a lens is on and `mode` is not kanban/gantt (`1`, `2`, `5`–`0`), calls `leave_lens` first (restoring the open board and its ordinary label) before switching or staging `_setup_state`; switching between kanban (`4`) and gantt (`3`) keeps the lens and re-reads no other board; setup never stages phases or settings on a composed lens board
module: taskboard/app.py
examples: (TC-6009) acme lens on DEV: `4` (kanban) and `3` (gantt) keep `lenses.acme.label` in both; `1`, `2`, `5`, `6`, `7`, `8`, `9`, `0` each leave the lens first so DEV is drawn with its ordinary label and no lens label, and view `0` (setup) stages nothing on the lens board; `B` then `esc` leaves the `lenses.acme.label` on DEV
examples: (TC-6008) acme lens (4 projects) change OPS then refresh and switch `3`↔`4` → lens still `freshness.after_tag_acme.lens_projects` and label `freshness.after_tag_acme.lens_label`

TaskboardApp.refresh_view
req: HLR-5622, HLR-5623, HLR-5628, LLR-5622.2, LLR-5628.2, LLR-5626.3, LLR-5623.2
in: TaskboardApp self
out: None
func: CHANGED: renders the lens board as `self.board` while a lens is on (no foreign re-read), keeps selection on lens rows, and lets the shipped head paint `Board.label`'s lens label text; leaves the open board render unchanged after `leave_lens`
module: taskboard/app.py
examples: (TC-6008) acme lens (4 projects), OPS file changed, cursor moved, refresh and kanban↔gantt switch → lens still `freshness.after_tag_acme.lens_projects` and label `freshness.after_tag_acme.lens_label` (`# acme · 3 boards · 4 projects`)
examples: (TC-5993) the painted kanban and gantt heads at 194 columns both hold `lenses.acme.label` text naming `# acme`; leaving renders DEV's ordinary label

TaskboardApp._select_first
req: HLR-5622, HLR-5626, LLR-5622.2, LLR-5628.2, LLR-5626.3
in: TaskboardApp self
out: None
func: CHANGED: selects from the lens board's visible rows while a lens is on without re-reading another board; after `leave_lens` selects DEV's task when it still exists else the shipped first-selection rule
module: taskboard/app.py
examples: (TC-6002) after deleting own `t-pdf` in the lens and `esc` → selection is DEV's shipped first task (not `ops:t-mesa`), `t-pdf` absent from DEV's file

## Entities

[Data: TaskboardApp.lens_tag]
in: str?
desc: the active lens tag (`"*"` for every board, `None` when no lens); set at `enter_lens`, cleared by `leave_lens`/`switch_board`

[Data: TaskboardApp._lens_home_board]
in: Board?
desc: the real open board kept while the lens is `self.board`, used by home card, `switch_board`, `leave_lens` and the open-board-only editor/link paths

[Data: Board.label]
in: tuple[str, str]?
desc: the head label; while a lens is on it carries `(<lens label text>, "lens")` with `"lens"` never a board colour

[Data: LensBoard.origins]
in: dict[str, Origin]
desc: per lens project/task id the `Origin(board_id, board_name, board_colour, own, original_id)` read by `origin` and `_foreign_refusal`

[Interface: I-T3-1 lens.py]
desc: `TagRow`, `tag_rows`, `sources`, `LensBoard`, `compose`, `origin`, `lens_label`; the open board's objects real, other boards copies with `<entry id>:` ids; `path`/`save`/`save_atomic`/`_serialized` delegate to the open board
offers: (TC-5987) "# / enter compose" → compose
offers: (TC-5994) "foreign edit key" → TaskboardApp._foreign_refusal

[Data: TaskboardApp.board]
desc: while a lens is on it is the `LensBoard`; otherwise the real open board; switching to non-kanban/gantt views leaves the lens first

[I/O: open board file]
desc: written only through the open board's `save`/`save_atomic`; never receives a foreign row or `<entry id>:` id (LLR-5625.2/.3)

## Edges

TaskboardApp.action_tag_lens ──▶ sources
TaskboardApp.action_tag_lens ──▶ tag_rows
TaskboardApp.action_tag_lens ──▶ TagPicker
TaskboardApp._on_tag ──▶ TaskboardApp.enter_lens
TaskboardApp.enter_lens ──▶ sources
TaskboardApp.enter_lens ──▶ compose
TaskboardApp.enter_lens ──▶ lens_label
TaskboardApp.enter_lens ──▶ [Data: TaskboardApp.lens_tag]
TaskboardApp.enter_lens ──▶ [Data: TaskboardApp._lens_home_board]
TaskboardApp.enter_lens ──▶ [Data: Board.label]
compose ──▶ TagRow
compose ──▶ LensBoard
compose ──▶ [Data: LensBoard.origins]
LensBoard ──▶ LensBoard._serialized
LensBoard._serialized ──▶ [I/O: open board file]
LensBoard.save ──▶ [I/O: open board file]
LensBoard.save_atomic ──▶ [I/O: open board file]
origin ──▶ [Data: LensBoard.origins]
TaskboardApp._foreign_refusal ──▶ origin
TaskboardApp._foreign_refusal ──▶ [Data: TaskboardApp.board]
TaskboardApp.leave_lens ──▶ [Data: TaskboardApp.lens_tag]
TaskboardApp.leave_lens ──▶ [Data: TaskboardApp._lens_home_board]
TaskboardApp.switch_board ──▶ [Data: TaskboardApp.lens_tag]
TaskboardApp.action_view ──▶ TaskboardApp.leave_lens
TaskboardApp.action_view ──▶ [Data: TaskboardApp.lens_tag]
TaskboardApp.action_focus_exit ──▶ TaskboardApp.leave_lens
TaskboardApp.action_details ──▶ TaskboardApp.leave_lens
TaskboardApp.action_project_move ──▶ compose
TaskboardApp.action_project_move ──▶ TaskboardApp._foreign_refusal
TaskboardApp.refresh_view ──▶ [Data: TaskboardApp.board]
TaskboardApp.refresh_view ──▶ [Data: Board.label]
TaskboardApp._select_first ──▶ [Data: TaskboardApp.board]
BoardsHome._load ──▶ [Data: TaskboardApp._lens_home_board]
BoardsHome._load ──▶ [Data: TaskboardApp.board]
TaskModal.compose ──▶ [Data: TaskboardApp._lens_home_board]
LinkPicker.__init__ ──▶ [Data: TaskboardApp._lens_home_board]
TaskboardApp.action_phase_move ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_prio_cycle ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_milestone_toggle ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_toggle_blocked ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_link ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_task_move_board ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_due_bump ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_cascade_mode ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_pin_toggle ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_project_pin_toggle ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_edit ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_delete ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_archive ──▶ TaskboardApp._foreign_refusal
TaskboardApp.action_edit ──▶ TaskModal.compose
TaskboardApp.action_link ──▶ LinkPicker.__init__
KEYMAP ──▶ TaskboardApp.check_action
[Interface: I-T3-1 lens.py] ──▶ TaskboardApp.enter_lens
[Data: TaskboardApp.lens_tag] ──▶ TaskboardApp.action_tag_lens
[Data: TaskboardApp.lens_tag] ──▶ TaskboardApp._foreign_refusal
[Data: TaskboardApp._lens_home_board] ──▶ TaskboardApp.leave_lens
[Data: TaskboardApp._lens_home_board] ──▶ TaskboardApp.action_edit
[Data: TaskboardApp._lens_home_board] ──▶ TaskboardApp.action_link
[Data: LensBoard.origins] ──▶ origin
[Data: TaskboardApp.board] ──▶ TaskboardApp.refresh_view
[Data: Board.label] ──▶ TaskboardApp.refresh_view
[Outside: key number_sign] ──▶ TaskboardApp.action_tag_lens
when: the view is kanban or gantt and no modal or home is over the main screen
[Outside: key percent_sign] ──▶ MarksManager
when: main screen or home
[Outside: key escape] ──▶ TaskboardApp.action_focus_exit
when: a lens is on in kanban or gantt
[Outside: key enter] ──▶ TaskboardApp.action_details
when: a lens is on and the selected row is on another board

### Requirement coverage
> HLR-5621 → TagRow, tag_rows, TagPicker, TagPicker.BINDINGS, TaskboardApp.action_tag_lens, TaskboardApp._on_tag, TaskboardApp.check_action
> HLR-5622 → compose, LensBoard, TaskboardApp.__init__, TaskboardApp.enter_lens, TaskboardApp.refresh_view, TaskboardApp._select_first, TaskboardApp.action_project_move
> HLR-5623 → compose, lens_label, TaskboardApp.enter_lens, TaskboardApp.refresh_view
> HLR-5624 → TaskboardApp._foreign_refusal, TaskModal.compose, LinkPicker.__init__, TaskboardApp.action_phase_move, TaskboardApp.action_prio_cycle, TaskboardApp.action_milestone_toggle, TaskboardApp.action_toggle_blocked, TaskboardApp.action_link, TaskboardApp.action_task_move_board, TaskboardApp.action_due_bump, TaskboardApp.action_cascade_mode, TaskboardApp.action_pin_toggle, TaskboardApp.action_project_pin_toggle, TaskboardApp.action_edit, TaskboardApp.action_delete, TaskboardApp.action_archive, TaskboardApp.action_project_move
> HLR-5625 → origin, LensBoard, LensBoard._serialized, LensBoard.save, LensBoard.save_atomic, TaskboardApp.__init__, TaskboardApp.leave_lens
> HLR-5626 → TaskboardApp.action_details, TaskboardApp.action_focus_exit, TaskboardApp.leave_lens, TaskboardApp.switch_board, TaskboardApp.__init__, TaskboardApp._select_first
> HLR-5627 → KEYMAP, TagPicker, TagPicker.BINDINGS, TaskboardApp.check_action, MarksManager.BINDINGS
> HLR-5628 → TaskboardApp.action_tag_lens, sources, TaskboardApp._on_tag, TaskboardApp.enter_lens, compose, TaskboardApp.action_view, TaskboardApp.refresh_view, TaskboardApp._select_first, BoardsHome._load, TaskboardApp.switch_board
> HLR-5629 → TagPicker, tag_rows, sources, TaskboardApp._foreign_refusal
> LLR-5621.1 → TagPicker, TagPicker.BINDINGS, TaskboardApp.action_tag_lens, TaskboardApp.check_action
> LLR-5621.2 → TagPicker
> LLR-5621.3 → TagRow, tag_rows, TagPicker
> LLR-5621.4 → TagPicker, TagPicker.BINDINGS
> LLR-5621.5 → TagPicker, TagPicker.BINDINGS, TaskboardApp._on_tag
> LLR-5621.6 → TagPicker, TagPicker.BINDINGS, TaskboardApp._on_tag
> LLR-5622.1 → sources, compose, TaskboardApp.__init__, TaskboardApp.enter_lens
> LLR-5622.2 → LensBoard, compose, TaskboardApp.refresh_view, TaskboardApp._select_first
> LLR-5622.3 → compose
> LLR-5622.4 → compose
> LLR-5622.5 → TaskboardApp.action_project_move
> LLR-5623.1 → compose, TaskboardApp.enter_lens
> LLR-5623.2 → lens_label, compose, TaskboardApp.enter_lens, TaskboardApp.refresh_view
> LLR-5624.1 → TaskboardApp._foreign_refusal, TaskboardApp.action_phase_move, TaskboardApp.action_prio_cycle, TaskboardApp.action_milestone_toggle, TaskboardApp.action_toggle_blocked, TaskboardApp.action_link, TaskboardApp.action_task_move_board, TaskboardApp.action_due_bump, TaskboardApp.action_cascade_mode, TaskboardApp.action_pin_toggle, TaskboardApp.action_project_pin_toggle, TaskboardApp.action_edit, TaskboardApp.action_delete, TaskboardApp.action_archive, TaskboardApp.action_project_move
> LLR-5624.2 → TaskboardApp.action_phase_move, TaskboardApp.action_prio_cycle, TaskboardApp.action_milestone_toggle, TaskboardApp.action_toggle_blocked, TaskboardApp.action_link, TaskboardApp.action_task_move_board, TaskboardApp.action_due_bump, TaskboardApp.action_cascade_mode, TaskboardApp.action_pin_toggle, TaskboardApp.action_project_pin_toggle, TaskboardApp.action_edit, TaskboardApp.action_delete, TaskboardApp.action_archive
> LLR-5624.3 → TaskModal.compose, TaskboardApp.action_edit
> LLR-5624.4 → LinkPicker.__init__, TaskboardApp.action_link
> LLR-5625.1 → origin
> LLR-5625.2 → LensBoard, LensBoard._serialized, LensBoard.save, LensBoard.save_atomic, TaskboardApp.__init__, TaskboardApp.leave_lens
> LLR-5625.3 → LensBoard, LensBoard._serialized, LensBoard.save, LensBoard.save_atomic
> LLR-5626.1 → TaskboardApp.action_details, TaskboardApp.switch_board
> LLR-5626.2 → TaskboardApp.action_focus_exit
> LLR-5626.3 → TaskboardApp.leave_lens, TaskboardApp.action_focus_exit, TaskboardApp.__init__, TaskboardApp.refresh_view, TaskboardApp._select_first
> LLR-5627.1 → KEYMAP, TaskboardApp.check_action
> LLR-5627.2 → MarksManager.BINDINGS
> LLR-5627.3 → TagPicker, TagPicker.BINDINGS
> LLR-5627.4 → KEYMAP
> LLR-5628.1 → TaskboardApp.action_tag_lens, sources
> LLR-5628.2 → sources, compose, TaskboardApp.enter_lens, TaskboardApp.action_view, TaskboardApp.refresh_view, TaskboardApp._select_first, TaskboardApp._on_tag
> LLR-5628.3 → TaskboardApp.action_view
> LLR-5628.4 → BoardsHome._load
> LLR-5628.5 → TaskboardApp.switch_board
> LLR-5629.1 → tag_rows, sources, TagPicker
> LLR-5629.2 → tag_rows, sources, TagPicker, TaskboardApp.enter_lens
> LLR-5629.3 → tag_rows, TagPicker
> LLR-5629.4 → sources
> LLR-5629.5 → TagPicker, TaskboardApp._foreign_refusal
