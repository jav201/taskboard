# Code-Wire prototype, inc13b

Differences from base for inc13b (US-6305 and US-6306), incorporating E3 design and security review findings F-1 through F-5.

## Nodes

TaskboardApp.notify
req: LLR-6305.1, LLR-6305.2
in: str message; str title = ""; str severity = "information"; float? timeout = None; bool markup = True
out: None result
func: CHANGED: sets safe_markup = bool(markup); if not isinstance(message, str), coerces message = str(message) and safe_markup = False; else if safe_markup, downgrades safe_markup to False when strip_controls(message) != message or textual.markup.to_content(message) raises; calls super().notify(message, title=title, severity=severity, timeout=timeout, markup=safe_markup) and passes safe_markup to kept_text(message, safe_markup)
examples: (TC-8140) `message="[bold]hi[/dim]"`, `message="a\x07b"`, or `message=123` with `markup=True` and `notifications=True` -> renders without `MarkupError`/`AttributeError`, toolkit notification has `markup=False`; `message="[bold]ok[/bold]"` with `markup=True` -> toolkit notification keeps `markup=True` and tray records `"ok"`
module: taskboard/app.py

TaskboardApp.action_undo
req: LLR-6306.1, LLR-6306.2
in: (none)
out: None result
func: CHANGED: switches all seven remaining non-atomic undo branches (`created` via `board.delete_task(tid, atomic=True)`, `entry` via `board.delete_task(tid, atomic=True)` or `board.save_atomic()`, `milestones`, `migration`, single-task `cascade`, `templates`, and default single-task/delete restore via `board.save_atomic()`) to atomic writes; copies `depends_on` list on restore; clears pending history queue via `board._log_write(False)` inside `fail_save` and `project_order` error handler alongside rollback, undo-stack re-push, and plain-text warning
examples: (TC-8142) each of the 7 undo branches -> `save_atomic` count `== 1` and `save` count `== 0`; injected `PermissionError` on `save_atomic` -> in-memory state rolled back, `board._log_queue == []` and `board._log_undo is False`, undo entry re-pushed, on-disk bytes unchanged, plain warning emitted
module: taskboard/app.py

Board.delete_task
req: LLR-6306.1, LLR-6306.3
in: str tid; bool atomic = False
out: None result
func: CHANGED: adds keyword-only `atomic: bool = False`; removes matching task, queues history deleted record, and persists via `self.save_atomic()` when `atomic` is True or `self.save()` when False
examples: (TC-8144) `board.delete_task(tid, atomic=True)` -> `save_atomic` count `== 1`, `save` count `== 0`; `board.delete_task(tid)` -> `save` count `== 1`, `save_atomic` count `== 0`
module: taskboard/models.py

LensBoard.delete_task
req: LLR-6306.3
in: str tid; bool atomic = False
out: None result
func: CHANGED: adds keyword-only `atomic: bool = False` matching `Board.delete_task` Liskov signature and forwards `self.open_board.delete_task(tid, atomic=atomic)`
examples: (TC-8144) `lens_board.delete_task(tid, atomic=True)` -> forwards `atomic=True` to `open_board.delete_task` with `save_atomic` count `== 1`
module: taskboard/lens.py
