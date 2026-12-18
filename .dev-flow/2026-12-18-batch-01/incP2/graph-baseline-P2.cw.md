# Code-Wire baseline — incP2 — the Plan's seats as the code stands (c9fe665)

The code incP2 touches or reuses, as it stands before incP2: the key seat's `p` row and the key
line, the app's project-add path, the screens that hold the seat, the undo stack, the outcome
seat, the lens refusal, the board readers, and the stage gantt's one bar drawing with the
shipped axis, ground and ruler. No Plan, no `Q` key and no `╍` fill exist today; `p` opens the
new-project form. TODAY is Friday 2026-12-18 (`examples.json` `fixture.today`). Every example
is read from `incP2/examples/examples.json` or from the requirement it names.

Extraction ruling (E2 step, not a gate; `e1-notes.md` §checks): incG1's and incG3's prototype
graphs were marked on a throwaway copy and extracted over `views.py`, `app.py` and `keymap.py`.
Of the nodes this baseline keeps, incG3's `_stage_cells` names its axis `axis` and its `today`
required; the code has `ax` and `today: date | None = None`. This baseline follows the code.
`KEYMAP` is a tuple, not a function: it is the entity `[Interface: KEYMAP seat]`, never a node.

## Nodes

key_line
req: LLR-5845.1
in: list[tuple[str, str]] pairs; int? width = None
out: Text line
func: a screen's key line in the key bar's style (keys bold bright, words mut, three spaces between pairs); fitted to `width` by dropping words from the right, then keys
module: taskboard/keymap.py
examples: (TC-6833) pairs `key_line.pairs` at width `78` → `ctrl+s Keep   esc Close · the draft waits   alt+1…6 Size   alt+0   alt+s   ↵` (`key_line.80x24`)

TaskboardApp.check_action
req: LLR-5845.6
in: str action; tuple parameters
out: bool? allowed
func: releases the board's priority arrows under a modal; while `BoardsHome`, `AllBoardsAgenda`, `PeopleDirectory`, `MarksManager`, `AddedList` or `CaptureView` is on the stack, no seat action but `quit` acts; `cursor`, `hmove`, `toggle_presentation`, `boards`, `chain_toggle`, `task_move_board` refused over any pushed screen
module: taskboard/app.py
examples: (TC-6838) `CaptureView` on the stack, action `cursor` → `False`; action `quit` → `True`
examples: (TC-6838) a plain `Screen` pushed over the main screen that is not in the list, action `kanban_sort` → `True` (the gap LLR-5845.6 closes for the Plan)

TaskboardApp.action_add_project
req: LLR-5851.1, LLR-5851.4
in: (none)
out: None
func: bound to `p` today; refuses in a lens with the board-wide message `New project`; pushes the new-project `ProjectModal` with the board's calendar hint and tags in use, its result to `_on_project_added`
module: taskboard/app.py
examples: (TC-6860) `p` in the kanban → `ProjectModal` (new) on top
examples: (TC-6863) `#` lens on → `New project works on one board — esc leaves the lens first.`, no form

TaskboardApp._on_project_added
req: LLR-5851.1
in: dict? data
out: None
func: builds the project from the form's payload (stages normalised), adds it with `Board.add_project` (one save), rolls back with `Could not save the board: <reason>` on `OSError`; no undo entry
module: taskboard/app.py
examples: (TC-6860) payload `{"name": "Nueva", "stages": []}` → a project `Nueva` appended, the board saved once

TaskboardApp._board_wide_refusal
req: LLR-5840.5, LLR-5851.4
in: str verb
out: bool refused
func: in a lens, notifies `<verb> works on one board — esc leaves the lens first.` (warning, markup off, the lens title) and returns True; without a lens returns False
module: taskboard/app.py
examples: (TC-6804) verb `Plan` with the `#` lens on → `True`, notice `Plan works on one board — esc leaves the lens first.`
examples: (TC-6804) verb `Plan`, no lens → `False`, no notice

