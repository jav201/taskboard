# Batch 14 inc14b — Mouse II: Context Menu, Passive Hover Echo, Clickable StatusRow/Chips/CalendarModal

## Nodes

_gantt_frame
req: LLR-6404.2
in: Board board, bool show_archived, str? selected_id, date? today, int width, int height, dict? line_map, int tick, str? focus, str? previous, str? pinned_id, bool done_rows, bool staged_hint, dict? hit_map
out: tuple frame
func: records row-0 chip spans for active focus ("focus_exit" on both focus_p and filtered-out focus branches) and staged_hint cue ("toggle_presentation") measured with board_chip prefix and bounded by paint_limit = w - 1 when header truncates else w, without altering painted bytes
examples: (TC-8306) classic Gantt with focus `p1` and staged_hint `True` -> row 0 records `("chip", "focus_exit")` over `" (focused: Alpha)"` and `("chip", "toggle_presentation")` over `" · ⇥ stages"`; narrow truncation omits phantom `"…"` cell
module: taskboard/views.py

stage_gantt
req: LLR-6404.2
in: Board board, StageScope scope, Any sel, date? today, int width, int height, str? search_query, dict? line_map, dict? hit_map
out: tuple result
func: records row-0 chip spans for scope.focused ("focus_exit") and unstaged_n cue ("toggle_presentation") measured with chip_prefix and bounded by paint_limit without altering painted bytes
examples: (TC-8306) Stage Gantt with unstaged project -> row 0 records `("chip", "toggle_presentation")` over `" · 1 without stages (⇥ all)"`
module: taskboard/views.py

_kanban_grouped
req: LLR-6404.2
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, str sort, str group, bool collapsed, str? focus, dict? hit_map
out: tuple result
func: records row-0 focus chip ("focus_exit") bounded by paint_limit and row-1 done-rail header chip ("collapse_toggle") over [rail_x0, rail_x0 + plan.rail_w) BEFORE the empty-board early return so empty focused boards and collapsed rails stay clickable
examples: (TC-8306) grouped Kanban with focus `p1` -> row 0 has `("chip", "focus_exit")` over `" · focus: Alpha"` and row 1 has `("chip", "collapse_toggle")` over done rail header even when collapsed or empty
module: taskboard/views.py

_kanban_lanes
req: LLR-6404.2
in: Board board, bool show_archived, str? selected_id, date today, int w, int height, dict? line_map, str sort, str group, bool collapsed, str? focus, dict? hit_map
out: list rows
func: records row-0 focus chip ("focus_exit") when focused is not None measured with board_chip prefix and bounded by paint_limit without altering painted bytes
examples: (TC-8306) lanes Kanban with focus `p1` -> row 0 has `("chip", "focus_exit")` over `" · focus: Alpha"`
module: taskboard/views.py

undo_suffix_span
req: LLR-6404.1, LLR-6404.5
in: str text, bool undo, Any width
out: tuple? span
func: rejects bool/non-int/non-positive width and undo=False; computes exact display-cell span (x0, min(width, x0 + vis(SUFFIX))) using format_outcome's exact strip_controls + clip(clean, room) measurement
examples: (TC-8305) text `"Moved to Done"`, undo `True`, width `60` -> `(13, 22)` matching `" · u undo"`; width `True` or `0` or undo `False` -> `None`
module: taskboard/ribbon.py

StatusLine._paint
req: LLR-6403.4, LLR-6403.5
in: StatusLine self
out: None
func: renders format_outcome(_text, _undo, w) when _text is non-empty, else muted markup-inert Text(clip(clean(_hover), w)) when _hover is non-empty, else empty Text (using plain assignments so markup census verifies inertness)
examples: (TC-8304) `_text="Saved"`, `_hover="Alpha"` -> paints `"Saved"` outcome; `_text=""`, `_hover="Alpha\x07 [red]x[/]"` -> paints literal `"Alpha [red]x[/]"` in mut tone
module: taskboard/ribbon.py

