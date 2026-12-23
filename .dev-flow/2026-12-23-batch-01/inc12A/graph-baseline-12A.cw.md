# Code-Wire baseline — inc12A (keymap.py, views.py, app.py)

Shipped baseline on `main` `588823e` before inc12A (`US-6201`, Gantt `Tab` layout toggle).

## Nodes

render_gantt
req: LLR-5721.4
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None
out: Text
func: renders classic task gantt via _gantt_frame plus optional pinned legend
module: taskboard/views.py
examples: (baseline) stageless board renders ◆ GANTT with all projects and Inbox

_gantt_frame
req: LLR-5721.4
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False
out: tuple
func: builds header (◆ GANTT + optional focus + past-due/chain right summary), ruler, and folded/unfolded project and task rows
module: taskboard/views.py
examples: (baseline) header carries ◆ GANTT and right summary without mode cue

stage_gantt
req: LLR-5721.1
in: Board board; StageScope scope; object sel; date? today; int width; int height; str? search_query = None; dict? line_map = None
out: tuple
func: builds ◆ GANTT · STAGES header, stage rows, LOG band, lower half, and legend for staged projects in scope only
module: taskboard/views.py
examples: (baseline) header omits any count of unstaged projects

render_view
req: LLR-5721.4
in: str mode; Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; str presentation = "grouped"; int tick = 0; str kanban_sort = "project"; str kanban_group = "project"; bool kanban_collapsed = False; str? kanban_focus = None; str? gantt_focus = None; str? gantt_previous = None; str lanes_presentation = "grid"; str focus_presentation = "tiles"; str? search_query = None; object team_state = None; str? team_filter = None; object setup_state = None; object stage_sel = None; dict? stage_rows = None
out: Text
func: when mode == "gantt", unconditionally dispatches to stage_gantt whenever _stage_scope is non-None; no gantt_presentation parameter
module: taskboard/views.py
examples: (baseline) any board with >=1 staged project always draws stage_gantt

TaskboardApp._stage_scope
req: LLR-5727.1
in: (none)
out: StageScope?
func: returns views_stage_scope(board, focused_project_id, show_archived, today) whenever view_mode == "gantt"
module: taskboard/app.py
examples: (baseline) returns StageScope on any staged board in gantt, hiding unstaged projects

TaskboardApp.action_toggle_presentation
req: LLR-202.2
in: (none)
out: None
func: cycles setup section, kanban_presentation (grouped/matrix/lanes), focus_presentation (5 modes), or lanes_presentation (grid/waves); no-op in gantt
module: taskboard/app.py
examples: (baseline) Tab in gantt does nothing

TaskboardApp.refresh_view
req: LLR-5721.4
in: (none)
out: None
func: validates focus, checks _stage_scope(), calls render_view without gantt_presentation, and updates #board
module: taskboard/app.py
examples: (baseline) passes no gantt_presentation to render_view

## Entities

[Data: KEYMAP]
in: tuple
desc: Key("tab", "⇥", "toggle_presentation", "Layout", priority=True, views=("kanban", "focus", "swimlanes"), primary=True, group="nav", words=("tab",))

## Edges

render_view ──▶ stage_gantt
render_view ──▶ render_gantt
render_gantt ──▶ _gantt_frame
TaskboardApp.refresh_view ──▶ TaskboardApp._stage_scope
TaskboardApp.refresh_view ──▶ render_view
[Data: KEYMAP] ──▶ TaskboardApp.action_toggle_presentation
TaskboardApp.action_toggle_presentation ──▶ TaskboardApp.refresh_view
