# Code-Wire baseline — incC2 — the counters setting (batch 2026-12-11-batch-01)

The code in scope as it stands on base `d8126ff` (incC1's calendar section not yet merged; `render_setup` is still the team setup). Every relative-day counter on screen paints calendar days (`d`) today. `req:` is `to trace` here: the C2 proto (`graph-proto-C2.cw.md`) carries the new requirement ids; the canon fold at batch end resolves the trace. TODAY Friday 2026-12-11; calendar-day tokens read from `examples/examples.json`.

## Nodes

reldue_token
req: to trace
in: Task task; date today; Board board; bool include_done = False
out: tuple[str text, str tone]
func: the short relative-due token + colour key: `-Nd` / `today` / `+Nd`, calendar days (`delta = (due - today).days`), coloured by `urgency`; done or no-due returns "" (done keeps the fact only when include_done)
module: taskboard/views.py
examples: due 2026-12-14 → `+3d`; due 2026-12-11 → `today`; due 2026-12-04 → `-7d`; no due → ``

date_chip
req: to trace
in: Task task; date today; Board board
out: tuple[str text, str tone]
func: the focus due chip `Dec 14 +3d` / `Dec 11 today` / `Dec 4 -7d` / `—` (no due) / `done`; the count is the calendar-day difference
module: taskboard/views.py
examples: due 2026-12-14 → `Dec 14 +3d`; due 2026-12-11 → `Dec 11 today`; no due → `—`

card_cell
req: to trace
in: Task task; Board board; int wc; bool selected; date? today = None
out: str row
func: a width-exact card; the `·Nd` aging token is `days_in_phase(task, today or date.today())` in calendar days, dim, shown only while open with a known stamp
module: taskboard/views.py
examples: stamp 2026-12-04 → `·7d`; stamp 2026-12-08 → `·3d`

_due_fact
req: to trace
in: date d; date today
out: tuple[str text, str tone]
func: the kanban band's project-due fact `due +Nd` / `due today` / `Nd late`, calendar days
module: taskboard/views.py
examples: due 2026-12-14 → `due +3d`; due 2026-12-04 → `7d late`; due 2026-12-11 → `due today`

band_milestone_facts
req: to trace
in: list[tuple[str, Task]] items; int room; str color; date today; Board board
out: list[tuple] facts
func: lays a band's milestones into `room` cells: ` · Nd late` / ` · in Nd` / ` · today` / ` ✓`, `n = (due - today).days` in calendar days
module: taskboard/views.py
examples: late 2026-12-04 → ` · 7d late`; ahead 2026-12-14 → ` · in 3d`

_chainmap_tile
req: to trace
in: _ChainmapCanvas cv; Board board; Task t; int rr; int x; int tile_w; bool is_sel; bool is_crit; date today; bool wide
out: bool is_sel
func: the chain map's two-row tile; the late meta `▲Nd` is `(today - due).days` in calendar days
module: taskboard/views.py
examples: due 2026-12-04 late → `▲7d`

_chainmap_open_tile
req: to trace
in: _ChainmapCanvas cv; Board board; Task t; int rr; int x; int w; bool is_sel; date today; bool wide
out: bool is_sel
func: the chain map's one-row `○` tile for an open unlinked task; the late meta `▲Nd` is `(today - due).days` in calendar days
module: taskboard/views.py
examples: due 2026-12-04 late → `▲7d`

gantt_due_chip
req: to trace
in: str? due_iso; date today; int width
out: str chip
func: the gantt's right-aligned due chip `▲Nd` / `today` / `Oct 6` / `no due`, calendar days
module: taskboard/views.py
examples: due 2026-12-04 → `▲7d`; due 2026-12-11 → `today`; due 2026-12-14 → `Dec 14`

gantt_milestone_chip
req: to trace
in: Task task; Board board; date today; int width
out: str chip
func: a milestone's chip `in Nd` / `today` / `▲Nd` / `✓ done` / `no due`, calendar days
module: taskboard/views.py
examples: due 2026-12-14 → `in 3d`; due 2026-12-04 → `▲7d`

_present_due
req: to trace
in: date? d; date today
out: tuple[str text, str tone]
func: the present/gantt due chip `▲Nd` / `today` / `in Nd` / `no due`, calendar days
module: taskboard/views.py
examples: due 2026-12-04 → `▲7d`; due 2026-12-14 → `in 3d`

_agenda_when
req: to trace
in: date d; date today
out: tuple[str text, str tone]
func: the all-agenda due chip `▲Nd` / `today` / `Fri 12`, calendar days
module: taskboard/views.py
examples: due 2026-12-04 → `▲7d`; due 2026-12-11 → `today`

_rail_cells
req: to trace
in: KanbanBand band; KanbanPlan plan; str? selected_id; date today
out: list[str] rows
func: the kanban rail's done titles over `done Nd ago` / `Nd ago`, the age `days_in_phase` in calendar days
module: taskboard/views.py
examples: stamp 2026-12-04 → `done 7d ago` and `7d ago`

render_setup
req: to trace
in: dict? setup_state; Board board; int width = 68; int height = 0
out: Text frame
func: the in-app setup screen (team / team projects / roster sections, staged); incC1 adds the calendar section, incC2 adds its `counters` row
module: taskboard/views.py
examples: a setup frame → the team, team projects and roster sections

TaskboardApp.action_setup_toggle
req: to trace
in: TaskboardApp self
out: None
func: `space` toggles the selected setup control (enabled, user id, project shared); no calendar row yet
module: taskboard/app.py
examples: `space` on the enabled row → toggles it

TaskboardApp.action_setup_save
req: to trace
in: TaskboardApp self
out: None
func: `ctrl+s` commits the staged team config to `team.json` and `board.settings`, then returns
module: taskboard/app.py
examples: `ctrl+s` → writes `team_shared_dir`/`team_user_id`/`team_sync_interval`

TaskboardApp._stage_setup_state
req: to trace
in: TaskboardApp self
out: dict state
func: snapshots the team configuration into the staged dict the setup view edits; no `calendar` key yet
module: taskboard/app.py
examples: open setup → a staged dict with `enabled`, `shared_dir`, `projects`, `roster`

Calendar
req: to trace
in: frozenset[int] weekend = {5, 6}; frozenset[date] holidays = {}
out: Calendar cal
func: frozen dataclass (incB3); `is_workday(d)` is `d.weekday() not in weekend and d not in holidays`
module: taskboard/dates.py
examples: 2026-12-11 working; 2026-12-12 not; 2026-12-13 not

workdays_between
req: to trace
in: date a; date b; Calendar cal
out: int count
func: working days d with a < d ≤ b, negated when b < a (incB3, I-B3-1)
module: taskboard/dates.py
examples: (2026-12-11, 2026-12-14) → `1`; (2026-12-14, 2026-12-11) → `-1`

last_workday_on_or_before
req: to trace
in: date d; Calendar cal
out: date day
func: d when d is a working day, else the latest working day before it (incB3, I-B3-1)
module: taskboard/dates.py
examples: 2026-12-12 → `2026-12-11`; 2026-12-13 → `2026-12-11`

board_calendar
req: to trace
in: Board board
out: Calendar cal
func: the board's calendar (incB3/B4): weekend {5, 6} plus the holiday set read leniently from `settings["calendar"]` (countries/add/drop); does not read `counters`
module: taskboard/models.py
examples: a board with no `calendar` → weekend {5, 6}, MX and US holidays

task_calendar
req: to trace
in: Board board; Task task
out: Calendar cal
func: the calendar that measures `task`; incB3: the board's (`board_calendar`); the per-step team calendar is incC3's
module: taskboard/models.py
examples: any task → the board calendar

## Edges

TaskboardApp._stage_setup_state ──▶ TaskboardApp._setup_config
board_calendar ──▶ Calendar
task_calendar ──▶ board_calendar
