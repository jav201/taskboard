# Code-Wire baseline — incP0 — notices, the status line, the start notice and the keys as the code stands at `c9fe665`

The current code in incP0's slice: where a `notify` goes today (Textual's own toast box, the
app does not override it), the one status-line outcome seat, batch 7's start notice (incG4:
`_notify_followups`, `notice_lanes`, `read_board_quiet`, `followup_notice_lines`,
`toast_content_width`), the keys the tray will borrow while its panel is open (`cursor`,
`details`, `focus_exit`), the board switch and task jump a tray jump will reuse, the clock tick,
the repaint, and the key seat. Built from the code, and checked against the extraction of
batch 7's graphs over a throwaway marked copy (`e1-notes.md` § Extraction: four drift lines in
this slice, ruled). TODAY Friday 2026-12-18.

## Nodes

read_board_quiet
req: HLR-5806, LLR-5806.3, LLR-5806.4
in: Path path
out: tuple(Board? board, str state)
func: incG4's no-write read (`app.py:1026`): `file_state`-free; one `read_text`, `clean_strings(json.loads(...))`, each project through `Project.from_dict` into an unsaved `Board`; `FileNotFoundError` → `(None, "file missing")`, any other `OSError`, a decode, type or recursion error or a non-object → `(None, "file unreadable")`; a path that is not a regular file is never opened (LLR-5733.6); never seeds, saves, quarantines or creates a file
module: taskboard/app.py
examples: (AT-5806) `calidad.json` holding `{ not json` → `(None, "file unreadable")`; the missing `legal.json` → `(None, "file missing")`, no file created

notice_lanes
req: HLR-5806, LLR-5806.1, LLR-5806.4
in: TaskboardApp app
out: list[tuple[str, str, Board?, str]] lanes
func: incG4's lanes (`app.py:1063`): every active registry board in registry order — the open one as the app holds it behind any lens (`_real_board`), every other through `read_board_quiet` — then an unlisted `--open` board last
module: taskboard/app.py
examples: (AT-5806) the fixture → `Desarrollo` (held), `Comercial`, `Operación`, `Calidad` `file unreadable`, `Legal` `file missing`; every file byte-identical

toast_content_width
req: LLR-5803.3
in: TaskboardApp app; str severity = "warning"
out: int width
func: the cells one line of Textual's toast holds on the app's screen (`app.py:1082`, R-BE-2): the app's stylesheet plus Textual's `ToastRack`/`Toast` rules on a detached rack and toast, the rack's scrollbar and the toast's gutter taken off
module: taskboard/app.py
examples: (TC-6615) at 196 → `57`; at 80 → `36` (incG4 `toast.content_width`)

followup_notice_lines
req: HLR-5807, LLR-5807.2
in: list lanes; date today; int content_width
out: tuple(str title, str message, int count)
func: incG4's box text (`app.py:1112`): one `«<text>» · <@handle | no owner> · <N>d · <project>` line per roadblock without follow-up (at most 8, then `… +<K> more`), each missing/unreadable board's line, the footer `3 opens the gantt · # every board shows them all`, each line cut to `content_width`; the plural title; count 0 when none
module: taskboard/app.py
examples: (AT-5807) the fixture at 196 → title `3 roadblocks without follow-up`, count `3`, last line `3 opens the gantt · # every board shows them all`

TaskboardApp.__init__
req: HLR-5801, LLR-5801.6, LLR-5806.4
in: TaskboardApp self; str|Path? board_path = None; float team_sync_interval = 1800.0; Registry? registry = None
out: None
func: the board, registry, people, marks and inbox loads; the session view, undo, lens, stage-selection and report state; `_started_board = None`; `_followup_noticed = False` (incG4); no tray state
module: taskboard/app.py
examples: (AT-5801) a fresh app → `_followup_noticed` `False`; no attribute holds notices

TaskboardApp.compose
req: LLR-5809.1, LLR-5809.2
in: TaskboardApp self
out: ComposeResult widgets
func: yields `Viewport#viewport` holding `BoardView#board`, then `Vertical#statusbar` (3 rows: `Ribbon#ribbon`, `StatusLine#statusline`, `KeyBar#keybar`) docked at the bottom
module: taskboard/app.py
examples: (AT-5809) at 196×62 → `#viewport` 196×59, `#statusbar` 196×3 at row 59

TaskboardApp.check_action
req: LLR-5808.3
in: TaskboardApp self; str action; tuple parameters
out: bool? allowed
func: releases the seat keys to pushed screens (`cursor`, `hmove`, `toggle_presentation`, `boards`, `chain_toggle`, `task_move_board` refused when the stack holds more than one screen), keeps only `quit` behind the home and the full screens, refuses every seat action while a one-line strip is mounted, and gates `#`, `A`, `@`, `%`, `N`, `n`; no `tray` action exists
module: taskboard/app.py
examples: (AT-5808) `cursor` with `ProjectModal` pushed → `False`; `quit` behind the home → `True`

