# Batch 14 inc14a — Mouse I: Pure Hit-Map Geometry, Click/Wheel, Clickable KeyBar

## Nodes

_add_hit
req: LLR-6401.1
in: dict? hit_map, int y, int x0, int x1, str kind, Any target
out: None
func: appends one horizontal span (x0, x1, kind, target) onto hit_map["rows"][y] when hit_map is not None and x1 > x0
examples: (TC-8201) hit_map `{}`, y `4`, x0 `0`, x1 `30`, kind `"task"`, target `"t1"` -> `hit_map["rows"][4] == [(0, 30, "task", "t1")]`
module: taskboard/views.py

_shift_hit_map
req: LLR-6401.1
in: dict? hit_map, int delta, int min_y
out: None
func: shifts row keys >= min_y in hit_map["rows"] and bar y coordinates in hit_map["gantt"]["bars"] by delta after overlay or strip insertion
examples: (TC-8201) hit_map with row 3 and bar at y 3, delta `2`, min_y `0` -> row 5 and bar at y 5
module: taskboard/views.py

hit_at
req: LLR-6401.2
in: dict? hit_map, Any x, Any y
out: tuple? target
func: validates integer non-negative coordinates and hit_map dict, returning the first (kind, target) span in hit_map["rows"][y] with x0 <= x < x1 or None
examples: (TC-8202) negative x `-1` -> `None`; non-int `"a"` -> `None`; x `5` inside `(0, 20, "task", "t1")` -> `("task", "t1")`
module: taskboard/views.py

render_view
req: LLR-6401.1
in: str mode, Board board, bool show_archived, str? selected_id, dict? line_map, dict? hit_map
out: Text frame
func: passes caller-owned hit_map through the dispatched view renderer, fills full-width task spans from line_map for linear views (swimlanes, agenda), and shifts hit_map by +2 when search overlay is active
examples: (TC-8201) mode `"kanban"`, query `"alpha"`, hit_map `{}` -> card spans shifted +2 rows below search bar with zero style.meta
module: taskboard/views.py

_gantt_frame
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, int width, int height, dict? line_map, dict? hit_map
out: tuple frame_info
func: records full-row task spans in hit_map["rows"] plus gantt axis metadata (ax, label_w, field_x0, field_w, chip_w, bars) and shifts rows >= 1 + GANTT_RULER_ROWS by +1 when milestone strip is inserted
examples: (TC-8201) classic gantt render with task `t1` on row 4 -> `hit_map["rows"][4]` maps `(0, w, "task", t1.id)` and `hit_map["gantt"]["ax"]` is GanttAxis
module: taskboard/views.py

stage_gantt
req: LLR-6401.1
in: Board board, StageScope scope, tuple? sel, date? today, int width, int height, str? search_query, dict? line_map, dict? hit_map
out: tuple frame_and_rows
func: populates hit_map["rows"] from every drawn stage, task, and roadblock entry row plus hit_map["gantt"] axis and task bar coordinates without mutating rendered text
examples: (TC-8201) stage_gantt with stage `s1` on row 4 and task `t1` on row 5 -> `hit_at(hm, 10, 4) == ("stage", ("stage", pid, "s1"))` and `hit_at(hm, 10, 5) == ("task", t1.id)`
module: taskboard/views.py

_kanban_grouped
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, dict? hit_map
out: tuple rows_and_pinned
func: records exact column-scoped (x0, x1, "task", tid) spans across both rows of each drawn card, rail done titles in [rail_x0, rail_x1), and column/rail phase ranges in hit_map["kanban"]
examples: (TC-8201) two cards `t1` in col 0 and `t2` in col 1 on the same y -> `hit_at(hm, 2, y) == ("task", t1.id)` and `hit_at(hm, col1_x + 2, y) == ("task", t2.id)`
module: taskboard/views.py

_kanban_lanes
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, dict? hit_map
out: list lines
func: records exact column-scoped (x0, x1, "task", tid) spans for every drawn lane card and column phase ranges in hit_map["kanban"]
examples: (TC-8201) kanban lanes render with card in column 1 -> `hit_at(hm, col1_x + 1, y) == ("task", tid)`
module: taskboard/views.py

_kanban_matrix
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, dict? hit_map
out: list lines
func: records phase-bucket task hits inside each project matrix row and project label hit to the project's first visible task
examples: (TC-8201) matrix row for project `p1` with task `t1` in col 0 -> `hit_at(hm, label_w + 2, y) == ("task", t1.id)`
module: taskboard/views.py

