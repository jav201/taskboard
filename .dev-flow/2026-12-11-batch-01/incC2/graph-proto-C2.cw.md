# Code-Wire prototype — incC2 — the counters setting (batch 2026-12-11-batch-01)

Only the differences from `graph-baseline-C2.cw.md`. TODAY Friday 2026-12-11; every token is read from `examples/examples.json` (computed by `examples/compute_examples.py`, `holidays` 0.110). Each counter site writes the unit suffix `wd` (a working-day mode) or `d` (calendar) from `counter_mode(board)` and the count from `counter_days`; the edges below show the count path. US-5402 and HLR-5411..5416 are covered by their LLRs; AT-5411..5414 appear as example sources.

## Nodes

counter_mode
req: LLR-5411.1, LLR-5411.2, LLR-5411.3
in: Board board
out: str mode
func: NEW (I-C2-1): the lenient reader of `settings["calendar"]["counters"]` — `calendar`, `workdays` or `workdays_holidays`; a missing, unknown or non-string value, or a non-mapping `calendar`, reads `calendar`
module: taskboard/models.py
examples: (TC-5541) `"workdays_holidays"` → `workdays_holidays`; (TC-5542) `"calendar": 5` → `calendar`; (TC-5543) `"weekdays"` → `calendar`

counter_days
req: LLR-5413.2, LLR-5413.3, LLR-5415.1, LLR-5415.2, LLR-5416.1, LLR-5416.2, LLR-5414.5
in: date a; date b; Board board; Task task = None; * str project_id = None
out: int count
func: NEW (I-C2-2): the gap rule. Calendar mode: `(b - a).days`. A working-day mode: `workdays_between(last_workday_on_or_before(a, cal), last_workday_on_or_before(b, cal), cal)` with `cal = Calendar()` for `workdays` and `cal = task_calendar(board, task)` when a task is given else `project_calendar(board, project_id)` for `workdays_holidays`; the count equals the day-by-day reference and the far range 2026-12-11 → 2028-12-11 uses at most 60 day checks, so the perf floor holds with `workdays_holidays`. The ONLY counting path — the excluded seats (axis/ruler labels, urgency, home `opened … ago`, plan-finish, reports/exports) never call it
module: taskboard/models.py
examples: (TC-5562) due 2026-12-14, workdays → `1`; (TC-5562) due 2026-12-12, workdays → `0`; (TC-5563) age stamp 2026-12-04 → today, workdays → `5`; (TC-5581) due 2026-12-25, workdays → `10`; (TC-5582) due 2026-12-25, workdays_holidays → `9`; (TC-5582) due 2027-01-01, workdays_holidays → `13`; (AT-5413) due 2026-12-25 → `9` and due 2027-01-01 → `13`, workdays_holidays; (TC-5591) 2026-12-11 → 2028-12-11, workdays_holidays → `491` in ≤ 60 day checks; (TC-5592) workdays_holidays with a far due 2028-12-11 → the perf floor holds; (TC-5575) excluded seats never call it → urgency of due 2026-12-14 stays `week`, home `opened 3d ago` stays `3d ago`, a report `in 14d` stays `14d`

reldue_token
req: LLR-5413.1, LLR-5413.2, LLR-5413.4, LLR-5414.1, LLR-5414.4
in: Task task; date today; Board board; bool include_done = False
out: tuple[str text, str tone]
func: CHANGED: `n = counter_days(today, due, board, task)`; n == 0 paints `today`; else the signed count with the unit — the calendar mode stays byte-identical, a working-day mode writes `wd`
module: taskboard/views.py
examples: (TC-5561) due 2026-12-14, calendar → `+3d`; (TC-5562) due 2026-12-14, workdays → `+1wd`; (TC-5562) due 2026-12-12, workdays → `today`; (TC-5574) due 2026-12-11, every unit → `today`; (TC-5564) no due → ``; (AT-5412) due 2026-12-12 → `today` and due 2026-12-14 → `+1wd`, workdays; (AT-5414) due 2026-12-14 → `+3d`, calendar

