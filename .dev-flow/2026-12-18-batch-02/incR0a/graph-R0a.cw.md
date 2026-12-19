# Code-Wire prototype — incR0a (keymap.py, app.py, modals.py) — one palette on `ctrl+p`, the legends

Only the differences from `graph-baseline-R0a.cw.md`, plus the new nodes the slice adds. Split
from `incR0/graph-R0.cw.md` at E3 (R-E3-B9-1); the E3 rulings are visible in `palette_tier`
(accents, several words: E3-R0-5), `SeatCommands.discover`/`.search` (Textual's commands but
`Quit`, `Maximize`, `Minimize`, ranked after the seat: E3-R0-12; the help escaped: E3-R0-9; no
`B` over the home: E3-R0-20) and `TaskboardApp.palette_run` (over the capture pad and the Plan
only `q`: E3-R0-6, R-E3-B9-2). TODAY Friday 2026-12-18. Every value is read from
`incR0a/examples/examples.json` (the mirror of R0a's rules in `compute_examples.py`) or
`incR0/audit/audit.json`. Textual's palette is reached only through
`[Outside: Textual CommandPalette]`.

Removed from the baseline (no node here, no code after): `palette_commands` (replaced by
`palette_rows`), `CommandPalette.on_input_changed`, `CommandPalette.action_run` (the whole
`modals.CommandPalette` and its `#palette-input` rules, R-E1-R0-2, R-OWN-9-1) and
`TaskboardApp._on_palette_run` (replaced by `TaskboardApp.palette_run`). Unchanged and kept for
the gate's evidence: `models._fold`, `TaskboardApp.open_on_board`, `CaptureView.on_unmount`,
`TaskboardApp.action_quit`, `key_bar_plain`.

## Nodes

Key
req: LLR-5902.3
in: str keys; str show; str action; str label; bool universal = False; bool priority = False; tuple? views = None; bool primary = False; str group = "misc"; bool bar = True; tuple words = ()
out: Key
func: CHANGED: one seat row; `words` are extra search words, English or Spanish, matched and never painted
module: taskboard/keymap.py
examples: (TC-7008) the `y` row → `words` `seat_r0a.y_words` (`tray`, `avisos`, `bandeja`); the 17 rows with words → `seat_r0a.words`
examples: (TC-7059) `⇥` → `tab`, `↵` → `enter`, `esc` → `escape` (`search_keynames_first`)

app_bindings
req: LLR-5905.1
in: (none)
out: list[Binding]
func: CHANGED (by the seat only): the `^p` row gives the priority binding `ctrl+p` → `command_palette`, so Textual adds none of its own
module: taskboard/keymap.py
examples: (TC-7023) → 76 bindings (`seat_r0a.rows`), exactly one on `command_palette`, priority, key `ctrl+p`

global_keys
req: LLR-5905.2
in: str view
out: list[Key]
func: unchanged code; through the seat it now starts with `^p Palette` and reads `Q New project`
module: taskboard/keymap.py
examples: (TC-7024) `kanban` → `global.kanban.r0a` (17 entries); at content width 69 → `global.kanban.rows_r0a.69` (4 rows)

palette_rows
req: LLR-5901.1, LLR-5901.4, LLR-5901.7
in: str view; bool home = False
out: list[Key]
func: NEW: every seat row but `^p` and, over the boards home, `B`; the rows live in `view` first (universal first, then seat order), then the others in seat order
module: taskboard/keymap.py
examples: (TC-7004) `kanban` → `palette.kanban.rows` (75; first `?  Map`); `gantt` → `palette.gantt.rows` (ends `… s  Sort, g  Group, z  Collapse, K  Proj↑, J  Proj↓, ⇥  Layout, ,  Save chain tpl, ␣  Toggle, ^s  Save`)
examples: (TC-7054) `("kanban", home=True)` → `palette.home.rows` (74, no `B  Boards`)

palette_tier
req: LLR-5902.1, LLR-5902.2, LLR-5902.4, LLR-5902.5, LLR-5902.6, LLR-5902.9, LLR-5902.10
in: Key key; str cleaned; str folded
out: int tier
func: NEW: the caller cleans the query once (`models.strip_controls`, whitespace trimmed and collapsed) and folds it once (`models._fold`'s rule, then `casefold`); the key, the name and each extra word are folded the same way; 3 when the cleaned query is the key (case kept) or the folded query is the folded name; 2 when the folded name, one of its words, an extra word or one of its words starts with it; 1 when every word of the folded query is held by the key, the name or an extra word, in any order; 0 otherwise; markup is literal text
module: taskboard/keymap.py
examples: (TC-7007) `Q` row, `'Q'` → 3; `q` row, `'Q'` → 2 (`Quit` starts with `q`); `5` row, `'q'` → 1 (its word `enfoque`); so `search_more['Q']` lists `Q  New project`, `q  Quit`, `5  Focus`
examples: (TC-7056) `8` row, `reunion` → 2 (its word `reunión` folds to `reunion`); casefold alone → 0 (`search_es_casefold_only`)
examples: (TC-7057) `Q` row, `proyecto nuevo` → 1 (both words held by `nuevo proyecto`)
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
examples: (TC-7016) `y` → `refuse_screen.y` (`Notices works on the board — esc leaves this screen first.`); `A` over the capture pad → `refuse_screen.A`

SeatCommands.discover
req: LLR-5901.1, LLR-5901.2, LLR-5901.3, LLR-5901.4, LLR-5901.5, LLR-5901.7, LLR-5901.8
in: (none)
out: Hits
func: NEW (`textual.command.Provider`): for `palette_rows(app.view_mode, home=<the boards home on top>)`, one `DiscoveryHit` each — display `Text("<show>  <label>")` (plain pieces, no markup parser), help `textual.markup.escape("works in <views>")` for a view-scoped row, command `partial(app.palette_run, action)`; then Textual's own `get_system_commands(screen)` but `Quit`, `Maximize` and `Minimize`, sorted by title
module: taskboard/app.py
examples: (TC-7001) over the Plan → 75 seat rows in `palette.kanban.rows` order (the current view is the kanban), then `Keys`, `Screenshot`, `Theme` (`gate_screens.plan.textual_listed`; Textual offered `Maximize` too, `.textual_offered`)
examples: (TC-7055) a help line holding `[b]Kanban[/b]` → painted as written (`help_markup.painted_escaped`)

SeatCommands.search
req: LLR-5901.6, LLR-5902.1, LLR-5902.2, LLR-5902.4, LLR-5902.5, LLR-5902.6, LLR-5902.7, LLR-5902.8, LLR-5902.9, LLR-5902.10
in: str query
out: Hits
func: NEW: the query cleaned and folded once; empty → every row as `discover` (score 1); else one `Hit` per seat row whose `palette_tier` > 0, then one per listed Textual command by the same tiers on its title, score = the tier, yielded seat first (Textual sorts by score, stably, so a seat row leads its tier)
module: taskboard/app.py
examples: (TC-7006) `avisos` and `bandeja` in the flow → `search.flow.avisos`, `search.flow.bandeja` (`y  Notices`)
examples: (TC-7053) `s` → `Screenshot` at `search_s_screenshot_index` (10), after the last tier-2 seat row (9); `quit` → `q  Quit` alone
examples: (TC-7013) 10,000 `x` → no hit within 0.1 s (`search_timing_mirror_s`)

TaskboardApp.COMMANDS
req: LLR-5901.5
in: (none)
out: set
func: NEW class attribute: `{SeatCommands}` — Textual's system provider is replaced; its commands but `Quit`, `Maximize`, `Minimize` are re-listed by `SeatCommands` after the seat rows, so the order is one provider's and no command is listed twice
module: taskboard/app.py
examples: (TC-7005) `ctrl+p` in the kanban → the tail `Keys`, `Screenshot`, `Theme` (`textual_listed`)

TaskboardApp.palette_run
req: LLR-5903.1, LLR-5903.2, LLR-5903.3, LLR-5903.4, LLR-5903.5, LLR-5903.6
in: str action
out: None
func: NEW (replaces `_on_palette_run`): pop every `HelpModal` and `HelpScreen` on top; on the main screen alone — the row view-scoped and not live in `view_mode` → `notify(refuse_view(key), title="Palette", severity="warning", markup=False)`, else `run_action(action)`; a text screen (`CaptureView`, `PlanView`) on the stack → `quit` runs (`action_quit` asks its question), every other row `notify(refuse_screen(key), …)`; over any other screen — `check_action(name)` true and `name` a screen key (`quit`, `agenda_all`, `people_directory`, `marks_manager`, `added_list`, `capture`) → `run_action(action)`, else `notify(refuse_screen(key), …)`; Textual's own commands run their callbacks as Textual does
module: taskboard/app.py
modify: [Data: TaskboardApp.screen_stack] (replace)
examples: (TC-7015) the gantt, `s  Sort` → notice `(warning, Palette, refuse_view.s)`, nothing else changes
examples: (TC-7016) the Plan, `y  Notices` → `refuse_screen.y`; the New project form, `p  Plan` → `refuse_screen.p`
examples: (TC-7017) the capture pad, `A  All boards` → `refuse_screen.A`, the pad stays (`gate_screens.capture.runs` = `q  Quit`); the home, `A  All boards` → the agenda (`gate_screens.home.runs`)
examples: (TC-7018) the kanban, `?`, `?`, `s  Sort` → the stack is the main screen alone, the sort changed

TaskboardApp.check_action
req: LLR-5906.2, LLR-5906.3
in: str action; tuple parameters
out: bool? allowed
func: CHANGED: `command_palette` (now a seat action) is allowed wherever the held screens allow `quit` — the home, the agenda, the people directory, the marks manager, the added list, the capture pad, the Plan — and over modals; the one-line strip still holds it
module: taskboard/app.py
examples: (TC-7029) the home, `ctrl+p` → the palette opens; so do the presentation and the tag picker (22 contexts)
examples: (TC-7030) the kanban, `d`, `ctrl+p` → no palette, the strip keeps its text

TaskboardApp.action_quit
req: LLR-5903.4
in: (none)
out: None
func: unchanged; the only board command the palette runs over a text screen
module: taskboard/app.py
examples: (TC-7017) the Plan, `q  Quit` → the shipped quit question while a draft waits

models._fold
req: LLR-5902.9
in: str text
out: str
func: unchanged; its rule (NFKD, combining marks dropped, lower-cased) folds the query, the names and the extra words, then `casefold`
module: taskboard/models.py
examples: (TC-7056) `REUNIÓN` → `reunion`; `configuración` → `configuracion` (`search_es_first`)

HelpModal.action_palette
req: LLR-5904.1
in: (none)
out: None
func: CHANGED: `?` in the help calls `app.action_command_palette()` — the same palette as `ctrl+p`, over the help
module: taskboard/modals.py
examples: (TC-7022) the kanban, `?`, `?` → Textual's `CommandPalette` with `palette.kanban.rows`

## Entities

[Interface: KEYMAP seat]
desc: CHANGED: 76 rows — the new `Key("ctrl+p", "^p", "command_palette", "Palette", universal=True, priority=True, group="system", bar=False)` after `B Boards` (index 4); `Q`'s label `New project`; 17 rows with `words` (`seat_r0a.words`). The palette's rows, help lines, search and refusals are generated from it (I-R0-1: R3's new key, its words included, needs no palette code)
offers: (TC-7023) "^p Palette" → TaskboardApp.check_action
offers: (TC-7001) "every row but ^p" → SeatCommands.discover

[Outside: Textual CommandPalette]
desc: Textual 8.2.8's `ctrl+p` palette; its provider is now `SeatCommands` alone (`App.COMMANDS`); it strips the query, sorts hits by score (stable), reads a hit's help line as markup (`command.py:1129`), shows `No matches found` after 0.5 s with no hit, and calls the chosen hit's command after it closes

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: as in the baseline; `palette_run` pops the help screens before it decides, and reads it for a text screen

[I/O: README.md]
desc: CHANGED: the `## Keys` table gains the `ctrl+p` row of LLR-5905.5 after the `B` row («by its key, its name or a Spanish word»)

## Edges

[Interface: KEYMAP seat] ──▶ palette_rows
[Interface: KEYMAP seat] ──▶ global_keys
[Interface: KEYMAP seat] ──▶ app_bindings
palette_rows ──▶ SeatCommands.discover
palette_rows ──▶ SeatCommands.search
palette_tier ──▶ SeatCommands.search
models._fold ──▶ palette_tier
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
TaskboardApp.palette_run ──▶ TaskboardApp.action_quit
