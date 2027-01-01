# Batch 14 inc14c — Mouse III: Gantt Bar Drag Cascade Preview & Kanban Card Column Drag

## Nodes

gantt_drag_mode
req: LLR-6405.1, LLR-6405.5
in: Any hit_map, Any x, Any y
out: tuple? result
func: validates non-bool ints (x, y) and hit_map["gantt"]["bars"]; returns ("resize", tid) for rightmost cell of a multi-cell bar (bx1 - bx0 >= 2 and x == bx1 - 1), ("move", tid) for bar body or 1-cell bar, else None without storing renderer state
examples: (TC-8401) bar `t1` at `(y=4, x0=30, x1=36)`: `(32, 4)` -> `("move", "t1")`, `(35, 4)` -> `("resize", "t1")`; 1-cell bar `(4, 30, 31)` -> `("move", "t1")`; `x=True` -> `None`
module: taskboard/views.py

gantt_drag_delta
req: LLR-6405.1, LLR-6405.5
in: Any hit_map, Any start_x, Any cur_x
out: int delta_days
func: validates non-bool ints (start_x, cur_x) and hit_map["gantt"] ax/field_x0; returns exact calendar-day shift (ax.day(cur_x - field_x0) - ax.day(start_x - field_x0)).days or 0 on invalid inputs
examples: (TC-8401) `GanttAxis` `k=1.0`, `field_x0=25`, `start_x=30`, `cur_x=33` -> `3`; `start_x=True` or malformed `hit_map` -> `0`
module: taskboard/views.py

kanban_col_at
req: LLR-6406.1, LLR-6406.4
in: Any hit_map, Any x, Any y
out: tuple? col
func: validates non-bool ints (x, y) and hit_map["kanban"] body_y0/cols; returns (phase_name, is_rail) when y >= body_y0 and cx0 <= x < cx1, else None for headers, separator gaps, OOB, or malformed containers
examples: (TC-8406) `body_y0=3`, col 0 `(0, 30, "Backlog", False)`, rail `(62, 80, "Done", True)`: `(5, 4)` -> `("Backlog", False)`, `(30, 4)` -> `None` (gap), `(5, 1)` -> `None` (header), `(65, 4)` -> `("Done", True)`
module: taskboard/views.py

BoardView.on_mouse_down
req: LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: BoardView self, MouseDown event
out: None
func: validates non-bool button==1 and ints (x, y); calls app._board_drag_start(event.x, event.y) and calls capture_mouse() and stops event only when drag armed
examples: (TC-8402) left press on Gantt bar arms drag and captures mouse; right press or bool coord ignored
module: taskboard/app.py

BoardView.on_mouse_move
req: LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: BoardView self, MouseMove event
out: None
func: validates non-bool ints (x, y); when app._drag is active routes to app._board_drag_move(event.x, event.y) and stops event, else forwards to passive app._board_hover with zero BoardView repaints
examples: (TC-8402) moving pointer during armed Gantt drag updates statusline preview without repainting BoardView
module: taskboard/app.py

BoardView.on_mouse_up
req: LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3
in: BoardView self, MouseUp event
out: None
func: when app._drag is set, releases mouse capture and delegates to app._board_drag_end(event.x, event.y) (coercing invalid coords safely to cancel), stopping handled events
examples: (TC-8403) releasing active Gantt drag commits via _apply_cascade and releases mouse capture
module: taskboard/app.py

BoardView.on_click
req: LLR-6405.3, LLR-6406.2
in: BoardView self, Click event
out: None
func: consumes and stops trailing left Click immediately after an active drag release via app._consume_suppressed_click() so post-drop outcome and selection survive intact
examples: (TC-8403) synthetic trailing Click after active drag drop is swallowed without clobbering statusline outcome
module: taskboard/app.py