TaskboardApp._open_board
req: HLR-5807, LLR-5807.1
in: TaskboardApp self; bool at_mount = False
out: bool ok
func: the per-board start (`app.py:3500`), once per board key: migration, announcements, sweep, mount, presence, team, milestone offer, then `_notify_followups()` unless the boards home is on the stack, then `_started_board`
module: taskboard/app.py
examples: (AT-5807) a registry start through the home → no call until `enter`; then one call

TaskboardApp._notify_followups
req: HLR-5807, LLR-5807.1, LLR-5807.2, LLR-5807.3
in: TaskboardApp self
out: None
func: once per run (`_followup_noticed`): `followup_notice_lines(notice_lanes(self), date.today(), toast_content_width(self))`, and when the count is above 0 `self.notify(message, title=title, severity="warning", timeout=60, markup=False)` — Textual's box over the bottom right of the board
module: taskboard/app.py
examples: (AT-5807) the fixture → one toolkit notification titled `3 roadblocks without follow-up`, timeout 60, 6 message lines

TaskboardApp.switch_board
req: LLR-5812.1, LLR-5812.2, LLR-5813.1
in: TaskboardApp self; str bid
out: None
func: opens another registered board in place (`app.py:3565`): the same board leaves a lens and runs a pending start; `file_state` refuses a missing or unreadable file with the warning `<name>: its file is missing|cannot be read (<path>). Nothing was opened.` (title `Boards`); `Board.load`, reset of the per-board state, `_open_board()` with the rollback of a failed start
module: taskboard/app.py
examples: (LLR-5813.1) `Legal` with no file → the warning `Legal: its file is missing (<boards>/legal.json). Nothing was opened.`; the open board unchanged; no file created

TaskboardApp._tick
req: LLR-5806.4
in: TaskboardApp self
out: None
func: the one 1-s interval: `Ribbon.update_clock()`, the presence renewal every 30 ticks, and one `refresh_view()` when the date has changed since the last render
module: taskboard/app.py
examples: (TC-6635) the clock passing midnight into 2026-12-19 → one `refresh_view`

TaskboardApp.say_outcome
req: LLR-5801.2, LLR-5805.2
in: TaskboardApp self; str text; bool undo = True
out: None
func: the one status-line outcome seat (I-S3-1): `StatusLine.show(text, undo)` on `#statusline`; posts no toast and keeps nothing
module: taskboard/app.py
examples: (AT-5804) `]` on `Pruebas de carga` → the status line `Pruebas de carga moved to Integración · u undo`; nothing kept after the next outcome

TaskboardApp._outcome
req: LLR-5801.2
in: TaskboardApp self; str text; bool undo = True; str title = "Move"
out: None
func: the outcome callers' entry: `say_outcome(text, undo)`
module: taskboard/app.py
examples: (AT-5801) a stage move's outcome → `say_outcome("…", True)`

TaskboardApp.action_cursor
req: LLR-5811.1
in: TaskboardApp self; int delta
out: None
func: `↑`/`↓`/`k`/`j` (priority seat keys): moves the board's selection (the stage gantt's `stage_sel` in stage mode) in the view's order and repaints
module: taskboard/app.py
examples: (TC-6662) `↓` on the kanban → the next task is selected

TaskboardApp.action_details
req: LLR-5812.1, LLR-5812.2
in: TaskboardApp self
out: None
func: `↵`: opens the selected task's details (or the stage gantt's own enter behaviour)
module: taskboard/app.py
examples: (AT-5812) `↵` with a task selected → `TaskDetails` is pushed

TaskboardApp.action_focus_exit
req: LLR-5808.2
in: TaskboardApp self
out: None
func: `esc`: cancels setup; in kanban/gantt clears the search, then the focus, then leaves a lens; nothing in the other views
module: taskboard/app.py
examples: (TC-6644) `esc` with a focused project on the kanban → the focus is cleared

TaskboardApp.jump_to
req: LLR-5812.2, LLR-5813.3
in: TaskboardApp self; str task_id
out: None
func: the details view's link jump (`app.py:4970`): a missing task returns silently; an archived task with `v` off says `<title> is archived — v shows it` (title `Links`); otherwise clears focus and search, selects the task (and `stage_sel = ("task", id)`), repaints, and says `<title> is not drawn in this view` when the view does not draw it
module: taskboard/app.py
examples: (LLR-5812.2) `t-carga` → selected on Desarrollo; an unknown id → nothing happens and nothing is said

TaskboardApp.refresh_view
req: LLR-5806.5, LLR-5809.1
in: TaskboardApp self
out: None
func: the one board repaint: validates focus, resets `stage_sel` outside the stage mode, renders `render_view` at `#board`'s width and `#viewport`'s height into `#board`, healing a stage selection the frame no longer draws
module: taskboard/app.py
examples: (LLR-5809.1) at 196×62 → the board renders 196 wide

