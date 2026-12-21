# Code-Wire prototype — incR0 (keymap.py, app.py, modals.py, views.py, plan_view.py) — one palette on `ctrl+p`, the legends, 80×24

Only the differences from `graph-baseline-R0.cw.md`, plus the new nodes the slice adds. TODAY
Friday 2026-12-18. Every value is read from `incR0/examples/examples.json` (the mirror of R0's
rules in `compute_examples.py`) or `incR0/audit/audit.json`. Textual's palette is reached only
through `[Outside: Textual CommandPalette]`.

Removed from the baseline (no node here, no code after): `palette_commands` (replaced by
`palette_rows`), `CommandPalette.on_input_changed`, `CommandPalette.action_run` (the whole
`modals.CommandPalette`, R-E1-R0-2) and `TaskboardApp._on_palette_run` (replaced by
`TaskboardApp.palette_run`).

## Nodes

Key
req: LLR-5902.3
in: str keys; str show; str action; str label; bool universal = False; bool priority = False; tuple? views = None; bool primary = False; str group = "misc"; bool bar = True; tuple words = ()
out: Key
func: CHANGED: one seat row; `words` are extra search words, matched and never painted
module: taskboard/keymap.py
examples: (TC-7008) the `y` row → `words` `seat_r0.y_words` (`tray`, `avisos`)

app_bindings
req: LLR-5905.1
in: (none)
out: list[Binding]
func: CHANGED (by the seat only): the `^p` row gives the priority binding `ctrl+p` → `command_palette`, so Textual adds none of its own
module: taskboard/keymap.py
examples: (TC-7023) → 76 bindings (`seat_r0.rows`), exactly one on `command_palette`, priority, key `ctrl+p`

global_keys
req: LLR-5905.2
in: str view
out: list[Key]
func: unchanged code; through the seat it now starts with `^p Palette` and reads `Q New project`
module: taskboard/keymap.py
examples: (TC-7024) `kanban` → `global.kanban.r0` (17 entries); at content width 69 → `global.kanban.rows_r0.69` (4 rows)

palette_rows
req: LLR-5901.1, LLR-5901.4
in: str view
out: list[Key]
func: NEW: every seat row but `^p`; the rows live in `view` first (universal first, then seat order), then the others in seat order
module: taskboard/keymap.py
examples: (TC-7004) `kanban` → `palette.kanban.rows` (75; first `?  Map`); `gantt` → `palette.gantt.rows` (ends `… s  Sort, g  Group, z  Collapse, K  Proj↑, J  Proj↓, ⇥  Layout, ,  Save chain tpl, ␣  Toggle, ^s  Save`)

palette_tier
req: LLR-5902.1, LLR-5902.2, LLR-5902.4, LLR-5902.5, LLR-5902.6
in: Key key; str query
out: int tier
func: NEW: the query cleaned (`models.strip_controls`, whitespace trimmed and collapsed) and folded; 3 when the cleaned query is the key (case kept) or the folded name; 2 when the name, one of its words or an extra word starts with it; 1 when the key, the name or an extra word holds it; 0 otherwise; markup is literal text
module: taskboard/keymap.py
examples: (TC-7007) `Q` row, `'Q'` → 3; `q` row, `'Q'` → 2 (`Quit` starts with `q`); so `search_more['Q']` lists `Q  New project` first
examples: (TC-7009) `p` row, `'pl\x00an'` → 2; `'[b]plan[/b]'` → 0 for every row

works_in
req: LLR-5901.3, LLR-5903.7
in: Key key
out: tuple[str, str] views_keys
func: NEW: the row's views and their keys, each joined (`A`; `A or B`; `A, B or C`) in the view keys' order 1…9, 0; the help line is `works in <views>`
module: taskboard/keymap.py
examples: (TC-7020) `esc Focus off` → (`Gantt, Kanban or Setup`, `3, 4 or 0`); `F` → (`Gantt or Kanban`, `3 or 4`) — `join_or`

refuse_view
req: LLR-5903.2
in: Key key
out: str message
func: NEW: `<name> works in <views> — press <keys> first.`
module: taskboard/keymap.py
examples: (TC-7015) `s` → `refuse_view.s` (`Sort works in Kanban — press 4 first.`); `d` → `refuse_view.d`

refuse_screen
req: LLR-5903.3
in: Key key
out: str message
func: NEW: `<name> works on the board — esc leaves this screen first.`
module: taskboard/keymap.py
examples: (TC-7016) `y` → `refuse_screen.y` (`Notices works on the board — esc leaves this screen first.`)

