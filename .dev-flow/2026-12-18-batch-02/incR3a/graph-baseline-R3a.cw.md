# Code-Wire baseline — incR3a — the seats the postmortem view uses, as the code stands (d6d9681 + R2)

The code incR3a touches or reuses, as it stands before incR3a: `6c7221d` + R0a, R0b and R1
integrated at `d6d9681`, plus R2's engine integrated at `713f033` (`taskboard/postmortem.py`, with
`StageRow.size_end`, R-E3-B9-19). The key seat and its palette and `?` legend helpers, the screens
that hold the seat, the shared clock, the lens refusal, the Plan's opening rule (the precedent `r`
follows), the `H` export's write toast and `o` offer, the presentation's lane rule and its `?`
window (the precedent of the postmortem's), the `P` list, the report extraction `H` calls, R2's
compilation, and the stage gantt's axis, ground and ruler. No postmortem view exists; `r` is bound
to nothing. TODAY is Friday 2026-12-18. Every example is read from `incR3a/examples/examples.json`
or from the requirement it names. This is incR3's baseline less R3b's page (`render`, the
workspace page), plus `works_in`, `PresentKeys.lines`, `task_stage` and `compile_postmortem`
(incR3/e1-notes.md §6 holds the E2 extraction run on incR3's baseline).

`KEYMAP` is a tuple, not a function: it is the entity `[Interface: KEYMAP seat]`, never a node.

## Nodes

key_line
req: LLR-5973.5
in: list[tuple[str, str]] pairs; int? width = None
out: Text line
func: a screen's key line in the key bar's style (keys bold bright, words mut, three spaces between pairs); fitted to `width` by dropping words from the right, then keys
module: taskboard/keymap.py
examples: (TC-7423) the postmortem's pairs `constants.key_pairs` at width `194` → `frames.p-acme.196x62.key_line`; at `78` → `frames.p-acme.80x24.key_line` (every word but `?`'s kept)

global_keys
req: LLR-5972.5
in: str view
out: list[Key] keys
func: the live seat rows with `bar=False` in seat order (`^p Palette` first): what the `?` Global line lists for `view`
module: taskboard/keymap.py
examples: (TC-7417) view `kanban` → the rows of «Global  ^p Palette  o URL  i Images  p Plan  Q New project …» (no `r` today)

palette_rows
req: LLR-5972.2
in: str view; bool home = False
out: list[Key] rows
func: the `ctrl+p` palette's seat rows: every row but `^p`, the rows live in `view` first (universal first), then the rest, in seat order
module: taskboard/keymap.py
examples: (TC-7414) view `kanban` → `p` Plan among the live rows; no row on `r`

palette_tier
req: LLR-5972.2
in: Key key; str cleaned; str folded
out: int tier
func: 3 the key or the folded name; 2 a name word or an extra word starts with the query; 1 every query word held; 0 none — accents and case ignored
module: taskboard/keymap.py
examples: (TC-7414) the `y` row, query `bandeja` → `2`

works_in
req: LLR-5972.2, LLR-5972.4
in: Key key
out: tuple(str views, str keys)
func: the views a view-scoped row works in and their view keys, each joined in the view keys' order with `, ` and ` or `; ("", "") for a row live everywhere
module: taskboard/keymap.py
examples: (TC-7414) a row live in the gantt and the kanban → («Gantt or Kanban», «3 or 4»)

help_line
req: LLR-5972.2
in: Key key
out: str help
func: `works in <views>` from `works_in` for a view-scoped row, "" otherwise
module: taskboard/keymap.py
examples: (TC-7414) a row live in the gantt and the kanban → «works in Gantt or Kanban»

refuse_view
req: LLR-5972.4
in: Key key
out: str notice
func: the palette's notice for a row chosen where it is not live: `<label> works in <views> — press <keys> first.` from `works_in`
module: taskboard/keymap.py
examples: (TC-7416) a row live in the gantt and the kanban labelled Postmortem → «Postmortem works in Gantt or Kanban — press 3 or 4 first.»

refuse_screen
req: LLR-5982.8
in: Key key
out: str notice
func: the palette's notice for a row chosen over another screen: `<label> works on the board — esc leaves this screen first.`
module: taskboard/keymap.py
examples: (TC-7463) the `r` row → «Postmortem works on the board — esc leaves this screen first.» (`seat.palette_refuse_screen`)

global_lines
req: LLR-5972.5
in: list[str] entries; int width
out: list[str] lines
func: `Global  <show> <label>  …` packed into `width`, breaking only between entries; continuation rows indented under the first entry
module: taskboard/modals.py
examples: (TC-7417) the kanban's entries at width `103` → 3 rows (`seat.global_lines.kanban.103.before_rows`); at `69` → 4 rows

PresentKeys.lines
req: LLR-5982.9
in: (none)
out: Text lines
func: the presentation's `?` window, generated from `PRESENT_KEYS` by group: `PRESENTATION KEYS`, one `show label` line per row, `? / esc close`; the precedent of the postmortem's window
module: taskboard/modals.py
examples: (TC-7492) the presentation in the gantt → «PRESENTATION KEYS · view gantt» … «? / esc close»

TaskboardApp.check_action
req: LLR-5982.8
in: str action; tuple parameters
out: bool? allowed
func: releases the board's priority keys under a modal; `agenda_all`, `people_directory`, `marks_manager`, `added_list` and `capture` act whenever no ModalScreen is on the stack (an early return); after it, while `BoardsHome`, `AllBoardsAgenda`, `PeopleDirectory`, `MarksManager`, `AddedList`, `CaptureView` or `PlanView` is on the stack, no seat action but `quit` and `command_palette` acts; `cursor`, `hmove`, `toggle_presentation`, `boards`, `chain_toggle`, `task_move_board` refused over any pushed screen
module: taskboard/app.py
examples: (TC-7463) `PlanView` on the stack, action `kanban_sort` → `False`; action `quit` → `True`
examples: (TC-7463) a non-modal screen not in the list pushed over the main screen, action `agenda_all` → `True` (the gap R-E3-B9-20 closes for the postmortem)

TaskboardApp._tick
req: LLR-5973.5, LLR-5983.3
in: (none)
out: None
func: the app's one clock: updates the main ribbon and the top pushed screen's `Ribbon`; at a date change calls `PlanView.on_date_change` on each Plan on the stack and repaints the board once
module: taskboard/app.py
examples: (TC-7466) a date change with a `PlanView` on the stack → its `on_date_change(<new day>)` called once

TaskboardApp.action_plan
req: LLR-5970.1, LLR-5970.3, LLR-5970.5
in: (none)
out: None
func: `p`: the lens refusal first; the kanban only; the planned project (the focused one, else the selected card's); refuses with a project that has stages; pushes `PlanView`
module: taskboard/app.py
examples: (TC-7400) kanban, `F` on Portal Globex (no stages) → `PlanView` for it; the precedent `action_postmortem` follows (the project rule, the refusal titles, the lens)

TaskboardApp._board_wide_refusal
req: LLR-5970.5
in: str verb
out: bool refused
func: in a lens, notifies `<verb> works on one board — esc leaves the lens first.` titled the lens title, and returns True; False with no lens
module: taskboard/app.py
examples: (TC-7404) verb `Postmortem` with the `#` lens on → True and «Postmortem works on one board — esc leaves the lens first.» (`copy.lens`)

TaskboardApp.action_manage_projects
req: LLR-5971.1
in: (none)
out: None
func: `P`: the lens refusal, then pushes `ProjectPicker(board)`
module: taskboard/app.py
examples: (TC-7408) `P` from the agenda → `ProjectPicker` on top

TaskboardApp.palette_run
req: LLR-5972.3, LLR-5972.4, LLR-5982.8
in: str action
out: None
func: runs the palette's chosen seat row where its key acts: refuses a view-scoped row outside its views (`refuse_view`), any row but `q` over a text screen, any row not in `PALETTE_SCREEN_KEYS` over another screen (`refuse_screen`)
module: taskboard/app.py
examples: (TC-7416) the `r` row from the agenda → the notice `refuse_view`, nothing run
examples: (TC-7463) the `A` row over a non-modal pushed screen → `agenda_all` runs (it is in `PALETTE_SCREEN_KEYS`)

TaskboardApp._write_report
req: LLR-5982.5, LLR-5982.7
in: (Callable) ->list[Path] write; Path folder; int skipped = 0
out: Path? first
func: the `H` and `x` write toast: runs `write`; on `OSError`, or `UnicodeError` (a lone surrogate in a board string: nothing written, E5-B9-10), the notice «Report not (fully) written: <e>» and None; else the toast naming the files, the folder and «o opens it (10 s)», and the first path
module: taskboard/app.py
examples: (TC-7462) `write` raising `PermissionError` → None and the error notice

TaskboardApp._open_report
req: LLR-5982.6
in: Path path
out: None
func: opens a report the app wrote with the OS handler (`os.startfile` / `webbrowser.open`); a notice when it cannot
module: taskboard/app.py
examples: (TC-7461) a written path → the opener called once with it

PresentScreen._deck_lane
req: LLR-5982.5
in: (none)
out: tuple lane
func: the presented board as `report_html.extract` names it: `(registry id, name, colour, board)` for a registry board, `(None, label name, label colour, board)` for an unlisted one; reads no other board
module: taskboard/app.py
examples: (TC-7490) the fixture's registry board `dev` → `("dev", "Desarrollo", "sky", <board>)`

PresentScreen.action_open_export
req: LLR-5982.6
in: (none)
out: None
func: `o` on the presentation: opens the last export while the app's single-use offer is live (10 s), clears the offer; nothing otherwise
module: taskboard/app.py
modify: [Data: TaskboardApp._report_offer] (clear)
examples: (TC-7461) an offer 3 s old → `_open_report(<path>)` once, the offer None

ProjectPicker.compose
req: LLR-5971.4
in: (none)
out: ComposeResult widgets
func: the list's box: one title row «[b]Projects[/b]  —  e edit · x archive · d delete · m move to board · esc close» and the `OptionList`
module: taskboard/modals.py
examples: (TC-7411) at 196×62 → the one title row cut at the box's width («… m move to b»), `esc close` not visible

ProjectPicker._project_line
req: LLR-5971.5
in: Project p
out: Text line
func: `<name>  ·  <status>[  ·  archived]  ·  <n> task(s)` as Text pieces
module: taskboard/modals.py
examples: (TC-7412) Portal Acme → «Portal Acme  ·  completed  ·  12 tasks» (no `✓ r` today)

ProjectPicker._current
req: LLR-5971.1, LLR-5971.3
in: (none)
out: Project? project
func: the highlighted row's project, None with no highlight
module: taskboard/modals.py
examples: (TC-7410) the board with no project (the disabled row) → `None`

read
req: LLR-5970.6
in: str board_path; bool every_kind = False
out: tuple(list[dict] records, int skipped)
func: R1's history reader, never raises: with `every_kind=True` every valid record in R1's every-kind shapes; a file it cannot read gives `([], 1)`; at most the first 64 MiB
module: taskboard/history.py
examples: (TC-7405) an unreadable `history.jsonl` → `([], 1)`

board_calendar
req: LLR-5970.6
in: Board board
out: Calendar cal
func: the board's working-day calendar: Monday to Friday and the holidays of `settings["calendar"]` (default MX and US)
module: taskboard/models.py
examples: (TC-7405) R2's fixture board → the MX holidays (`calendar`)

staged_calendar
req: LLR-5981.3
in: Board board
out: tuple(tuple[str, ...] codes, tuple[date, ...] add, tuple[date, ...] drop)
func: the lenient read of `settings["calendar"]`: the country codes in `HOLIDAY_CODES` order, the added and dropped days
module: taskboard/models.py
examples: (TC-7453) R2's fixture board → codes `("MX",)`

task_stage
req: LLR-5975.4
in: Project? project; Task task
out: str? stage_id
func: the task's stage id today, read from `Task.stage` and cleaned; None for no stage, an unusable id, or an id that names no stage of `project`
module: taskboard/models.py
examples: (TC-7435) a fixture task with no stage → None (`variants.tally_today`)

compile_postmortem
req: LLR-5970.6, LLR-5975.3
in: Board board; list[dict] records; str project_id; Calendar cal; date today
out: Postmortem? pm
func: R2's pure engine (integrated at `713f033`): a frozen `Postmortem` with its `end_basis`, `summary`, sections and skipped counts, `StageRow.size_end` included; None for an unknown project; reads no file, no clock
module: taskboard/postmortem.py
examples: (TC-7434) R2's fixture, `p-acme` → stage `s1` size end `2026-09-18` (`r2_seam.size_end_check.rows`)

extract
req: LLR-5982.5
in: list boards; dict people; dict marks; date today; str? project = None
out: dict d
func: the one extraction behind both HTML reports: JSON-able facts of the loaded boards (all, or one project key), read-only
module: taskboard/report_html.py
examples: (TC-7490) R2's fixture lane, project `dev:p-acme` → a dict scoped to Portal Acme

write_reports
req: LLR-5982.5
in: dict d; tuple[str, ...] kinds; Path folder; date today
out: list[Path] paths
func: renders each kind (`workspace`, `deck`) from the dict and writes it into `folder`; a bad kind writes nothing
module: taskboard/report_html.py
examples: (TC-7490) Acme's project dict, kinds `("workspace",)` → one path `workspace-desarrollo-portal-acme-2026-12-18.html`

gantt_axis
req: LLR-5973.2, LLR-5973.3
in: int field_w; date today; date lo; date hi; date ctx
out: GanttAxis ax
func: the fitted window: the smallest days-per-cell of `GANTT_SCALES` that holds [lo, hi]; spare cells buy past context back to `ctx`; a week-per-cell window starts on a Monday; when even 7 days a cell cannot hold the span, it starts at `lo`
module: taskboard/views.py
examples: (TC-7421) field `101`, lo `2026-09-06`, hi `2026-12-13` → start `2026-09-06`, k `1`, w `101` (`frames.p-acme.196x62.axis`)

gantt_field_text
req: LLR-5973.7, LLR-5975.3
in: list[tuple[str, str]] cells; GanttAxis ax; frozenset[int] guides; frozenset[int] weekends = frozenset()
out: Text field
func: the gantt ground as Rich `Text` from pieces: the cells, the guides `┆`, the weekend shade, the today rule `╎`; `bold:<key>` tones
module: taskboard/views.py
examples: (TC-7438) `formats.roadblock` cells on `formats.axis` → `formats.roadblock.field`

gantt_ruler_texts
req: LLR-5973.4
in: GanttAxis ax; date today; dict[int, tuple[str, str]] marks
out: tuple(Text month, Text day)
func: the shipped month row and day row as Rich `Text`, with marks on the month row
module: taskboard/views.py
examples: (TC-7422) Acme's axis at 196×62, marks `▽` and `▼` → `frames.p-acme.196x62.ruler` less the label

fit
req: LLR-5981.5
in: str s; int width; str align = "left"
out: str cut
func: a string padded to `width` cells, or cut to `width − 1` on a glyph boundary plus `…`
module: taskboard/views.py
examples: (TC-7455) the hostile name at `40` → `hostile.name_head_cut`

_stage_cut
req: LLR-5981.5
in: str text; int width
out: str cut
func: the plain line of a stored string cut to at most `width` cells, unpadded
module: taskboard/views.py
examples: (TC-7455) «Bloqueo 0 [red]rojo[/red] …» at `23` → «Bloqueo 0 [red]rojo[/r…»

_plain_line
req: LLR-5981.4
in: str text
out: str line
func: a stored string as one plain line: control bytes removed, a tab and a newline as one space
module: taskboard/views.py
examples: (TC-7454) the hostile name → `hostile.name_plain`

board_chip_text
req: LLR-5974.1
in: tuple[str, str]? label
out: Text chip
func: ` <board name cut to 24> ` bold on the board's colour, then a space; empty without a label
module: taskboard/views.py
examples: (TC-7426) `("Desarrollo", "sky")` → « Desarrollo  » (`board_chip`)

## Entities

[Interface: KEYMAP seat]
desc: the one key seat (`keymap.KEYMAP`, rows of the NamedTuple `Key`): the app's BINDINGS, the key bar, the `?` Global line and the `ctrl+p` palette are generated from it; 76 rows at d6d9681, none on `r`; `Key` has no `also` field

[Data: App.screen_stack]
desc: the Textual screen stack; `check_action` reads it to let a pushed screen hold the seat

[Data: TaskboardApp._report_offer]
desc: the single-use `o` offer of the last report written by `H` or `x`: `(path, deadline)` or None

[I/O: history.jsonl]
desc: the board's action log beside its file (R1); read by `history.read`

[I/O: reports folder]
desc: `<board dir>/reports/`, where `H` and `x` write their HTML files

[Interface: ? help Global line]
desc: the `?` help's pinned row of the bar-less seat rows (`HelpModal._key_texts` → `global_keys` → `global_lines`)

## Edges

[Interface: KEYMAP seat] ──▶ global_keys
[Interface: KEYMAP seat] ──▶ palette_rows
[Interface: KEYMAP seat] ──▶ TaskboardApp.check_action
[Data: App.screen_stack] ──▶ TaskboardApp.check_action
[Data: App.screen_stack] ──▶ TaskboardApp._tick
global_keys ──▶ [Interface: ? help Global line]
global_lines ──▶ [Interface: ? help Global line]
help_line ──▶ works_in
refuse_view ──▶ works_in
TaskboardApp.action_manage_projects ──▶ ProjectPicker.compose
ProjectPicker.compose ──▶ ProjectPicker._project_line
TaskboardApp.palette_run ──▶ refuse_view
TaskboardApp.palette_run ──▶ refuse_screen
TaskboardApp.palette_run ──▶ TaskboardApp.check_action
TaskboardApp._write_report ──▶ [I/O: reports folder]
[Data: TaskboardApp._report_offer] ──▶ PresentScreen.action_open_export
PresentScreen.action_open_export ──▶ TaskboardApp._open_report
[I/O: history.jsonl] ──▶ read
