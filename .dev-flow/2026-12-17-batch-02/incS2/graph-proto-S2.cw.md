# Code-Wire prototype — incS2 (strip.py, app.py, modals.py; keymap.py guard) — quick add on `a`

Only the differences from `graph-baseline-S2.cw.md`. Rulings R-E1-2 (cap 200, shared
`clean_line` with CR/LF/CRLF read as a space), R-E1-3 (landing project, first phase, echo
`new task <title> · in <project> · <phase>`, `⇥` prefills the project), R-E1-4 (longest
trailing date word, 2 words then 1, through `dates.read_date_word`) and R-E1-5 (outcome
`Added <title> · in <project>`) are applied. TODAY Friday `2026-12-11`; every computed value
(echo, outcome, prefill, cleaned line, size cut, key hint, landing project/phase) comes from
`incS2/examples/examples.json`.

> `strip.py` does not exist on the base; its nodes are NEW (incS1 creates the widget, incS2
> extends it). The baseline nodes `TaskboardApp.action_add_task`, `TaskboardApp.action_undo`,
> `TaskboardApp.check_action`, `TaskModal.__init__` and `TaskModal.compose` are CHANGED; the
> two guard nodes (`TaskboardApp._on_task_added`, `KEYMAP`) are marked UNCHANGED and carry the
> requirements that pin untouched seats.

## Nodes

STRIP_MAX_CHARS
req: LLR-5668.3, LLR-5666.5
in: none
out: int cap
func: NEW: the one shared strip cap, `200` characters for every strip kind (R-E1-2); the `d` and `add` strips use it instead of `INK_MAX_LINE`
module: taskboard/strip.py
examples: (TC-6169) value → cap `200`; `size.cut_204.cleaned_len` `200`; `size.paste_10000.cleaned_len` `200`
examples: (TC-6163) 10,000-character paste prefill title length → `200` (`size.paste_10000.title_len`)

clean_line
req: HLR-5668, LLR-5668.1, LLR-5668.2, LLR-5668.3, LLR-5668.5, LLR-5662.1
in: str text
out: str cleaned
func: NEW: the one shared clean rule (R-E1-2): read a pasted CR, LF or CRLF as one space, remove control characters through `models.strip_controls`, collapse every whitespace run to one space, strip outer whitespace, cut to `STRIP_MAX_CHARS`
module: taskboard/strip.py
examples: (TC-6167) text "Call\x07 the printer fri" → cleaned "Call the printer fri"
examples: (TC-6167) text "Call\x1b the printer fri" → cleaned "Call the printer fri"
examples: (TC-6168) text "Call the printer fri\r\nsecond line" → cleaned "Call the printer fri second line"
examples: (TC-6168) text "Call the printer fri\nsecond line" → cleaned "Call the printer fri second line"
examples: (TC-6168) text "\r\nCall the printer" → cleaned "Call the printer"
examples: (TC-6168) text "Call\tthe printer fri" → cleaned "Call the printer fri"
examples: (TC-6169) text 204 chars ("a" × 200 + " fri", `raw_len` `204`) → cleaned length `200`; 10,000 "b" (`size.paste_10000`) → cleaned length `200`
examples: (TC-6171) text "Llamar a Lucía" → cleaned "Llamar a Lucía"; "Comprar 🎂" → cleaned "Comprar 🎂"

AddPlan
req: LLR-5662.1, LLR-5664.1, LLR-5664.2, LLR-5666.1
in: str title; str? due_date; str? project_id; str phase
out: AddPlan plan
func: NEW dataclass: the add plan in `Echo.plan`; `due_date` the ISO `YYYY-MM-DD` or `None`, `project_id` the landing project id (`None` for Inbox), `phase` `board.phases[0]`
module: taskboard/strip.py
examples: (TC-6154) title "Call the printer", due_date "2026-12-18", project_id "p-casa", phase "Backlog" → plan title "Call the printer", due_date "2026-12-18", project_id "p-casa", phase "Backlog"
examples: (TC-6154) Inbox arm title "Call the printer", due_date "2026-12-18", project_id None, phase "Backlog" → plan project_id None, phase "Backlog"

