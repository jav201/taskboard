# Code-Wire prototype — incB4 group G2 (views.py, app.py) — the gantt shading and the notice

Only the differences from `graph-baseline-B4.cw.md`. Reads I-B3-1 / I-B3-2 (`Calendar`, `board_calendar`). TODAY values per example.

## Nodes

GanttAxis.weekends
req: LLR-5134.1
in: GanttAxis self; Calendar? cal = None
out: frozenset[int] cells
func: CHANGED: gains `cal`; while k ≤ 1, the cells whose days are all non-working — `not cal.is_workday(d)` when `cal` is given, else `d.weekday() >= 5` (the presentation seats and any other caller keep today's output)
module: taskboard/views.py
examples: (TC-5341) TODAY 2027-01-27, the board calendar (MX, US), 196 columns → the 2027-02-01 cell is in the set, the 2027-02-02 cell is not

gantt_day_row
req: LLR-5134.1
in: GanttAxis ax; date today; object echo; bool shade_weekends = True; Calendar? cal = None
out: tuple[list[str], dict] rows_and_spans
func: CHANGED: passes `cal` to `ax.weekends(cal)`
module: taskboard/views.py
examples: (AT-5133) the 2027-02-01 day figure sits on the weekend background

_gantt_frame
req: LLR-5134.1
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int? tick = None; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False
out: Text frame
func: CHANGED: `cal = board_calendar(board)`; `ax.weekends(cal)` and `gantt_day_row(…, cal=cal)`
module: taskboard/views.py
examples: (AT-5133) key `1`, TODAY 2027-01-27, 196x62 → the 2027-02-01 column has the weekend background

TaskboardApp._announce_working_days
req: LLR-5135.1, LLR-5135.2
in: TaskboardApp self
out: None
func: CHANGED: the notice reads `This board now counts working days (Mon–Fri, Mexico and United States holidays off)`; the in-memory setting is `{"weekend": [5, 6], "countries": ["MX", "US"]}`
module: taskboard/app.py
examples: (TC-5351) a board with no setting → that exact notice
examples: (TC-5352) after opening → the setting equals `{"weekend": [5, 6], "countries": ["MX", "US"]}`; the file is unchanged until the next save

## Edges

_gantt_frame ──▶ board_calendar
_gantt_frame ──▶ GanttAxis.weekends
gantt_day_row ──▶ GanttAxis.weekends