SeatCommands.discover
req: LLR-5901.1, LLR-5901.2, LLR-5901.3, LLR-5901.4, LLR-5901.5
in: (none)
out: Hits
func: NEW (`textual.command.Provider`): for `palette_rows(app.view_mode)`, one `DiscoveryHit` each — display `Text("<show>  <label>")` (plain pieces, no markup parser), help `works in <views>` for a view-scoped row, command `partial(app.palette_run, action)`; then Textual's own `get_system_commands(screen)` with `discover` set, sorted by title
module: taskboard/app.py
examples: (TC-7001) over the Plan → 75 seat rows in `palette.kanban.rows` order (the current view is the kanban), then `Keys`, `Maximize`, `Quit`, `Screenshot`, `Theme`
examples: (TC-7005) in the kanban → the tail `Keys`, `Quit`, `Screenshot`, `Theme`

SeatCommands.search
req: LLR-5902.1, LLR-5902.2, LLR-5902.4, LLR-5902.5, LLR-5902.6, LLR-5902.7, LLR-5902.8
in: str query
out: Hits
func: NEW: the query cleaned once; empty → every row as `discover` (score 1); else one `Hit` per row whose `palette_tier` > 0, score = the tier, yielded in discovery order (Textual sorts by score, stably); Textual's own commands matched by the same rule on their titles
module: taskboard/app.py
examples: (TC-7006) `avisos` in the flow → `search.flow.avisos` (`y  Notices`)
examples: (TC-7013) 10,000 `x` → no hit within 0.1 s

TaskboardApp.COMMANDS
req: LLR-5901.5
in: (none)
out: set
func: NEW class attribute: `{SeatCommands}` — Textual's system provider is replaced; its commands are re-listed by `SeatCommands` after the seat rows, so the order is one provider's
module: taskboard/app.py
examples: (TC-7005) `ctrl+p` in the kanban → no command listed twice but `Quit` (the seat's `q  Quit` and Textual's `Quit`, the same app action)

TaskboardApp.palette_run
req: LLR-5903.1, LLR-5903.2, LLR-5903.3, LLR-5903.4, LLR-5903.5, LLR-5903.6
in: str action
out: None
func: NEW (replaces `_on_palette_run`): pop every `HelpModal` and `HelpScreen` on top; on the main screen alone — the row view-scoped and not live in `view_mode` → `notify(refuse_view(key), title="Palette", severity="warning", markup=False)`, else `run_action(action)`; over another screen — `check_action(name)` true and `name` a screen key (`quit`, `agenda_all`, `people_directory`, `marks_manager`, `added_list`, `capture`) → `run_action(action)`, else `notify(refuse_screen(key), …)`; Textual's own commands run their callbacks as Textual does
module: taskboard/app.py
modify: [Data: TaskboardApp.screen_stack] (replace)
examples: (TC-7015) the gantt, `s  Sort` → notice `(warning, Palette, refuse_view.s)`, nothing else changes
examples: (TC-7016) the Plan, `y  Notices` → `refuse_screen.y`; the New project form, `p  Plan` → `refuse_screen.p`
examples: (TC-7017) the Plan, `A  All boards` → the agenda of every board on top (`gate_screens.plan.runs`)
examples: (TC-7018) the kanban, `?`, `?`, `s  Sort` → the stack is the main screen alone, the sort changed

TaskboardApp.check_action
req: LLR-5906.2, LLR-5906.3
in: str action; tuple parameters
out: bool? allowed
func: CHANGED: `command_palette` (now a seat action) is allowed wherever the held screens allow `quit` — the home, the agenda, the people directory, the marks manager, the added list, the capture pad, the Plan — and over modals; the one-line strip still holds it
module: taskboard/app.py
examples: (TC-7029) the home, `ctrl+p` → the palette opens
examples: (TC-7030) the kanban, `d`, `ctrl+p` → no palette, the strip keeps its text

HelpModal.action_palette
req: LLR-5904.1
in: (none)
out: None
func: CHANGED: `?` in the help calls `app.action_command_palette()` — the same palette as `ctrl+p`, over the help
module: taskboard/modals.py
examples: (TC-7022) the kanban, `?`, `?` → Textual's `CommandPalette` with `palette.kanban.rows`

HelpModal.compose
req: LLR-5909.1, LLR-5909.2, LLR-5909.3, LLR-5909.4, LLR-5909.5, LLR-5909.6
in: (none)
out: ComposeResult
func: CHANGED: the Legend and Example group and the Usage column are composed so they can stand side by side (Usage left, 48 cells) or stacked (Legend, Example, Usage, each at the content width W = box width − 7); the meaning `Label` takes its column's width and wraps at spaces; Legend lines stay `_HelpLine` (LLR-1104.1's clip)
module: taskboard/modals.py
examples: (TC-7040) kanban at 80×24 → stacked; the Legend lines `help.kanban@80x24.r0.legend` whole
examples: (TC-7041) kanban at 196×62 → side by side; the meaning in 2 rows `help.kanban@196x62.r0.meaning_rows`

