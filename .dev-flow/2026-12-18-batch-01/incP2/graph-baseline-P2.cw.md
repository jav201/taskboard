# Code-Wire baseline — incP2 — the Plan's seats as the code stands (c9fe665)

The code incP2 touches or reuses, as it stands before incP2: the key seat's `p` row and the key
line, the screens that hold the seat, the lens refusal, the shared clock, the quiet board
reader, the kanban's empty-board hints, and the stage gantt's one bar drawing with the shipped
axis, ground and ruler. No Plan and no `╍` fill exist today; `p` opens the new-project form.
(E3, R-E3-B8-1: the project-add path, the undo stack and the outcome seat moved to
`incP3/graph-baseline-P3.cw.md` with the keep; `board_lanes` left this baseline because the
Plan now reads other boards through `read_board_quiet`, R-E3-B8-8.) TODAY is Friday 2026-12-18 (`examples.json` `fixture.today`). Every example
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

TaskboardApp._board_wide_refusal
req: LLR-5840.5, LLR-5851.4
in: str verb
out: bool refused
func: in a lens, notifies `<verb> works on one board — esc leaves the lens first.` (warning, markup off, the lens title) and returns True; without a lens returns False
module: taskboard/app.py
examples: (TC-6804) verb `Plan` with the `#` lens on → `True`, notice `Plan works on one board — esc leaves the lens first.`
examples: (TC-6804) verb `Plan`, no lens → `False`, no notice

TaskboardApp._tick
req: LLR-5841.6
in: (none)
out: None
func: the one 1 s clock: updates the default screen's `#ribbon` (App queries resolve on the default screen), renews the presence marker every 30 ticks, re-renders at midnight
module: taskboard/app.py
examples: (TC-6810) a pushed screen with its own `Ribbon` → its clock is not updated by `_tick` (the gap P2's lines in `_tick` close, E3-P2-13; the Plan runs no interval of its own)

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

read_board_quiet
req: LLR-5844.2, LLR-5844.3, LLR-5844.8
in: Path path
out: tuple(Board? board, str state) read
func: another board read for the start notice WITHOUT any write: one `read_text`, `clean_strings(json.loads(...))`, each stored project through `Project.from_dict` into an unsaved `Board(projects, [], path)` — no tasks and no settings, so `models.board_calendar` gives it the default calendar; `file missing` / `file unreadable`; a path that is not a regular file is `file unreadable`, never opened
module: taskboard/app.py
examples: (TC-6871) a file whose settings are `quiet_calendar.stored_settings` → a board with `settings == {}`; its calendar holds `2027-02-01` as a holiday (`quiet_calendar.holiday_without_settings`)
examples: (TC-6828) a FIFO path → `(None, "file unreadable")`, never opened

_plain_line
req: LLR-5846.3
in: object text
out: str line
func: a stored string as one plain line: `models.strip_controls`, then a tab and a newline each read as one space (E3-G3-9)
module: taskboard/views.py
examples: (TC-6842) `plain_line.stored` (`Acme\nX\tY`) → `plain_line.painted` (`Acme X Y`)

render_swimlanes
req: LLR-5840.7
in: Board board; bool show_archived; str? selected_id; date? today
out: list lines
func: the kanban's swimlane layout; a board with no project draws `views_hints.before` (`  (no projects — press 'p' to add one)`)
module: taskboard/views.py
examples: (TC-6868) a board with no project → the hint row `views_hints.before`

_kanban_matrix
req: LLR-5840.7
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict line_map
out: list[str] lines
func: the kanban's matrix layout; a board with no project draws `views_hints.before`
module: taskboard/views.py
examples: (TC-6868) a board with no project, matrix layout → the hint row `views_hints.before`

## Entities

[Interface: KEYMAP seat]
desc: the one key declaration list (`keymap.KEYMAP`); `app_bindings()` generates `TaskboardApp.BINDINGS` from it; today the row `Key("p", "p", "add_project", "New proj", group="misc", bar=False)` and no row on `Q`
offers: (TC-6860) "p New proj" → TaskboardApp.action_add_project

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: Textual's stack; the main screen first; a pushed full screen (`CaptureView`, `AddedList` …) holds the seat through `check_action`

[I/O: other board files]
desc: every other active board's JSON; `read_board_quiet` reads one once with no write, `peek_board` (through `board_lanes`) reads it twice

## Edges

[Interface: KEYMAP seat] ──▶ TaskboardApp.action_add_project
[Data: TaskboardApp.screen_stack] ──▶ TaskboardApp.check_action
[I/O: other board files] ──▶ read_board_quiet
TaskboardApp._tick ──▶ [Data: TaskboardApp.screen_stack]
gantt_axis.out ──▶ _stage_cells.ax
_stage_cells.out ──▶ _gantt_field.cells
gantt_axis.out ──▶ gantt_month_row.ax
gantt_axis.out ──▶ gantt_day_row.ax
