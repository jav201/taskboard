# Rulings, inc14c

E3 builder: gemini-pro

E5 builder: gemini-pro

Conductor: gemini-pro

E3 reviewer: design-security-gemini (gemini-pro)

E3 reviewer: design-security-qwen (qwen3.5-9b-16k)

E5 reviewer: code-security-gemini (gemini-pro)

E5 reviewer: code-security-qwen (qwen3.5-9b-16k)

| Id | Stage | Severity | Ruling | Where |
|---|---|---|---|---|
| F-1 | E3 | BLOCKER | fixed | `inc14c/01-requirements.md` LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3 and `inc14c/graph.md` BoardView.on_mouse_down, on_mouse_move, on_click, _drag_cancel, _board_drag_end (reset _suppress_click on fresh MouseDown, require non-zero displacement to activate, suppress trailing Click on Escape cancel of active drag, limit click suppression to button==1) |
| F-2 | E3 | BLOCKER | fixed | `tests/test_perf_floor.py` test_TC_5151_a_drag_selects_nothing (authorizes updating TC-5151 to verify zero-repaint drag on empty Kanban canvas plus zero text-selection/pre-drop repaint during `(2, 5) -> (60, 5)` card drag while keeping HLR-5006 / LLR-5006.1 and `ALLOW_SELECT = False` intact) |
| F-3 | E3 | BLOCKER | fixed | `inc14c/01-requirements.md` LLR-6405.5, LLR-6406.2, LLR-6406.4 and `inc14c/graph.md` _board_drag_start, _board_drag_move, _board_drag_end (silent origin() check on hit task for LensBoard foreign refusal, reject foreign-only merged lens phases before set_task_phase, mutate real_board and call recompose_lens) |
| F-4 | E3 | BLOCKER | fixed | `inc14c/01-requirements.md` LLR-6405.1..4 and `inc14c/graph.md` _task_bar_bounds, _board_drag_start, _board_drag_move, _board_drag_end (align _task_bar_bounds to 1-cell milestone/same-day bars and ranged due/start-only bars, coerce milestones/one-date/right-clipped bars to move, cancel on 0 clamped delta, guard None finish dates and flag conflicts) |
| F-5 | E3 | BLOCKER | fixed | `inc14c/01-requirements.md` LLR-6405.5, LLR-6406.1, LLR-6406.3 and `inc14c/graph.md` gantt_drag_delta, _shift_hit_map, _kanban_grouped, _kanban_lanes, kanban_col_at, BoardView.on_mouse_move, on_mouse_up (bound cur_x/k against OverflowError, add kanban body_y1 excluding fold rows/bottom rules, reject outside-#viewport Kanban drops) |
| F-6 | E3 | MAJOR | fixed | `inc14c/01-requirements.md` LLR-6405.4, LLR-6406.3 and `inc14c/graph.md` BoardView.on_mouse_release, TaskboardApp.refresh_view, _board_drag_move, _board_drag_end (cancel drag on MouseRelease capture loss, overlay/view change, or external refresh_view) |
| F-7 | E3 | MAJOR | fixed | `inc14c/01-requirements.md` LLR-6405.3, LLR-6406.2, LLR-6406.4 and `inc14c/graph.md` _board_drag_start, _board_drag_move, _board_drag_end (Kanban collapsed/narrow rail relocation + save_atomic rollback + _say_ready + _warn_history_error, Stage Gantt stage_sel sync, matrix guard, sl.show preview with reset on 0-delta/same-col) |
| F-8 | E3 | MINOR | fixed | `inc14c/graph.md` BoardView.on_mouse_up (ignore non-left releases not in (0, 1) or bool while drag is active; cancel safely on invalid release coords) |
| F-9 | E5 | BLOCKER | fixed | `taskboard/app.py` _board_drag_start validates dict hit_map, GanttAxis w/k/field_x0 finiteness and wraps end_cell against OverflowError/ZeroDivisionError |
| F-10 | E5 | BLOCKER | fixed | `taskboard/app.py` _board_drag_start guards dict hit_map and requires kanban_col_at(hit_map, x, y) is not None before arming Kanban drag |
| F-11 | E5 | MAJOR | fixed | `taskboard/app.py` BoardView.on_click ignores clicks while _drag is active (blocking mid-drag right-click ContextMenu) and BoardView.on_mouse_down cancels stale _drag before clearing _suppress_click |
| F-12 | E5 | MAJOR | fixed | `taskboard/app.py` _board_drag_start coerces inverted s >= d bars to move and _gantt_effective_deltas/_board_drag_move/_board_drag_end guard extreme stored dates against OverflowError |
| F-13 | E5 | MINOR | fixed | `taskboard/views.py` _task_bar_bounds returns None for off-window 1-day bars (s == d) and narrow milestones (ax.w < 3) matching _gantt_bar/gantt_milestone_cells |
| F-14 | E5 | MINOR | fixed | `taskboard/app.py` _board_drag_move reads canonical plan.project_end_before and plan.project_end_after (removed duplicate _project_finish_with) |
| F-15 | E5 | MAJOR | fixed | `tests/test_batch14_inc14c.py` test_tc_8401..8409 expanded to earn all 9 full marks against every requirement clause and negative control |
| F-16 | E5 | MINOR | rejected | `taskboard/views.py` and `taskboard/app.py` Qwen E5 notes claiming missing on_mouse_move, uninitialized hit_map["kanban"], or uncleared _drag rejected (all three are explicitly present in diff at app.py:169, app.py:6948, views.py:7684/8028) |
| F-17 | E5 | MAJOR | fixed | `taskboard/app.py` _board_drag_end reports atomic save failure via say_outcome(..., undo=False) instead of adding an unbaselined notify() call site so HLR-5801 call-site census (test_tray_model.py, test_tray_app.py) stays exact without modifying legacy tests |
