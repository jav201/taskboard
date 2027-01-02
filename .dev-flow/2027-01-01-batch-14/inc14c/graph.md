# Batch 14 inc14c — Mouse III: Gantt Bar Drag Cascade Preview & Kanban Card Column Drag

## Nodes

_shift_hit_map
req: LLR-6406.1
in: dict? hit_map, int delta, int min_y
out: None
func: shifts row keys, gantt bar rows, and both kanban body_y0 and optional body_y1 >= min_y by delta (clamped >= 0, rejecting bools) while keeping rows < min_y intact
examples: (TC-8406) kanban `{"body_y0": 3, "body_y1": 24, "cols": []}` shifted by `2` (`min_y=1`) -> `body_y0 == 5`, `body_y1 == 26`
module: taskboard/views.py

_task_bar_bounds
req: LLR-6405.1
in: Task t, GanttAxis ax, int field_x0
out: tuple? bounds
func: computes drawn bar bounds aligned with _gantt_bar and gantt_milestone_cells: None when ax.w <= 0; 1-cell at ax.cell(d) for milestones and s == d single-day bars; ranged [ax.cell(s or ax.today), ax.end_cell(d or ax.today) + 1) clipped to [0, ax.w] with 1-cell edge fallback
examples: (TC-8401) milestone at `k=0.5` -> 1-cell `(field_x0 + c, field_x0 + c + 1)`; due-only task spans `[today, due]`
module: taskboard/views.py

_kanban_grouped
req: LLR-6406.1
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, str sort, str group, bool collapsed, str? focus, dict? hit_map
out: tuple result
func: populates hit_map["kanban"]["body_y1"] excluding any pinned fold row at the bottom while preserving empty-column drop area
examples: (TC-8406) grouped Kanban with pinned fold row -> `body_y1` excludes the fold row at the bottom
module: taskboard/views.py

_kanban_lanes
req: LLR-6406.1
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, str sort, str group, bool collapsed, str? focus, dict? hit_map
out: list rows
func: populates hit_map["kanban"]["body_y1"] as len(lines) - 1 excluding the bottom feet rule
examples: (TC-8406) lanes Kanban -> `body_y1` equals bottom rule y so drops on feet rule return `None`
module: taskboard/views.py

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
func: validates non-bool ints start_x/cur_x, GanttAxis ax with valid w > 0 and finite positive k, bounded start_x in [field_x0, field_x0 + ax.w) and cur_x in [0, field_x0 + ax.w + chip_w), wrapping ax.day() against OverflowError/ValueError to return exact calendar-day shift or 0
examples: (TC-8401) `GanttAxis` `k=1.0`, `field_x0=25`, `start_x=30`, `cur_x=33` -> `3`; `cur_x=10**9` or `start_x=True` -> `0`
module: taskboard/views.py

kanban_col_at
req: LLR-6406.1, LLR-6406.4
in: Any hit_map, Any x, Any y
out: tuple? col
func: validates non-bool ints (x, y), hit_map["kanban"] body_y0, optional body_y1, and strict column tuple types; returns (phase_name, is_rail) when body_y0 <= y (< body_y1 if set) and cx0 <= x < cx1, else None
examples: (TC-8406) `body_y0=3`, `body_y1=20`, col 0 `(0, 30, "Backlog", False)`, rail `(62, 80, "Done", True)`: `(5, 4)` -> `("Backlog", False)`, `(30, 4)` -> `None`, `(5, 1)` -> `None`, `(5, 20)` -> `None`, `(65, 4)` -> `("Done", True)`
module: taskboard/views.py

BoardView.on_mouse_down
req: LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: BoardView self, MouseDown event
out: None
func: validates non-bool ints (button, x, y); clears stale _suppress_click and any stale drag; on button==1 calls app._board_drag_start(event.x, event.y) and calls capture_mouse() and stops event only when armed
examples: (TC-8402) left press on Gantt bar arms drag and captures mouse; fresh press clears any sticky `_suppress_click`; right press or bool coord ignored
module: taskboard/app.py

