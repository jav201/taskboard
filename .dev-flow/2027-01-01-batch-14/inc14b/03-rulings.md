# Rulings, inc14b

E3 builder: gemini-pro

Conductor: gemini-pro

E3 reviewer: design-security-gemini (gemini-pro)

E3 reviewer: design-security-qwen (qwen3.5-9b-16k)

| Id | Stage | Severity | Ruling | Where |
|---|---|---|---|---|
| F-1 | E3 | BLOCKER | fixed | `inc14b/01-requirements.md` LLR-6404.4 and `inc14b/graph.md` CalendarModal.on_click (_last_day_click cache prevents adjacent-month double-click drift) |
| F-2 | E3 | BLOCKER | fixed | `inc14b/graph.md` ContextMenu (authorizes registering `"ContextMenu": {}` in `tests/test_modal_keys.py::INVENTORY` with zero Button widgets) |
| F-3 | E3 | BLOCKER | fixed | `inc14b/01-requirements.md` LLR-6404.4, LLR-6404.5 and `inc14b/graph.md` CalendarModal.on_click (use get_widget_at + content_region offset for #cal-grid padding and scrolled #cal-box) |
| F-4 | E3 | BLOCKER | fixed | `inc14b/01-requirements.md` LLR-6404.3 and `inc14b/graph.md` TaskboardApp._board_click (focus_exit chip clears focused_project_id directly without consuming active search_query or lens) |
| F-5 | E3 | MAJOR | fixed | `inc14b/01-requirements.md` LLR-6404.3 and `inc14b/graph.md` TaskboardApp._board_click (restrict _last_click double-click cache to task/setup and validate isinstance(target, str)) |
| F-6 | E3 | MAJOR | fixed | `inc14b/01-requirements.md` LLR-6403.1, LLR-6403.2 and `inc14b/graph.md` ContextMenu, _context_menu_items, _board_context_menu (textual.actions.parse check_action, height cap, content-based clamping, async callback guard, frame border, census-safe Text assignments) |
| F-7 | E3 | MAJOR | fixed | `inc14b/01-requirements.md` LLR-6404.2 and `inc14b/graph.md` _gantt_frame, stage_gantt, _kanban_grouped, _kanban_lanes (paint_limit avoids phantom ellipsis chips, empty-board early return, filtered-out focus branch) |
| F-8 | E3 | MAJOR | fixed | `inc14b/01-requirements.md` LLR-6403.4, LLR-6403.5, LLR-6404.1, LLR-6404.5 and `inc14b/graph.md` undo_suffix_span, StatusLine, Counter, BoardView, refresh_view, say_outcome, _clear_outcome (bool coord guards, empty-_text guard, stale hover clearing) |
| F-9 | E3 | MINOR | fixed | `inc14b/graph.md` _gantt_frame, stage_gantt, _kanban_lanes, TaskboardApp.__init__ (synced real parameter signatures) |
