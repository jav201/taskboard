# Rulings, inc14b

E3 builder: gemini-pro

E5 builder: gemini-pro

Conductor: gemini-pro

E3 reviewer: design-security-gemini (gemini-pro)

E3 reviewer: design-security-qwen (qwen3.5-9b-16k)

E5 reviewer: code-security-gemini (gemini-pro)

E5 reviewer: code-security-qwen (qwen3.5-9b-16k)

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
| F-10 | E5 | BLOCKER | fixed | `taskboard/app.py` _board_hover stage lookup uses `Stage` dataclass attributes (`s.id`, `st.name`) instead of dict `.get()` |
| F-11 | E5 | MAJOR | fixed | `taskboard/app.py` _board_hover entry lookup uses `entries.project_entries(proj)` total reader (`e.id`, `ent.kind`, `ent.text`) so malformed `extra["entries"]` never raises `TypeError` |
| F-12 | E5 | MAJOR | fixed | `taskboard/modals.py` CalendarModal.on_click checks `chain >= 2` `_last_day_click` screen-coord cache before `get_widget_at` so 6w->5w odd-height bottom-row double-clicks pick accurately |
| F-13 | E5 | MAJOR | fixed | `tests/test_batch14_inc14b.py` test_tc_8304, test_tc_8305, test_tc_8307, test_tc_8309, test_tc_8310 strengthened to earn all 10 `full` marks |
| F-14 | E5 | MINOR | fixed | `taskboard/modals.py` ContextMenu reserves vertical scrollbar width when overflowing and scrolls `#ctx-box` in `action_move` to keep `_sel` visible |
| F-15 | E5 | MINOR | rejected | `taskboard/app.py` and `taskboard/modals.py` Qwen E5 notes Q-1..Q-7 suggesting removal of `isinstance(..., bool)` guards or 5-cell double-click tolerance rejected (in Python `issubclass(bool, int)` is True and `LLR-6404.5` mandates bool rejection) |
