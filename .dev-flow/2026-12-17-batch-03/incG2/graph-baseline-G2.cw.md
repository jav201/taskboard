# Code-Wire baseline — incG2 — the entry-log slice as the code stands at the batch-6 snapshot

The code incG2 touches, as it stands on this snapshot (incG2 not yet merged): the shared
`WhenStrip` and its input in `strip.py`, the app's when-strip dispatch, selection init/reset,
outcome and undo seats and the `KEYMAP`; the reusable helpers the entry strip builds on
(`strip.clean_line`, `strip._cut`, `keymap.key_line`, `TaskboardApp.check_action`,
`TaskboardApp._close_when_strip`). `entries.py` does not exist yet; `people.py` and the email
belong to incG1 (R-E1-1). TODAY Thursday 2026-12-17; values read from
`incG2/examples/examples.json` where noted.

## Nodes

strip.clean_line
req: LLR-5713.5
in: str raw
out: str line
func: the one shared cleaning rule: CR, LF and CRLF read as one space, `models.strip_controls`, whitespace runs (tab included) collapsed to one space, outer whitespace stripped, cut to `STRIP_MAX_CHARS` (200); printable Unicode stays literal; unchanged by incG2
module: taskboard/strip.py
examples: (TC-6352) raw `b: api\r\ncaída @maria` → `b: api caída @maria` (`clean.crlf`)

strip._cut
req: LLR-5713.3
in: str text; int width
out: str cut
func: cuts `text` to `width` cells with `…` as the last cell when wider, else returns it whole; the cut the echo row reuses; unchanged by incG2
module: taskboard/strip.py
examples: (TC-6350) the long roadblock echo at width `194` → the `194`-cell line ending `…` (`echo_cut.cut_194`, `echo_cut.cut_194_len`)

strip.WhenStrip.__init__
req: LLR-5713.2, LLR-5713.3
in: WhenStrip self; object app = None; object task = None; Echo? echo = None; str kind = "due"
out: None
func: sets the widget id `when-strip`, the app/task references, `kind`, `echo`, `refusal`; creates `WhenStripInput` with placeholder `ADD_PLACEHOLDER` only for kind `add` (else `""`), the echo row, and a hint row only for kind `add`; sets height `3` only for kind `add`; no `entry` kind today
module: taskboard/strip.py
examples: (AT-5713) kind `due` → height `2`, placeholder `""`, no hint row; kind `add` → height `3`, placeholder `"Call the printer fri"`, hint row present; kind `"entry"` is not accepted today

strip.WhenStrip.add_hint
req: LLR-5713.3
in: WhenStrip self
out: str plain
func: the add strip's key hint through `keymap.key_line` for the pairs `↵ add`, `⇥ form`, `esc close`, at the content width; there is no entry hint today
module: taskboard/strip.py
examples: (AT-5713) width `194` → the add hint with `↵ add   ⇥ form   esc close`; no `b: roadblock` pair

strip.WhenStrip.on_mount
req: LLR-5713.2, LLR-5713.3, LLR-5713.4
in: WhenStrip self
out: None
func: for kind `add` calls `_on_add_changed` then `_paint_hint`, else paints the echo; puts the cursor at the end and focuses the input; no entry callback today
module: taskboard/strip.py
examples: (AT-5713) a mounted due strip → focus on its `WhenStripInput`, echo painted; no entry callback runs

strip.WhenStrip.on_resize
req: LLR-5713.3
in: WhenStrip self; object event
out: None
func: for kind `add` recomputes the add echo/hint; else calls `app._on_when_changed` (or repaints the echo); no entry path today
module: taskboard/strip.py
examples: (AT-5713) a due strip resized → `_on_when_changed` paints the cut echo at the new width; an add strip repaints its hint