date_chip
req: LLR-5413.1, LLR-5413.2, LLR-5414.1, LLR-5414.4
in: Task task; date today; Board board
out: tuple[str text, str tone]
func: CHANGED: the due chip counts `counter_days(today, due, board, task)` — `Dec 14 +1wd` / `Dec 11 today`; the focus `start …` text is a literal date and stays (R-E1-21); done / no-due keep today's form
module: taskboard/views.py
examples: (TC-5571) due 2026-12-14, workdays → `Dec 14 +1wd`; (TC-5561) due 2026-12-14, calendar → `Dec 14 +3d`

card_cell
req: LLR-5413.3, LLR-5414.3
in: Task task; Board board; int wc; bool selected; date? today = None
out: str row
func: CHANGED: the age token `·Nd` becomes `·Nwd` via `counter_days(stamp, today, board, task)`, never negative; an unknown stamp keeps no token
module: taskboard/views.py
examples: (TC-5563) stamp 2026-12-04, workdays → `·5wd`; (TC-5561) stamp 2026-12-04, calendar → `·7d`; (AT-5412) stamp 2026-12-04, workdays → `·5wd`

_due_fact
req: LLR-5413.1, LLR-5413.2, LLR-5414.1
in: date d; date today; Board board; str project_id
out: tuple[str text, str tone]
func: CHANGED: gains `board` + `project_id`; `n = counter_days(today, d, board, project_id=project_id)` for the project's due; `due +Nwd` / `Nwd late` / `due today`
module: taskboard/views.py
examples: (TC-5571) due 2026-12-14, workdays → `due +1wd`; due 2026-12-04, workdays → `5wd late`

band_milestone_facts
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: list[tuple[str, Task]] items; int room; str color; date today; Board board
out: list[tuple] facts
func: CHANGED: each milestone's `n = counter_days(today, due, board, t)` — ` · Nwd late` / ` · in Nwd` / ` · today`
module: taskboard/views.py
examples: (TC-5572) late 2026-12-04, workdays → ` · 5wd late`; ahead 2026-12-14, workdays → ` · in 1wd`

_chainmap_tile
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: _ChainmapCanvas cv; Board board; Task t; int rr; int x; int tile_w; bool is_sel; bool is_crit; date today; bool wide
out: bool is_sel
func: CHANGED: the late meta `▲Nd` → `▲Nwd` via `counter_days(today, due, board, t)`
module: taskboard/views.py
examples: (TC-5572) due 2026-12-04, workdays → `▲5wd`

_chainmap_open_tile
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: _ChainmapCanvas cv; Board board; Task t; int rr; int x; int w; bool is_sel; date today; bool wide
out: bool is_sel
func: CHANGED: the late meta `▲Nd` → `▲Nwd` via `counter_days(today, due, board, t)`
module: taskboard/views.py
examples: (TC-5572) due 2026-12-04, workdays → `▲5wd`