render_focus
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, str presentation, dict? hit_map
out: Text frame
func: records multi-column tile rects (all 11 rows x TILE_W) in tiles presentation and full-row task spans in cards, review, stale, inspector, and images presentations
examples: (TC-8201) focus tiles with 2 side-by-side tasks -> clicking right tile x hits task 2 on every row of the 11-row tile
module: taskboard/views.py

render_chainmap
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, dict? hit_map
out: Text frame
func: records 2-row tile rects [col_x, col_x + tile_w) for linked chain tiles and full-row spans for unlinked open tiles
examples: (TC-8201) chainmap with depth-0 tile `t1` and depth-1 tile `t2` on same row -> clicking col 1 hits `t2`
module: taskboard/views.py

render_setup
req: LLR-6401.1
in: dict? setup_state, Board board, int width, int height, dict? hit_map
out: Text frame
func: records full-row ("setup", (section_idx, row_idx)) spans for every navigable row in the Setup screen
examples: (TC-8201) setup render -> clicking team mode row returns `("setup", (0, 0))`
module: taskboard/views.py

bar_hit_map
req: LLR-6402.1
in: int width, str view, str layer
out: list spans
func: pairs fit_bar(width, view, layer) entries with bar_keys(view, layer) and returns [(x0, x1, Key)] measured in display cells matching render_key_bar exactly
examples: (TC-8207) width `118`, view `"kanban"`, layer `"primary"` -> each `(x0, x1, key)` slices `key_bar_plain(118, "kanban", "primary")` to that key's rendered text
module: taskboard/keymap.py

KeyBar.on_click
req: LLR-6402.2
in: Click event
out: None
func: handles left clicks on KeyBar by subtracting left padding, resolving the clicked Key via bar_hit_map, stopping propagation, and awaiting app.run_action(key.action)
examples: (TC-8208) left click on `3 Gantt` in KeyBar -> `app.view_mode == "gantt"`; click on gap or right-click -> no-op
module: taskboard/keymap.py

TaskboardApp.refresh_view
req: LLR-6401.1
in: None
out: None
func: initializes fresh self._hit_map dict and passes hit_map=self._hit_map into render_view on every render pass
examples: (TC-8201) after refresh_view on kanban -> `self._hit_map["rows"]` holds drawn card spans
module: taskboard/app.py

BoardView.on_click
req: LLR-6401.3, LLR-6401.4, LLR-6401.6
in: Click event
out: None
func: forwards left-button board clicks (event.x, event.y, event.chain) to self.app._board_click and stops event when handled
examples: (TC-8203) left click on card `t2` -> calls `app._board_click(x, y, chain=1)`
module: taskboard/app.py

TaskboardApp._board_click
req: LLR-6401.3, LLR-6401.4, LLR-6401.6
in: int x, int y, int chain
out: bool handled
func: rejects clicks behind modals/pushed screens/when-strip, resolves hit_at(self._hit_map, x, y), selects task/stage/entry/setup row, refreshes view, and opens details (or toggles/edits setup row) when chain >= 2
examples: (TC-8203) single click on card `t2` -> `selected_task_id == t2.id`; (TC-8204) double click (`chain=2`) -> pushes `TaskDetails` for `t2`
module: taskboard/app.py

Viewport.on_mouse_scroll_up
req: LLR-6401.5, LLR-6401.6
in: MouseScrollUp event
out: None
func: delegates wheel-up to app._board_wheel(-1) and stops/prevents default scroll only when handled
examples: (TC-8205) wheel up in kanban -> moves cursor -1 and stops native scroll; wheel up in flow -> leaves native scroll intact
module: taskboard/app.py

Viewport.on_mouse_scroll_down
req: LLR-6401.5, LLR-6401.6
in: MouseScrollDown event
out: None
func: delegates wheel-down to app._board_wheel(1) and stops/prevents default scroll only when handled
examples: (TC-8205) wheel down in gantt -> moves cursor +1 and stops native scroll
module: taskboard/app.py

TaskboardApp._board_wheel
req: LLR-6401.5, LLR-6401.6
in: int delta
out: bool handled
func: guards main screen (len(screen_stack) == 1), no when-strip, no active pinfo drawer, and view_mode in selectable views, calling action_cursor(delta) and returning True, else returning False
examples: (TC-8205) kanban main screen -> calls `action_cursor(delta)` and returns True; (TC-8206) modal open or flow view -> returns False
module: taskboard/app.py