strip.WhenStrip.on_input_changed
req: LLR-5713.3
in: WhenStrip self; Input.Changed event
out: None
func: for kind `add` calls `app._on_add_changed(event.value)`, else calls `app._on_when_changed(event.value)`; no entry dispatch today
module: taskboard/strip.py
examples: (AT-5713) typing into a due strip → `_on_when_changed` runs; typing into an add strip → `_on_add_changed` runs

strip.WhenStrip.on_input_submitted
req: LLR-5713.4, LLR-5719.1
in: WhenStrip self; Input.Submitted event
out: None
func: stops the event, then calls `app._commit_add_strip(event.value)` for kind `add`, else `app._on_when_submitted(event.value)`; no entry commit today
module: taskboard/strip.py
examples: (AT-5713) `enter` in a due strip → `_on_when_submitted` runs once; `enter` in an add strip → `_commit_add_strip` runs once

strip.WhenStrip.action_submit
req: LLR-5713.4, LLR-5719.1
in: WhenStrip self
out: None
func: submits the current input value through `_commit_add_strip` for kind `add`, else `_on_when_submitted`; the `ctrl+m` and `enter` route; no entry commit today
module: taskboard/strip.py
examples: (AT-5713) `ctrl+m` in a due strip → `_on_when_submitted` runs with the input value; no second strip action

strip.WhenStrip.action_close
req: LLR-5713.4
in: WhenStrip self
out: None
func: `esc` closes unchanged: calls `_on_add_cancelled` for kind `add`, else `_on_when_cancelled`
module: taskboard/strip.py
examples: (TC-6351) `esc` in an open due strip → `_on_when_cancelled` closes it with no board write

strip.WhenStrip._paint_echo
req: LLR-5713.3
in: WhenStrip self
out: None
func: takes `self.refusal` if set else `self.echo.text`, cuts it with `_cut` to `echo_width()` and paints a markup-inert Rich `Text` into the echo row
module: taskboard/strip.py
examples: (TC-6350) a long echo at `194` content columns → the echo row holds the `194`-cell line ending `…` (`echo_cut.cut_194`)

strip.WhenStripInput._on_key
req: LLR-5713.6
in: WhenStripInput self; events.Key event
out: None
func: a printable key stops the event and inserts its character through the shared cleaning rule (`_typed_insert`), any other key goes to `Input._on_key`; unchanged by incG2
module: taskboard/strip.py
examples: (TC-6353) input focused, keys `colon`, `at`, `plus`, `b`, `space` → the clean line holds `: @ + b ` and focus stays on the input; no seat action runs

strip.WhenStripInput
req: LLR-5713.4, LLR-5713.6
in: WhenStripInput self; object kwargs
out: None
func: the shared Input subclass with `ctrl+m` bound to submit, compact styling, and paste/typed cleaning through `clean_line`; reused by every strip kind; unchanged by incG2
module: taskboard/strip.py
examples: (TC-6352) pasted `n: hola\x07\r\nmundo` → the input value is `n: hola mundo` (`clean.control`)

keymap.key_line
req: LLR-5713.3
in: list[tuple[str, str]] pairs; int? width = None
out: Text line
func: renders a screen's key hint in the bar's style, three spaces between pairs, dropping words then keys to fit `width`; unchanged by incG2
module: taskboard/keymap.py
examples: (TC-6350) the entry pairs at width `194` → `b: roadblock   n: note   t: task   r: resolve   @ owner   + stakeholder   next <day>   ↵ log it   esc close` (`hint.plain_194`)

KEYMAP
req: LLR-5713.1
in: none
out: tuple[Key, ...] rows
func: the one key seat; today the task group holds `enter` details, `a` add_task, `e` edit, `delete`, `d` due, `L` link, ...; there is no `E` row today
module: taskboard/keymap.py
examples: (TC-6348) lookup of keys `E` → no row; after the `add_task` row comes the `edit` row `e`

