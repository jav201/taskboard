# Code-Wire baseline — incB4 — the calendar, the gantt weekend cells and the notice, as incB3 leaves them

Nodes as `incB3/graph-proto-B3-G1.cw.md` and `graph-proto-B3-G2.cw.md` design them (incB3 is built in parallel), plus the gantt axis as it stands on `9acd43b`.

## Nodes

board_calendar
req: LLR-5121.1
in: Board board
out: Calendar cal
func: `Calendar()` for every board: weekend {5, 6}, no holidays; the setting is not read (R-E1-7)
module: taskboard/models.py
examples: any board → weekend {5, 6}, no holidays

GanttAxis.weekends
req: HLR-209
in: GanttAxis self
out: frozenset[int] cells
func: while k ≤ 1, the field cells whose days are all Saturday or Sunday; none at coarser scales
module: taskboard/views.py
examples: a gantt at 196 → the Saturday and Sunday cells

gantt_day_row
req: HLR-209
in: GanttAxis ax; date today; object echo; bool shade_weekends = True
out: tuple[list[str], dict] rows_and_spans
func: the day-figure row; reads `ax.weekends()` for the weekend background
module: taskboard/views.py
examples: the weekend figures on the weekend background

_gantt_frame
req: HLR-209, LLR-5012.1
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int? tick = None; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False
out: Text frame
func: the board gantt; reads `ax.weekends()` for the field's weekend background
module: taskboard/views.py
examples: Saturday and Sunday cells shaded

TaskboardApp._announce_working_days
req: LLR-5126.1, LLR-5126.2, LLR-5126.3
in: TaskboardApp self
out: None
func: when the board has no `calendar` setting: notify `This board now counts working days (Mon–Fri)` and set `settings["calendar"] = {"weekend": [5, 6]}` in memory
module: taskboard/app.py
examples: a board with no setting → the notice and the in-memory setting

## Edges

_gantt_frame ──▶ GanttAxis.weekends
gantt_day_row ──▶ GanttAxis.weekends