BoardView.on_mouse_move
req: LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: BoardView self, MouseMove event
out: None
func: validates non-bool ints (x, y); when app._drag is set checks viewport bounds for Kanban (passing (-1, -1) if outside #viewport), routes to app._board_drag_move and stops event; else forwards to passive app._board_hover with zero BoardView repaints
examples: (TC-8402) moving pointer during armed Gantt drag updates `#statusline` preview without repainting `BoardView`
module: taskboard/app.py

BoardView.on_mouse_up
req: LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3
in: BoardView self, MouseUp event
out: None
func: when app._drag is set ignores non-left buttons (not in (0, 1) or bool), releases mouse capture, checks viewport bounds for Kanban (passing (-1, -1) if outside #viewport or invalid coords), delegates to app._board_drag_end, and stops event
examples: (TC-8403) releasing active Gantt drag commits via `_apply_cascade` and releases capture; releasing Kanban drag over `#statusline` cancels cleanly
module: taskboard/app.py

BoardView.on_mouse_release
req: LLR-6405.4, LLR-6406.3
in: BoardView self, MouseRelease event
out: None
func: if app._drag is still set when Textual revokes capture (e.g. modal push mid-drag), calls app._drag_cancel() cleanly
examples: (TC-8404) modal push mid-drag delivers `MouseRelease` -> cancels drag and restores `#statusline`
module: taskboard/app.py

BoardView.on_click
req: LLR-6405.3, LLR-6406.2
in: BoardView self, Click event
out: None
func: on button==1 consumes and stops trailing Click immediately after an active drag release via app._consume_suppressed_click() without ever swallowing button==3 right-clicks
examples: (TC-8403) synthetic trailing left Click after active drag drop is swallowed without clobbering statusline outcome; subsequent fresh clicks work normally
module: taskboard/app.py

TaskboardApp.__init__
req: LLR-6405.2, LLR-6406.2
in: TaskboardApp self, Any board_path, float team_sync_interval, Any registry
out: None
func: initializes _drag to None and _suppress_click to False alongside _hit_map, _last_click, and _last_hover_hit
examples: (TC-8402) freshly initialized TaskboardApp has `_drag is None` and `_suppress_click is False`
module: taskboard/app.py

TaskboardApp.refresh_view
req: LLR-6405.4, LLR-6406.3
in: TaskboardApp self
out: None
func: if self._drag is not None when refresh_view runs (external view switch or resize mid-drag), cancels drag via _drag_cancel before re-rendering
examples: (TC-8404) mid-drag resize/refresh cancels drag cleanly so stale `_hit_map` is never used
module: taskboard/app.py

TaskboardApp._consume_suppressed_click
req: LLR-6405.3, LLR-6406.2
in: TaskboardApp self
out: bool consumed
func: returns True once and resets _suppress_click to False when an active drag just ended, else returns False
examples: (TC-8403) first call after active drag drop returns `True`, second call returns `False`
module: taskboard/app.py

TaskboardApp._drag_cancel
req: LLR-6405.4, LLR-6406.3
in: TaskboardApp self
out: bool cancelled
func: cancels any armed or active drag, releases #board capture, sets _suppress_click=True and restores saved prior_outcome on #statusline (clear if empty) ONLY when drag["active"] was True, resets _drag=None, and returns True if a drag existed
examples: (TC-8404) `_drag_cancel()` during active drag restores prior statusline outcome and leaves board unchanged; cancelling an unmoved press does not touch `#statusline` or `_suppress_click`
module: taskboard/app.py

TaskboardApp._board_drag_start
req: LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: TaskboardApp self, int x, int y
out: bool armed
func: guards _board_mouse_active(); silently refuses foreign lens tasks checked directly on the hit task via origin() and real_board lookup; arms Gantt bar drag (coercing milestones, one-date tasks, and right-clipped bars to "move") or Kanban card drag (only in grouped/lanes with valid hit_map["kanban"]), saving prior #statusline outcome and view_mode
examples: (TC-8402) press on Gantt bar returns `True` with `_drag["kind"] == "gantt"`; press on foreign lens task, matrix Kanban, or behind PlanView returns `False` silently
module: taskboard/app.py

TaskboardApp._board_drag_move
req: LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4
in: TaskboardApp self, int x, int y
out: None
func: cancels if inactive overlay or view changed; activates only on non-zero displacement (x != start_x for Gantt, (x, y) != (start_x, start_y) for Kanban); computes pure Gantt plan_move preview with clamped (eff_sd, eff_dd), None-safe finish dates, and push/conflict count or Kanban real-board phase preview, displaying via sl.show(preview, undo=False) with zero BoardView repaints
examples: (TC-8402) dragging Gantt bar +3d shows `"ends Dec 20 → Dec 23"` on `#statusline` while `task.due_date` stays unchanged; moving back to 0d shows cancel preview
module: taskboard/app.py

TaskboardApp._board_drag_end
req: LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3
in: TaskboardApp self, int x, int y
out: bool handled
func: cancels if inactive/view changed/unmoved; sets _suppress_click=True if active; commits non-zero clamped Gantt move via stage_sel/selection sync + _apply_cascade on real board (1 undo); commits valid real-board Kanban phase change via set_task_phase + save_atomic rollback + _warn_history_error + collapsed-rail neighbor relocation + recompose_lens/refresh_view + say_outcome + _say_ready (1 undo); restores prior_outcome on no-op or invalid drop
examples: (TC-8403) drop Gantt bar +3d commits dates and pushes 1 cascade undo entry; drop clamped to 0d or Kanban drop onto foreign-only lens phase cancels with 0 undo entries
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
BoardView.on_mouse_release -> TaskboardApp._drag_cancel
BoardView.on_click -> TaskboardApp._consume_suppressed_click
TaskboardApp.refresh_view -> TaskboardApp._drag_cancel
TaskboardApp._board_drag_start -> gantt_drag_mode
TaskboardApp._board_drag_move -> gantt_drag_delta
TaskboardApp._board_drag_move -> kanban_col_at
TaskboardApp._board_drag_move -> TaskboardApp._drag_cancel
TaskboardApp._board_drag_end -> gantt_drag_delta
TaskboardApp._board_drag_end -> kanban_col_at
TaskboardApp._board_drag_end -> TaskboardApp._drag_cancel
TaskboardApp.action_focus_exit -> TaskboardApp._drag_cancel