TaskboardApp.__init__
req: LLR-5717.1
in: TaskboardApp self; object board_path = None; float team_sync_interval = 1800.0; object registry = None
out: None
func: loads the board, registry, people/marks/inbox stores and initialises session state (`view_mode`, `focused_project_id`, `selected_task_id`, `_when_strip`, `_when_task_id`, `_undo_stack`, ...); no `selected_entry_id` or `selected_stage_id` today
module: taskboard/app.py
examples: (AT-5717) a fresh app → `selected_task_id` `None`, `_when_strip` `None`; neither `selected_entry_id` nor `selected_stage_id` exists

TaskboardApp.switch_board
req: LLR-5717.1
in: TaskboardApp self; str bid
out: None
func: loads another registered board in place and resets per-board session state (`selected_task_id`, `focused_project_id`, `search_query`, `_undo_stack`, `_gantt_group`, `team_state`, setup state); no entry/stage selection attributes to reset today
module: taskboard/app.py
examples: (AT-5717) switching to board B → `selected_task_id` `None`, `focused_project_id` `None`, `_undo_stack` `[]`; no entry/stage selection attribute exists

TaskboardApp.check_action
req: LLR-5713.4, LLR-5713.6
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool allowed
func: while `_when_strip` is mounted returns False for every seat action and for `focus_next`, `focus_previous`, `escape`, `tab`, `shift+tab`; also holds keys under home/agenda/people/marks/added-list/capture screens; unchanged guard the entry strip reuses
module: taskboard/app.py
examples: (TC-6351) `_when_strip` mounted, action `escape` or `focus_next` → `False`; action `quit` → `True`

TaskboardApp.action_due
req: LLR-5713.2
in: TaskboardApp self
out: None
func: `d`: returns when `_when_strip` is already mounted or no task is selected; else builds `strip.echo_due` and mounts one `WhenStrip` kind due after `#viewport`
module: taskboard/app.py
examples: (AT-5713) a when strip already mounted, `d` pressed → no second strip is mounted

TaskboardApp.action_add_task
req: LLR-5713.2
in: TaskboardApp self
out: None
func: `a`: setup view branches to setup add; returns when `_when_strip` is already mounted; else builds `strip.echo_add` and mounts one `WhenStrip` kind add after `#viewport`
module: taskboard/app.py
examples: (AT-5713) a when strip already mounted, `a` pressed → no second strip is mounted

TaskboardApp._on_when_changed
req: LLR-5713.3
in: TaskboardApp self; str text
out: None
func: recomputes `strip.echo_due(self.board, task, text, date.today())` for the strip's task and paints it; no entry kind branch today
module: taskboard/app.py
examples: (AT-5713) typing in a due strip → the echo widget shows the due echo; no entry echo is computed

TaskboardApp._on_when_submitted
req: LLR-5713.4, LLR-5719.1
in: TaskboardApp self; str text
out: None
func: recomputes the due echo; on `ok` commits through `_commit_when` and closes the strip; on an empty or unchanged echo closes, else keeps the strip open and refocused; no entry kind branch today
module: taskboard/app.py
examples: (AT-5713) `enter` in a due strip with a refusal → the strip stays open and focused; with an accepted due → `_commit_when` runs and the strip closes

TaskboardApp._close_when_strip
req: LLR-5719.1
in: TaskboardApp self
out: None
func: clears `_when_strip` and `_when_task_id`, resets the input value/cursor and removes the mounted widget; the one strip closes through it
module: taskboard/app.py
examples: (AT-5713) an open strip closed → `_when_strip` is `None`, the input value `""`, the widget removed

TaskboardApp._outcome
req: LLR-5719.2, LLR-5719.3
in: TaskboardApp self; str text; bool undo = True; str title = "Move"
out: None
func: the one outcome seat: passes the suffix-less `text` to `say_outcome(text, undo)`; `undo=True` appends ` · u undo`, `undo=False` does not; never posts a toast itself
module: taskboard/app.py
examples: (TC-6373) `text` `Logged roadblock «El proveedor no entrega los certificados» · Integración is blocked`, undo True → status line `Logged roadblock «El proveedor no entrega los certificados» · Integración is blocked · u undo` (`outcomes.status_line.roadblock_owner`)