read_add_line
req: HLR-5662, LLR-5662.1, LLR-5662.2, LLR-5662.3, LLR-5662.4, LLR-5668.4, LLR-5668.5
in: str text; date today
out: tuple(str cleaned, str title, date? due)
func: NEW: `clean_line` then the longest trailing date word, 2 words then 1, each through `dates.read_date_word` only and only when a title word remains before it; a failing two-word tail falls back to the last word; `DateWordError` leaves the word in the title with no due; a date-only line is the whole title
module: taskboard/strip.py
examples: (TC-6145) text "Call the printer fri", today `2026-12-11` → cleaned "Call the printer fri", title "Call the printer", due `2026-12-18`
examples: (TC-6145) text "Llamar al proveedor jan 11" → title "Llamar al proveedor", due `2027-01-11`
examples: (TC-6145) text "Llamar al proveedor 11 jan" → title "Llamar al proveedor", due `2027-01-11`
examples: (TC-6145) text "Call the printer at fri" → title "Call the printer at", due `2026-12-18`
examples: (TC-6146) text "Call the printer 5" → title "Call the printer 5", due None
examples: (TC-6146) text "Call the printer 3d" → title "Call the printer 3d", due None
examples: (TC-6147) text "fri" → title "fri", due None
examples: (TC-6147) text "jan 11" → title "jan 11", due None
examples: (TC-6148) text "Call fri the printer" → title "Call fri the printer", due None
examples: (TC-6170) text "Call the printer +9999d" → title "Call the printer +9999d", due None
examples: (TC-6171) text "Llamar a Lucía" → title "Llamar a Lucía", due None; text "Comprar 🎂" → title "Comprar 🎂", due None

echo_add
req: HLR-5663, HLR-5664, LLR-5663.1, LLR-5663.2, LLR-5663.3, LLR-5663.4, LLR-5664.2, LLR-5666.1
in: Board board; Task? task_or_none; str text; date today; str? focused_project_id = None
out: Echo echo
func: NEW: pure echo/plan for kind `add` (I-S1-1; optional `focused_project_id` proposed): landing project is `focused_project_id` when it exists on the board, else `task_or_none.project_id` when it exists, else Inbox; phase `board.phases[0]`; exact echo texts; empty line prompt `ok` False with plan title `""`; never touches the board
module: taskboard/strip.py
examples: (TC-6149) text "Call the printer" → echo "new task Call the printer · in Inbox · Backlog", ok True, plan title "Call the printer", due_date None, project_id None, phase "Backlog"
examples: (TC-6150) text "Call the printer fri" → echo "new task Call the printer · in Inbox · Backlog · due Dec 18", ok True, plan due_date "2026-12-18", due_label "Dec 18"
examples: (TC-6151) text "" → echo "a title, then a date word if wanted", ok False, plan title ""
examples: (TC-6152) typing "Call the printer fri" key by key → echo "new task Call the printer · in Inbox · Backlog · due Dec 18"; board tasks `0` unchanged, selected_task_id unchanged, `_undo_stack` length `0`
examples: (TC-6154) selected task in Portal, focused_project_id None, text "Call the printer fri" → echo "new task Call the printer · in Portal · Backlog · due Dec 18", plan project_id "p-portal"
examples: (TC-6154) selected task in Portal, focused_project_id "p-casa", text "Call the printer fri" → echo "new task Call the printer · in Casa · Backlog · due Dec 18", plan project_id "p-casa", phase "Backlog"

StripLine.add_bindings
req: LLR-5669.1, LLR-5669.2, LLR-5669.3
in: none
out: list bindings
func: CHANGED for kind `add` (incS1 widget): binds `tab` and `ctrl+i` to the form callback, `escape` and `ctrl+left_square_brace` to close, `enter` and `ctrl+m` to submit; printable keys including `a` stay with the focused Input and reach no board action
module: taskboard/strip.py
examples: (TC-6173) add strip open in kanban grouped → BINDINGS holds `tab,ctrl+i` form and `escape,ctrl+left_square_brace` close; `toggle_presentation` does not run
examples: (TC-6174) add strip open with `search_query` "x" and `focused_project_id` "p-portal" → escape closes the strip; both values stay "x" and "p-portal"
examples: (TC-6172) add strip focused, keys a b a → line "aba", echo "new task aba · in Inbox · Backlog", one strip mounted, task count unchanged

StripLine.add_hint
req: LLR-5661.4
in: none
out: str hint
func: NEW: the add strip's only key hint, `keymap.key_line([("↵", "add"), ("⇥", "form"), ("esc", "close")]).plain`, fitted to the strip's measured content width
module: taskboard/strip.py
examples: (TC-6144) width 118x30 → hint "↵ add   ⇥ form   esc close" (`examples.json` `key_hint`)
examples: (TC-6144) width 80x24 → `keymap.key_line` pairs fitted to the strip width, key glyphs `↵`, `⇥` and `esc` all present

