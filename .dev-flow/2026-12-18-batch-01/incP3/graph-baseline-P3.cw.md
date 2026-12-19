# Code-Wire baseline — incP3 — keep, undo, quit and `Q` as the code stands (c9fe665)

The code incP3 touches or reuses, as it stands before the batch: the key seat's `p` row (New
project today) and no `Q` row, the app's project-add path, the lens refusal, the undo stack and
its branches, the outcome seat, the view switch, the quit path with the capture view's guard,
the shipped yes/no `ConfirmModal`, and the project picker's empty-list string. No keep, no
`plan` undo shape and no quit question exist today. TODAY is Friday 2026-12-18. Every example
is read from `incP3/examples/examples.json` (or `P2:` from `incP2/examples/examples.json`).

Moved here from `incP2/graph-baseline-P2.cw.md` at E3 (R-E3-B8-1): `action_add_project`,
`_on_project_added`, `action_undo`, `_outcome`, `say_outcome`, `action_view` and the undo-stack
and board-file entities. New here: `action_quit`, `ConfirmModal`, `ProjectPicker._reload`.

## Nodes

TaskboardApp.action_add_project
req: LLR-5851.1, LLR-5851.4
in: (none)
out: None
func: bound to `p` today; refuses in a lens with the board-wide message `New project`; pushes the new-project `ProjectModal` with the board's calendar hint and tags in use, its result to `_on_project_added`
module: taskboard/app.py
examples: (TC-6860) `p` in the kanban → `ProjectModal` (new) on top
examples: (TC-6863) `#` lens on → `copy.refuse_lens_new`, no form

TaskboardApp._on_project_added
req: LLR-5851.1
in: dict? data
out: None
func: builds the project from the form's payload (stages normalised), adds it with `Board.add_project` (one save), rolls back with `Could not save the board: <reason>` on `OSError`; no undo entry
module: taskboard/app.py
examples: (TC-6860) payload `{"name": "Nueva", "stages": []}` → a project `Nueva` appended, the board saved once

TaskboardApp._board_wide_refusal
req: LLR-5851.4
in: str verb
out: bool refused
func: in a lens, notifies `<verb> works on one board — esc leaves the lens first.` (warning, markup off, the lens title) and returns True; without a lens returns False
module: taskboard/app.py
examples: (TC-6863) verb `New project` with the `#` lens on → `True`, notice `copy.refuse_lens_new`

TaskboardApp.action_undo
req: LLR-5850.2, LLR-5850.3, LLR-5850.4, LLR-5850.5
in: (none)
out: None
func: on `board = _real_board()`, pops the newest entry and restores it by its shape (`created`, `entry`, `milestones`, `migration`, `templates`, `project_order`, a task snapshot …); a stale entry is skipped with no write (the `created` rule); a failed save rolls back, re-pushes the entry and warns through `fail_save`; `done()` recomposes a lens or refreshes the view; no `plan` shape today
module: taskboard/app.py
modify: [Data: TaskboardApp._undo_stack] (replace)
examples: (TC-6858) stack top `{"templates": ["t1", "t2"]}` → tasks `t1`, `t2` removed, one save, outcome `Template insert undone — 2 tasks removed`
examples: (TC-6902) stack top `{"created": {"task_id": "gone"}}` → skipped, no write, the next entry popped

TaskboardApp._outcome
req: LLR-5848.4
in: str text; bool undo = True; str title = "Move"
out: None
func: the one outcome seat: passes `text` to `say_outcome`, which shows it on the status line with ` · u undo` when `undo`
module: taskboard/app.py
examples: (TC-6850) text `keep.deadline.outcome`, undo `True` → the status line `keep.deadline.outcome` + ` · u undo`

TaskboardApp.say_outcome
req: LLR-5848.4, LLR-5850.4
in: str text; bool undo = True
out: None
func: shows one outcome on the default screen's `#statusline` (`StatusLine.show`), replacing the previous one; never a toast
module: taskboard/app.py
examples: (TC-6866) text `keep.deadline.undo`, undo `False` → the status line holds it with no ` · u undo`

TaskboardApp.action_view
req: LLR-5848.5
in: str mode
out: None
func: switches `view_mode` (leaving a lens first outside kanban/gantt; staging Setup), refreshes the key bar and the view
module: taskboard/app.py
examples: (TC-6851) mode `gantt` from the kanban → `view_mode` `gantt`

TaskboardApp.action_quit
req: LLR-5860.2, LLR-5860.5, LLR-5860.6
in: (none)
out: None
func: `q` / `ctrl+q`: with the capture view holding an unsaved pad, write first (a failed write warns and arms; a second quit exits without saving); else `_retry_pending_once()` and `exit()`; nothing asks about anything else
module: taskboard/app.py
examples: (TC-6909) no capture view → `exit` called once
examples: (TC-6905) a Plan draft typed (P2 holds it) → `exit` called at once: the draft is lost (the gap HLR-5860 closes)

ConfirmModal
req: LLR-5860.3, LLR-5860.4
in: str message; str confirm = "Delete"; str variant = "error"
out: bool answer
func: the small yes/no confirm: `y` confirms, `n` or `esc` cancel, a key line says so; the message is a `Text` (no markup parser) that wraps in the box; a stray `enter` answers nothing
module: taskboard/modals.py
examples: (TC-6907) message `quit.one`, confirm `Quit`, `y` → dismissed with `True`; `esc` → `False`

ProjectPicker._reload
req: LLR-5851.5
in: str? keep = None
out: None
func: rebuilds the projects list from the board; with no project, one disabled row `No projects yet — press esc, then p to add one.` (`law.modals_string.before`)
module: taskboard/modals.py
examples: (TC-6903) a board with no project, `P` → the disabled row `law.modals_string.before`

## Entities

[Interface: KEYMAP seat]
desc: the one key declaration list (`keymap.KEYMAP`); `app_bindings()` generates `TaskboardApp.BINDINGS` from it; today the row `Key("p", "p", "add_project", "New proj", group="misc", bar=False)` and no row on `Q` (`seat.Q_free_before`)
offers: (TC-6860) "p New proj" → TaskboardApp.action_add_project
offers: (TC-6909) "q Quit" → TaskboardApp.action_quit

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: the session LIFO of pre-mutation entries; each shape restored by its branch of `action_undo`; no `plan` shape today

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: Textual's stack; the main screen first; modals and full screens pushed over it

[I/O: board file]
desc: the open board's JSON (`Board.save` writes it plainly, `Board.save_atomic` through `write_atomic`); `history.jsonl` beside it gets a birth line per `Board.add_task`

[I/O: README.md]
desc: PR #12's README (`readme.ref`, `readme.sha`): the `## Keys` table row `readme.row_replaced`, the Key Reference cell `readme.key_reference_cell.before`, the Projects line `readme.projects_prose.before` — three places that teach `p` for a new project

## Edges

[Interface: KEYMAP seat] ──▶ TaskboardApp.action_add_project
[Interface: KEYMAP seat] ──▶ TaskboardApp.action_quit
TaskboardApp.action_add_project ──▶ TaskboardApp._board_wide_refusal
TaskboardApp.action_add_project ──▶ TaskboardApp._on_project_added
TaskboardApp._on_project_added ──▶ [I/O: board file]
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
TaskboardApp.action_undo ──▶ [I/O: board file]
TaskboardApp.action_undo ──▶ TaskboardApp.say_outcome
TaskboardApp._outcome ──▶ TaskboardApp.say_outcome
[Data: TaskboardApp.screen_stack] ──▶ TaskboardApp.action_quit
