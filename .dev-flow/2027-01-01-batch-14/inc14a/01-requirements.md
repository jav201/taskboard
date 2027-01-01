# Requirements, taskboard, increment inc14a

## User stories

**US-6401.** As an operator, I want left-clicking, double-clicking, and scrolling with the mouse wheel over any board view to select tasks, stages, roadblocks, or setup rows, open task details, and move through selectable lists accurately using pure renderer geometry, so that mouse navigation works seamlessly across every view without breaking span economy or hover performance.

**US-6402.** As an operator, I want every visible entry on the docked key bar to respond to a left click by executing its bound action through the same action guard and modal isolation as keyboard shortcuts, so that every advertised shortcut on the bar is directly clickable with the mouse without altering the bar's painted output.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6401.1 | When the board renderer draws any selectable view with a caller-supplied geometry container, the system shall populate row-indexed horizontal hit spans for every rendered task (across multi-column Kanban, grid swimlanes, all six Focus layouts, chainmap tiles, and shared Gantt milestone lanes), stage, roadblock entry, and visible windowed setup row (shifted accurately for overlays and strips without shifting row zero) plus Gantt axis and Kanban column metadata without storing state in the renderer or adding click markup or span metadata. [US-6401] | 10/10 | a mutant that omits multi-column bounds in Kanban or grid swimlanes, shifts row zero on search overlay, or records unwindowed setup rows |
| LLR-6401.2 | If a pointer hit lookup receives an input coordinate outside the rendered frame bounds, a boolean or malformed coordinate value, or a missing or malformed geometry container, then the system shall return no target without raising an error or changing selection. [US-6401] | 6/6 | a mutant that accepts boolean coordinates or indexes malformed hit containers without validation |
| LLR-6401.3 | When the operator left-clicks a rendered task, stage, roadblock entry, or setup row on the active main board, the system shall move selection (including stage-gantt selection synchronization) to the clicked target and refresh the board, ignoring clicks over empty canvas or non-left buttons. [US-6401] | 6/6 | a mutant that ignores board clicks, fails to update stage selection on a Stage Gantt task click, or selects the wrong column card |
| LLR-6401.4 | When the operator double-clicks a rendered task or setup row on the active main board, the system shall preserve the initial clicked target across single-click recentering, open read-only task details for a task, or dispatch setup toggle/edit for a setup row without opening task details on non-task stage or entry rows. [US-6401] | 4/4 | a mutant that ignores click chain counts greater than one, lets single-click recentering drift the double-click target, or opens task details on a stage row |
| LLR-6401.5 | When the operator scrolls the mouse wheel over a selectable board view (swimlanes, agenda, gantt, kanban, focus, chainmap, or setup) on the active main screen with no strip, notice tray, or project info drawer open, the system shall advance or rewind selection by one step, leaving native scrolling intact in flow, standup, people, modals, and drawers. [US-6401] | 5/5 | a mutant that leaves mouse wheel events unhandled in selectable views or intercepts wheel scrolling inside flow view or beside an open notice tray |
| LLR-6401.6 | If a board click or wheel event arrives on the main board surface behind an open modal, pushed screen, active one-line strip, open notice tray, or open project info drawer, then the system shall ignore the event without mutating selection or invoking actions. [US-6401] | 5/5 | a mutant that processes board click or wheel events without checking the screen stack, active strip, notice tray, and project info drawer |
| LLR-6402.1 | When the docked key bar computes clickable spans for a given width, view, and layer, the system shall map each visible entry to its exact painted display-cell range and action definition without changing the rendered key bar text or styling. [US-6402] | 4/4 | a mutant that drops display-cell offset alignment or alters rendered key bar output bytes |
| LLR-6402.2 | When the operator left-clicks a visible entry on the docked key bar on the active main screen with no modal or pushed screen above it, the system shall adjust for horizontal and vertical padding and dispatch that entry's action through the application action guard, ignoring clicks behind modals or on gaps, padding, overflow counts, or non-left buttons. [US-6402] | 6/6 | a mutant that dispatches key bar clicks behind an open modal, skips left-padding adjustment, or ignores valid key bar clicks |

## Slice

| Function | File | Requirements |
|---|---|---|
| hit_at | taskboard/views.py | LLR-6401.2 |
| _add_hit | taskboard/views.py | LLR-6401.1 |
| _shift_hit_map | taskboard/views.py | LLR-6401.1 |
| render_view | taskboard/views.py | LLR-6401.1 |
| render_swimlanes | taskboard/views.py | LLR-6401.1 |
| _grid_render | taskboard/views.py | LLR-6401.1 |
| render_gantt | taskboard/views.py | LLR-6401.1 |
| _gantt_frame | taskboard/views.py | LLR-6401.1 |
| stage_gantt | taskboard/views.py | LLR-6401.1 |
| render_kanban | taskboard/views.py | LLR-6401.1 |
| _kanban_grouped | taskboard/views.py | LLR-6401.1 |
| _kanban_lanes | taskboard/views.py | LLR-6401.1 |
| _kanban_matrix | taskboard/views.py | LLR-6401.1 |
| render_focus | taskboard/views.py | LLR-6401.1 |
| _focus_tiles | taskboard/views.py | LLR-6401.1 |
| _focus_cards | taskboard/views.py | LLR-6401.1 |
| _focus_review | taskboard/views.py | LLR-6401.1 |
| _focus_stale | taskboard/views.py | LLR-6401.1 |
| _focus_inspector | taskboard/views.py | LLR-6401.1 |
| _focus_images | taskboard/views.py | LLR-6401.1 |
| render_chainmap | taskboard/views.py | LLR-6401.1 |
| render_setup | taskboard/views.py | LLR-6401.1 |
| bar_hit_map | taskboard/keymap.py | LLR-6402.1 |
| KeyBar.on_click | taskboard/keymap.py | LLR-6402.2 |
| TaskboardApp.__init__ | taskboard/app.py | LLR-6401.1, LLR-6401.4 |
| TaskboardApp.refresh_view | taskboard/app.py | LLR-6401.1 |
| BoardView.on_click | taskboard/app.py | LLR-6401.3, LLR-6401.4, LLR-6401.6 |
| Viewport.on_mouse_scroll_up | taskboard/app.py | LLR-6401.5, LLR-6401.6 |
| Viewport.on_mouse_scroll_down | taskboard/app.py | LLR-6401.5, LLR-6401.6 |
| TaskboardApp._board_click | taskboard/app.py | LLR-6401.3, LLR-6401.4, LLR-6401.6 |
| TaskboardApp._board_wheel | taskboard/app.py | LLR-6401.5, LLR-6401.6 |