StripLine.on_paste
req: LLR-5668.1, LLR-5668.2, LLR-5668.3
in: StripLine self; str text
out: None
func: NEW/CHANGED for kind `add`: handles a Textual paste before Input's first-line cut and inserts `clean_line(text)`, so pasted CR/LF/CRLF become spaces, controls are removed and the line is capped
module: taskboard/strip.py
examples: (TC-6168) pasted "Call the printer fri\r\nsecond line" → strip line "Call the printer fri second line"; echo "new task Call the printer fri second line · in Inbox · Backlog"
examples: (TC-6167) pasted "Call\x07 the printer fri" → strip line "Call the printer fri"; echo "new task Call the printer · in Inbox · Backlog · due Dec 18"
examples: (TC-6169) pasted 10,000 "b" → strip line length `200`; echo length `230`

StripLine.action_close
req: HLR-5665, LLR-5665.2
in: StripLine self
out: None
func: NEW for kind `add`: `esc` closes the add strip unchanged, creates nothing, writes no board, pushes no undo entry and leaves the selection and the view's search/focus unchanged
module: taskboard/strip.py
examples: (TC-6158) line "Call the printer fri", escape → strip gone; board bytes, `selected_task_id` and `_undo_stack` length unchanged

TaskboardApp.action_add_task
req: HLR-5661, LLR-5661.1, LLR-5661.2
in: TaskboardApp self
out: None
func: CHANGED: setup branch stays (`action_setup_add`, no strip); otherwise opens the one add strip of kind `add` focused and empty with placeholder, key hint, `echo_add` callback and submit/tab/cancel callbacks; pushes no screen, one strip at a time
module: taskboard/app.py
examples: (TC-6141) bare main screen at 118x30, `a` → docked add strip mounted focused with value "", placeholder "Call the printer fri", key hint "↵ add   ⇥ form   esc close", screen stack depth `1`
examples: (TC-6141) add strip focused, key `a` typed → line "a", one strip mounted, no screen pushed
examples: (TC-6142) setup proyectos row 0, `a` → `TextPrompt` opens, no add strip mounted

TaskboardApp._commit_add_strip
req: HLR-5664, HLR-5665, HLR-5667, LLR-5664.1, LLR-5664.2, LLR-5664.3, LLR-5664.4, LLR-5665.1, LLR-5667.1
in: TaskboardApp self; str text
out: None
func: NEW: on Enter computes `echo_add(board, selected_task, text, today, focused_project_id=focused_project_id)`; if not ok shows `empty_refusal` in place and keeps the strip open with no task, board write or undo entry; else builds `Task` from the `AddPlan` with the shipped defaults, pushes one undo entry `{"created": {"task_id": ..., "title": ...}}`, calls `board.add_task` (stamps `created`, saves), selects the task, refreshes, closes the strip and hands the outcome text to the I-S3-1 seat (`notify` until incS3)
module: taskboard/app.py
examples: (TC-6153) text "Call the printer fri" → one task title "Call the printer", due_date "2026-12-18", `created` stamped `YYYY-MM-DDTHH:MM:SS`, task count +1
examples: (TC-6154) selected task in Portal, `F` off, text "Call the printer fri" → new task project_id "p-portal", phase "Idea" on the fixture board (its first phase)
examples: (TC-6154) `F` on focused Casa, selected task in Portal → new task project_id "p-casa", phase "Backlog"
examples: (TC-6155) after Enter → strip closed, `selected_task_id` the created task id, board file read fresh holds it
examples: (TC-6156) text "Call the printer" → outcome "Added Call the printer · in Inbox"; text "Call the printer fri" → outcome "Added Call the printer · in Inbox · due Dec 18", markup off
examples: (TC-6157) text "" then Enter → notice "Nothing added: the line has no title.", strip stays open, no task, no board write, `_undo_stack` length unchanged; then "Call the printer" Enter creates the task
examples: (TC-6164) two commits "Call the printer" and "Call the bank" → `_undo_stack` grows by `2`, one created entry per commit

