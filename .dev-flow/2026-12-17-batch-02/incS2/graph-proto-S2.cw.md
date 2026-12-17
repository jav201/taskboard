# Code-Wire prototype — incS2 (strip.py, app.py, modals.py; keymap.py guard) — quick add on `a`

Only the differences from `graph-baseline-S2.cw.md`. Rulings R-E1-2 (cap 200, shared
`clean_line` with CR/LF/CRLF read as a space), R-E1-3 (landing project, first phase, echo
`new task <title> · in <project> · <phase>`, `⇥` prefills the project), R-E1-4 (longest
trailing date word, 2 words then 1, through `dates.read_date_word`), R-E1-5 (outcome
`Added <title> · in <project>`), R-E3-2 (incS2 extends incS1's `WhenStrip`/`WhenStripInput`,
never a second widget; cleaning lives in incS1's input on typed text, `ctrl+v` and
`events.Paste`) and R-E3-3 (outcome seat `_outcome(text, undo=True)` without ` · u undo` in
the passed text; key-bar snapshots on the post-incS1 tree) are applied. TODAY Friday
`2026-12-11`; every computed value (echo, outcome, prefill, cleaned line, size cut, key hint,
echo width cut, post-incS1 key bar, landing project/phase) comes from
`incS2/examples/examples.json`.

> `strip.py` does not exist on the base; incS1 creates `WhenStrip`/`WhenStripInput`, and incS2
> extends them for kind `add` (no second widget/input). The baseline nodes
> `TaskboardApp.action_add_task`, `TaskboardApp.action_undo`, `TaskboardApp.check_action`,
> `TaskModal.__init__` and `TaskModal.compose` are CHANGED; the two guard nodes
> (`TaskboardApp._on_task_added`, `KEYMAP`) are marked UNCHANGED and carry the requirements
> that pin untouched seats. `TaskboardApp._outcome` is incS1's one reused seat and
> `TaskboardApp._on_add_changed` is NEW.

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

WhenStrip
req: HLR-5665, LLR-5665.2, LLR-5661.1
in: TaskboardApp app
out: WhenStrip strip
func: EXTENDS incS1's one docked strip widget for kind `add` (never a second widget): mounts incS1's `WhenStripInput` and echo Static between `#viewport` and `#statusbar`, one strip at a time, empty and focused on open; `Input.Changed` → `TaskboardApp._on_add_changed`; `Input.Submitted` → `TaskboardApp._commit_add_strip`; priority escape → `WhenStrip.action_close`; reuses incS1's `WhenStrip.on_resize` echo cut
module: taskboard/strip.py
examples: (TC-6141) `a` at 118x30 → one docked `WhenStrip` above `#statusbar` with one focused `Input`, no `ModalScreen`, screen stack depth `1`; a second `a` typed into the input
examples: (TC-6158) `a`, "Call the printer fri", `escape` → strip gone, board bytes, selection and undo stack unchanged

WhenStrip.add_bindings
req: LLR-5669.1, LLR-5669.2, LLR-5669.3
in: WhenStrip self
out: list bindings
func: EXTENDS incS1's `WhenStrip` for kind `add` (no second widget): binds `tab` and `ctrl+i` to the form callback, `escape` and `ctrl+left_square_brace` to incS1's close, `enter` and `ctrl+m` to submit; printable keys including `a` stay with incS1's `WhenStripInput` and reach no board action; one strip at a time
module: taskboard/strip.py
examples: (TC-6173) add strip open in kanban grouped → BINDINGS holds `tab,ctrl+i` form and `escape,ctrl+left_square_brace` close; `toggle_presentation` does not run
examples: (TC-6174) add strip open with `search_query` "x" and `focused_project_id` "p-portal" → escape closes the strip; both values stay "x" and "p-portal"
examples: (TC-6172) add strip focused, keys a b a → line "aba", echo "new task aba · in Inbox · Backlog", one strip mounted, task count unchanged
examples: (TC-6172) add strip open → `check_action("add_task", ())`, `check_action("cursor", (1,))`, `check_action("hmove", (-1,))` are False; `down`, `j`, `h` leave selection, dates and view state unchanged

