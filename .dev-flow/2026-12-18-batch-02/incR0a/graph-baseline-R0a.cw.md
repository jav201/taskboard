# Code-Wire baseline — incR0a — the palettes and the `?` legends as the code stands (489c32c)

Split from `incR0/graph-baseline-R0.cw.md` at E3 (R-E3-B9-1): the palette, seat and legend nodes
stay here; the help's columns, the stage-bar drawing and the Plan's widths moved to
`incR0b/graph-baseline-R0b.cw.md`. Added at E3: the route over the capture pad that a palette
command would open (E3-R0-6), and the accent fold the app already has (E3-R0-5). TODAY is Friday
2026-12-18. Every example is read from `incR0a/examples/examples.json` or
`incR0/audit/audit.json`.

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
examples: (TC-7001) `gantt` → 66 rows (`incR0/audit/audit.json` `surveys.3.mpalette_all`); `kanban` → 69

key_bar_plain
req: LLR-5905.4
in: int width; str view; str layer = "more"
out: str
func: the key bar as a reader sees it: the live `bar=True` rows, words dropped from the right before any key
module: taskboard/keymap.py
examples: (TC-7026) `(196, "kanban", "more")` → the shipped bar (unchanged by R0a)

models._fold
req: LLR-5902.9
in: str text
out: str
func: lower-cased, stripped, NFKD with the combining marks dropped — the city search's accent-blind rule («the accent is how the city is SPELLED, not how it is searched for»); no palette uses it today
module: taskboard/models.py
examples: (TC-7056) `"Reunión"` → `reunion`; the shipped help palette folds by `lower()` only, so `reunion` finds nothing (`search_es_casefold_only`)

TaskboardApp.check_action
req: LLR-5903.3, LLR-5903.4, LLR-5906.2, LLR-5906.3
in: str action; tuple parameters
out: bool? allowed
func: the seat's gate: the strip holds every seat action; `tray` only on the main screen alone; `tag_lens` only there in the kanban or the gantt; `agenda_all`, `people_directory`, `marks_manager`, `added_list`, `capture` unless a modal is on the stack (`capture` never under the home); any other seat action only `quit` while the home, the agenda, the people directory, the marks manager, the added list, the capture pad or the Plan is on the stack; `cursor`, `hmove`, `toggle_presentation`, `boards`, `chain_toggle`, `task_move_board` only on the main screen alone; else True (also over a modal); `command_palette` is not a seat action today
module: taskboard/app.py
examples: (TC-7016) over the New project form `plan` → True (`gate_screens.form.check_action_shipped`)
examples: (TC-7017) over the capture pad `agenda_all` → True (`gate_screens.capture.check_action_shipped`): a key the pad types as text is allowed through to the board

TaskboardApp._on_palette_run
req: LLR-5903.1, LLR-5903.5
in: str? action
out: None
func: the help palette's result: none → nothing; else pop every `HelpModal` on top, then `run_action(action)` — a view-scoped action outside its views is a guarded no-op that says nothing
module: taskboard/app.py
examples: (TC-7014) `tray` from the kanban's help palette → the panel opens (`incR0/audit/audit.json`: `y` acts in 10 views)
examples: (TC-7015) `kanban_sort` is not offered outside the kanban (it is not listed there)

TaskboardApp.open_on_board
req: LLR-5903.4
in: str path; target
out: None
func: pops every screen above the main screen, then opens the target; called by the agenda's `↵` (`app.py:1185`), `N` (`:1298`) and `@` (`:1390`)
module: taskboard/app.py
examples: (TC-7017) over the capture pad, the agenda's `↵` pops `CaptureView` too — its `on_unmount` write, not its guarded `esc` close

CaptureView.on_unmount
req: LLR-5903.4
in: (none)
out: None
func: writes the pad and swallows an `OSError` (`app.py:2356-2365`); `esc`'s close writes, warns and arms instead (`app.py:2392`, LLR-4407.24/25)
module: taskboard/app.py
examples: (TC-7017) reached only through the pop above; never from a key the pad types

TaskboardApp.action_quit
req: LLR-5903.4
in: (none)
out: None
func: the quit question; guards the capture pad and the Plan (a waiting draft is kept or asked about, `app.py:3455-3488`); one question at a time
module: taskboard/app.py
examples: (TC-7017) `q` over the Plan → the shipped quit question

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
examples: (TC-7006) `new project`, `tray`, `avisos` → no row; `plan` → `p  Plan` (`incR0/audit/audit-table.md` §B)

CommandPalette.action_run
req: LLR-5903.1
in: (none)
out: None
func: dismisses with the highlighted row's action (the first row when none is highlighted); no row → nothing
module: taskboard/modals.py
examples: (TC-7012) no match → nothing runs

## Entities

[Interface: KEYMAP seat]
desc: the one key declaration list (`keymap.KEYMAP`, 75 rows); `app_bindings`, the bar, `global_keys` and `palette_commands` are generated from it; `Q`'s label `New proj`; no `ctrl+p` row; no search word
offers: (TC-7023) "Q New proj" → TaskboardApp.check_action

[Outside: Textual CommandPalette]
desc: Textual 8.2.8's `ctrl+p` palette; its providers are `App.COMMANDS` (the system provider only) and the screen's `COMMANDS` (none); it lists `Keys`, `Quit`, `Screenshot`, `Theme` (and `Maximize` on the capture pad and the Plan), and no app command in any of the 14 contexts (`incR0/audit/audit-table.md` §C)

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: Textual's stack; the main screen first; the help, the home, the capture pad, the Plan, the agenda, the people directory, the marks manager, the added list and modals pushed over it

[I/O: README.md]
desc: the `## Keys` table: one row per seat key (the law guard `test_the_readme_keybinding_table_matches_the_seat`); no `ctrl+p` row

## Edges

[Interface: KEYMAP seat] ──▶ app_bindings
[Interface: KEYMAP seat] ──▶ global_keys
[Interface: KEYMAP seat] ──▶ palette_commands
[Interface: KEYMAP seat] ──▶ key_bar_plain
HelpModal.action_palette ──▶ palette_commands
HelpModal.action_palette ──▶ CommandPalette.on_input_changed
CommandPalette.action_run ──▶ TaskboardApp._on_palette_run
TaskboardApp._on_palette_run ──▶ TaskboardApp.check_action
[Data: TaskboardApp.screen_stack] ──▶ TaskboardApp.check_action
TaskboardApp.open_on_board ──▶ CaptureView.on_unmount
