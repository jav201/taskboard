# Code-Wire baseline — incR0 — the palettes, the `?` legends and the 80×24 drawing as the code stands (489c32c)

The code incR0 touches or reuses, as it stands before the batch: the key seat and the functions it
generates (the app's bindings, the bar, the `?` Global line, the help palette's list), the help
modal (its two columns, its Global line, its `?` to the help palette), the help palette
(`modals.CommandPalette`: a substring filter over the live keys), the gate the palette runs through
(`_on_palette_run` → `run_action` → `check_action`), Textual's own `ctrl+p` palette with its system
provider only, the one stage-bar drawing, and the Plan's width tiers. TODAY is Friday 2026-12-18.
Every example is read from `incR0/examples/examples.json` or `incR0/audit/audit.json`.

## Nodes

Key
req: LLR-5902.3
in: str keys; str show; str action; str label; bool universal = False; bool priority = False; tuple? views = None; bool primary = False; str group = "misc"; bool bar = True
out: Key
func: one seat row (a NamedTuple); no extra search words
module: taskboard/keymap.py
examples: (TC-7008) `Key("y", "y", "tray", "Notices", group="misc", bar=False)` → `seat_shipped.y_row`

app_bindings
req: LLR-5905.1
in: (none)
out: list[Binding]
func: one `Binding(keys, action, label, priority)` per seat row; no `ctrl+p` row, so Textual adds its own priority `ctrl+p` → `command_palette` binding at the app's init
module: taskboard/keymap.py
examples: (TC-7023) → 75 bindings (`seat_shipped.rows`), none on `command_palette` (`seat_shipped.has_ctrl_p` false)

global_keys
req: LLR-5905.2
in: str view
out: list[Key]
func: the seat rows live in `view` with `bar=False`, in seat order
module: taskboard/keymap.py
examples: (TC-7024) `kanban` → `global.kanban.shipped` (`o URL` … `Q New proj` … `y Notices`, 16 entries)

palette_commands
req: LLR-5901.1, LLR-5901.4
in: str view
out: list[tuple[str, str, str]]
func: `(show, label, action)` of the rows live in `view`, universal first, then seat order; the rows not live there are left out
module: taskboard/keymap.py
examples: (TC-7001) `gantt` → 66 rows (`audit.json` `surveys.3.mpalette_all`); `kanban` → 69

key_bar_plain
req: LLR-5905.4
in: int width; str view; str layer = "more"
out: str
func: the key bar as a reader sees it: the live `bar=True` rows, words dropped from the right before any key
module: taskboard/keymap.py
examples: (TC-7026) `(196, "kanban", "more")` → the shipped bar (unchanged by R0)

TaskboardApp.check_action
req: LLR-5903.3, LLR-5903.4, LLR-5906.2, LLR-5906.3
in: str action; tuple parameters
out: bool? allowed
func: the seat's gate: the strip holds every seat action; `tray` only on the main screen alone; `tag_lens` only there in the kanban or the gantt; `agenda_all`, `people_directory`, `marks_manager`, `added_list`, `capture` unless a modal is on the stack (`capture` never under the home); any other seat action only `quit` while the home, the agenda, the people directory, the marks manager, the added list, the capture pad or the Plan is on the stack; `cursor`, `hmove`, `toggle_presentation`, `boards`, `chain_toggle`, `task_move_board` only on the main screen alone; else True (also over a modal); `command_palette` is not a seat action today
module: taskboard/app.py
examples: (TC-7016) over the New project form `plan` → True (`gate_screens.modal.check_action_shipped`)
examples: (TC-7017) on the home `agenda_all` → True, `tray` → False

TaskboardApp._on_palette_run
req: LLR-5903.1, LLR-5903.5
in: str? action
out: None
func: the help palette's result: none → nothing; else pop every `HelpModal` on top, then `run_action(action)` — a view-scoped action outside its views is a guarded no-op that says nothing
module: taskboard/app.py
examples: (TC-7014) `tray` from the kanban's help palette → the panel opens (`audit.json`: `y` acts in 10 views)
examples: (TC-7015) `kanban_sort` is not offered outside the kanban (it is not listed there)

HelpModal.compose
req: LLR-5909.1, LLR-5909.2, LLR-5905.2
in: (none)
out: ComposeResult
func: the title; two columns side by side — Usage (48 cells) and the right column (Legend lines as `_HelpLine`, clipped at a word boundary with `…`; the Example and its meaning as plain `Label`s, cut by the column) — then the Keys band, then the pinned foot (the Global line from `global_keys`, the hint `m full map · ? palette · esc/q closes`)
module: taskboard/modals.py
examples: (TC-7040) kanban at 80×24 → right column 21 cells, `help.kanban@80x24.legend_cut` (`▐  project band, by…`, `▊  a task card, in…`, `==  normal priority,…`)
examples: (TC-7041) kanban at 196×62 → the meaning cut to `… · 3d in phase · 2 wa`