WhenStrip.add_hint
req: LLR-5661.4
in: WhenStrip self
out: str hint
func: EXTENDS incS1's `WhenStrip` for kind `add`: the add strip's only key hint, `keymap.key_line([("↵", "add"), ("⇥", "form"), ("esc", "close")]).plain`, fitted to the strip's measured content width (78 cells at 80×24)
module: taskboard/strip.py
examples: (TC-6144) width 118x30 → hint "↵ add   ⇥ form   esc close" (`examples.json` `key_hint`)
examples: (TC-6144) width 80x24 (content width `key_hint_width_80` 78) → `examples.json` `key_hint_80`, key glyphs `↵`, `⇥` and `esc` all present

WhenStripInput
req: LLR-5668.1, LLR-5668.2, LLR-5668.3
in: str raw
out: str value
func: REUSED incS1 input (R-E3-2: no second input, no incS2 paste override): its typed-insert, bracketed paste (`_on_paste`, `events.Paste`) and `ctrl+v` (`action_paste`) paths insert `clean_line(raw)` into the focused input (no CR/LF/CR, no control, at most `STRIP_MAX_CHARS`); incS2 relies on this cleaning for the add strip
module: taskboard/strip.py
examples: (TC-6168) pasted "Call the printer fri\r\nsecond line" via `events.Paste` and via `ctrl+v` (monkeypatched clipboard) → strip line "Call the printer fri second line"; echo "new task Call the printer fri second line · in Inbox · Backlog"
examples: (TC-6167) pasted "Call\x07 the printer fri" → strip line "Call the printer fri"; echo "new task Call the printer · in Inbox · Backlog · due Dec 18"
examples: (TC-6169) pasted 10,000 "b" → strip line length `200`; echo length `230`

WhenStrip.show_refusal
req: HLR-5665, LLR-5665.1
in: WhenStrip self; str text
out: None
func: NEW for kind `add`: paints the refusal text (`examples.json` `empty_refusal`) as markup-inert `Text` in the echo line, keeps the strip open and focused, clears the refusal when the text changes or the strip closes; writes no board
module: taskboard/strip.py
examples: (TC-6157) empty line + Enter → echo line "Nothing added: the line has no title.", strip remains focused, no task/board write/undo; typing "Call the printer" clears the refusal
examples: (TC-6157) `WhenStrip.show_refusal` receives "Nothing added: the line has no title." → painted literally, no markup span

WhenStrip.action_close
req: HLR-5665, LLR-5665.2
in: WhenStrip self
out: None
func: EXTENDS incS1 `WhenStrip` priority escape for kind `add`: `esc` closes the add strip unchanged, creates nothing, writes no board, pushes no undo entry and leaves the selection and the view's search/focus unchanged
module: taskboard/strip.py
examples: (TC-6158) line "Call the printer fri", escape → strip gone; board bytes, `selected_task_id` and `_undo_stack` length unchanged

WhenStrip.on_resize
req: LLR-5663.5
in: WhenStrip self
out: None
func: REUSED incS1 `WhenStrip.on_resize` cut for kind `add`: cuts the add echo line on one row to the strip content width with `…` as its last cell (the `views.set_cell_size` rule) at 196, 194, 118 and 80 columns, long title, CJK and long project name; board untouched
module: taskboard/strip.py
examples: (TC-6176) long-title echo at widths 196/194/118/80 → `echo_cut.cases.long_title.cuts["196"|"194"|"118"|"80"]`, each cell width ≤ width
examples: (TC-6176) CJK echo and long-project echo at widths 196/194/118/80 → `echo_cut.cases.cjk.cuts[...]` and `echo_cut.cases.long_project.cuts[...]`

