# Requirements, taskboard, increment inc14b

## User stories

**US-6403.** As an operator, I want right-clicking a rendered task, card, or bar to open a floating key-map-derived context menu anchored near the pointer, and moving the pointer across the board to echo a quiet summary on the status line without clobbering active outcomes or repainting the board, so that contextual task actions and pointer discovery work smoothly with zero hover flicker.

**US-6404.** As an operator, I want clicking the visible notice counter, the status line undo suffix, view header and done-rail chips, and calendar modal day cells or month arrows to invoke their corresponding actions directly, so that every visible interactive status, header, and date control works with the mouse.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6403.1 | When the operator right-clicks a rendered task on the active main board, the system shall select that task (including stage-gantt selection synchronization) and open a floating context menu clamped inside the viewport bounds whose entries come from the key map filtered by active view, stage scope, and parsed application action guard without changing double-click details behavior. [US-6403] | 6/6 | a mutant that hardcodes a non-keymap menu list, skips view or guard filtering, or omits task selection on right-click |
| LLR-6403.2 | When the operator activates an entry in the floating context menu by left click or enter, the system shall dismiss the menu and dispatch that entry's key-map action asynchronously on the active main screen guarded against any intervening blocking overlay. [US-6403] | 4/4 | a mutant that ignores context menu item clicks or fails to dispatch the chosen action after dismissal |
| LLR-6403.3 | When the operator presses escape or clicks outside the floating context menu box, the system shall dismiss the menu without mutating board state or dispatching any action. [US-6403] | 4/4 | a mutant that keeps the context menu open on outside click or escape or fires an action on cancel |
| LLR-6403.4 | When the pointer moves across the active main board, the system shall echo a concise control-stripped summary of the hovered target on the status line (preserving any active outcome untouched and clearing stale hover text on empty canvas, board refresh, or pointer leave) with zero board repaints. [US-6403] | 5/5 | a mutant that repaints the board on pointer move, overwrites an active outcome with hover text, or leaves stale hover text on pointer leave |
| LLR-6403.5 | If a right-click or hover input arrives with out-of-bounds, boolean, or malformed coordinates, behind an open modal, strip, tray, or drawer, over empty canvas, or targeting a task title containing control characters or markup-like text, then the system shall reject invalid targets safely, clamp menu placement within terminal bounds, and render menu and hover text markup-inert without raising an error. [US-6403] | 6/6 | a mutant that bypasses overlay guards on right-click or hover, fails to clamp menu anchor coordinates, or parses hostile task titles as markup |
| LLR-6404.1 | When the operator left-clicks the visible notice counter or the active undo suffix of the status line on the active main screen with no modal above it, the system shall invoke the notice tray or undo action through the application action guard and ignore clicks on non-suffix outcome text, empty outcomes, padding, hidden counters, non-left buttons, or behind modals. [US-6404] | 6/6 | a mutant that ignores counter or undo-suffix clicks, triggers undo on non-suffix outcome text, or dispatches behind an open modal |
| LLR-6404.2 | When the board renderer draws active focus tags (including filtered-out focus and empty focused boards), Gantt layout cues, or the Kanban done rail header with a caller-supplied geometry container, the system shall record exact row-indexed chip hit spans bounded by painted non-ellipsis columns without altering rendered bytes or adding click markup or span metadata. [US-6404] | 5/5 | a mutant that omits chip hit spans in Gantt or Kanban headers, emits phantom spans on truncated ellipsis cells, or alters rendered output bytes |
| LLR-6404.3 | When the operator left-clicks a rendered header or done-rail chip on the active main board, the system shall dispatch only the allowlisted focus-clear (clearing project focus directly without consuming active search or lens state), layout-toggle, or collapse-toggle action through the application action guard without reusing stale double-click chip caches. [US-6404] | 5/5 | a mutant that ignores chip clicks, consumes active search query on focus-chip click, or accepts non-allowlisted chip action names |
| LLR-6404.4 | When the operator left-clicks a visible day cell or month arrow in the calendar modal adjusted for widget padding and scroll, the system shall move selection to the clicked day on single click, preserve that initial clicked day across month-switching redraws to pick and dismiss with its ISO date on double click, and step the displayed month on previous or next month arrow clicks. [US-6404] | 6/6 | a mutant that ignores day clicks, lets adjacent-month redraw drift double-click picks, ignores widget padding, or leaves month arrow clicks unhandled |
| LLR-6404.5 | If a calendar modal or status-row click input carries a boolean, negative, or out-of-bounds coordinate, lands on a weekday header, clipped scrolled widget, or inter-day separator gap, or uses a non-left mouse button, then the system shall ignore the click without changing selection, dismissing the modal, or raising an error. [US-6404] | 5/5 | a mutant that accepts boolean or negative calendar or status coordinates, treats weekday headers as clickable days, or dispatches on right-click |

## Slice

| Function | File | Requirements |
|---|---|---|
| _gantt_frame | taskboard/views.py | LLR-6404.2 |
| stage_gantt | taskboard/views.py | LLR-6404.2 |
| _kanban_grouped | taskboard/views.py | LLR-6404.2 |
| _kanban_lanes | taskboard/views.py | LLR-6404.2 |
| undo_suffix_span | taskboard/ribbon.py | LLR-6404.1, LLR-6404.5 |
| StatusLine._paint | taskboard/ribbon.py | LLR-6403.4, LLR-6403.5 |
| StatusLine.set_hover | taskboard/ribbon.py | LLR-6403.4, LLR-6403.5 |
| StatusLine.show | taskboard/ribbon.py | LLR-6403.4 |
| StatusLine.clear | taskboard/ribbon.py | LLR-6403.4 |
| StatusLine.on_click | taskboard/ribbon.py | LLR-6404.1, LLR-6404.5 |
| Counter.on_click | taskboard/ribbon.py | LLR-6404.1, LLR-6404.5 |
| ContextMenu | taskboard/modals.py | LLR-6403.1, LLR-6403.2, LLR-6403.3, LLR-6403.5 |
| calendar_day_at | taskboard/modals.py | LLR-6404.4, LLR-6404.5 |
| calendar_month_arrow_at | taskboard/modals.py | LLR-6404.4, LLR-6404.5 |
| CalendarModal._title_text | taskboard/modals.py | LLR-6404.4 |
| CalendarModal.on_click | taskboard/modals.py | LLR-6404.4, LLR-6404.5 |
| BoardView.on_click | taskboard/app.py | LLR-6403.1, LLR-6403.5 |
| BoardView.on_mouse_move | taskboard/app.py | LLR-6403.4, LLR-6403.5 |
| BoardView.on_leave | taskboard/app.py | LLR-6403.4 |
| TaskboardApp.__init__ | taskboard/app.py | LLR-6403.4 |
| TaskboardApp.refresh_view | taskboard/app.py | LLR-6403.4 |
| TaskboardApp.say_outcome | taskboard/app.py | LLR-6403.4 |
| TaskboardApp._clear_outcome | taskboard/app.py | LLR-6403.4 |
| TaskboardApp._context_menu_items | taskboard/app.py | LLR-6403.1, LLR-6403.5 |
| TaskboardApp._board_context_menu | taskboard/app.py | LLR-6403.1, LLR-6403.2, LLR-6403.5 |
| TaskboardApp._board_hover | taskboard/app.py | LLR-6403.4, LLR-6403.5 |
| TaskboardApp._board_hover_clear | taskboard/app.py | LLR-6403.4 |
| TaskboardApp._board_click | taskboard/app.py | LLR-6404.3 |