StatusLine.set_hover
req: LLR-6403.4, LLR-6403.5
in: StatusLine self, str text
out: None
func: deduplicates identical hover strings, stores _hover, and repaints StatusLine only when _text is empty so active outcomes are never clobbered
examples: (TC-8304) `set_hover("Alpha · Doing")` with `_text=""` -> updates painted text; with `_text="Saved"` -> keeps painted outcome unchanged
module: taskboard/ribbon.py

StatusLine.show
req: LLR-6403.4
in: StatusLine self, str text, bool undo
out: None
func: sets _text and _undo, clears _hover, and repaints StatusLine
examples: (TC-8304) `show("Moved", True)` after hover echo -> replaces hover with outcome `"Moved · u undo"`
module: taskboard/ribbon.py

StatusLine.clear
req: LLR-6403.4
in: StatusLine self
out: None
func: resets _text, _undo, and _hover and repaints blank StatusLine
examples: (TC-8304) `clear()` -> `outcome == ("", False)` and painted text is `""`
module: taskboard/ribbon.py

StatusLine.on_click
req: LLR-6404.1, LLR-6404.5
in: StatusLine self, Click event
out: None
func: rejects bool/non-left button, bool/non-int coords, non-main screen, empty _text or _undo=False, and y != padding.top; when cx falls inside undo_suffix_span(_text, _undo, _content_width()), stops event and awaits app.run_action("undo")
examples: (TC-8305) left-click on `" · u undo"` -> dispatches `"undo"`; click on outcome text, hover text, bool coord, or behind modal -> no-op
module: taskboard/ribbon.py

Counter.on_click
req: LLR-6404.1, LLR-6404.5
in: Counter self, Click event
out: None
func: rejects bool/non-left button, bool/non-int coords, non-main screen, hidden Counter or cells <= 0, and y != padding.top; when 0 <= cx < self.cells, stops event and awaits app.run_action("tray")
examples: (TC-8305) left-click on visible `"#counter"` -> toggles notice tray; click on hidden counter, padding, bool coord, or behind modal -> no-op
module: taskboard/ribbon.py

ContextMenu
req: LLR-6403.1, LLR-6403.2, LLR-6403.3, LLR-6403.5
in: list items, tuple anchor, str title
out: ContextMenu screen
func: ModalScreen[str | None] registered in test_modal_keys INVENTORY with zero Button widgets; computes content-based box width/height capped to terminal size and clamps offset in on_mount and on_resize; uses frame border (accent only on cursor); renders markup-inert Text rows; box.region.contains(screen_x, screen_y) detects outside click; left click on item row or Enter dismisses with action; Esc/outside click dismisses with None
examples: (TC-8302) items `[("e", "Edit", "edit")]`, anchor `(999, 999)`, title `"T\x07[red]x[/]"` -> clamps inside screen, renders literal title, left-click item returns `"edit"`, click outside returns `None`
module: taskboard/modals.py

calendar_day_at
req: LLR-6404.4, LLR-6404.5
in: int year, int month, Any x, Any y
out: date? day
func: maps CalendarModal #cal-grid content-local (x, y) to date or None, rejecting bools, negative/OOB coordinates, y==0 weekday header, and x % 3 == 2 separator gaps
examples: (TC-8308) `(2026, 12, 0, 0)` -> `None`; `(2026, 12, 2, 1)` -> `None`; `(2026, 12, True, 1)` -> `None`; `(2026, 12, 3, 1)` -> `date(2026, 12, 1)`
module: taskboard/modals.py

calendar_month_arrow_at
req: LLR-6404.4, LLR-6404.5
in: str title_plain, Any x, Any y
out: int? delta
func: maps CalendarModal #cal-title content-local (x, y) to -1 for "‹" or "[", +1 for "›" or "]", or None for non-arrow cells, y != 0, or bool/negative/OOB coordinates
examples: (TC-8308) title `"‹ December 2026 ›  —  ... [ ] month ..."`, x `0`, y `0` -> `-1`; x on `"›"` -> `1`; x on `"December"` -> `None`
module: taskboard/modals.py