TaskboardApp._on_add_changed
req: HLR-5663, LLR-5661.1, LLR-5663.3, LLR-5663.4, LLR-5663.5, LLR-5665.1
in: TaskboardApp self; str text
out: None
func: NEW: `Input.Changed` callback for the add strip: computes `echo_add(board, selected_task, text, today, focused_project_id=focused_project_id)`, stores the Echo on the strip, paints `Echo.text` as markup-inert `Text` (never markup) cut to the strip content width, and clears any in-place refusal; also called on open to paint the initial `empty_echo`; performs no board, selection or undo change
module: taskboard/app.py
examples: (TC-6149) text "Call the printer" → echo line "new task Call the printer · in Inbox · Backlog"
examples: (TC-6150) text "Call the printer fri" → echo line "new task Call the printer · in Inbox · Backlog · due Dec 18"
examples: (TC-6151) text "" → echo line "a title, then a date word if wanted"
examples: (TC-6152) typing "Call the printer fri" key by key → echo line `cases["Call the printer fri"].echo`; board bytes, task count, `selected_task_id` and `_undo_stack` length unchanged
examples: (TC-6157) after a refusal, typing a character clears the refusal; `Call [red] the printer fri` paints `markup.case.echo` literally
examples: (TC-6176) long-title, CJK and long-project echo lines cut to `echo_cut.cases[...].cuts[...]` at 196/194/118/80

TaskboardApp._outcome
req: HLR-5664, HLR-5667, LLR-5664.4, LLR-5667.2
in: TaskboardApp self; str text; bool undo = True
out: None
func: REUSED incS1's one outcome seat (I-S3-1): receives `text` WITHOUT ` · u undo`; `undo=True` adds ` · u undo`, `undo=False` does not; today calls `notify(text, markup=False)` at the single call site where incS3 will call `say_outcome`; incS2 calls this seat only and adds no second outcome/notify call site
module: taskboard/app.py
examples: (TC-6156) outcome text "Added Call the printer · in Inbox" → `_outcome(..., undo=True)`, markup off; "Added Call the printer · in Inbox · due Dec 18" same seat
examples: (TC-6156) `markup.case.outcome` "Added Call [red] the printer · in Inbox · due Dec 18" → painted literally with markup off
examples: (TC-6165) undo text "Undone — Call the bank left the board." → `_outcome(..., undo=False)`, markup off, title Undo
examples: (TC-6166) modal-add `u` → "Nothing to undo." notice outside this seat

TaskboardApp.action_add_task
req: HLR-5661, LLR-5661.1, LLR-5661.2
in: TaskboardApp self
out: None
func: CHANGED: setup branch stays (`action_setup_add`, no strip); otherwise opens incS1's one `WhenStrip` for kind `add` focused and empty (`WhenStripInput`, never a second widget) with placeholder, key hint, `_on_add_changed` callback, submit/tab/cancel callbacks, paints the initial `empty_echo`, and pushes no screen; one strip at a time
module: taskboard/app.py
examples: (TC-6141) bare main screen at 118x30, `a` → docked add strip mounted focused with value "", placeholder "Call the printer fri", key hint "↵ add   ⇥ form   esc close", initial echo line "a title, then a date word if wanted", screen stack depth `1`
examples: (TC-6141) add strip focused, key `a` typed → line "a", one strip mounted, no screen pushed
examples: (TC-6142) setup proyectos row 0, `a` → `TextPrompt` opens, no add strip mounted

