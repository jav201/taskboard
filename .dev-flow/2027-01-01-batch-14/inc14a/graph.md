# Batch 14 inc14a — Mouse I: Pure Hit-Map Geometry, Click/Wheel, Clickable KeyBar

## Nodes

_add_hit
req: LLR-6401.1
in: dict? hit_map, int y, int x0, int x1, str kind, Any target
out: None
func: appends one horizontal span (x0, x1, kind, target) onto hit_map["rows"][y] when hit_map is a dict, y >= 0, and x1 > x0
examples: (TC-8201) hit_map `{}`, y `4`, x0 `0`, x1 `30`, kind `"task"`, target `"t1"` -> `hit_map["rows"][4] == [(0, 30, "task", "t1")]`
module: taskboard/views.py

_shift_hit_map
req: LLR-6401.1
in: dict? hit_map, int delta, int min_y
out: None
func: shifts row keys >= min_y in hit_map["rows"], bar y coordinates >= min_y in hit_map["gantt"]["bars"], and hit_map["kanban"]["body_y0"] >= min_y by delta while leaving rows < min_y (e.g. row 0 header) intact
examples: (TC-8201) hit_map with row 0 header, row 3 task, gantt bar at y 3, kanban body_y0 3, delta `2`, min_y `1` -> row 0 unchanged, row 5, bar y 5, body_y0 5
module: taskboard/views.py

hit_at
req: LLR-6401.2
in: Any hit_map, Any x, Any y
out: tuple? target
func: rejects bool/non-int/negative coordinates and non-dict hit_map or rows containers, returning the first valid (kind, target) span in rows[y] with x0 <= x < x1 or None
examples: (TC-8202) x `True` -> `None`; x `-1` -> `None`; hit_map `"bad"` -> `None`; x `5` inside `(0, 20, "task", "t1")` -> `("task", "t1")`
module: taskboard/views.py

render_view
req: LLR-6401.1
in: str mode, Board board, bool show_archived, str? selected_id, dict? line_map, dict? hit_map
out: Text frame
func: passes caller-owned hit_map through every selectable view renderer, uses internal line_map when line_map is None and hit_map is given for linear views (swimlanes waves, agenda), and shifts hit_map by +2 with min_y=1 when search overlay is active
examples: (TC-8201) mode `"kanban"`, query `"alpha"`, hit_map `{}` -> card spans shifted +2 rows below search bar while row 0 stays unshifted
module: taskboard/views.py

render_swimlanes
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, int tick, str presentation, dict? hit_map
out: Text frame
func: forwards hit_map to _grid_render in grid presentation and populates full-row task spans in waves presentation
examples: (TC-8201) grid presentation with 2 columns -> column 0 and column 1 tasks occupy disjoint horizontal spans on shared y
module: taskboard/views.py

_grid_render
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date today, int width, int height, dict? line_map, dict? hit_map
out: Text frame
func: records column-scoped spans (ci * (col_w + 1), ci * (col_w + 1) + col_w, "task", tid) for every task row across the 1..2 side-by-side project panels
examples: (TC-8201) 2-column grid at width 118 -> clicking column 1 returns right-panel task id, never column 0's task id
module: taskboard/views.py

render_gantt
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, int tick, str? focus, str? previous, bool staged_hint, dict? hit_map
out: Text frame
func: forwards hit_map into _gantt_frame and returns the rendered classic Gantt frame unchanged
examples: (TC-8201) render_gantt with hit_map={} -> populates hit_map["rows"] and hit_map["gantt"]
module: taskboard/views.py

_gantt_frame
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, int tick, str? focus, str? previous, bool staged_hint, dict? hit_map
out: tuple frame_info
func: records per-milestone _lane_marks horizontal spans before fallback full-row task spans, populates hit_map["gantt"] = {ax, label_w, field_x0, field_w, chip_w, bars: {tid: (y, x0, x1)}}, and calls _shift_hit_map(hit_map, 1, 1 + GANTT_RULER_ROWS) when milestone strip is inserted
examples: (TC-8201) gantt row with two milestones in one lane -> clicking milestone 2 x hits milestone 2 id; task bar records exact (y, x0, x1) clamped to [field_x0, field_x0 + field_w]
module: taskboard/views.py

