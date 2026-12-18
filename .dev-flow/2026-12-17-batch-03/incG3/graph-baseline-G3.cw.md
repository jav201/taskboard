# Code-Wire baseline — incG3 — the gantt, its slice and the seats it builds on, at `b4c8f4b`

The current code incG3 touches or builds on, as it stands before the increment: the shipped
gantt renderer and view dispatch (`views.render_gantt`, `views.render_view`), the app's gantt
session state, repaint, selection, focus keys and outcome seats (`app.py`), and the one key
seat (`keymap.KEYMAP`, `keymap.app_bindings`). incG1's stages/`.closed`/`task_stage(project,
task)` and incG2's entries/`Roadblock.entry` are not on this base; batch 5's lens (`#`, `F`
seat changes) also arrives with the merge. TODAY for the fixture is Thursday 2026-12-17;
`gantt_columns` widths are from `examples.json` (`columns`).

## Nodes

render_gantt
req: LLR-5721.4
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None
out: Text frame
func: the shipped gantt frame: `_gantt_frame` rows (header, two-row ruler, planned groups with folded `✓n` counts) and the shipped one-line legend pinned when a row is spare; there is no stage path today, and incG3 leaves it untouched (R-E3-3: `render_view` dispatches)
module: taskboard/views.py
examples: (TC-6384) Desarrollo board at 196×62 → the shipped `◆ GANTT` frame with `label 30` chip `7` field `157` and no stage head

render_view
req: LLR-5721.4, LLR-5727.6
in: str mode; Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; str presentation = "grouped"; int tick = 0; str kanban_sort = "project"; str kanban_group = "project"; bool kanban_collapsed = False; str? kanban_focus = None; str? gantt_focus = None; str? gantt_previous = None; str lanes_presentation = "waves"; str focus_presentation = "cards"; str? search_query = None; TeamState? team_state = None; str team_filter = "equipo"; dict? setup_state = None
out: Text frame
func: dispatches by mode; in `gantt` calls `render_gantt` on the board, or on `filtered_board` with `bar_h = height - 2` and the two-row search overlay when a query is active; no stage dispatch today
module: taskboard/views.py
examples: (TC-6406) mode `gantt`, query `sso`, 196×62 → `render_gantt(filtered_board(board, query, show_archived), bar_h = height - 2)` plus the two-row search overlay

TaskboardApp.__init__
req: LLR-5729.1
in: TaskboardApp self; str|Path? board_path = None; float team_sync_interval = 1800.0; Registry? registry = None
out: None
func: loads the board, registry, people, marks and inbox, and sets the session view state (`view_mode = "swimlanes"`, `focused_project_id = None`, `selected_task_id = None`, `search_query = None`, `_undo_stack = []`, the gantt group fields); no stage selection today
module: taskboard/app.py
examples: (AT-5729) a fresh app over the fixture → `view_mode` `swimlanes`, `selected_task_id` `None`, `_undo_stack` `[]`

TaskboardApp.refresh_view
req: LLR-5721.4, LLR-5727.1, LLR-5728.4, LLR-5729.1, LLR-5729.3
in: TaskboardApp self
out: None
func: validates the focus, calls `_select_first` and `_track_gantt_group`, builds `render_view` with the current board, selection, focus, search and presentation, updates `#board` (the one sink `tests/test_markup_census.py` exempts by the exact source text of this `render_view(...)` call), scrolls the selected task into view and heals the chain-map line map; the gantt uses the shipped path today
module: taskboard/app.py
examples: (TC-6384) Desarrollo in the gantt at 196×62 → the shipped `render_gantt` output painted into `#board`

TaskboardApp.action_cursor
req: LLR-5729.1
in: TaskboardApp self; int delta
out: None
func: `↑`/`↓`/`k`/`j`: moves `selected_task_id` one row within the current `nav_model` column with no wrap at the ends and repaints; setup uses its own cursor
module: taskboard/app.py
examples: (TC-6411) Portal Acme in the gantt at 196×62 → `selected_task_id` moves one task row and stays put at the top and bottom of its column

TaskboardApp._select_first
req: LLR-5729.1, LLR-5721.4
in: TaskboardApp self
out: None
func: keeps `selected_task_id` on a drawn task: focus/filter and gantt archived-task rules use `_nav_flat`/`sort_by_due`, kanban milestones move to a drawn card, chainmap keeps only linked tasks; no stage selection handling today
module: taskboard/app.py
examples: (TC-6411) a selection on a task outside the gantt's drawn order → `selected_task_id` heals to a drawn neighbour or the first drawn task

TaskboardApp.action_focus_cycle
req: LLR-5727.2, LLR-5727.1
in: TaskboardApp self
out: None
func: `F` in kanban/gantt cycles `focused_project_id` through `board.visible_projects(show_archived)` and then off (`None`); a guarded no-op in other views
module: taskboard/app.py
examples: (TC-6402) Desarrollo in the gantt with Portal Acme focused → next `F` moves focus to App móvil, the next clears it to `None`

TaskboardApp.action_focus_exit
req: LLR-5727.8, LLR-5729.1
in: TaskboardApp self
out: None
func: `esc` clears an active `search_query` first, then `focused_project_id`, else does nothing; setup exits separately; batch 5's lens-leave and the stage selection reset are not on this base
module: taskboard/app.py
examples: (TC-6402) gantt with a search query and a focused project → first `esc` clears the query, the next clears the focus

