# Code-Wire baseline — incC3 — a country per step (the calendar seam and the dialogs/gantt as they stand)

The code in scope as it stands on the base tree (incC1 and incC2 not yet merged; the board's
`settings["calendar"]` and the country-name table of R-E1-1 are owned by incC1/incC2). The
calendar seam (`board_calendar`, `task_calendar`, `project_calendar`) already exists from
incB3/incB4 and resolves to the board's calendar; the country reader and the dialogs' `Team`
select do not exist yet.

## Nodes

board_calendar
req: LLR-5131.1, LLR-5132.1, LLR-5133.1
in: Board board
out: Calendar cal
func: the board's working-day calendar: weekend {5, 6} plus the holiday set read leniently from `settings["calendar"]` — the national holidays of its on countries within the year window, plus its `add` dates, minus its `drop` dates; a board with no `calendar` stages MX+US with nothing added or dropped
module: taskboard/models.py
examples: a board with `countries` MX+US → `cal.is_workday(2027-01-18)` False (US MLK Day) and `cal.is_workday(2027-01-26)` True (not a board holiday)

task_calendar
req: R-E3-9
in: Board board; Task task
out: Calendar cal
func: the calendar that measures and moves `task`; incB3/incB4: `board_calendar(board)`. The per-step country (incC3) will return the step's, else its project's, else the board's
module: taskboard/models.py
examples: any task → the board calendar

project_calendar
req: R-E3-9
in: Board board; str? project_id
out: Calendar cal
func: the calendar for a project's measures; incB3/incB4: `board_calendar(board)`. incC3 narrows it to the project's own
module: taskboard/models.py
examples: any project → the board calendar

plan_move
req: LLR-604.1, LLR-5123.1
in: Board board; str task_id; int start_delta; int due_delta; str mode; date today
out: Plan plan
func: pure; plans the cascade of one date move. Each task's calendar is `task_calendar(board, t)`; the moved task's own dates shift by the deltas in calendar days; `lead_wd` and each dependent's push count working days in that task's own calendar
module: taskboard/models.py
examples: predecessor due 2027-01-22, `together`, due_delta +1 → the dependent's move is measured in its own calendar (today the board's)

TaskboardApp.action_due_bump
req: LLR-5122.1, LLR-604.2
in: TaskboardApp self; int delta
out: None
func: `+`/`-`: `cal = task_calendar(self.board, task)`; base = the task's readable due, else today; target = `add_workdays(base, delta, cal)`; then `self._apply_cascade(task, 0, (target - base).days)`
module: taskboard/app.py
examples: due 2027-01-25, `+` → 2027-01-26 (the board calendar)

TaskboardApp._apply_cascade
req: LLR-604.2
in: TaskboardApp self; Task task; int sd; int dd; str? mode = None; bool say_solo = True
out: None
func: the one seat for a date move: plan via `plan_move`, snapshot, apply, push one multi-task undo entry, save, say it
module: taskboard/app.py
examples: any `+`/`-`/`m` date move routes here

TaskModal.compose
req: to trace
in: TaskModal self
out: ComposeResult result
func: full-screen task editor: `#f-project` (project select), `#f-phase`, `#f-priority`, the dates, the flags, notes, urls, images, Save/Cancel. No `Team` select today
module: taskboard/modals.py
examples: a new task → the editor draws without a `Team` select

TaskModal._save
req: to trace
in: TaskModal self
out: None
func: reads the controls and builds a dict of the known task keys, then `self.dismiss(data)`. No `country` key today
module: taskboard/modals.py
examples: save an edited task → a dict of the known fields, no `country`

ProjectModal.compose
req: to trace
in: ProjectModal self
out: ComposeResult result
func: project editor: name, color, status, pinned, start/due, the `Linked dates` select, Save/Cancel. No `Team` select today
module: taskboard/modals.py
examples: a new project → the editor draws without a `Team` select

ProjectModal._save
req: to trace
in: ProjectModal self
out: None
func: reads the controls and builds a dict of the known project keys (`name`, `color`, `status`, `pinned`, `start_date`, `due_date`, `date_links`), then `self.dismiss(data)`
module: taskboard/modals.py
examples: save a project → a dict of the known fields, no `country`

ProjectPicker._on_edited
req: to trace
in: ProjectPicker self; Project proj; dict? data
out: None
func: applies an edited project: the `date_links` key routes to `proj.extra["date_links"]`, every other key is `setattr`; then saves and refreshes
module: taskboard/modals.py
examples: edit a project's color → `proj.color` set and saved

TaskboardApp._on_task_added
req: to trace
in: TaskboardApp self; dict? data
out: None
func: pops `milestone`, builds `Task(**data)`, adds the task. An unknown `country` key would raise `TypeError` today
module: taskboard/app.py
examples: add a task → the task is built from the dict's known keys

TaskboardApp._on_task_edited
req: LLR-604.3
in: TaskboardApp self; Task task; dict? data
out: None
func: pops `archived`/`milestone` and the dates; `setattr(task, k, v)` for the rest; the date deltas ride the cascade; saves. A `country` key would set a non-field attribute that `asdict` drops on save
module: taskboard/app.py
examples: edit a task's title → `setattr` and save

TaskboardApp._on_project_added
req: to trace
in: TaskboardApp self; dict? data
out: None
func: pops `date_links`, builds `Project(**data)`, then `proj.extra["date_links"]`; adds the project. A `country` key would raise `TypeError` today
module: taskboard/app.py
examples: add a project → built from the dict's known keys, `date_links` in `extra`

_gantt_frame
req: LLR-102.5, LLR-5134.1
in: Board board; bool show_archived; str selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False
out: tuple(list[str] lines, set[str] drawn, list groups, GanttAxis ax)
func: the whole board, fitted: `cal = board_calendar(board)`; `guides, weekends = ax.guides(), ax.weekends(cal)`; every body row shades the board's set via the `row` helper and `_gantt_field`; the shared milestone lane row draws `gantt_lane_label`; there is no per-row country slot
module: taskboard/views.py
examples: a board with MX+US on → the ruler and every row shade the board's non-working days only

_gantt_field
req: LLR-5134.1
in: list[tuple[str, str]] cells; GanttAxis ax; frozenset[int] guides; frozenset[int] weekends = frozenset()
out: str markup
func: cells to markup over the field's own ground (lattice, the calendar guide, the today rule); a cell in `weekends` wears the weekend background under whatever it holds
module: taskboard/views.py
examples: a cell at column x with `x in weekends` → the weekend ground under its glyph

gantt_lane_label
req: LLR-4601.8
in: tuple[Task, ...] lane; str? selected_id; Board board; GanttAxis ax; date today; int label_w
out: str label
func: the milestone lane row's label column: `◆ <N> milestones` when nothing is selected; a member's title (through `title_markup(..., selected=True)`) only when a member is selected
module: taskboard/views.py
examples: a lane with no selected member → `◆ 3 milestones`

## Edges

TaskboardApp.action_due_bump ──▶ task_calendar
TaskboardApp.action_due_bump ──▶ TaskboardApp._apply_cascade
TaskboardApp._apply_cascade ──▶ plan_move
plan_move ──▶ task_calendar
plan_move ──▶ project_calendar
task_calendar ──▶ board_calendar
project_calendar ──▶ board_calendar
_gantt_frame ──▶ board_calendar
_gantt_frame ──▶ gantt_lane_label
_gantt_frame ──▶ _gantt_field