TaskboardApp._open_task_modal_from_strip
req: HLR-5666, LLR-5666.1, LLR-5666.2, LLR-5666.3, LLR-5666.4, LLR-5666.5
in: TaskboardApp self; str text
out: None
func: NEW: on `tab` (`⇥`) computes the cleaned parse and landing project through `echo_add`/`read_add_line`, closes the add strip, calls `_refresh_directories`, pushes `TaskModal(board, None, people=..., marks=..., initial_title=..., initial_due=..., initial_project=...)` with callback `_on_task_added`; cancel creates nothing and leaves the strip closed; save uses the shipped modal add path with no undo entry
module: taskboard/app.py
examples: (TC-6159) text "Call the printer fri" → `TaskModal` New task on the stack, `#f-title` "Call the printer", `#f-due` "2026-12-18", `#f-project` "__none__"; strip closed
examples: (TC-6159) selected task in Portal, `F` off → `#f-project` "p-portal"; `F` on focused Casa → `#f-project` "p-casa"
examples: (TC-6159) text "fri" → `#f-title` "fri", `#f-due` "", `#f-project` "__none__"; text "" → `#f-title` "", `#f-due` "", `#f-project` "__none__"
examples: (TC-6163) pasted "Call the printer fri\r\nsecond line" then `tab` → `#f-title` "Call the printer fri second line", `#f-due` "", `#f-project` "__none__"; 10,000-char paste → `#f-title` length `200`
examples: (TC-6161) text "Call the printer fri", `tab`, `alt+s` → one task title "Call the printer", due_date "2026-12-18", project_id the landing project, selected, persisted; `_undo_stack` length unchanged; `u` says "Nothing to undo."
examples: (TC-6162) text "Call the printer fri", `tab`, `escape` → no `TaskModal`, no add strip, screen stack depth `1`, board bytes unchanged

TaskboardApp._on_task_added
req: LLR-5666.3, LLR-5667.3
in: TaskboardApp self; dict? data
out: None
func: UNCHANGED guard: builds `Task` from the TaskModal payload, applies the milestone flag and country, calls `board.add_task` (stamp and save), selects the task and refreshes; pushes no undo entry
module: taskboard/app.py
examples: (TC-6161) data from the prefilled TaskModal with title "Call the printer", due_date "2026-12-18", project_id "p-casa" → one task added and selected; `_undo_stack` length unchanged
examples: (TC-6166) then `u` → "Nothing to undo." and the task stays in the board and file

TaskboardApp.action_undo
req: HLR-5667, LLR-5667.1, LLR-5667.2, LLR-5667.3
in: TaskboardApp self
out: None
func: CHANGED: adds the created-task branch — when the popped entry has `"created"`, removes that task id from the board, saves, clears `selected_task_id` when it was the removed id and notifies `Undone — <title> left the board.` (markup off, title `Undo`); the single-task, cascade, milestones, migration and templates branches stay untouched; an empty stack says `Nothing to undo.`
module: taskboard/app.py
examples: (TC-6165) commits "Call the printer" then "Call the bank"; `u` → "Call the bank" gone, "Call the printer" stays, notice "Undone — Call the bank left the board.", `selected_task_id` not the removed id; second `u` removes "Call the printer"; third `u` says "Nothing to undo."
examples: (TC-6166) modal add then `u` → "Nothing to undo." and the task stays

TaskboardApp.check_action
req: HLR-5669, LLR-5661.3, LLR-5669.1, LLR-5669.2, LLR-5669.3
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool? allowed
func: CHANGED: while the add strip is open releases the seat's actions — notably `add_task` (`a`), `toggle_presentation` (`tab`) and `focus_exit` (`escape`) — so the focused strip consumes them and no board action runs; keeps the shipped modal/home/capture/Added-list gating and every other refusal
module: taskboard/app.py
examples: (TC-6143) action "add_task" with `AddedList` on the stack → False; with `CaptureView` → False; on the bare main screen → True; with `TaskModal` or `ConfirmModal` on the stack, `a` changes nothing
examples: (TC-6172) add strip open → `check_action("add_task", ())` False; typing a b a gives line "aba", echo "new task aba · in Inbox · Backlog"
examples: (TC-6173) add strip open in kanban grouped → `check_action("toggle_presentation", ())` False; after `tab` and `escape` `kanban_presentation` still "grouped"
examples: (TC-6174) add strip open with `search_query` "x" and `focused_project_id` "p-portal" → `check_action("focus_exit", ())` False; escape leaves both unchanged