TaskboardApp._outcome
req: LLR-5729.5
in: TaskboardApp self; str text; bool undo = True; str title = "Move"
out: None
func: the one outcome seat: forwards `text` and the `undo` flag to `say_outcome`; it never posts a toast
module: taskboard/app.py
examples: (AT-5729) text `Pasarela de pagos moved to Diseño` → status line outcome `Pasarela de pagos moved to Diseño` with the undo flag on

TaskboardApp.say_outcome
req: LLR-5729.5
in: TaskboardApp self; str text; bool undo = True
out: None
func: shows one outcome on `#statusline` with the ` · u undo` suffix when `undo` is true, replacing the previous outcome; refusals and warnings stay on `notify`
module: taskboard/app.py
examples: (AT-5729) `undo` true with `Pasarela de pagos moved to Diseño` → `#statusline` shows `Pasarela de pagos moved to Diseño · u undo`

TaskboardApp._snapshot
req: LLR-5729.5, LLR-5729.8
in: TaskboardApp self; Task task; bool deleted = False
out: dict entry
func: captures `task_id` and the `_UNDO_FIELDS` values verbatim (lists copied) before a mutation; a delete also keeps the task object and index; `_UNDO_FIELDS` is `phase`, `phase_changed`, `priority`, `blocked`, `due_date`, `archived`, `pinned`, `depends_on`, `start_date`, `milestone` — no `stage`, so a snapshot alone cannot undo a stage move (E3-G3-3)
module: taskboard/app.py
examples: (AT-5729) task `t-pagos` → entry `task_id` `t-pagos` and a fields map of its pre-mutation values

TaskboardApp.action_undo
req: LLR-5729.8
in: TaskboardApp self
out: None
func: `u`: pops the latest entry; a plain entry `{"task_id", "fields"}` sets every field of `entry["fields"]` back on the task (`setattr`, whatever the field names), saves with `board.save()`, and on `OSError`/`PermissionError` rolls back, re-pushes the entry and warns `Could not save the board: <reason>`; this plain path is what restores a stage move's `{"fields": {"stage": <before>}}`
module: taskboard/app.py
examples: (TC-6491) entry `{"task_id": "t-pagos", "fields": {"stage": "s3"}}` → `t-pagos` back in `s3`, outcome `Undone — Pasarela de pagos is back as it was.`

TaskboardApp.selected_task
req: LLR-5729.5
in: TaskboardApp self
out: Task? task
func: returns `board.task_by_id(selected_task_id)` or `None`
module: taskboard/app.py
examples: (AT-5729) `selected_task_id` `t-pagos` → Task `Pasarela de pagos`

KEYMAP
req: LLR-5729.2, LLR-5729.5
in: none
out: tuple keys
func: the one key seat on this base: shipped rows including `3` view('gantt'), `F` focus_cycle, `escape` focus_exit, arrows/k/j, `/` search and `number_sign` marks_manager (batch 5's `#` tag_lens and incG2's `E` arrive with the merge); no `<`/`>` row today
module: taskboard/keymap.py
examples: (TC-6412) base key seat → `number_sign` carries `marks_manager`, no key carries `stage_move(-1)` or `stage_move(1)`

app_bindings
req: LLR-5729.2
in: none
out: list bindings
func: generates `TaskboardApp.BINDINGS` from `KEYMAP`, one `Binding(k.keys, k.action, k.label, priority=k.priority)` per row
module: taskboard/keymap.py
examples: (TC-6412) base `KEYMAP` → `BINDINGS` has no `stage_move` action and `escape` runs `focus_exit`

## Entities

[Data: TaskboardApp.selected_task_id]
in: str?
desc: the selected task id the shipped views draw; `None` when nothing is selected

[Data: TaskboardApp.focused_project_id]
in: str?
desc: the session project focus for kanban/gantt, `None` off

[Data: TaskboardApp.search_query]
in: str?
desc: the active `/` query, `None` off

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: the session LIFO of pre-mutation snapshots; never persisted

[Data: TaskboardApp._line_map]
in: dict[str, int]
desc: the task id to drawn row map of the last repaint

[Interface: KEYMAP seat]
desc: the one key declaration list and the bindings generated from it
offers: (TC-6412) "3 Gantt" → TaskboardApp.refresh_view
offers: (TC-6402) "F Focus" → TaskboardApp.action_focus_cycle
offers: (TC-6402) "esc Focus off" → TaskboardApp.action_focus_exit

## Edges

[Data: TaskboardApp.selected_task_id] ──▶ TaskboardApp.selected_task
TaskboardApp.selected_task ──▶ [Data: TaskboardApp.selected_task_id]
TaskboardApp.refresh_view ──▶ TaskboardApp._select_first
TaskboardApp.refresh_view ──▶ views.render_view
TaskboardApp.action_cursor ──▶ TaskboardApp.refresh_view
TaskboardApp.action_focus_cycle ──▶ TaskboardApp.refresh_view
TaskboardApp.action_focus_exit ──▶ TaskboardApp.refresh_view
TaskboardApp._snapshot ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._outcome ──▶ TaskboardApp.say_outcome
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
[Data: TaskboardApp.focused_project_id] ──▶ TaskboardApp.refresh_view
[Data: TaskboardApp.search_query] ──▶ TaskboardApp.refresh_view
[Interface: KEYMAP seat] ──▶ app_bindings