stage_gantt
req: LLR-6401.1
in: Board board, StageScope scope, tuple? sel, date? today, int width, int height, str? search_query, dict? line_map, dict? hit_map
out: tuple frame_and_rows
func: populates hit_map["rows"] from every drawn stage, task, and roadblock entry row plus identical-schema hit_map["gantt"] = {ax, label_w, field_x0, field_w, chip_w, bars} without mutating rendered text
examples: (TC-8201) stage_gantt with stage `s1` on row 4 and task `t1` on row 5 -> `hit_at(hm, 10, 4) == ("stage", ("stage", pid, "s1"))` and `hit_at(hm, 10, 5) == ("task", t1.id)`
module: taskboard/views.py

render_kanban
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, str presentation, str sort, str group, bool collapsed, str? focus, dict? hit_map
out: Text frame
func: forwards hit_map into _kanban_grouped, _kanban_lanes, or _kanban_matrix while keeping rendered output byte-identical
examples: (TC-8201) render_kanban(..., presentation="grouped", hit_map={}) -> populates card spans and hit_map["kanban"]
module: taskboard/views.py

_kanban_grouped
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, dict? hit_map
out: tuple rows_and_pinned
func: carries per-row column-scoped spans (both rows of every open card and both rows of every rail done item) separately from line_map, emits hits only after _fold_keep and cut slicing, and writes hit_map["kanban"] = {cols: [(x0, x1, phase, is_rail), ...], body_y0}
examples: (TC-8201) two cards `t1` in col 0 and `t2` in col 1 on same y (and row y+1) -> clicking row y+1 in col 1 returns `("task", t2.id)` and `hit_map["kanban"]["cols"]` includes done rail with `is_rail=True`
module: taskboard/views.py

_kanban_lanes
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, dict? hit_map
out: list lines
func: records column-scoped (x0, x1, "task", tid) spans for every drawn lane card starting at label_w + 1 and writes hit_map["kanban"] = {cols: [(x0, x1, phase, False), ...], body_y0: 3}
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
func: dispatches hit_map and exact base_y into all six Focus helpers (tiles, stale, review, inspector, cards, images)
examples: (TC-8201) focus presentation `"stale"` -> tile hits start at base_y `2` with exact gap_widths x offsets
module: taskboard/views.py

_focus_tiles
req: LLR-6401.1
in: Board board, list tasks, str? selected_id, date today, int inner, dict? line_map, bool show_project_headers, dict? hit_map, int base_y
out: list lines
func: records (x0, x0 + TILE_W, "task", t.id) using computed gap_widths across all 11 rows of each tile offset by base_y
examples: (TC-8201) 2 side-by-side tiles at width 120 with base_y `1` -> right tile starts at `TILE_W + gap_widths[0]` for all 11 rows
module: taskboard/views.py

_focus_cards
req: LLR-6401.1
in: Board board, list tasks, str? selected_id, date today, int inner, dict? line_map, dict? hit_map, int base_y
out: list lines
func: records (0, inner, "task", t.id) for every painted body row of each focus card (excluding separator rules) offset by base_y
examples: (TC-8201) 4-row focus card starting at local_y 0 with base_y 1 -> rows 1..4 map to `("task", t.id)`
module: taskboard/views.py

_focus_review
req: LLR-6401.1
in: Board board, list tasks, str? selected_id, date today, int inner, dict? line_map, dict? hit_map, int base_y
out: list lines
func: records left detail pane [0, w_l) for selected task and right queue pane [w_l + gap, w_l + gap + w_r) for each queued task row
examples: (TC-8201) review layout -> clicking left pane selects current task; clicking right pane row selects queued task
module: taskboard/views.py

_focus_stale
req: LLR-6401.1
in: Board board, list tasks, str? selected_id, date today, int inner, dict? line_map, dict? hit_map
out: list lines
func: delegates to _focus_tiles with show_project_headers=False and base_y=2 below header and pressure strip
examples: (TC-8201) stale layout -> first tile row maps at y `2`
module: taskboard/views.py

_focus_inspector
req: LLR-6401.1
in: Board board, list tasks, str? selected_id, date today, int inner, dict? line_map, dict? hit_map, int base_y
out: list lines
func: records left list pane [0, left_w) per listed task and right detail pane [left_w + 1, inner) for selected task
examples: (TC-8201) inspector layout -> clicking right detail pane does not hijack selection to adjacent left-list task
module: taskboard/views.py