CalendarModal._title_text
req: LLR-6404.4
in: CalendarModal self
out: Text title
func: builds markup-inert Text with dim "‹ ", bold month-year, dim " ›", and existing "[ ] month" key hint preserved intact
examples: (TC-8308) `_sel=date(2026, 10, 15)` -> contains bold `"October 2026"`, `"‹ "`, `" ›"`, and `"[ ] month"` without backslashes
module: taskboard/modals.py

CalendarModal.on_click
req: LLR-6404.4, LLR-6404.5
in: CalendarModal self, Click event
out: None
func: validates non-bool button==1 and screen_x/screen_y; resolves visible target via get_widget_at(screen_x, screen_y) and content_region.contains; maps #cal-grid clicks with _last_day_click cache so double-clicking adjacent-month dim days picks the initial day without month-switch drift; maps #cal-title clicks to month(-1/+1) clearing _last_day_click
examples: (TC-8308) single-click day `22` updates `_sel` to `"2026-12-22"`; double-click out-of-month `"2026-11-30"` dismisses `"2026-11-30"`; click `"›"` advances to January 2027
module: taskboard/modals.py

BoardView.on_click
req: LLR-6403.1, LLR-6403.5
in: BoardView self, Click event
out: None
func: rejects bool/non-int button and coords; dispatches button==1 to app._board_click and button==3 to app._board_context_menu(event.x, event.y, event.screen_x, event.screen_y), stopping handled events
examples: (TC-8301) right-click `button=3` on card -> calls `_board_context_menu` and stops event; bool button `True` -> ignored
module: taskboard/app.py

BoardView.on_mouse_move
req: LLR-6403.4, LLR-6403.5
in: BoardView self, MouseMove event
out: None
func: rejects bool/non-int coords and forwards local (event.x, event.y) to app._board_hover without ever calling self.refresh or self.update on BoardView
examples: (TC-8304) hover sweep across BoardView -> `render_line == 0`, `refresh == 0`, `#statusline` echoes hovered task
module: taskboard/app.py

BoardView.on_leave
req: LLR-6403.4
in: BoardView self, Leave event
out: None
func: clears statusline hover echo via app._board_hover_clear without repainting BoardView
examples: (TC-8304) pointer leaves BoardView -> `#statusline` hover echo cleared to `""`
module: taskboard/app.py

TaskboardApp.__init__
req: LLR-6403.4
in: TaskboardApp self, Any board_path, float team_sync_interval, Any registry
out: None
func: initializes _last_hover_hit to None alongside _hit_map and _last_click
examples: (TC-8304) freshly initialized TaskboardApp has `_last_hover_hit is None`
module: taskboard/app.py

TaskboardApp.refresh_view
req: LLR-6403.4
in: TaskboardApp self
out: None
func: clears stale hover echo via _board_hover_clear when redrawing the board so view switches and mutations never leave stale hover text (never clobbering active outcomes)
examples: (TC-8304) switching views after hover clears `#statusline` hover echo while preserving active outcomes
module: taskboard/app.py

TaskboardApp.say_outcome
req: LLR-6403.4
in: TaskboardApp self, str text, bool undo
out: None
func: resets _last_hover_hit to None when showing an outcome so subsequent hover after outcome clear re-echoes cleanly
examples: (TC-8304) `say_outcome("Saved", True)` clears `_last_hover_hit` to `None`
module: taskboard/app.py

TaskboardApp._clear_outcome
req: LLR-6403.4
in: TaskboardApp self
out: None
func: resets _last_hover_hit to None when clearing an outcome so subsequent pointer movement over the same target echoes cleanly
examples: (TC-8304) `_clear_outcome()` resets `_last_hover_hit` to `None`
module: taskboard/app.py

