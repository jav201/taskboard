# Code-Wire prototype — inc12A (keymap.py, views.py, app.py)

Differences from `graph-baseline-12A.cw.md` for inc12A (`US-6201`, `HLR-6201`–`HLR-6204`,
`I-12-1`, `I-12-2`). Every oracle value is read from `inc12A/examples/examples.json`.

## Nodes

render_gantt
req: LLR-6203.3
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; bool staged_hint = False
out: Text
func: CHANGED: forwards optional staged_hint=False to _gantt_frame; byte-identical to baseline when staged_hint is False
module: taskboard/views.py
examples: (TC-8008) staged_hint=False matches stageless_gantt_sha256; staged_hint=True shows ⇥ stages cue

_gantt_frame
req: LLR-6203.3
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False; bool staged_hint = False
out: tuple
func: CHANGED: when staged_hint is True, appends dim " · all projects (⇥ stages)" (unfocused) or " · ⇥ stages" (focused) after ◆ GANTT only when vis(title) + len(cue) + vis(right) + 2 <= w; omits when False or narrow
module: taskboard/views.py
examples: (TC-8008) shows cue at w=118, sheds cleanly when narrow, absent when staged_hint=False

stage_gantt
req: LLR-6203.2
in: Board board; StageScope scope; object sel; date? today; int width; int height; str? search_query = None; dict? line_map = None
out: tuple
func: CHANGED: computes right summary first; when scope.focused is None and unstaged_n > 0 (unarchived projects without stages), appends dim " · <N> without stages (⇥ all)" after title only if vis(title) + len(cue) + vis(right) + 2 <= w
module: taskboard/views.py
examples: (TC-8007) shows " · 2 without stages (⇥ all)" at w=194/118 while preserving right suffix; omits when N=0 or focused

render_view
req: LLR-6203.1
in: str mode; Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; str presentation = "grouped"; int tick = 0; str kanban_sort = "project"; str kanban_group = "project"; bool kanban_collapsed = False; str? kanban_focus = None; str? gantt_focus = None; str? gantt_previous = None; str lanes_presentation = "grid"; str focus_presentation = "tiles"; str gantt_presentation = "stages"; str? search_query = None; object team_state = None; str? team_filter = None; object setup_state = None; object stage_sel = None; dict? stage_rows = None
out: Text
func: CHANGED: adds gantt_presentation = "stages"; when mode == "gantt" and gantt_presentation == "tasks", skips _stage_scope and calls render_gantt(..., staged_hint=has_staged)
module: taskboard/views.py
examples: (TC-8006) gantt_presentation="tasks" paints staged + unstaged + Inbox with staged_hint=True

TaskboardApp._stage_scope
req: LLR-6204.1
in: (none)
out: StageScope?
func: CHANGED: returns None when view_mode != "gantt" or gantt_presentation == "tasks", routing cursor, F focus cycle, Esc, and stage_move to classic all-projects gantt
module: taskboard/app.py
examples: (TC-8009) returns None in tasks mode so F cycles all visible projects and cursor walks classic gantt tasks

TaskboardApp.action_toggle_presentation
req: LLR-6202.1, LLR-6202.2, LLR-6202.3
in: (none)
out: None
func: CHANGED: adds elif view_mode == "gantt": modes = ("stages", "tasks"); if board has zero unarchived staged projects, keeps "stages" and calls say_outcome(empty_stages_outcome, undo=False); else cycles gantt_presentation, preserves stage/project task selection on stages->tasks, clears unstaged focused_project_id and seeds stage_sel on tasks->stages, and calls refresh_view()
module: taskboard/app.py
examples: (TC-8003, TC-8004, TC-8005, TC-8010) cycles stages<->tasks on mixed boards and in # lens; keeps stages + status outcome on stageless boards

TaskboardApp.refresh_view
req: LLR-6202.1
in: (none)
out: None
func: CHANGED: passes gantt_presentation=self.gantt_presentation into render_view(...)
module: taskboard/app.py
examples: (TC-8003) renders classic gantt when gantt_presentation == "tasks"

## Entities

[Data: KEYMAP]
in: tuple
desc: CHANGED: updates Key("tab", "⇥", "toggle_presentation", "Layout", priority=True, views=("kanban", "focus", "swimlanes", "gantt"), primary=True, group="nav", words=("tab",)); len(KEYMAP) unchanged at 78

## Edges

render_view ──▶ stage_gantt
render_view ──▶ render_gantt
render_gantt ──▶ _gantt_frame
TaskboardApp.refresh_view ──▶ TaskboardApp._stage_scope
TaskboardApp.refresh_view ──▶ render_view
[Data: KEYMAP] ──▶ TaskboardApp.action_toggle_presentation
TaskboardApp.action_toggle_presentation ──▶ TaskboardApp._stage_scope
TaskboardApp.action_toggle_presentation ──▶ TaskboardApp.refresh_view