format_outcome
req: LLR-5804.3
in: str text; bool undo; int width
out: Text line
func: the status line's pure formatter (`ribbon.py:29`): controls removed, tab/newline as a space, cut in cells to `width`, the ` · u undo` suffix whole when `undo`; markup-inert `Text`, `ink` and `mut`
module: taskboard/ribbon.py
examples: (AT-5804) `("Pruebas de carga moved to Integración", True, 194)` → `Pruebas de carga moved to Integración · u undo`

Ribbon.update_clock
req: LLR-5803.3, LLR-5803.7
in: Ribbon self; datetime? now = None
out: str markup
func: the clock row: ` HH:MM:SS · Ddd DD Mon YYYY · Wnn · <city> HH:MM · <city> HH:MM ` (bold bright time, ink date, mut week and names, hd city times, frame separators), updated every second
module: taskboard/ribbon.py
examples: (TC-6615) frozen at 12:34:56 → plain `clock.plain` (71 cells; 72 with the padding)

StatusLine._paint
req: LLR-5804.1, LLR-5804.3
in: StatusLine self
out: None
func: `update(format_outcome(text, undo, content width))`: the outcome only, the row blank with no outcome
module: taskboard/ribbon.py
examples: (AT-5804) no outcome → a blank row of 194 cells at 196

StatusLine.show
req: LLR-5801.2
in: StatusLine self; str text; bool undo = True
out: None
func: stores the outcome and repaints
module: taskboard/ribbon.py
examples: (AT-5804) `show("x", True)` → `x · u undo`

KEYMAP
req: LLR-5808.4
in: none
out: tuple(Key) keys
func: the one key seat (`keymap.py:55`): 73 rows; no row binds `y` and no action is `tray`; palette-only globals carry `bar=False` (`R`, `A`, `N`, `n`, `@`, `%`, `I`, `S`, …)
module: taskboard/keymap.py
examples: (TC-6646) `keys.keymap_len_before` → `73`; `keys.y_free_in_keymap` → `true`

app_bindings
req: LLR-5808.3, LLR-5808.4
in: none
out: list[Binding] bindings
func: the app's `BINDINGS`, one `Binding(keys, action, label, priority)` per `KEYMAP` row
module: taskboard/keymap.py
examples: (TC-6646) `len(TaskboardApp.BINDINGS) == len(KEYMAP)`

## Entities

[Data: TaskboardApp._followup_noticed]
in: bool
desc: incG4's once-per-run flag; False at construction, True at the first `_notify_followups`

[Data: Toolkit notification list]
in: Notifications
desc: Textual's `App._notifications`, filled by `App.notify` → `Notify` → `_on_notify`; each screen's `ToastRack` mounts a `Toast` box per live notification (60 wide, 50% at most, padding 1, bottom right, one row above the bottom); 361 test reads use it

[Outside: Textual App.notify]
desc: Textual 8.2.8 `App.notify(message, *, title, severity, timeout, markup)`; `Widget.notify` forwards to it, so the 37 calls in `modals.py` reach the app's method

[I/O: Board files]
desc: every active board's file; the start notice reads the others through `read_board_quiet` only

[Outside: key enter]
desc: `enter` → the seat's `details`

[Outside: key escape]
desc: `escape` → the seat's `focus_exit`

[Outside: keys up down j k]
desc: priority seat keys → `cursor(±1)`

## Edges

TaskboardApp._open_board ──▶ TaskboardApp._notify_followups
TaskboardApp._notify_followups ──▶ notice_lanes
TaskboardApp._notify_followups ──▶ followup_notice_lines
TaskboardApp._notify_followups ──▶ toast_content_width
TaskboardApp._notify_followups ──▶ [Outside: Textual App.notify]
TaskboardApp._notify_followups ──▶ [Data: TaskboardApp._followup_noticed]
[Data: TaskboardApp._followup_noticed] ──▶ TaskboardApp._notify_followups
TaskboardApp.__init__ ──▶ [Data: TaskboardApp._followup_noticed]
[Outside: Textual App.notify] ──▶ [Data: Toolkit notification list]
notice_lanes ──▶ read_board_quiet
[I/O: Board files] ──▶ read_board_quiet
TaskboardApp.switch_board ──▶ TaskboardApp._open_board
TaskboardApp._outcome ──▶ TaskboardApp.say_outcome
TaskboardApp.say_outcome ──▶ StatusLine.show
StatusLine.show ──▶ StatusLine._paint
StatusLine._paint ──▶ format_outcome
TaskboardApp._tick ──▶ Ribbon.update_clock
TaskboardApp._tick ──▶ TaskboardApp.refresh_view
TaskboardApp.action_cursor ──▶ TaskboardApp.refresh_view
TaskboardApp.jump_to ──▶ TaskboardApp.refresh_view
KEYMAP ──▶ app_bindings
[Outside: key enter] ──▶ TaskboardApp.action_details
[Outside: key escape] ──▶ TaskboardApp.action_focus_exit
[Outside: keys up down j k] ──▶ TaskboardApp.action_cursor