_focus_images
req: LLR-6401.1
in: Board board, list tasks, str? selected_id, date today, int inner, dict? line_map, dict? hit_map, int base_y
out: list lines
func: records (0, inner, "task", t.id) across both rows of image cards and single rows of compact cards offset by base_y
examples: (TC-8201) focus images card -> both row 1 and row 2 hit `("task", t.id)`
module: taskboard/views.py

render_chainmap
req: LLR-6401.1
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, dict? hit_map
out: Text frame
func: records 2-row tile rects [col_x, col_x + tile_w) for linked tiles and full-row spans for unlinked tiles, bounded by y < 1 + max(0, body_h)
examples: (TC-8201) chainmap with depth-0 tile `t1` and depth-1 tile `t2` on same row -> clicking col 1 hits `t2`
module: taskboard/views.py

render_setup
req: LLR-6401.1
in: dict? setup_state, Board board, int width, int height, TeamState? team_state, dict? hit_map
out: Text frame
func: tracks pre-window interactive row targets across all 4 setup sections (excluding non-selectable next-off preview) and emits post-window ("setup", (sec, row)) hits omitting rows replaced by up/down more indicators
examples: (TC-8201) setup at height 24 -> windowed calendar rows map to exact post-window y and `↑ more`/`↓ more` lines return `None`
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
func: guards left button, len(screen_stack) == 1, screen is active top screen, and event.y == padding.top; adjusts event.x by padding.left, resolves Key via bar_hit_map, stops event, and awaits app.run_action(key.action)
examples: (TC-8208) left click on `3 Gantt` on main screen -> switches to gantt; click behind TaskDetails modal -> ignored
module: taskboard/keymap.py

TaskboardApp.__init__
req: LLR-6401.1, LLR-6401.4
in: str? board_path
out: None
func: initializes self._hit_map = {} and self._last_click = None on app construction
examples: (TC-8201) fresh TaskboardApp has empty `_hit_map` and `_last_click is None`
module: taskboard/app.py

TaskboardApp.refresh_view
req: LLR-6401.1
in: None
out: None
func: clears self._hit_map when no board widget exists and resets self._hit_map = {} inside every iteration of the 3-pass render loop before calling render_view(..., hit_map=self._hit_map)
examples: (TC-8201) Stage Gantt heal pass 2 resets `_hit_map` so zero stale pass-1 spans remain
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
func: rejects clicks unless len(screen_stack) == 1, _when_strip is None, not _tray_open, and not _pinfo_open; caches (x, y, kind, target) on chain==1 and reuses on chain>=2 at same (x, y) to prevent recenter drift; updates selected_task_id or stage_sel+_mirror_stage_sel or setup cursor, refreshes, and on chain>=2 opens details for tasks or dispatches setup toggle/edit for setup rows (never opening details on stage/entry rows)
examples: (TC-8203) single click on Stage Gantt task sets `stage_sel == ("task", tid)` and `selected_task_id == tid`; (TC-8204) double click on lower Setup row preserves target across recentering and invokes toggle or edit
module: taskboard/app.py

Viewport.on_mouse_scroll_up
req: LLR-6401.5, LLR-6401.6
in: MouseScrollUp event
out: None
func: delegates wheel-up to app._board_wheel(-1) and calls event.stop() and event.prevent_default() only when handled
examples: (TC-8205) wheel up in kanban -> moves cursor -1 and stops native scroll; wheel up in flow -> leaves native scroll intact
module: taskboard/app.py

Viewport.on_mouse_scroll_down
req: LLR-6401.5, LLR-6401.6
in: MouseScrollDown event
out: None
func: delegates wheel-down to app._board_wheel(1) and calls event.stop() and event.prevent_default() only when handled
examples: (TC-8205) wheel down in gantt -> moves cursor +1 and stops native scroll
module: taskboard/app.py

TaskboardApp._board_wheel
req: LLR-6401.5, LLR-6401.6
in: int delta
out: bool handled
func: guards len(screen_stack) == 1, _when_strip is None, not _tray_open, not _pinfo_open, and view_mode in ("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap", "setup"); calls action_cursor(delta) and returns True, else returns False
examples: (TC-8205) kanban main screen -> calls `action_cursor(delta)` and returns True; (TC-8206) modal, tray, pinfo drawer, strip, or flow view -> returns False
module: taskboard/app.py
