# Code-Wire baseline — incT3 — the lens slice as the code stands on `dc9f7ed`

The functions of `01-requirements.md` §6 that exist on the base (incT3 not yet merged, incT2 not
yet landed): the task editor and link picker, the key seat and the marks manager, the app's
board/session state, the home, board switching, the view switch, selection/refresh, and the
fifteen base edit actions. The new `lens.py` nodes, `TagPicker`, the lens app methods and
incT2's `action_project_move` do not exist here; they are in `graph-proto-T3.cw.md`. TODAY
Thursday 2026-12-17.

## Nodes

TaskModal.compose
req: LLR-5624.3
in: TaskModal self
out: ComposeResult view
func: builds the task form; `#f-project`'s options are Inbox first then every project of `self.board` (`self.board.projects`)
module: taskboard/modals.py
examples: (TC-5996) acme lens whose `self.board` is the lens board → `#f-project` offers `com:c-acme` and `ops:o-acme` among the projects (today, no open-board filter)

LinkPicker.__init__
req: LLR-5624.4
in: LinkPicker self; Board board; Task waiter
out: None
func: stores `board` and `waiter`, computes `loopers_of(board, waiter)` and counts `link_candidates(board, waiter)` over every task of that board
module: taskboard/modals.py
examples: (TC-5997) acme lens whose picker receives the lens board → candidates include `com:t-renov` and `ops:t-mesa` (today)

KEYMAP
req: LLR-5627.1, LLR-5627.4
in: none
out: tuple[Key] seat
func: the key seat today: `number_sign` `#` is `marks_manager` label `Milestone classes` group `misc` off the bar; no `tag_lens`; `percent_sign` unbound
module: taskboard/keymap.py
examples: (TC-6003) seat lookup `number_sign` → action `marks_manager` show `#` label `Milestone classes`; lookup `tag_lens` → absent (today)

TaskboardApp.__init__
req: LLR-5622.1, LLR-5626.3
in: TaskboardApp self; str | Path | None board_path = None; float team_sync_interval = 1800.0; Registry | None registry = None
out: None
func: loads `board`, registry, people, marks and inbox; sets `board_id`, `view_mode` `"swimlanes"`, view state, focus/search/selection, undo stack and team state; no lens state
module: taskboard/app.py
examples: (AT-5622) a fresh app on Desarrollo → `board` is DEV, `view_mode` `"swimlanes"`, no `lens_tag` attribute (today)

TaskboardApp.check_action
req: LLR-5627.1, LLR-5621.1
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool | None
func: releases board priority bindings behind modals; lets `agenda_all`, `people_directory`, `marks_manager`, `added_list`, `capture` act only with no modal; holds seat actions on home/agenda/people/marks/added/capture; no `tag_lens` branch
module: taskboard/app.py
examples: (TC-6003) today `tag_lens` is not in `SEAT_ACTIONS` or the global allow list because the seat has no such action

MarksManager.BINDINGS
req: LLR-5627.2
in: none
out: list bindings
func: priority bindings `escape,number_sign` → `back`, `up,k`, `down,j`, `space`, `n`, `e`; both `esc` and `#` close the manager
module: taskboard/app.py
examples: (TC-6004) manager open → `#` (`number_sign`) closes it today and `%` (`percent_sign`) is not bound

BoardsHome._load
req: LLR-5628.4
in: BoardsHome self
out: None
func: reads `registry.active()`; the entry whose id is `app.board_id` takes `app.board` (whatever board the app currently holds), other entries `peek_board(e.path)` or `None`
module: taskboard/app.py
examples: (TC-6010) with a lens on DEV (`app.board` the 3-project lens) → the open card's board is the 3-project lens (today)

TaskboardApp.switch_board
req: LLR-5628.5, LLR-5626.1
in: TaskboardApp self; str bid
out: None
func: loads the registry entry's board in place, resets selection/focus/search/undo/gantt/team/setup and relabels; no lens state to clear today
module: taskboard/app.py
examples: (TC-6011) choosing COM → `board` is COM, `board_id` `com`, `selected_task_id` `None`; there is no lens state (today)

TaskboardApp.action_phase_move
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self; int delta
out: None
func: `[`/`]`: clamps `phase_index + delta`, snapshots, `board.set_task_phase`, pushes undo, saves and refreshes; no foreign-row guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `]` → the copied task's phase moves and no refusal notice is shown (today, the negative control)

TaskboardApp.action_prio_cycle
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `!`: snapshots, cycles the selected task's priority through `TASK_PRIORITIES`, saves and refreshes; no guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `!` → the copy's priority changes and no notice (today)

TaskboardApp.action_milestone_toggle
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `M`: snapshots, runs `set_milestone(task, not task.milestone)`, saves, refreshes and notifies; refusals via `set_milestone`; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `M` → acts on the copy and shows no refusal (today)

TaskboardApp.action_toggle_blocked
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `b`: snapshots, flips `task.blocked`, saves and refreshes; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `b` → the copy's `blocked` flips and no notice (today)

TaskboardApp.action_link
req: LLR-5624.1, LLR-5624.4
in: TaskboardApp self
out: None
func: `L`: in the gantt pushes `GanttLinkMode(self.board, task, ...)`, else `open_link_picker(task)` pushing `LinkPicker(self.board, waiter)`; no foreign guard
module: taskboard/app.py
examples: (TC-5997) lens cursor on `t-sso`, `L` → `LinkPicker` receives the lens board and lists foreign tasks (today)

