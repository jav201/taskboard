# Code-Wire baseline — incS2 — the slice as the code stands at `a5fb5e6`

The current code of the incS2 slice (`01-requirements.md` §7) that exists on the base
(`incS1` has not created `strip.py` yet): the `a` action, the undo action, the action gate,
and `TaskModal`'s constructor and compose. No add strip, no `strip.py`, no `clean_line`,
no `echo_add`, no prefill keywords, no created-task undo branch.

## Nodes

TaskboardApp.action_add_task
req: LLR-5661.1, LLR-5661.2
in: TaskboardApp self
out: None
func: in setup calls `action_setup_add` and returns; otherwise refreshes the people and marks directories and pushes `TaskModal(self.board, people=self.people, marks=self.marks)` with `_on_task_added`; no add strip exists today
module: taskboard/app.py
examples: (TC-6141) main screen in kanban at 118x30 → pushes `TaskModal`, no add strip mounted
examples: (TC-6142) view_mode `setup` on proyectos row 0 → `action_setup_add` opens `TextPrompt`, no `TaskModal`

TaskboardApp.action_undo
req: LLR-5667.1, LLR-5667.2, LLR-5667.3
in: TaskboardApp self
out: None
func: `u` pops the session undo stack LIFO: milestones, migration, cascade, templates, then the single-task snapshot branch restores fields or re-inserts a deleted task; an empty or stale stack notifies `Nothing to undo.`; no created-task entry kind exists today
module: taskboard/app.py
examples: (TC-6164) empty `_undo_stack` → notify `Nothing to undo.`
examples: (TC-6165) one single-task snapshot entry → restores that task's fields and notifies `Undone — <title> is back as it was.`

TaskboardApp.check_action
req: LLR-5661.3, LLR-5669.1, LLR-5669.2, LLR-5669.3
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool? allowed
func: gates the seat: board actions are refused behind BoardsHome, AllBoardsAgenda, PeopleDirectory, MarksManager, AddedList or CaptureView (`quit` excepted); cursor/hmove/toggle_presentation/boards/chain_toggle/task_move_board refused while another screen is on the stack; no rule knows of an open add strip
module: taskboard/app.py
examples: (TC-6143) action `add_task` with `AddedList` on the stack → False
examples: (TC-6143) action `add_task` on the bare main screen → True
examples: (TC-6173) action `toggle_presentation` with one screen on the stack → True (no strip release today)

TaskModal.__init__
req: LLR-5666.1, LLR-5666.2
in: TaskModal self; Board board; Task? task = None; Directory? people = None; object? marks = None
out: None
func: stores the board, edit task, people and marks; initializes mark state, mention drop state, the image key (new id for a new task) and the pen fields; takes no initial title, due or project prefill arguments today
module: taskboard/modals.py
examples: (TC-6159) `TaskModal(board, None)` → `_edit_task` `None`, image key a new id
examples: (TC-6160) `TaskModal(board, None)` on a fixture board → edit fields unset, no prefill stored

TaskModal.compose
req: LLR-5666.1, LLR-5666.2, LLR-5666.3, LLR-5666.4, LLR-5666.5
in: TaskModal self
out: ComposeResult result
func: builds the full-screen editor; for a new task (`_edit_task is None`) seeds `#f-title` `""`, `#f-due` `""`, `#f-project` the `(none · Inbox)` option, `#f-phase` the board's first phase, priority `normal`, start `""`, present checked, flags unchecked and notes/urls/images empty; label `New task`, all 18 widget ids and the shipped key line unchanged
module: taskboard/modals.py
examples: (TC-6159) `TaskModal(board, None)` → `#f-title` value `""`, `#f-due` value `""`, `#f-project` value `__none__`
examples: (TC-6160) `TaskModal(board, None)` at 118x30 → `#f-phase` value `Backlog`, `#f-priority` value `normal`, `#f-present` checked, key line unchanged

## Entities

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: Textual's stack of mounted screens; the base of a new task pushes TaskModal over the main screen

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: session LIFO of pre-mutation snapshots; today its entries are `task_id`/`fields` snapshots or `milestones`, `migration`, `cascade`, `templates` records; no created-task record exists yet

[Data: TaskboardApp.focused_project_id]
in: str?
desc: the kanban/gantt project focus (F cycles; None off); no add path reads it today

## Edges

TaskboardApp.action_add_task ──▶ [Data: TaskboardApp.screen_stack]
[Data: TaskboardApp.screen_stack] ──▶ TaskboardApp.check_action
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.check_action ──▶ [Data: TaskboardApp.screen_stack]
