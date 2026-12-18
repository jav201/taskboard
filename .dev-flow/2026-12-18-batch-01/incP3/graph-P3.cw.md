# Code-Wire prototype — incP3 (app.py, modals.py, keymap.py, plan_view.py) — keep, undo, quit, `Q`

Only the differences from `graph-baseline-P3.cw.md`, plus the new nodes the slice adds. TODAY
Friday 2026-12-18. Every value is read from `incP3/examples/examples.json` (`P2:` keys from
`incP2/examples/examples.json`); the E3 run used P1's own mirror (`provenance.engine`); a value
in parentheses is that run's, the key wins. P1's engine is consumed only through
`[Outside: P1 plan.py]`; the Plan view (its binding of `ctrl+s`, the draft held on every change,
`plan_drafts`) through `[Outside: P2 Plan view]`.

Moved here from `incP2/graph-P2.cw.md` at E3 (R-E3-B8-1), with the E3 corrections:
`PlanView.action_keep`, `TaskboardApp.keep_plan`, the `plan` branch of `action_undo`, and the
seat's `Q` row. New: `action_quit`'s question, `waiting_drafts`, `quit_question`, the
`ProjectPicker` string.

## Nodes

PlanView.action_keep
req: LLR-5848.1, LLR-5849.1, LLR-5849.2
in: (none)
out: None
func: NEW (the `ctrl+s` hook on P2's `PlanView`): the reading's first problem → `copy.keep_problem`, more → `copy.keep_problem_more` (a 33rd stage line is P1's problem, E3-P2-7); no step → `copy.keep_empty`; else P1 `plan_records(schedule, project_id, board.phases[0])` (I-P1-6, items (b), (m)) and `TaskboardApp.keep_plan(project_id, stages, tasks, text, deadline)`
module: taskboard/plan_view.py
examples: (TC-6853) text `Diseño\nby banana` → `copy_examples.keep_problem`, nothing written
examples: (TC-6855) 33 stage lines → `copy_examples.keep_33` (`… line 33: Too many stages — a project takes at most 32.`)
examples: (TC-6847) `P2:scenarios.deadline.text` → `keep_plan` called with 7 stage dicts (`keep.deadline.stage_keys`) and 2 tasks in phase `phase.first` (`Backlog`)

TaskboardApp.keep_plan
req: LLR-5848.1, LLR-5848.2, LLR-5848.3, LLR-5848.4, LLR-5848.5, LLR-5848.6, LLR-5848.7, LLR-5849.4, LLR-5849.5, LLR-5850.1, LLR-5860.7
in: str project_id; list[dict] stages; list[Task] tasks; str text; date? deadline
out: bool kept
func: NEW: the project on the board as held, re-checked (missing, archived or with stages → `copy.keep_project_changed`, False); the stage dicts appended as they are, the tasks appended with one `models.stamp()` for those without `created`; with a deadline and no due date (None or blank) → `due_date = deadline.isoformat()`; one `save_atomic` (the last save wins); on `OSError`/`PermissionError` the stages, tasks and due date rolled back, `copy.save_failed`, False; else the undo entry `{"plan": {project_id, stage_ids, task_ids, due_set, due_before, due_written}}`, the draft's `text` and `kept` set to `text`, `pop_screen`, `action_view("gantt")`, focus the project, `stage_sel = None`, `_outcome(copy.outcome + due suffix, undo=True, title="Plan")`
module: taskboard/app.py
modify: [Data: TaskboardApp._undo_stack] (append); [Outside: P2 Plan view] (replace)
examples: (TC-6850) `P2:scenarios.deadline` → status line `keep.deadline.outcome` + ` · u undo` (`Portal Globex: 7 stages and 2 tasks planned · plan finish Fri Mar 26 · due set to Mar 26 · u undo`)
examples: (TC-6900) project due `keep.due.has_one.stored` (`2027-04-30`) → unchanged, suffix `keep.due.has_one.suffix`
examples: (TC-6849) → `save_atomic` `1` call, `save` `0`, `history.append` `0`
examples: (TC-6856) `save_atomic` raising `PermissionError(13, "Permission denied")` → `copy_examples.save_failed`, stages `[]`, `due_date` `None`, the undo stack unchanged, the Plan on top
examples: (TC-6901) the project archived behind the Plan → `copy_examples.keep_project_changed`, nothing written

TaskboardApp.action_undo
req: LLR-5850.2, LLR-5850.3, LLR-5850.4, LLR-5850.5, LLR-5860.8
in: (none)
out: None
func: CHANGED: a `plan` entry, on the real open board: the project missing → skipped, no write (its tasks stay in the Inbox); no id still present and the due date not to give back → skipped, no write; else remove its stages and the board's tasks with the entry's ids still present, give back `due_before` while `due_date == due_written`, drop the draft's `kept`, one `save` (the shipped `fail_save` on error), `say_outcome(copy.undo, undo=False)` with the counts removed, `done()`
module: taskboard/app.py
modify: [Data: TaskboardApp._undo_stack] (replace); [Outside: P2 Plan view] (replace)
examples: (TC-6866) after keeping `P2:scenarios.deadline` → `keep.deadline.undo`; after the form deleted `Lanzamiento` → `keep.deadline.undo_after_form_delete`
examples: (TC-6858) after a form edit adding `Extra` → the project's stages `Extra` alone; after the form set due `keep.due.form_changed_after_keep.form` → that date stays
examples: (TC-6902) every kept id gone → skipped, no write

TaskboardApp.waiting_drafts
req: LLR-5860.1
in: (none)
out: list[str] names
func: NEW: the project names of the waiting drafts, in `plan_drafts`' insertion order: an entry waits when `text.strip()` is not empty and differs from `(kept or "").strip()`; the text of a `PlanView` on the stack is read from its field, not from the entry
module: taskboard/app.py
examples: (TC-6904) each case of `waiting` → its `waits` (`kept_unchanged` → no, `kept_then_edited` → yes)

TaskboardApp.action_quit
req: LLR-5860.2, LLR-5860.4, LLR-5860.5, LLR-5860.6
in: (none)
out: None
func: CHANGED: with the capture view holding an unsaved pad, its guard acts first as shipped — the pad written, or a failed write warns, arms and returns (a second quit goes on without saving) — and where it would quit the flow goes on (R-E4-B8-21); then a quit question already on the stack → return; then `waiting_drafts()` non-empty → push `ConfirmModal(quit_question(names), confirm=copy.quit_confirm)`, `exit()` when it answers True (no pending retry after the capture guard); else as shipped (`_retry_pending_once()` unless the guard acted, `exit()`)
module: taskboard/app.py
examples: (TC-6905) a waiting draft, `q` → `ConfirmModal` with `quit.one` on top, `exit` not called
examples: (TC-6908) the question up, `q`, `ctrl+q` → still one question, no exit
examples: (TC-6909) no waiting draft → `exit` called once

quit_question
req: LLR-5860.3
in: list[str] names
out: str message
func: NEW: `copy.quit_one` for one name, `copy.quit_many` for several — at most `quit.names_max` names in order, each through `views._plain_line`, then `, …`
module: taskboard/modals.py
examples: (TC-6906) `["Portal Globex", "Mudanza de oficina"]` → `quit.two`; four names → `quit.four`; `["Acme\nX\tY"]` → `quit.hostile_name`

ProjectPicker._reload
req: LLR-5851.5
in: str? keep = None
out: None
func: CHANGED: with no project, the disabled row reads `law.modals_string.after` (`No projects yet — press esc, then Q to add one.`)
module: taskboard/modals.py
examples: (TC-6903) a board with no project, `P` → the disabled row `law.modals_string.after`

## Entities

[Interface: KEYMAP seat]
desc: CHANGED: `Key("Q", "Q", "add_project", "New proj", group="misc", bar=False)` (`seat.Q`) right after P2's `p` → `plan` row (`seat.p`)
offers: (TC-6860) "Q New proj" → TaskboardApp.action_add_project
offers: (TC-6905) "q Quit" → TaskboardApp.action_quit

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: CHANGED: gains the shape `{"plan": {"project_id", "stage_ids", "task_ids", "due_set", "due_before", "due_written"}}` (`undo_entry.shape`), one per accepted keep

[Outside: P2 Plan view]
desc: owned by P2 (`incP2/graph-P2.cw.md`): `PlanView` (its `ctrl+s` binding, its reading, its field), `TaskboardApp.plan_drafts` (`{"text", "project"}` per `(board path, project id)`, held on every change); P3 adds the `kept` key and reads the entries

[Outside: P1 plan.py]
desc: owned by P1: `plan_records(schedule, project_id, phase) -> (list[dict], list[Task])` (I-P1-6), `PlanText.deadline`, `PlanText.problems`

[Interface: quit question]
desc: NEW: the shipped `ConfirmModal` with `quit_question(names)` and the confirm `copy.quit_confirm`; `y` quit, `n` / `esc` cancel (`quit.keys`)
offers: (TC-6907) "y quit" → TaskboardApp.action_quit

[I/O: board file]
desc: the open board's JSON; one `save_atomic` per accepted keep (stages, tasks, due date), one `save` per undone keep; nothing for a refused keep or a skipped entry

[I/O: README.md]
desc: CHANGED (doc, after `main` is merged in, R-E3-B8-2): the `## Keys` table holds `readme.rows` in place of `readme.row_replaced`; the Key Reference cell `readme.key_reference_cell.after`; the Projects line `readme.projects_prose.after`

## Edges

[Outside: P2 Plan view] ──▶ PlanView.action_keep
[Outside: P1 plan.py] ──▶ PlanView.action_keep
PlanView.action_keep ──▶ TaskboardApp.keep_plan
TaskboardApp.keep_plan ──▶ [I/O: board file]
TaskboardApp.keep_plan ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.keep_plan ──▶ [Outside: P2 Plan view]
TaskboardApp.keep_plan ──▶ TaskboardApp.action_view
TaskboardApp.keep_plan ──▶ TaskboardApp._outcome
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
TaskboardApp.action_undo ──▶ [I/O: board file]
TaskboardApp.action_undo ──▶ [Outside: P2 Plan view]
TaskboardApp.action_undo ──▶ TaskboardApp.say_outcome
[Interface: KEYMAP seat] ──▶ TaskboardApp.action_add_project
[Interface: KEYMAP seat] ──▶ TaskboardApp.action_quit
TaskboardApp.action_quit ──▶ TaskboardApp.waiting_drafts
[Outside: P2 Plan view] ──▶ TaskboardApp.waiting_drafts
TaskboardApp.action_quit ──▶ quit_question
when: at least one draft waits
TaskboardApp.action_quit ──▶ [Interface: quit question]
when: at least one draft waits and no question is up
[Interface: quit question] ──▶ TaskboardApp.action_quit
when: answered `y`
quit_question ──▶ _plain_line
