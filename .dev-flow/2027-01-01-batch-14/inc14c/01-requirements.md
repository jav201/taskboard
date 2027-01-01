# Requirements, taskboard, increment inc14c

## User stories

**US-6405.** As an operator, I want to drag a task bar on the Gantt or Stage Gantt chart (shifting start and due on the bar body, or resizing only due on the right edge) with a live pure cascade finish preview on the status line, single-undo atomic commit on release, and escape cancel, so that schedule changes work directly on the timeline without accidental edits.

**US-6406.** As an operator, I want to drag a task card across Kanban phase columns and the done rail with a live target-column preview on the status line, single-undo commit on drop, escape cancel, preserved post-drop outcome, and zero drag arming in read-only planning screens or text selection, so that phase moves work smoothly and safely with the mouse.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6405.1 | When the system computes Gantt drag mode and calendar-day shift from a caller-supplied geometry container and pointer columns, the system shall classify the rightmost cell of a multi-cell bar as due-date resize, the bar body or any single-cell bar as bar move, and convert horizontal pointer motion into exact calendar-day deltas from the Gantt axis without storing drag state in the renderer. [US-6405] | 6/6 | a mutant that classifies single-cell bars as resize, ignores the right-edge resize handle, or miscomputes calendar-day deltas |
| LLR-6405.2 | When the operator drags a task bar horizontally in classic Gantt or Stage Gantt on the active main board, the system shall compute a pure non-mutating cascade preview (preserving due-only tasks without inventing start dates and clamping right-edge resize at or after start date) and display the projected finish-date shift and downstream push count on the status line without modifying the board or repainting the board before release. [US-6405] | 5/5 | a mutant that mutates task dates during drag move before release, omits the finish-date preview, or invents a start date for a due-only task |
| LLR-6405.3 | When the operator releases a Gantt bar drag with a non-zero day shift, the system shall commit the move or right-edge due resize through the cascade engine as one undoable atomic update and keep the post-drop status-line outcome intact across trailing release and click events. [US-6405] | 5/5 | a mutant that skips cascade commit on drop, records multiple undo entries, or lets trailing release click events clobber the post-drop outcome |
| LLR-6405.4 | When the operator releases a Gantt bar drag at zero day shift or presses escape during the drag, the system shall cancel the drag, release pointer capture, and restore the prior status line without mutating board dates, pushing an undo entry, or clearing active search or focus state. [US-6405] | 4/4 | a mutant that commits on zero-delta drop, ignores escape during drag, or fails to restore the prior status line on cancel |
| LLR-6405.5 | If a Gantt drag input arrives with boolean, negative, or out-of-bounds coordinates, a non-left mouse button, a malformed geometry container, a foreign lens task, or behind an open modal, pushed screen, strip, tray, or drawer, then the system shall reject the input without arming capture, mutating task dates, or raising an error. [US-6405] | 6/6 | a mutant that arms Gantt drags on bool coordinates, non-left clicks, foreign lens tasks, or behind open overlays |
| LLR-6406.1 | When the system resolves a pointer position against a caller-supplied Kanban geometry container, the system shall map cells at or below the column body start to their phase name and done-rail flag and return no target for header rows, separator gaps, or out-of-bounds columns without storing state in the renderer. [US-6406] | 6/6 | a mutant that maps header rows or separator gaps to phase columns or returns wrong done-rail flags |
| LLR-6406.2 | When the operator drags a task card across phase columns or the done rail in grouped or lanes Kanban on the active main board, the system shall preview the target column on the status line without mutating the board before release and commit a drop onto a different valid phase through the phase-stamp setter as one undoable saved update whose status-line outcome survives trailing release and click events. [US-6406] | 6/6 | a mutant that mutates task phase before drop, skips undo recording on drop, or lets trailing release click events clobber the post-drop outcome |
| LLR-6406.3 | When the operator releases a Kanban card drag over its original column, over an invalid gap or header, or presses escape during the drag, the system shall cancel the drag, release pointer capture, and restore the prior status line without mutating the board, pushing an undo entry, or clearing active search or focus state. [US-6406] | 4/4 | a mutant that writes or pushes undo on same-column drop, ignores escape during card drag, or loses the prior status line |
| LLR-6406.4 | If a Kanban drag input arrives with boolean, negative, or out-of-bounds coordinates, a non-left button, a malformed geometry container, a foreign lens task, or behind a read-only planning screen, modal, strip, tray, or drawer, then the system shall never arm a drag, never enable board text drag selection, and ignore the input without mutating state or raising an error. [US-6406] | 6/6 | a mutant that arms Kanban drags in read-only planning screens, enables board text selection, or accepts bool coordinates or foreign lens tasks |

## Slice

| Function | File | Requirements |
|---|---|---|
| gantt_drag_mode | taskboard/views.py | LLR-6405.1, LLR-6405.5 |
| gantt_drag_delta | taskboard/views.py | LLR-6405.1, LLR-6405.5 |
| kanban_col_at | taskboard/views.py | LLR-6406.1, LLR-6406.4 |
| BoardView.on_mouse_down | taskboard/app.py | LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| BoardView.on_mouse_move | taskboard/app.py | LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| BoardView.on_mouse_up | taskboard/app.py | LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3 |
| BoardView.on_click | taskboard/app.py | LLR-6405.3, LLR-6406.2 |
| TaskboardApp.__init__ | taskboard/app.py | LLR-6405.2, LLR-6406.2 |
| TaskboardApp._consume_suppressed_click | taskboard/app.py | LLR-6405.3, LLR-6406.2 |
| TaskboardApp._drag_cancel | taskboard/app.py | LLR-6405.4, LLR-6406.3 |
| TaskboardApp._board_drag_start | taskboard/app.py | LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| TaskboardApp._board_drag_move | taskboard/app.py | LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| TaskboardApp._board_drag_end | taskboard/app.py | LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3 |
| TaskboardApp.action_focus_exit | taskboard/app.py | LLR-6405.4, LLR-6406.3 |
