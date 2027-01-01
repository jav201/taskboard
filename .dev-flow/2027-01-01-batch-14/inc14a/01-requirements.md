# Requirements, taskboard, increment inc14a

## User stories

**US-6401.** As an operator, I want left-clicking, double-clicking, and scrolling with the mouse wheel over any board view to select tasks, stages, roadblocks, or setup rows, open task details, and move through selectable lists accurately using pure renderer geometry, so that mouse navigation works seamlessly across every view without breaking span economy or hover performance.

**US-6402.** As an operator, I want every visible entry on the docked key bar to respond to a left click by executing its bound action through the same action guard as keyboard shortcuts, so that every advertised shortcut on the bar is directly clickable with the mouse without altering the bar's painted output.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6401.1 | When the board renderer draws any selectable view with a caller-supplied geometry container, the system shall populate row-indexed horizontal hit spans for every rendered task, stage, roadblock entry, and setup row (shifted accurately across search overlays and milestone strips) plus Gantt axis and Kanban column rectangles without storing state in the renderer or adding click markup or span metadata. [US-6401] | 8/8 | a mutant that omits horizontal column bounds in Kanban or skips search-overlay row shifting in the hit map |
| LLR-6401.2 | If a pointer hit lookup receives an input coordinate outside the rendered frame bounds, a missing geometry container, or a malformed coordinate value, then the system shall return no target without raising an error or changing selection. [US-6401] | 4/4 | a mutant that indexes hit rows unconditionally without bounds or type validation |
| LLR-6401.3 | When the operator left-clicks a rendered task, stage, roadblock entry, or setup row on the active main board, the system shall move selection to the clicked target and refresh the board, ignoring clicks over empty canvas or non-left buttons. [US-6401] | 5/5 | a mutant that ignores board clicks or selects the wrong column card on a shared Kanban row |
| LLR-6401.4 | When the operator double-clicks a rendered task or setup row on the active main board, the system shall select that target and open its read-only details view (or edit/toggle the setup row). [US-6401] | 2/2 | a mutant that ignores click chain counts greater than one on the board surface |
| LLR-6401.5 | When the operator scrolls the mouse wheel over a selectable board view on the active main screen with no strip or info drawer open, the system shall advance or rewind selection by one step, leaving native scrolling intact in flow, standup, people, modals, and drawers. [US-6401] | 4/4 | a mutant that leaves mouse wheel events unhandled in selectable views or intercepts wheel scrolling inside flow view |
| LLR-6401.6 | If a board click or wheel event arrives on the main board surface behind an open modal, pushed screen, or active one-line strip, then the system shall ignore the event without mutating selection or invoking actions. [US-6401] | 3/3 | a mutant that processes board click or wheel events without checking the screen stack and active strip |
| LLR-6402.1 | When the docked key bar computes clickable spans for a given width, view, and layer, the system shall map each visible entry to its exact painted display-cell range and action definition without changing the rendered key bar text or styling. [US-6402] | 4/4 | a mutant that drops display-cell offset alignment or alters rendered key bar output bytes |
| LLR-6402.2 | When the operator left-clicks a visible entry on the docked key bar, the system shall adjust for horizontal padding and dispatch that entry's action through the application action guard, ignoring clicks on gaps, padding, overflow counts, or non-left buttons. [US-6402] | 4/4 | a mutant that ignores key bar clicks or dispatches actions without adjusting for bar left padding |

## Slice

| Function | File | Requirements |
|---|---|---|
| hit_at | taskboard/views.py | LLR-6401.2 |
| _add_hit | taskboard/views.py | LLR-6401.1 |
| _shift_hit_map | taskboard/views.py | LLR-6401.1 |
| render_view | taskboard/views.py | LLR-6401.1 |
| _gantt_frame | taskboard/views.py | LLR-6401.1 |
| stage_gantt | taskboard/views.py | LLR-6401.1 |
| _kanban_grouped | taskboard/views.py | LLR-6401.1 |
| _kanban_lanes | taskboard/views.py | LLR-6401.1 |
| _kanban_matrix | taskboard/views.py | LLR-6401.1 |
| render_focus | taskboard/views.py | LLR-6401.1 |
| render_chainmap | taskboard/views.py | LLR-6401.1 |
| render_setup | taskboard/views.py | LLR-6401.1 |
| bar_hit_map | taskboard/keymap.py | LLR-6402.1 |
| KeyBar.on_click | taskboard/keymap.py | LLR-6402.2 |
| BoardView.on_click | taskboard/app.py | LLR-6401.3, LLR-6401.4, LLR-6401.6 |
| Viewport.on_mouse_scroll_up | taskboard/app.py | LLR-6401.5, LLR-6401.6 |
| Viewport.on_mouse_scroll_down | taskboard/app.py | LLR-6401.5, LLR-6401.6 |
| TaskboardApp.refresh_view | taskboard/app.py | LLR-6401.1 |
| TaskboardApp._board_click | taskboard/app.py | LLR-6401.3, LLR-6401.4, LLR-6401.6 |
| TaskboardApp._board_wheel | taskboard/app.py | LLR-6401.5, LLR-6401.6 |