HelpModal._fit_keys
req: LLR-5909.1
in: (none)
out: None
func: on mount and resize, lays the Keys band and the Global line out at the box's measured content width
module: taskboard/modals.py
examples: (TC-7024) content width 69 at 80×24 → the Global line in 4 rows (`global.kanban.rows_shipped.69`)

HelpModal.action_palette
req: LLR-5904.1
in: (none)
out: None
func: `?` in the help: pushes `CommandPalette(palette_commands(mode))`, its result to `_on_palette_run`
module: taskboard/modals.py
examples: (TC-7022) kanban, `?`, `?` → `modals.CommandPalette` with 69 rows

CommandPalette.on_input_changed
req: LLR-5902.1
in: Input.Changed event
out: None
func: keeps the rows whose label or show holds the lower-cased typed text as a substring
module: taskboard/modals.py
examples: (TC-7006) `new project`, `tray`, `avisos` → no row; `plan` → `p  Plan` (`audit-table.md` §B)

CommandPalette.action_run
req: LLR-5903.1
in: (none)
out: None
func: dismisses with the highlighted row's action (the first row when none is highlighted); no row → nothing
module: taskboard/modals.py
examples: (TC-7012) no match → nothing runs

_stage_cells
req: LLR-5907.1, LLR-5907.2, LLR-5907.3, LLR-5907.4, LLR-5907.5
in: GanttAxis ax; stage; str tone; date? today; str? state; str fill = "━"
out: list[tuple[str, str]]
func: `┣` at the start cell, `fill` through the plan-end cell, `┫` there (a one-cell span: the `┫` overwrites the `┣`); the overrun `┅` and a `soon` `┫` from the cell after the plan end through the closed day; `◂`/`▸` at the edges; the today column blank when `a < tc ≤ b`
module: taskboard/views.py
examples: (TC-7031) `bar_units.mid` → `........┫...........`
examples: (TC-7033) `bar_units.overrun_far` → `........┫┅┅┅┫.......`

stage_cells
req: LLR-5907.1
in: GanttAxis ax; date start; date end; str tone; date today; str fill = "━"; date? closed = None
out: list[tuple[str, str]]
func: a `Stage` stub over `_stage_cells`; the Plan's rows and its solo slots draw through it
module: taskboard/views.py
examples: (TC-7031) the Plan at 80×24, `Lanzamiento 2` → `plan_80x24.typed.lanzamiento_before`

plan_widths
req: LLR-5908.1
in: int width
out: PlanWidths
func: field 34/30/24 and chip 10/9/7 by width ≥ 150 / ≥ 100 / less; end 7 from 100 else 6; the gantt field the rest after three gutters, at least `GANTT_MIN`
module: taskboard/plan_view.py
examples: (TC-7036) 80 → `plan_80x24.widths_shipped` (`[24, 7, 6, 40]`)

line_row
req: LLR-5908.2
in: int line_no; PlanReading reading; GanttAxis ax; str hue; PlanWidths widths; date today; bool cursor
out: Text
func: one Plan bar row by the line's kind; the deadline row's chip is `views.fit("deadline", widths.chip, "right")`
module: taskboard/plan_view.py
examples: (TC-7037) at 80×24 → `plan_80x24.deadline.deadline_row_before` (`deadli…`)

## Entities

[Interface: KEYMAP seat]
desc: the one key declaration list (`keymap.KEYMAP`, 75 rows); `app_bindings`, the bar, `global_keys` and `palette_commands` are generated from it; `Q`'s label `New proj`; no `ctrl+p` row
offers: (TC-7023) "Q New proj" → TaskboardApp.check_action

[Outside: Textual CommandPalette]
desc: Textual 8.2.8's `ctrl+p` palette; its providers are `App.COMMANDS` (the system provider only) and the screen's `COMMANDS` (none); it lists `Keys`, `Quit`, `Screenshot`, `Theme` (and `Maximize` on the capture pad and the Plan), and no app command in any of the 14 contexts (`audit-table.md` §C)

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: Textual's stack; the main screen first; the help, the home, the capture pad, the Plan and modals pushed over it

[I/O: README.md]
desc: the `## Keys` table: one row per seat key (the law guard `test_the_readme_keybinding_table_matches_the_seat`); no `ctrl+p` row

## Edges

[Interface: KEYMAP seat] ──▶ app_bindings
[Interface: KEYMAP seat] ──▶ global_keys
[Interface: KEYMAP seat] ──▶ palette_commands
[Interface: KEYMAP seat] ──▶ key_bar_plain
HelpModal.compose ──▶ global_keys
HelpModal._fit_keys ──▶ global_keys
HelpModal.action_palette ──▶ palette_commands
HelpModal.action_palette ──▶ CommandPalette.on_input_changed
CommandPalette.action_run ──▶ TaskboardApp._on_palette_run
TaskboardApp._on_palette_run ──▶ TaskboardApp.check_action
[Data: TaskboardApp.screen_stack] ──▶ TaskboardApp.check_action
stage_cells ──▶ _stage_cells
line_row ──▶ stage_cells
plan_widths ──▶ line_row