TaskModal.__init__
req: HLR-5666, LLR-5666.1, LLR-5666.5
in: TaskModal self; Board board; Task? task = None; Directory? people = None; object? marks = None; str? initial_title = None; str? initial_due = None; str? initial_project = None
out: None
func: CHANGED: adds the optional prefill keywords for a new task (existing board, task, people, marks callers unchanged); stores `initial_title`, `initial_due` and `initial_project`; `_edit_task` stays `None` for the add-strip form and the New task editor path
module: taskboard/modals.py
examples: (TC-6159) TaskModal(board, None, initial_title="Call the printer", initial_due="2026-12-18", initial_project="p-casa") → initial_title "Call the printer", initial_due "2026-12-18", initial_project "p-casa", `_edit_task` None
examples: (TC-6159) TaskModal(board, None) → initial_title None, initial_due None, initial_project None; existing edit call TaskModal(board, task) unchanged

TaskModal.compose
req: HLR-5666, LLR-5666.1, LLR-5666.2, LLR-5666.3, LLR-5666.4, LLR-5666.5
in: TaskModal self
out: ComposeResult result
func: CHANGED: when `_edit_task` is `None` seeds `#f-title` from `initial_title` ("" when None), `#f-due` from `initial_due` ("" when None) and `#f-project` from `initial_project` (`NONE_VALUE` "__none__" when None); keeps the `New task` label, all 18 widget ids, payload keys, bindings, key line and every other new-task default
module: taskboard/modals.py
examples: (TC-6159) new modal initial_title "Call the printer", initial_due "2026-12-18", initial_project "p-casa" → `#f-title` "Call the printer", `#f-due` "2026-12-18", `#f-project` "p-casa"
examples: (TC-6159) empty line prefill initial_title "", initial_due "", initial_project None → `#f-title` "", `#f-due` "", `#f-project` "__none__"
examples: (TC-6160) new modal from "Call the printer fri" → `#f-phase` "Backlog", `#f-priority` "normal", `#f-start` "", `#f-present` checked, `#f-blocked`/`#f-archived`/`#f-pinned`/`#f-milestone` unchecked, `#f-notes`/`#f-urls`/`#f-images` empty; key line byte-identical to base at 118x30 and 80x24
examples: (TC-6163) CRLF prefill initial_title "Call the printer fri second line", initial_due "" → `#f-title` "Call the printer fri second line", `#f-due` "", no control character or line break

KEYMAP
req: HLR-5669, LLR-5669.4
in: none
out: tuple[Key, ...] rows
func: UNCHANGED guard: keeps the one `a` row `Key("a", "a", "add_task", "Add", primary=True, group="task")` live in every view and shown on the primary key bar; adds no row for the strip's `tab`, `esc` or `enter`
module: taskboard/keymap.py
examples: (TC-6175) KEYMAP rows → one row with show "a": action "add_task", label "Add", primary True, views None; no row whose action is a strip action; `key_bar_plain` at 118 columns in swimlanes and kanban names "a Add"

## Edges

TaskboardApp.action_add_task ──▶ [Data: StripLine.line]
TaskboardApp.action_add_task ──▶ echo_add
StripLine.on_paste ──▶ clean_line
[Data: StripLine.line] ──▶ echo_add
echo_add ──▶ read_add_line
read_add_line ──▶ clean_line
echo_add ──▶ AddPlan
TaskboardApp._commit_add_strip ──▶ echo_add
TaskboardApp._commit_add_strip ──▶ AddPlan
TaskboardApp._commit_add_strip ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._open_task_modal_from_strip ──▶ echo_add
TaskboardApp._open_task_modal_from_strip ──▶ TaskModal.__init__
TaskboardApp._open_task_modal_from_strip ──▶ TaskboardApp._on_task_added
TaskModal.__init__ ──▶ [Data: TaskModal.prefill]
[Data: TaskModal.prefill] ──▶ TaskModal.compose
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
[Data: StripLine.line] ──▶ TaskboardApp.check_action
StripLine.add_bindings ──▶ TaskboardApp._open_task_modal_from_strip
StripLine.add_bindings ──▶ StripLine.action_close

## Entities

[Data: StripLine.line]
in: str
desc: the add strip's current text, set through `clean_line` on paste and read through `clean_line`/`read_add_line`; one strip at a time, closed by `esc` or by a commit that creates the task

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: CHANGED: session LIFO of pre-mutation snapshots; also holds the add-strip creation entry `{"created": {"task_id": str, "title": str}}`, removed and reversed by `action_undo`'s created branch