TaskboardApp.__init__
req: LLR-6405.2, LLR-6406.2
in: TaskboardApp self, Any board_path, float team_sync_interval, Any registry
out: None
func: initializes _drag to None and _suppress_click to False alongside _hit_map, _last_click, and _last_hover_hit
examples: (TC-8402) freshly initialized TaskboardApp has `_drag is None` and `_suppress_click is False`
module: taskboard/app.py

TaskboardApp._consume_suppressed_click
req: LLR-6405.3, LLR-6406.2
in: TaskboardApp self
out: bool consumed
func: returns True once and resets _suppress_click to False when a drag just completed, else returns False
examples: (TC-8403) first call after active drag drop returns `True`, second call returns `False`
module: taskboard/app.py

TaskboardApp._drag_cancel
req: LLR-6405.4, LLR-6406.3
in: TaskboardApp self
out: bool cancelled
func: cancels any armed or active drag, releases #board mouse capture, restores saved prior_outcome on #statusline (or clears when empty), resets _drag to None, and returns True if a drag existed
examples: (TC-8404) `_drag_cancel()` during active drag restores prior statusline outcome and leaves board unchanged
module: taskboard/app.py

TaskboardApp._board_drag_start
req: LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: TaskboardApp self, int x, int y
out: bool armed
func: guards _board_mouse_active() and rejects foreign lens tasks; arms Gantt bar drag via gantt_drag_mode in classic/stage gantt or Kanban card drag via hit_at in grouped/lanes kanban, saving prior #statusline outcome
examples: (TC-8402) press on Gantt bar returns `True` with `_drag["kind"] == "gantt"`; press inside PlanView or on foreign lens task returns `False`
module: taskboard/app.py

TaskboardApp._board_drag_move
req: LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: TaskboardApp self, int x, int y
out: None
func: computes pure non-mutating Gantt plan_move cascade preview (ends A -> B, push count, due-only start preservation, resize >= start clamp) or Kanban kanban_col_at preview and displays on #statusline without mutating board or repainting BoardView
examples: (TC-8402) dragging Gantt bar +3d shows `"ends Dec 20 → Dec 23"` on `#statusline` while `task.due_date` stays unchanged
module: taskboard/app.py

TaskboardApp._board_drag_end
req: LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3
in: TaskboardApp self, int x, int y
out: bool handled
func: if active sets _suppress_click=True; commits non-zero Gantt shift via _apply_cascade (1 undo entry) or different valid Kanban phase via set_task_phase + 1 undo snapshot + save + say_outcome (surviving trailing events); cancels and restores prior outcome on zero shift, same phase, or invalid drop
examples: (TC-8403) drop Gantt bar +3d commits dates and pushes 1 cascade undo entry; drop at +0d restores prior outcome with 0 undo entries
module: taskboard/app.py

TaskboardApp.action_focus_exit
req: LLR-6405.4, LLR-6406.3
in: TaskboardApp self
out: None
func: checks self._drag first and calls self._drag_cancel() before tray, drawer, search, focus, or lens exit so pressing Escape during a drag cancels only the drag
examples: (TC-8404) Escape during active Kanban drag with search_query active cancels drag while preserving `search_query` and `focused_project_id`
module: taskboard/app.py

## Edges

BoardView.on_mouse_down -> TaskboardApp._board_drag_start
BoardView.on_mouse_move -> TaskboardApp._board_drag_move
BoardView.on_mouse_up -> TaskboardApp._board_drag_end
BoardView.on_click -> TaskboardApp._consume_suppressed_click
TaskboardApp._board_drag_start -> gantt_drag_mode
TaskboardApp._board_drag_move -> gantt_drag_delta
TaskboardApp._board_drag_move -> kanban_col_at
TaskboardApp._board_drag_end -> gantt_drag_delta
TaskboardApp._board_drag_end -> kanban_col_at
TaskboardApp._board_drag_end -> TaskboardApp._drag_cancel
TaskboardApp.action_focus_exit -> TaskboardApp._drag_cancel