TaskboardApp._commit_add_strip
req: HLR-5664, HLR-5665, HLR-5667, LLR-5664.1, LLR-5664.2, LLR-5664.3, LLR-5664.4, LLR-5665.1, LLR-5667.1
in: TaskboardApp self; str text
out: None
func: NEW: on Enter computes `echo_add(board, selected_task, text, today, focused_project_id=focused_project_id)`; if not ok calls `WhenStrip.show_refusal(echo.text)` (paints `empty_refusal` in place as markup-inert `Text`) and keeps the strip open with no task, board write or undo entry; else builds `Task` from the `AddPlan` with the shipped defaults, pushes one undo entry `{"created": {"task_id": ..., "title": ...}}`, calls `board.add_task` (stamps `created`, saves), selects the task, refreshes, closes the strip and hands the outcome text (WITHOUT ` · u undo`) to incS1's one `_outcome(outcome_text, undo=True)` seat (markup off inside `_outcome`; no second notify/outcome call site)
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
func: CHANGED: adds the created-task branch — when the popped entry has `"created"`, looks up `board.task_by_id(id)`; if `None`, `continue` (skip the stale entry with no write and no false notice; an empty stack still says `Nothing to undo.`); otherwise removes that task id from the board, saves, clears `selected_task_id` when it was the removed id and hands `Undone — <title> left the board.` to `_outcome(..., undo=False)` (markup off inside `_outcome`, title `Undo`); the single-task, cascade, milestones, migration and templates branches stay untouched; an empty stack says `Nothing to undo.`
module: taskboard/app.py
examples: (TC-6165) commits "Call the printer" then "Call the bank"; `u` → "Call the bank" gone, "Call the printer" stays, outcome "Undone — Call the bank left the board.", `selected_task_id` not the removed id; second `u` removes "Call the printer"; third `u` says "Nothing to undo."
examples: (TC-6165) stale created entry whose task id is no longer on the board → `continue` skips it with no write and no `Undone` notice; empty stack then says "Nothing to undo."
examples: (TC-6166) modal add then `u` → "Nothing to undo." and the task stays

TaskboardApp.check_action
req: HLR-5669, LLR-5661.3, LLR-5669.1, LLR-5669.2, LLR-5669.3
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool? allowed
func: CHANGED: while any strip (`WhenStrip`) is open returns False for every `SEAT_ACTIONS` action including the priority `cursor`/`hmove` rows (and `add_task`/`a`, `toggle_presentation`/`tab`, `focus_exit`/`escape`), shared with incS1, so the focused strip consumes them and no board action runs; keeps the shipped modal/home/capture/Added-list gating and every other refusal
module: taskboard/app.py
examples: (TC-6143) action "add_task" with `AddedList` on the stack → False; with `CaptureView` → False; on the bare main screen → True; with `TaskModal` or `ConfirmModal` on the stack, `a` changes nothing
examples: (TC-6172) add strip open → `check_action("add_task", ())` False, `check_action("cursor", (1,))` False, `check_action("hmove", (-1,))` False; `down`/`j`/`h` leave selection, dates and view state unchanged; typing a b a gives line "aba", echo "new task aba · in Inbox · Backlog"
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
func: UNCHANGED guard (relative to incS1): keeps the one `a` row `Key("a", "a", "add_task", "Add", primary=True, group="task")` live in every view and shown on the primary key bar; adds no row for the strip's `tab`, `esc` or `enter`; key-bar snapshots are taken on the post-incS1 tree (R-E3-3)
module: taskboard/keymap.py
examples: (TC-6175) KEYMAP rows → one row with show "a": action "add_task", label "Add", primary True, views None; no row whose action is a strip action; on the post-incS1 tree `key_bar_plain` equals `examples.json` `key_bar.views[...]`: at 118 both layers show the bare `a` key (`a_key` true, `a_add` false) and at 196/194 primary they name `a Add` (`a_add` true)

## Edges