HelpModal._fit_keys
req: LLR-5909.1, LLR-5909.6
in: (none)
out: None
func: CHANGED: on mount and resize also decides the layout: stacked while `W − 48` is less than the widest Legend line or the Example line (cells), side by side otherwise; then lays out the Keys band and the Global line at W as shipped
module: taskboard/modals.py
examples: (TC-7038) `help.*.r0.stacked`: 80×24 kanban, gantt, lanes, chains → stacked (right 21); 196×62, 194×29 kanban and gantt, 118×30 gantt → side by side (right 55–56)

_stage_cells
req: LLR-5907.1, LLR-5907.2, LLR-5907.3, LLR-5907.4, LLR-5907.5
in: GanttAxis ax; stage; str tone; date? today; str? state; str fill = "━"
out: list[tuple[str, str]]
func: CHANGED: a plan span whose start and end fall in one cell `a` inside a field of at least 2 cells draws `┣┫` at `a, a+1` (at `a−1, a` when `a` is the last cell), in the tone; an overrun runs from the cell after the form's `┫` through the closed day (`┅`, `┫` in `soon`), or turns the form's `┫` `soon` when the closed day's cell is not past it; the today column is blanked only when `a < tc ≤` the stage's own end (or overrun) cell; every other span and a one-cell field as shipped
module: taskboard/views.py
examples: (TC-7031) `bar_units.mid` → `........┣┫..........`; the Plan's `Lanzamiento 2` at 80×24 → `plan_80x24.typed.lanzamiento_after`
examples: (TC-7032) `bar_units.last_cell` → `..................┣┫`
examples: (TC-7033) `bar_units.overrun_far` → `........┣┫┅┅┫.......`; `overrun_next` → `┣┫` with the `┫` in `soon`
examples: (TC-7034) `bar_units.today_next_cell` → `.........┣┫.........`
examples: (TC-7035) `bar_units.sweep` → 3,891 spans not one cell, 0 differ from shipped

plan_widths
req: LLR-5908.1
in: int width
out: PlanWidths
func: CHANGED: under 100 columns the chip is 8 cells and the gantt field one cell less; from 100 as shipped
module: taskboard/plan_view.py
examples: (TC-7036) `plan_80x24.widths_tiers`: 80 → `[24, 8, 6, 39]`, 99 → `[24, 8, 6, 58]`, 100 → `[30, 9, 7, 51]`

line_row
req: LLR-5908.2
in: int line_no; PlanReading reading; GanttAxis ax; str hue; PlanWidths widths; date today; bool cursor
out: Text
func: unchanged code; with the 8-cell chip the deadline row reads `deadline` whole
module: taskboard/plan_view.py
examples: (TC-7037) at 80×24 → `plan_80x24.deadline.deadline_row_after`

## Entities

[Interface: KEYMAP seat]
desc: CHANGED: 76 rows — the new `Key("ctrl+p", "^p", "command_palette", "Palette", universal=True, priority=True, group="system", bar=False)` after `B Boards` (index 4); `Q`'s label `New project`; `y` with `words=("tray", "avisos")`. The palette's rows, help lines, search and refusals are generated from it (I-R0-1: R3's new key needs no palette code)
offers: (TC-7023) "^p Palette" → TaskboardApp.check_action
offers: (TC-7001) "every row but ^p" → SeatCommands.discover

[Outside: Textual CommandPalette]
desc: Textual 8.2.8's `ctrl+p` palette; its provider is now `SeatCommands` alone (`App.COMMANDS`); it sorts hits by score (stable), shows `No matches found` after 0.5 s with no hit, and calls the chosen hit's command after it closes

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: as in the baseline; `palette_run` pops the help screens before it decides

[I/O: README.md]
desc: CHANGED: the `## Keys` table gains the `ctrl+p` row of LLR-5905.5 after the `B` row

## Edges

[Interface: KEYMAP seat] ──▶ palette_rows
[Interface: KEYMAP seat] ──▶ global_keys
[Interface: KEYMAP seat] ──▶ app_bindings
palette_rows ──▶ SeatCommands.discover
palette_rows ──▶ SeatCommands.search
palette_tier ──▶ SeatCommands.search
works_in ──▶ SeatCommands.discover
works_in ──▶ refuse_view
SeatCommands.discover ──▶ [Outside: Textual CommandPalette]
SeatCommands.search ──▶ [Outside: Textual CommandPalette]
TaskboardApp.COMMANDS ──▶ [Outside: Textual CommandPalette]
[Outside: Textual CommandPalette] ──▶ TaskboardApp.palette_run
HelpModal.action_palette ──▶ [Outside: Textual CommandPalette]
TaskboardApp.palette_run ──▶ refuse_view
TaskboardApp.palette_run ──▶ refuse_screen
TaskboardApp.palette_run ──▶ TaskboardApp.check_action
HelpModal._fit_keys ──▶ HelpModal.compose
HelpModal.compose ──▶ global_keys
plan_widths ──▶ line_row
line_row ──▶ _stage_cells
