# Increment plan

| Increment | Stories | Scope | Order | Shared interfaces |
|---|---|---|---|---|
| inc14a | US-6401, US-6402 | Pure renderer hit-map geometry, click select, double-click open, mouse wheel navigation, and clickable KeyBar entries | 1 | `views.render_view(..., hit_map=...)` geometry dict; `keymap.bar_hit_map` |
| inc14b | US-6403, US-6404 | KEYMAP-derived right-click context menu, passive StatusLine hover echo, clickable StatusRow/header chips, and clickable CalendarModal | 2 | `app.TaskboardApp._hit_map` read by hover/context/chip handlers |
| inc14c | US-6405, US-6406 | Gantt bar drag with live plan_move cascade preview and Kanban card column drag with single-undo commit and esc cancel | 3 | `views.render_view(..., hit_map=...)` Gantt axis and Kanban column rects |

## Read-back

This batch delivers full mouse support across taskboard following PLAN-A A12 through A14 in three bounded increments after operator approval of the interactive mouse prototype round (`prototypes/mouse_round/mouse-round.html`, decisions D1 through D6). Every mouse surface uses pure geometry returned from views or keymap with zero span meta, zero click markup tags in views, zero board repaints on hover, and at most four source files per increment.

## Assumptions

| Assumption | Probe | Observed output | Verdict | Ruling |
|---|---|---|---|---|
| BoardView keeps auto_links and ALLOW_SELECT disabled with zero mouse handlers today | `taskboard/app.py:130-141` | `auto_links = False`, `ALLOW_SELECT = False`, only `on_resize` defined at lines 134-139 | TRUE | none |
| Adding a geometry parameter to render_view passes the markup census untouched | `tests/test_markup_census.py:81-84` | `EXEMPT` pins exact call text `content <- render_view(... stage_rows=stage_rows)` at lines 81-83 | FALSE | Re-key the existing `TaskboardApp.refresh_view` EXEMPT entry in `tests/test_markup_census.py` when adding `hit_map` in inc14a. |
| KeyBar and StatusRow widgets already handle pointer clicks | `grep -n "on_click\|on_mouse" taskboard/keymap.py taskboard/ribbon.py taskboard/modals.py` | 0 matches across `keymap.py`, `ribbon.py`, and `modals.py` | FALSE | Add pure `bar_hit_map` plus `KeyBar.on_click` in inc14a, and `StatusLine`/`Counter`/`CalendarModal` click handlers in inc14b. |
| Hovering across BoardView must trigger zero BoardView repaints or highlights | `tests/test_perf_floor.py:581-618` | `test_TC_5141` asserts `render_line: 0, refresh: 0` and `_painted(board) == before_paint` | TRUE | none |
| Dragging across Kanban row 5 in test_TC_5151 is unaffected by card drag | `tests/test_perf_floor.py:625-654` | `test_TC_5151` drags `(2, 5)` to `(60, 5)` on Kanban and asserts `_painted(board) == before` | FALSE | Inspect row 5 target in inc14c and amend `HLR-5006` / `test_TC_5151` explicitly if `(2, 5)` lands on a draggable card while keeping `ALLOW_SELECT = False`. |
| US-64xx and LLR-64xx identifiers are unused in canon REQUIREMENTS.md | `grep -n "US-64\|LLR-64\|HLR-64" REQUIREMENTS.md` | 0 matches (`US-64xx FREE`) | TRUE | none |