TaskboardApp.action_task_move_board
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `O`: refuses an unlisted board or no other active board; pushes `MoveTarget` for the selected task; moves under lock through `move_task`; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `O` → opens the move flow on the copy and shows no refusal (today)

TaskboardApp.action_due_bump
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self; int delta
out: None
func: `+`/`-`: computes the next/previous working day from the task's due (or today) and calls `_apply_cascade(task, 0, delta_days)`; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `+` → the copy's due is pushed and no refusal notice (today)

TaskboardApp.action_cascade_mode
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `m`: in chainmap cycles the project rule; else re-applies the top cascade undo entry under the next mode or refuses `m re-applies the last date move — nothing to re-apply`; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `m` with a cascade on top → changes the copy's dates and shows no refusal (today)

TaskboardApp.action_pin_toggle
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `t`: snapshots, flips `task.pinned`, saves and refreshes; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `t` → the copy's `pinned` flips and no notice (today)

TaskboardApp.action_project_pin_toggle
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `T`: looks up the task's project, flips `proj.pinned`, saves, notifies `"<name>" pinned|unpinned` and refreshes; Inbox refuses; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `T` → pins the copied project and shows no refusal (today)

TaskboardApp.action_focus_exit
req: LLR-5626.2, LLR-5626.3
in: TaskboardApp self
out: None
func: `esc`: setup exits setup; non-kanban/gantt returns; clears `search_query` if set, else clears `focused_project_id` if set, else returns; no lens leave
module: taskboard/app.py
examples: (TC-6001) with no search and no focus on a lens → `esc` returns without leaving any lens (today)

TaskboardApp.action_details
req: LLR-5626.1
in: TaskboardApp self
out: None
func: `↵`: setup opens setup edit; else pushes `TaskDetails(task, self.board)` for the selected task; no foreign jump
module: taskboard/app.py
examples: (TC-6000) lens cursor on `ops:t-mesa`, `↵` → opens details of the copy on the lens board, no board switch (today)

TaskboardApp.action_edit
req: LLR-5624.1, LLR-5624.3
in: TaskboardApp self
out: None
func: `e`: pushes `TaskModal(self.board, task, ...)` and on save `_on_task_edited` mutates the task, saves `self.board`; no foreign guard
module: taskboard/app.py
examples: (TC-5996) lens cursor on `t-sso`, `e` → `TaskModal` is built with the lens board and offers foreign projects (today)

TaskboardApp.action_delete
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `d`: checks `_refuse(task, "delete")`, pushes `ConfirmModal`; on confirm snapshots, `board.delete_task(task.id)`, clears selection and refreshes; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `d` → confirm deletes the copied task from the lens board and shows no refusal (today)

TaskboardApp.action_archive
req: LLR-5624.1, LLR-5624.2
in: TaskboardApp self
out: None
func: `x`: setup removes setup row; chainmap unlinks first incoming link; else checks archive refusal, snapshots, flips `task.archived`, saves and notifies; no foreign guard
module: taskboard/app.py
examples: (TC-5994) lens cursor on `ops:t-mesa`, `x` → archives the copy on the lens board and shows no refusal (today)

TaskboardApp.action_view
req: LLR-5628.3
in: TaskboardApp self; str mode
out: None
func: validates `mode in VIEW_ORDER`; when `mode == "setup"` stages `self._setup_state = self._stage_setup_state()` before switching; sets `view_mode`, refreshes the bar and the view; no lens leave or lens guard
module: taskboard/app.py
examples: (TC-6009) a lens on DEV, press `1` or `0` → draws the lens board in lanes/setup and setup stages from the lens board (today)

TaskboardApp.refresh_view
req: LLR-5622.2, LLR-5628.2, LLR-5626.3
in: TaskboardApp self
out: None
func: validates focus, `_select_first`, tracks the gantt group, renders `self.board` with the current view/search/focus state and repaints `#board`; no lens distinction
module: taskboard/app.py
examples: (TC-6008) a lens board rendered by `refresh_view` → draws `self.board` as loaded; no lens guard

TaskboardApp._select_first
req: LLR-5622.2, LLR-5626.3
in: TaskboardApp self
out: None
func: picks a visible task through `_view_board()` (filtered `self.board`), the focus/first rules, and updates `selected_task_id`; no separate home-board selection
module: taskboard/app.py
examples: (TC-6002) selecting after a deleted task → uses the current board's visible tasks and the shipped first-selection rule (today)

## Entities

[Data: Board.label]
desc: the head label pair `(name, colour)` or `None`, set by `_label_board`; today the open board's own chip only

[Data: TaskboardApp.board]
desc: the board every view renders and saves; today it is always the loaded open board (no lens)

[Data: TaskboardApp.selected_task_id]
desc: the selected task id in the current board

[Interface: KEYMAP]
desc: the one key seat, `Key` tuple in `taskboard/keymap.py`; today `number_sign` is `marks_manager`

[I/O: open board file]
desc: the board JSON written by `Board.save` and `Board.save_atomic`

## Edges

[Interface: KEYMAP] ──▶ TaskboardApp.check_action
[Data: TaskboardApp.board] ──▶ BoardsHome._load
[Data: TaskboardApp.board] ──▶ TaskboardApp.refresh_view
[Data: Board.label] ──▶ BoardsHome._load
TaskboardApp.switch_board ──▶ [Data: TaskboardApp.board]
TaskboardApp.switch_board ──▶ [Data: TaskboardApp.selected_task_id]
TaskboardApp.action_view ──▶ [Data: TaskboardApp.board]
TaskboardApp.refresh_view ──▶ [I/O: open board file]