TaskboardApp.say_outcome
req: LLR-5719.2, LLR-5719.3
in: TaskboardApp self; str text; bool undo = True
out: None
func: shows the outcome on the one status line via `StatusLine.show`, replacing the previous one and posting no toast; no ` · u undo` suffix when `undo` is False
module: taskboard/app.py
examples: (TC-6374) `say_outcome("Undone — the entry left Integración.", undo=False)` → status line `Undone — the entry left Integración.` with no ` · u undo` (`undo.roadblock`)

TaskboardApp.action_undo
req: LLR-5719.3, LLR-5719.5
in: TaskboardApp self
out: None
func: `u` pops the newest undo record and reverses it: created task, milestones, migration, cascade, templates or single-task snapshot; a stale record is skipped; a failed save restores memory, re-pushes the record and warns `Could not save the board: <reason>`; there is no entry-record branch today
module: taskboard/app.py
examples: (TC-6374) undo a single-task snapshot → status line `Undone — <title> is back as it was.`; an `entry`-kind record finds no branch today
examples: (TC-6375) a failing `Board.save` during `u` → the record is pushed back, memory restored, warning `Could not save the board: ` shown

## Entities

[Data: TaskboardApp._when_strip]
in: WhenStrip?
desc: the one mounted when strip or None; blocks a second strip and holds the seat actions and focus guards

[Data: TaskboardApp._when_task_id]
in: str?
desc: the task id the due strip was opened for; read by the due-strip callbacks

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: session LIFO of undo records; cleared on board switch, popped by `action_undo`; no `entry` record shape today

[Data: project.extra]
in: dict
desc: each project's extra record in the board file; no `entries` key is written or read today

[Interface: KEYMAP]
desc: the one key seat; task group rows as on the snapshot, with no `E` row
offers: (TC-6348) "a Add" → TaskboardApp.action_add_task

## Edges

strip.WhenStrip.__init__ ──▶ strip.WhenStripInput
strip.WhenStrip.on_mount ──▶ strip.WhenStrip._paint_echo
strip.WhenStrip.on_mount ──▶ strip.WhenStrip.add_hint
strip.WhenStrip.on_mount ──▶ keymap.key_line
strip.WhenStrip.on_resize ──▶ strip.WhenStrip._paint_echo
strip.WhenStrip.on_input_changed ──▶ TaskboardApp._on_when_changed
strip.WhenStrip.on_input_submitted ──▶ TaskboardApp._on_when_submitted
strip.WhenStrip.action_submit ──▶ TaskboardApp._on_when_submitted
strip.WhenStrip.action_close ──▶ TaskboardApp._close_when_strip
strip.WhenStrip._paint_echo ──▶ strip._cut
strip.WhenStripInput._on_key ──▶ strip.clean_line
TaskboardApp.action_due ──▶ strip.WhenStrip
TaskboardApp.action_add_task ──▶ strip.WhenStrip
TaskboardApp._on_when_changed ──▶ [Data: TaskboardApp._when_strip]
TaskboardApp._on_when_submitted ──▶ strip.WhenStrip._paint_echo
TaskboardApp._on_when_submitted ──▶ TaskboardApp._close_when_strip
TaskboardApp._close_when_strip ──▶ [Data: TaskboardApp._when_strip]
TaskboardApp._close_when_strip ──▶ [Data: TaskboardApp._when_task_id]
TaskboardApp._outcome ──▶ TaskboardApp.say_outcome
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.action_undo ──▶ TaskboardApp._outcome
TaskboardApp.switch_board ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.check_action ──▶ [Data: TaskboardApp._when_strip]
[Interface: KEYMAP] ──▶ TaskboardApp.action_add_task
[Data: TaskboardApp._when_strip] ──▶ TaskboardApp.check_action