gantt_due_chip
req: LLR-5413.1, LLR-5413.2, LLR-5414.2, LLR-5414.4
in: str? due_iso; date today; int width; Board board; Task task = None; * str project_id = None
out: str chip
func: CHANGED: gains `board`; `task=None, *, project_id=None` (the span row's project due passes `project_id`); `▲Nd` → `▲Nwd` via `counter_days(today, due, board, task, project_id=project_id)`; `today`, `Dec 14`, `no due` unchanged
module: taskboard/views.py
examples: (TC-5572) due 2026-12-04, workdays → `▲5wd`; (TC-5574) due 2026-12-11 → `today`

gantt_milestone_chip
req: LLR-5413.1, LLR-5413.2, LLR-5414.2, LLR-5414.4
in: Task task; Board board; date today; int width
out: str chip
func: CHANGED: `in Nd` / `▲Nd` → `in Nwd` / `▲Nwd` via `counter_days(today, due, board, task)`; `today`, `✓ done`, `no due` unchanged
module: taskboard/views.py
examples: (TC-5572) due 2026-12-14, workdays → `in 1wd`; (TC-5574) due 2026-12-11 → `today`

_present_due
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: date? d; date today; Board board; Task task = None; * str project_id = None
out: tuple[str text, str tone]
func: CHANGED: gains `board`; `task=None, *, project_id=None` (the project header passes `project_id`); `▲Nd` / `in Nd` → `▲Nwd` / `in Nwd` via `counter_days(today, d, board, task, project_id=project_id)`; `today` / `no due` unchanged
module: taskboard/views.py
examples: (TC-5572) due 2026-12-04, workdays → `▲5wd`; due 2026-12-14, workdays → `in 1wd`

_agenda_when
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: date d; date today; Board board; Task task
out: tuple[str text, str tone]
func: CHANGED: gains `board`/`task`; `▲Nd` → `▲Nwd` via `counter_days(today, d, board, task)`; `today` / `Fri 12` unchanged
module: taskboard/views.py
examples: (TC-5572) due 2026-12-04, workdays → `▲5wd`

_rail_cells
req: LLR-5413.3, LLR-5414.3
in: KanbanBand band; KanbanPlan plan; str? selected_id; date today; Board board
out: list[str] rows
func: CHANGED: gains `board`; `done Nd ago` / `Nd ago` → `done Nwd ago` / `Nwd ago` via `counter_days(stamp, today, board, t)`, never negative; an unknown stamp keeps no token
module: taskboard/views.py
examples: (TC-5573) stamp 2026-12-04, workdays → `done 5wd ago` and `5wd ago`

milestone_mark
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: Task task; Board board; date today
out: tuple[str glyph, str style, str chip]
func: CHANGED (R-E5-1): the late chip counts `counter_days(today, due, board, task)` and writes the unit — `▲Nwd` in a working-day mode, `▲Nd` byte-identical in calendar mode; the reached `✓` and the empty chip are unchanged. THE seat both painted sites read — `gantt_milestone_row` pass 3 (the gantt milestone lane) and `action_milestone_toggle`'s toast — so neither of them changes
module: taskboard/views.py
examples: (TC-5576) late 2026-12-04, workdays → `▲5wd`; (TC-5579) late 2026-12-04, calendar → `▲7d`

gantt_milestone_row
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: tuple[Task, ...] lane; str? selected_id; Board board; GanttAxis ax; date today
out: list[tuple[str, str]] cells
func: existing (Inc MR-a): the milestone lane's field; its pass 3 paints the lead's `milestone_mark` chip in `over` when it starts with `▲` — the painted site R-E5-1 names, unchanged because the seat it reads now counts in the unit
module: taskboard/views.py
examples: (TC-5576) a late milestone due 2026-12-04, workdays → the lane holds `▲5wd`; (TC-5579) calendar → `▲7d`

TaskboardApp.action_milestone_toggle
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: TaskboardApp self
out: None
func: existing: the `M` toast interpolates `milestone_mark(task, self.board, today)`'s chip as ` · {chip}` when it starts with `▲` — R-E5-1's second site, unchanged because the seat it reads now counts in the unit
module: taskboard/app.py
examples: (TC-5577) `M` on a task due 2026-12-04, workdays → the toast says `▲5wd`; (TC-5579) calendar → `▲7d`

lane_facts
req: LLR-5413.2, LLR-5414.2
in: Board board; date today; str name; str hue; str status; str? due_date; list[Task] rows; * str? start_date = None
out: LaneFacts lane
func: CHANGED (R-E5-2): `LaneFacts` gains a `board` field (default `None`) and `lane_facts` sets it, so the swimlanes' counter seats reach the board's unit; the calendar-day `due_in`/`start_in`/`worst` fields are unchanged — they still drive the ranking, the field geometry and the sediment scale
module: taskboard/views.py
examples: (TC-5578) a lane of a workdays board → `lane.board` is that board, so `pressure_chip`, `_grid_c_hub` and `lead_band` count in `wd`; (R-E4-2) a `LaneFacts` built without a board → calendar days

pressure_chip
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: LaneFacts lane; date? today = None
out: tuple[str text, str tone]
func: CHANGED (R-E5-2): gains an optional `today`; the lane's own due and its worst late task count `counter_days(..., lane.board, task)` and write the unit — `▲Nwd` / `+Nwd` / `Nwd` — and a working-day count of 0 paints `today` (R-E1-11); `today=None` or a lane with no board keeps the calendar-day fields (R-E4-2), so calendar mode stays byte-identical
module: taskboard/views.py
examples: (TC-5578) worst late 2026-12-04, workdays → `▲5wd`; a lane due Saturday 2026-12-12, workdays → `today`; (TC-5579) worst late 2026-12-04, calendar → `▲7d`

_grid_c_hub
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: LaneFacts lane; date today
out: tuple[str hub, int? days]
func: CHANGED (R-E5-2): the hub's `▲Nd` counts `counter_days(today, due, lane.board, nxt)` and writes the unit; the returned offset stays calendar days (the sediment bar's scale)
module: taskboard/views.py
examples: (TC-5578) next due 2026-12-04, workdays → `Dec 4 ▲5wd ·1`; (TC-5579) calendar → `Dec 4 ▲7d ·1`