TaskboardApp._context_menu_items
req: LLR-6403.1, LLR-6403.5
in: TaskboardApp self
out: list items
func: projects ordered task-scoped (show, label, action) entries strictly from keymap.KEYMAP filtered by view_mode, active _stage_scope for stage_move, and self.check_action(base, params) parsed via textual.actions.parse
examples: (TC-8301) in `"kanban"` -> includes `("↵", "Details", "details")` and `("e", "Edit", "edit")` and excludes `"< Stage−"`; in Stage Gantt -> includes `"< Stage−"`
module: taskboard/app.py

TaskboardApp._board_context_menu
req: LLR-6403.1, LLR-6403.2, LLR-6403.5
in: TaskboardApp self, int x, int y, int screen_x, int screen_y
out: bool handled
func: when _board_mouse_active() and hit_at(_hit_map, x, y) hits a live task and _context_menu_items() is non-empty, clears hover, selects task (with stage_sel sync in Stage Gantt), refreshes board, and pushes ContextMenu anchored at (screen_x, screen_y) with async callback verifying chosen in offered_actions and _board_mouse_active() before await run_action(chosen)
examples: (TC-8301) right-click on card `t2` in Kanban -> selects `t2` and pushes `ContextMenu`; right-click behind modal or on empty canvas -> `False`
module: taskboard/app.py

TaskboardApp._board_hover
req: LLR-6403.4, LLR-6403.5
in: TaskboardApp self, int x, int y
out: None
func: deduplicates hit_at(_hit_map, x, y) against _last_hover_hit when _board_mouse_active() and updates #statusline via set_hover with a safe control-stripped summary across task/stage/entry/setup/chip targets (or clears when inactive/miss) with zero BoardView repaints
examples: (TC-8304) move over task `t1` -> `#statusline` echoes `"Alpha Backlog · Backlog · due 2026-12-19"`; move over empty -> `""`
module: taskboard/app.py

TaskboardApp._board_hover_clear
req: LLR-6403.4
in: TaskboardApp self
out: None
func: resets _last_hover_hit to None and calls #statusline.set_hover("")
examples: (TC-8304) `_board_hover_clear()` -> `_last_hover_hit is None` and `#statusline` hover is `""`
module: taskboard/app.py

TaskboardApp._board_click
req: LLR-6404.3
in: TaskboardApp self, int x, int y, int chain
out: bool handled
func: reuses _last_click on chain>=2 only for task/setup hits; for kind=="chip" clears _last_click, checks isinstance(target, str) and target in _CHIP_ACTIONS and check_action(target, ()), clearing focused_project_id directly for "focus_exit" (preserving search_query and lens) or calling action_toggle_presentation / action_collapse_toggle
examples: (TC-8307) left-click on `("chip", "focus_exit")` clears `focused_project_id` while keeping `search_query`; injected `("chip", "quit")` or unhashable `("chip", [])` returns `False`
module: taskboard/app.py

## Edges

BoardView.on_click -> TaskboardApp._board_click
BoardView.on_click -> TaskboardApp._board_context_menu
BoardView.on_mouse_move -> TaskboardApp._board_hover
BoardView.on_leave -> TaskboardApp._board_hover_clear
TaskboardApp.refresh_view -> TaskboardApp._board_hover_clear
TaskboardApp._board_context_menu -> TaskboardApp._board_hover_clear
TaskboardApp._board_context_menu -> TaskboardApp._context_menu_items
TaskboardApp._board_context_menu -> ContextMenu
TaskboardApp._board_hover -> StatusLine.set_hover
TaskboardApp._board_hover_clear -> StatusLine.set_hover
StatusLine.set_hover -> StatusLine._paint
StatusLine.show -> StatusLine._paint
StatusLine.clear -> StatusLine._paint
StatusLine.on_click -> undo_suffix_span
CalendarModal.on_click -> calendar_day_at
CalendarModal.on_click -> calendar_month_arrow_at
