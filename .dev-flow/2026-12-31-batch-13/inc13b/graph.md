# Code-Wire prototype, inc13b

Differences from base for inc13b (US-6305 and US-6306): malformed-markup downgrade in TaskboardApp.notify and atomic board persistence across all seven remaining non-atomic branches of TaskboardApp.action_undo plus atomic mode on Board.delete_task.

## Nodes

TaskboardApp.notify
req: LLR-6305.1, LLR-6305.2
in: str message; str title = ""; str severity = "information"; float? timeout = None; bool markup = True
out: None result
func: CHANGED: when markup is True, verifies message is a str free of disallowed control characters (strip_controls(message) == message) and parses cleanly through textual.markup.to_content; if either check fails, downgrades safe_markup to False before calling super().notify(message, ..., markup=safe_markup) and kept_text(message, safe_markup), preventing Toast.render MarkupError while preserving valid markup notifications
examples: (TC-8140) `message="[bold]hi[/dim]"` with `markup=True` and `notifications=True` -> renders without `MarkupError`, toolkit notification has `markup=False`, tray records `"[bold]hi[/dim]"`; `message="[bold]ok[/bold]"` with `markup=True` -> toolkit notification keeps `markup=True` and tray records `"ok"`
module: taskboard/app.py

TaskboardApp.action_undo
req: LLR-6306.1, LLR-6306.2
in: (none)
out: None result
func: CHANGED: switches all seven remaining non-atomic undo branches (`created` via `board.delete_task(tid, atomic=True)`, `entry` via `board.delete_task(tid, atomic=True)` or `board.save_atomic()`, `milestones`, `migration`, single-task `cascade`, `templates`, and default single-task/delete restore via `board.save_atomic()`) to atomic writes while keeping rollback, undo-stack re-push, and plain-text warning on OSError/PermissionError
examples: (TC-8142) each of the 7 undo branches -> `save_atomic` count `== 1` and `save` count `== 0`; injected `PermissionError` on `save_atomic` -> in-memory state rolled back, undo entry re-pushed, on-disk bytes unchanged, plain warning emitted
module: taskboard/app.py

Board.delete_task
req: LLR-6306.1, LLR-6306.3
in: str tid; bool atomic = False
out: None result
func: CHANGED: adds keyword-only `atomic: bool = False`; removes matching task, queues history deleted record, and persists via `self.save_atomic()` when `atomic` is True or `self.save()` when False
examples: (TC-8144) `board.delete_task(tid, atomic=True)` -> `save_atomic` count `== 1`, `save` count `== 0`; `board.delete_task(tid)` -> `save` count `== 1`, `save_atomic` count `== 0`
module: taskboard/models.py