lead_band
req: LLR-5413.1, LLR-5413.2, LLR-5414.2
in: LaneFacts lane; FieldGeo geo; date today; int inner; int prof; int phase = 0; Board? board = None
out: list[Row] rows
func: CHANGED (R-E5-2): the tail's `▲Nd` counts `counter_days(today, due, lane.board, worst)` and writes the unit, and `today` reaches `pressure_chip` for the head's chip
module: taskboard/views.py
examples: (TC-5578) worst late 2026-12-04, workdays → the tail reads `▲5wd`; (TC-5579) calendar → `▲7d`

project_calendar
req: LLR-5415.2
in: Board board; str project_id
out: Calendar cal
func: existing (incB3/B4): the project's calendar — the board's before incC3; `counter_days` reads it for a project's due in `workdays_holidays`
module: taskboard/models.py
examples: (R-E3-6) a board with MX and US on → the board calendar

_PresentGeo
req: LLR-5413.2, LLR-5414.2
in: int width; int label_w; int chip_w; int field_w; GanttAxis ax; set chain; date today; bool wide; str hue; Board board
out: _PresentGeo geo
func: CHANGED: the present geometry gains a `board` field so `_present_brief` and `_all_label` reach it for the due count
module: taskboard/views.py
examples: (R-E3-6) a `_PresentGeo` with a `board` → the present due counts in the unit

_present_stack
req: LLR-5413.2, LLR-5414.2
in: _PresentColumn col; int room; int w; str hue; date today; int scroll; bool whole; tuple[str, ...] marks = (); Board board
out: list[str] rows
func: CHANGED: threads `board` to `_present_heading`
module: taskboard/views.py
examples: (R-E3-6) a stack with `board` → each heading's due counts in the unit

