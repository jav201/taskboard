# Requirements, taskboard, increment inc14c

## User stories

**US-6405.** As an operator, I want to drag a task bar on the Gantt or Stage Gantt chart (shifting start and due on the bar body, or resizing only due on the right edge) with a live pure cascade finish preview on the status line, single-undo atomic commit on release, and escape cancel, so that schedule changes work directly on the timeline without accidental edits.

**US-6406.** As an operator, I want to drag a task card across Kanban phase columns and the done rail with a live target-column preview on the status line, single-undo commit on drop, escape cancel, preserved post-drop outcome, and zero drag arming in read-only planning screens or text selection, so that phase moves work smoothly and safely with the mouse.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6405.1 | When the system computes Gantt bar bounds, drag mode, and calendar-day shift from a caller-supplied geometry container and pointer columns, the system shall align bounds to drawn milestone, single-day, and ranged bars, classify only the rightmost cell of a multi-cell unclipped two-date bar as due-date resize and all other bar cells as bar move, and convert bounded horizontal pointer motion into exact calendar-day deltas from the Gantt axis without storing drag state in the renderer. [US-6405] | 6/6 | a mutant that classifies single-cell or milestone bars as resize, ignores the right-edge resize handle, or miscomputes calendar-day deltas |
| LLR-6405.2 | When the operator drags a task bar horizontally past zero displacement in classic Gantt or Stage Gantt on the active main board, the system shall compute a pure non-mutating cascade preview (preserving due-only and start-only tasks without inventing missing dates, clamping right-edge resize at or after start date, and guarding missing project finish dates) and display the projected finish-date shift and push or conflict count on the status line without modifying the board or repainting the board before release. [US-6405] | 6/6 | a mutant that mutates task dates during drag move before release, omits the finish-date preview, or invents a start date for a due-only task |
| LLR-6405.3 | When the operator releases a Gantt bar drag with a non-zero clamped day shift, the system shall synchronize stage-gantt or board selection, commit the move or right-edge due resize through the cascade engine against the real board as one undoable atomic update, and keep the post-drop status-line outcome intact across trailing release and click events without swallowing subsequent clicks. [US-6405] | 6/6 | a mutant that skips cascade commit on drop, records multiple undo entries, or lets trailing release click events clobber the post-drop outcome |
| LLR-6405.4 | When the operator releases a Gantt bar drag at zero clamped shift, presses escape during the drag, or triggers a mid-drag capture loss, modal push, or view refresh, the system shall cancel the drag, release pointer capture, and restore the prior status line without mutating board dates, pushing an undo entry, or clearing active search or focus state. [US-6405] | 5/5 | a mutant that commits on zero clamped shift, ignores escape or capture loss during drag, or fails to restore the prior status line on cancel |
| LLR-6405.5 | If a Gantt drag input arrives with boolean, negative, extreme out-of-bounds, or non-finite coordinates or axis parameters, a non-left mouse button, a malformed geometry container, a foreign lens task, or behind an open modal, pushed screen, strip, tray, or drawer, then the system shall reject the input without arming capture, mutating task dates, or raising an error. [US-6405] | 6/6 | a mutant that overflows on extreme coordinates, arms drags on bool coordinates or foreign lens tasks, or ignores overlay guards |
| LLR-6406.1 | When the system resolves a pointer position against a caller-supplied Kanban geometry container, the system shall map cells within the vertical column body bounds (excluding header rows, fold rows, and bottom rules) to their phase name and done-rail flag and return no target for header rows, footers, separator gaps, or out-of-bounds coordinates without storing state in the renderer. [US-6406] | 6/6 | a mutant that maps header rows, bottom rules, out-of-bounds rows, or separator gaps to phase columns or returns wrong done-rail flags |
| LLR-6406.2 | When the operator drags a task card past zero displacement across phase columns or the done rail in grouped or lanes Kanban on the active main board, the system shall preview the target column on the status line without mutating the board before release and commit a drop onto a different phase belonging to the real board through the phase-stamp setter with atomic save, rollback on write failure, collapsed-rail cursor relocation, readiness notices, and one undo entry whose status-line outcome survives trailing release events without swallowing subsequent clicks. [US-6406] | 6/6 | a mutant that mutates task phase before drop, demotes a task via a foreign-only lens phase, skips undo recording, or lets trailing release click events clobber the post-drop outcome |
| LLR-6406.3 | When the operator releases a Kanban card drag over its original column, over an invalid gap, header, footer, or outside-viewport region, or presses escape or loses capture during the drag, the system shall cancel the drag, release pointer capture, and restore the prior status line without mutating the board, pushing an undo entry, or clearing active search or focus state. [US-6406] | 5/5 | a mutant that writes or pushes undo on same-column or outside-viewport drop, ignores escape during card drag, or loses the prior status line |
| LLR-6406.4 | If a Kanban drag input arrives with boolean, negative, or out-of-bounds coordinates, a non-left button, a malformed geometry container, matrix presentation, a foreign lens task, or behind a read-only planning screen, modal, strip, tray, or drawer, then the system shall never arm a drag, never enable board text drag selection, and ignore the input without mutating state or raising an error. [US-6406] | 6/6 | a mutant that arms Kanban drags in read-only planning screens or matrix layout, enables board text selection, or accepts bool coordinates or foreign lens tasks |

## Slice

| Function | File | Requirements |
|---|---|---|
| _shift_hit_map | taskboard/views.py | LLR-6406.1 |
| _task_bar_bounds | taskboard/views.py | LLR-6405.1 |
| _kanban_grouped | taskboard/views.py | LLR-6406.1 |
| _kanban_lanes | taskboard/views.py | LLR-6406.1 |
| gantt_drag_mode | taskboard/views.py | LLR-6405.1, LLR-6405.5 |
| gantt_drag_delta | taskboard/views.py | LLR-6405.1, LLR-6405.5 |
| kanban_col_at | taskboard/views.py | LLR-6406.1, LLR-6406.4 |
| BoardView.on_mouse_down | taskboard/app.py | LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| BoardView.on_mouse_move | taskboard/app.py | LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| BoardView.on_mouse_up | taskboard/app.py | LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3 |
| BoardView.on_mouse_release | taskboard/app.py | LLR-6405.4, LLR-6406.3 |
| BoardView.on_click | taskboard/app.py | LLR-6405.3, LLR-6406.2 |
| TaskboardApp.__init__ | taskboard/app.py | LLR-6405.2, LLR-6406.2 |
| TaskboardApp.refresh_view | taskboard/app.py | LLR-6405.4, LLR-6406.3 |
| TaskboardApp._consume_suppressed_click | taskboard/app.py | LLR-6405.3, LLR-6406.2 |
| TaskboardApp._drag_cancel | taskboard/app.py | LLR-6405.4, LLR-6406.3 |
| TaskboardApp._board_drag_start | taskboard/app.py | LLR-6405.1, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| TaskboardApp._board_drag_move | taskboard/app.py | LLR-6405.2, LLR-6405.5, LLR-6406.2, LLR-6406.4 |
| TaskboardApp._board_drag_end | taskboard/app.py | LLR-6405.3, LLR-6405.4, LLR-6406.2, LLR-6406.3 |
| TaskboardApp.action_focus_exit | taskboard/app.py | LLR-6405.4, LLR-6406.3 |