TaskboardApp.action_undo
req: LLR-5850.2, LLR-5850.3, LLR-5850.4
in: (none)
out: None
func: pops the newest entry of the undo stack and restores it by its shape (`created`, `entry`, `milestones`, `migration`, `templates`, `project_order`, a task snapshot …); a stale entry is skipped with no write; a failed save rolls back, re-pushes the entry and warns through `fail_save`; no `plan` shape today
module: taskboard/app.py
modify: [Data: TaskboardApp._undo_stack] (replace)
examples: (TC-6858) stack top `{"templates": ["t1", "t2"]}` → tasks `t1`, `t2` removed, one save, outcome `Template insert undone — 2 tasks removed`

TaskboardApp._outcome
req: LLR-5848.4
in: str text; bool undo = True; str title = "Move"
out: None
func: the one outcome seat: passes `text` to `say_outcome`, which shows it on the status line with ` · u undo` when `undo`
module: taskboard/app.py
examples: (TC-6850) text `scenarios.deadline.outcome`, undo `True` → the status line `Portal Globex: 7 stages and 2 tasks planned · plan finish Fri Mar 26 · u undo`

TaskboardApp.say_outcome
req: LLR-5848.4, LLR-5850.4
in: str text; bool undo = True
out: None
func: shows one outcome on the default screen's `#statusline` (`StatusLine.show`), replacing the previous one; never a toast
module: taskboard/app.py
examples: (TC-6866) text `Plan undone — 7 stages and 2 tasks removed from Portal Globex`, undo `False` → the status line holds it with no ` · u undo`

TaskboardApp.action_view
req: LLR-5848.5
in: str mode
out: None
func: switches `view_mode` (leaving a lens first outside kanban/gantt; staging Setup), refreshes the key bar and the view
module: taskboard/app.py
examples: (TC-6851) mode `gantt` from the kanban → `view_mode` `gantt`

TaskboardApp._tick
req: LLR-5841.6
in: (none)
out: None
func: the one 1 s clock: updates the default screen's `#ribbon` (App queries resolve on the default screen), renews the presence marker every 30 ticks, re-renders at midnight
module: taskboard/app.py
examples: (TC-6810) a pushed screen with its own `Ribbon` → its clock is not updated by `_tick` (the reason the Plan runs its own 1 s interval)

board_lanes
req: LLR-5844.2, LLR-5844.3
in: TaskboardApp app
out: tuple(list lanes, list ids) lanes
func: every active board as `(name, colour, board | None, state)` and its registry id — the open board as the app holds it, every other read once (`peek_board`), `None` when its file is missing or unreadable
module: taskboard/app.py
examples: (TC-6828) a registry of `Desarrollo`, `Operación` and a board whose file raises `PermissionError` → three lanes, the third with board `None`

gantt_axis
req: LLR-5841.5
in: int field_w; date today; date lo; date hi; date ctx
out: GanttAxis ax
func: the fitted window: the smallest of `GANTT_SCALES` days per cell holding `[lo, hi]`, spare cells spent on past context back to `ctx`, a week window starting on a Monday
module: taskboard/views.py
examples: (TC-6809) field `142`, today `2026-12-18`, the `typed` plan's days less 1 and plus 2 → start `2026-12-17`, k `1`, w `142` (`axis.196x62`)

_stage_cells
req: LLR-5842.1, LLR-5842.9
in: GanttAxis ax; object stage; str tone; date? today = None; str? state = None
out: list[tuple(str, str)] cells
func: the stage gantt's one bar drawing: `┣` at the start cell, `━` through the plan end, `┫` there, in `tone`; the `┅` overrun to the closed day in `soon`; `◂`/`▸` at a window edge; the today column blank inside the span; no bar without both dates
module: taskboard/views.py
examples: (TC-6820) a stage `2027-01-01`→`2027-01-15` on `axis.196x62` → cells `15` to `29` hold `┣━━━━━━━━━━━━━┫` (`axis.196x62.rows.Diseño`)