_present_heading
req: LLR-5413.2, LLR-5414.2
in: Task task; int w; bool on; str hue; date today; bool empty; Board board
out: str row
func: CHANGED: threads `board` to `_present_due` (the task's due)
module: taskboard/views.py
examples: (R-E3-6) due 2026-12-14, workdays → `in 1wd`

_present_brief
req: LLR-5413.2, LLR-5414.2
in: Task task; _PresentGeo p; bool cursor; int width
out: str row
func: CHANGED: threads `p.board` to `_present_due` (the task's due)
module: taskboard/views.py
examples: (R-E3-6) due 2026-12-14, workdays → `in 1wd`

_all_label
req: LLR-5413.2, LLR-5414.2
in: Project p; list[Task] ts; _PresentGeo g; bool on; str caret
out: str label
func: CHANGED: threads `g.board` and `project_id=p.id` to `_present_due` (the project header's due)
module: taskboard/views.py
examples: (R-E3-6) a project due 2026-12-14, workdays → `in 1wd`

_person_when
req: LLR-5413.2, LLR-5414.2
in: date? d; date today; Board board; Task task
out: tuple[str text, str tone]
func: CHANGED: threads `board`/`task` to `_agenda_when`
module: taskboard/views.py
examples: (R-E3-6) due 2026-12-04, workdays → `▲5wd`

render_setup
req: LLR-5412.1
in: dict? setup_state; Board board; int width = 68; int height = 0
out: Text frame
func: CHANGED: the calendar section incC1 builds gains its row 5 `counters`, whose control reads exactly `calendar days` / `working days (Mon–Fri)` / `working days, holidays off` for the staged unit
module: taskboard/views.py
examples: (TC-5551) staged `workdays` → the frame holds `working days (Mon–Fri)`; staged `workdays_holidays` → `working days, holidays off`

TaskboardApp.action_setup_toggle
req: LLR-5412.2
in: TaskboardApp self
out: None
func: CHANGED: on the `counters` row, `space` cycles the staged unit `calendar` → `workdays` → `workdays_holidays` → `calendar` (space only — `↵` never reaches it)
module: taskboard/app.py
examples: (TC-5552) `space` on `workdays` → `workdays_holidays`; (AT-5411) `space` cycles `calendar days` → `working days (Mon–Fri)` → `working days, holidays off`

TaskboardApp.action_setup_edit
req: LLR-5412.5
in: TaskboardApp self
out: None
func: CHANGED: the calendar-section branch incC1 adds (I-C1-4) gains the counters row's `↵` case — `↵` on the `counters` row cycles the staged unit exactly as `space` (`calendar` → `workdays` → `workdays_holidays` → `calendar`)
module: taskboard/app.py
examples: (TC-5555) `↵` on `workdays` → `workdays_holidays`

TaskboardApp.action_setup_save
req: LLR-5412.3
in: TaskboardApp self
out: None
func: CHANGED: writes `settings["calendar"]["counters"]` as the staged unit's string — always, the default `calendar` included — leaving the other `settings["calendar"]` keys exactly as incC1 writes them
module: taskboard/app.py
examples: (TC-5553) staged `workdays` + `ctrl+s` → the board file holds `"counters": "workdays"`; staged `calendar` + `ctrl+s` → `"counters": "calendar"`

TaskboardApp._stage_setup_state
req: LLR-5412.1, LLR-5412.4
in: TaskboardApp self
out: dict state
func: CHANGED: seeds the staged `counters` from `counter_mode(board)`; the staged copy (counters included) is discarded on `esc`, so a counter change never reaches the file until save
module: taskboard/app.py
examples: (TC-5554) cycle to `workdays` then `esc` → the board file is byte-identical (the staged counters was never saved)

## Entities

[Interface: counter_mode (I-C2-1)]
desc: `counter_mode(board) -> str` — the lenient reader of the counter unit

[Interface: counter_days (I-C2-2)]
desc: `counter_days(a, b, board, task=None, *, project_id=None) -> int` — the gap-rule count in the unit; a project's due passes `project_id`

## Edges

reldue_token ──▶ counter_days
date_chip ──▶ counter_days
card_cell ──▶ counter_days
_due_fact ──▶ counter_days
band_milestone_facts ──▶ counter_days
_chainmap_tile ──▶ counter_days
_chainmap_open_tile ──▶ counter_days
gantt_due_chip ──▶ counter_days
gantt_milestone_chip ──▶ counter_days
_present_due ──▶ counter_days
_agenda_when ──▶ counter_days
_rail_cells ──▶ counter_days
milestone_mark ──▶ counter_days
gantt_milestone_row ──▶ milestone_mark
TaskboardApp.action_milestone_toggle ──▶ milestone_mark
pressure_chip ──▶ counter_days
_grid_c_hub ──▶ counter_days
lead_band ──▶ counter_days
lead_band ──▶ pressure_chip
counter_days ──▶ counter_mode
counter_days ──▶ workdays_between
counter_days ──▶ last_workday_on_or_before
counter_days ──▶ task_calendar
counter_days ──▶ project_calendar
task_calendar ──▶ board_calendar
project_calendar ──▶ board_calendar
TaskboardApp._stage_setup_state ──▶ counter_mode
_present_stack ──▶ _present_heading
_present_heading ──▶ _present_due
_present_brief ──▶ _present_due
_all_label ──▶ _present_due
_person_when ──▶ _agenda_when