TaskboardApp.action_add_task ──▶ WhenStrip
TaskboardApp.action_add_task ──▶ [Data: WhenStrip.line]
TaskboardApp.action_add_task ──▶ TaskboardApp._on_add_changed
TaskboardApp.action_add_task ──▶ echo_add
WhenStripInput ──▶ clean_line
WhenStripInput ──▶ STRIP_MAX_CHARS
[Data: WhenStrip.line] ──▶ TaskboardApp._on_add_changed
[Data: WhenStrip.line] ──▶ echo_add
TaskboardApp._on_add_changed ──▶ echo_add
TaskboardApp._on_add_changed ──▶ [Data: WhenStrip.echo]
TaskboardApp._on_add_changed ──▶ [Data: WhenStrip.refusal]
echo_add ──▶ read_add_line
read_add_line ──▶ clean_line
echo_add ──▶ AddPlan
TaskboardApp._commit_add_strip ──▶ echo_add
TaskboardApp._commit_add_strip ──▶ AddPlan
TaskboardApp._commit_add_strip ──▶ WhenStrip.show_refusal
TaskboardApp._commit_add_strip ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._commit_add_strip ──▶ TaskboardApp._outcome
WhenStrip.show_refusal ──▶ [Data: WhenStrip.refusal]
WhenStrip.on_resize ──▶ TaskboardApp._on_add_changed
TaskboardApp._open_task_modal_from_strip ──▶ echo_add
TaskboardApp._open_task_modal_from_strip ──▶ TaskModal.__init__
TaskboardApp._open_task_modal_from_strip ──▶ TaskboardApp._on_task_added
TaskModal.__init__ ──▶ [Data: TaskModal.prefill]
[Data: TaskModal.prefill] ──▶ TaskModal.compose
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
TaskboardApp.action_undo ──▶ TaskboardApp._outcome
[Data: WhenStrip.line] ──▶ TaskboardApp.check_action
WhenStrip.add_bindings ──▶ TaskboardApp._open_task_modal_from_strip
WhenStrip.add_bindings ──▶ WhenStrip.action_close
WhenStrip.add_bindings ──▶ TaskboardApp._commit_add_strip

## Entities

[Data: WhenStrip.line]
in: str
desc: the add strip's current text, cleaned by incS1's `WhenStripInput` on typed text, bracketed paste (`events.Paste`) and `ctrl+v` (R-E3-2), and read through `clean_line`/`read_add_line`; one strip at a time, closed by `esc` or by a commit that creates the task