[Data: TaskModal.prefill]
in: object
desc: CHANGED: the new-task prefill `(initial_title, initial_due, initial_project)` stored by `TaskModal.__init__` and read by `TaskModal.compose` when `_edit_task` is `None`

[Interface: KEYMAP]
desc: the one key seat; unchanged by incS2 (`a Add` primary row kept, no strip row)

### Requirement coverage
HLR-5661 → TaskboardApp.action_add_task
HLR-5662 → read_add_line
HLR-5663 → echo_add
HLR-5664 → TaskboardApp._commit_add_strip, echo_add
HLR-5665 → TaskboardApp._commit_add_strip, StripLine.action_close
HLR-5666 → TaskboardApp._open_task_modal_from_strip, TaskModal.__init__, TaskModal.compose
HLR-5667 → TaskboardApp._commit_add_strip, TaskboardApp.action_undo
HLR-5668 → clean_line, read_add_line, StripLine.on_paste
HLR-5669 → TaskboardApp.check_action, StripLine.add_bindings, KEYMAP
LLR-5661.1 → TaskboardApp.action_add_task
LLR-5661.2 → TaskboardApp.action_add_task
LLR-5661.3 → TaskboardApp.check_action
LLR-5661.4 → StripLine.add_hint
LLR-5662.1 → read_add_line, clean_line, AddPlan, echo_add
LLR-5662.2 → read_add_line
LLR-5662.3 → read_add_line
LLR-5662.4 → read_add_line
LLR-5663.1 → echo_add
LLR-5663.2 → echo_add
LLR-5663.3 → echo_add
LLR-5663.4 → echo_add
LLR-5664.1 → TaskboardApp._commit_add_strip, AddPlan
LLR-5664.2 → TaskboardApp._commit_add_strip, echo_add, AddPlan
LLR-5664.3 → TaskboardApp._commit_add_strip
LLR-5664.4 → TaskboardApp._commit_add_strip
LLR-5665.1 → TaskboardApp._commit_add_strip
LLR-5665.2 → StripLine.action_close
LLR-5666.1 → TaskboardApp._open_task_modal_from_strip, TaskModal.__init__, TaskModal.compose, echo_add, AddPlan
LLR-5666.2 → TaskModal.compose, TaskboardApp._open_task_modal_from_strip
LLR-5666.3 → TaskboardApp._open_task_modal_from_strip, TaskboardApp._on_task_added, TaskModal.compose
LLR-5666.4 → TaskboardApp._open_task_modal_from_strip, TaskModal.compose
LLR-5666.5 → TaskboardApp._open_task_modal_from_strip, clean_line, TaskModal.__init__, TaskModal.compose, STRIP_MAX_CHARS
LLR-5667.1 → TaskboardApp._commit_add_strip, TaskboardApp.action_undo
LLR-5667.2 → TaskboardApp.action_undo
LLR-5667.3 → TaskboardApp._on_task_added, TaskboardApp.action_undo
LLR-5668.1 → clean_line, StripLine.on_paste
LLR-5668.2 → clean_line, StripLine.on_paste
LLR-5668.3 → clean_line, STRIP_MAX_CHARS, StripLine.on_paste
LLR-5668.4 → read_add_line
LLR-5668.5 → clean_line, read_add_line
LLR-5669.1 → TaskboardApp.check_action, StripLine.add_bindings
LLR-5669.2 → StripLine.add_bindings, TaskboardApp.check_action
LLR-5669.3 → StripLine.add_bindings, StripLine.action_close, TaskboardApp.check_action
LLR-5669.4 → KEYMAP

### Proposed interface changes
1. I-S1-1 `echo_add`: add the optional keyword `focused_project_id: str | None = None` after `today`. R-E1-3 makes the focused project the first landing choice, but the pinned four-argument signature carries no focused project; the default keeps every four-argument call unchanged and the node above reads `echo_add(board, task_or_none, text, today, focused_project_id=...)`.
2. `TaskModal.__init__`: add the optional `initial_project: str | None = None` beside `initial_title`/`initial_due` (all default None, existing callers unchanged), so `⇥` can prefill `#f-project` with the landing project as R-E1-3 requires. This extends the canon LLR-2503.2 amendment already recorded for the two other keywords.
3. Clarification (no shape change): `echo_add` returns an `AddPlan` even when `ok` is false (empty line: `title` `""`, `due_date` `None`, landing `project_id`, `phase`), so `_open_task_modal_from_strip` can prefill the landing project on the empty-line arm; the app still commits `plan` only when `ok` is true (I-S1-1).