_gantt_field
req: LLR-5842.1, LLR-5846.3
in: list[tuple(str, str)] cells; GanttAxis ax; frozenset guides; frozenset weekends = frozenset()
out: str markup
func: cells to Rich markup over the field's ground — lattice `·`, guide `┆`, today rule `╎` in the accent where a cell is blank, the weekend background on weekend cells
module: taskboard/views.py
examples: (TC-6812) the `Diseño` cells on `axis.196x62` → markup whose plain text holds `┣` at cell `15` and `╎` at cell `1`

gantt_month_row
req: LLR-5841.5
in: GanttAxis ax; date today; dict marks
out: list[str] cells
func: the month row as one markup string per cell: `┃` at each month's first cell, the marks (a goal's glyph, the Plan's `▼`), today's number in the accent, each band's month name in the first free run
module: taskboard/views.py
examples: (TC-6809) marks `{<cell of 2027-03-26>: ("▼", "bright")}` on the `deadline` axis → the cell holds `▼`

gantt_day_row
req: LLR-5841.5
in: GanttAxis ax; date today; object echo; bool shade_weekends = True; Calendar? cal = None
out: tuple(list cells, dict meta) row
func: the day row as one markup string per cell: day ticks at the cadence, the today rule or today's tick in the accent, guides, the weekend background
module: taskboard/views.py
examples: (TC-6809) `axis.196x62` with echo `None` → cell `1` holds the accent `╎` or today's tick `18`

board_chip_text
req: LLR-5843.1
in: tuple? label
out: Text chip
func: the open board's chip as a `Text` (no parser): ` <name cut to 24> ` bold on the board's colour, then a space; empty without a label
module: taskboard/views.py
examples: (TC-6821) label `("Desarrollo", "violet")` → plain ` Desarrollo  `

fit
req: LLR-5842.5, LLR-5846.3
in: str s; int width; str align = "left"
out: str cut
func: fits plain text to `width` cells (cell width, not codepoints): padded, or cut on a glyph boundary to `width − 1` cells plus `…`
module: taskboard/views.py
examples: (TC-6842) `日本語 🚀 Diseño` at width `10` → a string of cell width `10` ending in `…`

## Entities

[Interface: KEYMAP seat]
desc: the one key declaration list (`keymap.KEYMAP`); `app_bindings()` generates `TaskboardApp.BINDINGS` from it; today the row `Key("p", "p", "add_project", "New proj", group="misc", bar=False)` and no row on `Q`
offers: (TC-6860) "p New proj" → TaskboardApp.action_add_project

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: the session LIFO of pre-mutation entries; each shape restored by its branch of `action_undo`; no `plan` shape today

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: Textual's stack; the main screen first; a pushed full screen (`CaptureView`, `AddedList` …) holds the seat through `check_action`

[I/O: board file]
desc: the open board's JSON (`Board.save` writes it plainly, `Board.save_atomic` through `write_atomic`); `history.jsonl` beside it gets a birth line per `Board.add_task`

## Edges

[Interface: KEYMAP seat] ──▶ TaskboardApp.action_add_project
TaskboardApp.action_add_project ──▶ TaskboardApp._board_wide_refusal
TaskboardApp.action_add_project ──▶ TaskboardApp._on_project_added
TaskboardApp._on_project_added ──▶ [I/O: board file]
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
TaskboardApp.action_undo ──▶ [I/O: board file]
TaskboardApp._outcome ──▶ TaskboardApp.say_outcome
[Data: TaskboardApp.screen_stack] ──▶ TaskboardApp.check_action
gantt_axis.out ──▶ _stage_cells.ax
_stage_cells.out ──▶ _gantt_field.cells
gantt_axis.out ──▶ gantt_month_row.ax
gantt_axis.out ──▶ gantt_day_row.ax