[Data: WhenStrip.echo]
in: Echo?
desc: the last add `Echo` painted as markup-inert `Text` in the echo line (cut to the strip content width by incS1's `WhenStrip.on_resize` cut), produced by `echo_add` through `TaskboardApp._on_add_changed` and read by resize/submit

[Data: WhenStrip.refusal]
in: str?
desc: the in-place add refusal text (`empty_refusal`) shown on the echo line by `WhenStrip.show_refusal`, cleared on the next text change or close; writes nothing

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: CHANGED: session LIFO of pre-mutation snapshots; also holds the add-strip creation entry `{"created": {"task_id": str, "title": str}}`, removed and reversed by `action_undo`'s created branch (a stale missing id is skipped with no write or notice)

[Data: TaskModal.prefill]
in: object
desc: CHANGED: the new-task prefill `(initial_title, initial_due, initial_project)` stored by `TaskModal.__init__` and read by `TaskModal.compose` when `_edit_task` is `None`

[Interface: KEYMAP]
desc: the one key seat; unchanged by incS2 (`a Add` primary row kept, no strip row); key-bar snapshots are taken on the post-incS1 tree (R-E3-3)

### Requirement coverage
HLR-5661 → TaskboardApp.action_add_task, TaskboardApp._on_add_changed
HLR-5662 → read_add_line
HLR-5663 → echo_add, TaskboardApp._on_add_changed, WhenStrip.on_resize
HLR-5664 → TaskboardApp._commit_add_strip, echo_add, TaskboardApp._outcome
HLR-5665 → TaskboardApp._commit_add_strip, WhenStrip.action_close, WhenStrip.show_refusal
HLR-5666 → TaskboardApp._open_task_modal_from_strip, TaskModal.__init__, TaskModal.compose
HLR-5667 → TaskboardApp._commit_add_strip, TaskboardApp.action_undo, TaskboardApp._outcome
HLR-5668 → clean_line, read_add_line, WhenStripInput
HLR-5669 → TaskboardApp.check_action, WhenStrip.add_bindings, WhenStripInput, KEYMAP
LLR-5661.1 → TaskboardApp.action_add_task, TaskboardApp._on_add_changed
LLR-5661.2 → TaskboardApp.action_add_task
LLR-5661.3 → TaskboardApp.check_action
LLR-5661.4 → WhenStrip.add_hint
LLR-5662.1 → read_add_line, clean_line, AddPlan, echo_add
LLR-5662.2 → read_add_line
LLR-5662.3 → read_add_line
LLR-5662.4 → read_add_line
LLR-5663.1 → echo_add
LLR-5663.2 → echo_add
LLR-5663.3 → echo_add, TaskboardApp._on_add_changed
LLR-5663.4 → echo_add, TaskboardApp._on_add_changed
LLR-5663.5 → WhenStrip.on_resize, TaskboardApp._on_add_changed
LLR-5664.1 → TaskboardApp._commit_add_strip, AddPlan
LLR-5664.2 → TaskboardApp._commit_add_strip, echo_add, AddPlan
LLR-5664.3 → TaskboardApp._commit_add_strip
LLR-5664.4 → TaskboardApp._commit_add_strip, TaskboardApp._outcome
LLR-5665.1 → TaskboardApp._commit_add_strip, WhenStrip.show_refusal, TaskboardApp._on_add_changed
LLR-5665.2 → WhenStrip.action_close
LLR-5666.1 → TaskboardApp._open_task_modal_from_strip, TaskModal.__init__, TaskModal.compose, echo_add, AddPlan
LLR-5666.2 → TaskModal.compose, TaskboardApp._open_task_modal_from_strip
LLR-5666.3 → TaskboardApp._open_task_modal_from_strip, TaskboardApp._on_task_added, TaskModal.compose
LLR-5666.4 → TaskboardApp._open_task_modal_from_strip, TaskModal.compose
LLR-5666.5 → TaskboardApp._open_task_modal_from_strip, clean_line, TaskModal.__init__, TaskModal.compose, STRIP_MAX_CHARS
LLR-5667.1 → TaskboardApp._commit_add_strip, TaskboardApp.action_undo
LLR-5667.2 → TaskboardApp.action_undo, TaskboardApp._outcome
LLR-5667.3 → TaskboardApp._on_task_added, TaskboardApp.action_undo
LLR-5668.1 → clean_line, WhenStripInput
LLR-5668.2 → clean_line, WhenStripInput
LLR-5668.3 → clean_line, STRIP_MAX_CHARS, WhenStripInput
LLR-5668.4 → read_add_line
LLR-5668.5 → clean_line, read_add_line
LLR-5669.1 → TaskboardApp.check_action, WhenStrip.add_bindings, WhenStripInput
LLR-5669.2 → WhenStrip.add_bindings, TaskboardApp.check_action
LLR-5669.3 → WhenStrip.add_bindings, WhenStrip.action_close, TaskboardApp.check_action
LLR-5669.4 → KEYMAP

### Proposed interface changes
1. I-S1-1 `echo_add`: add the optional keyword `focused_project_id: str | None = None` after `today`. R-E1-3 makes the focused project the first landing choice, but the pinned four-argument signature carries no focused project; the default keeps every four-argument call unchanged and the node above reads `echo_add(board, task_or_none, text, today, focused_project_id=...)`.
2. `TaskModal.__init__`: add the optional `initial_project: str | None = None` beside `initial_title`/`initial_due` (all default None, existing callers unchanged), so `⇥` can prefill `#f-project` with the landing project as R-E1-3 requires. This extends the canon LLR-2503.2 amendment already recorded for the two other keywords.
3. Clarification (no shape change): `echo_add` returns an `AddPlan` even when `ok` is false (empty line: `title` `""`, `due_date` `None`, landing `project_id`, `phase`), so `_open_task_modal_from_strip` can prefill the landing project on the empty-line arm; the app still commits `plan` only when `ok` is true (I-S1-1).
