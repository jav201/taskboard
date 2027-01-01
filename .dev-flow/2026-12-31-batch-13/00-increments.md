# Increment plan

| Increment | Stories | Scope | Order | Shared interfaces |
|---|---|---|---|---|
| inc13a | US-6301, US-6302, US-6303, US-6304 | Executable python3 pre-commit hook, portable local image open, POSIX file lock fast-fail, and regular-file gate in peek_board and Board.load | 1 | none |
| inc13b | US-6305, US-6306 | Notification malformed-markup fallback in TaskboardApp.notify and atomic writes across all remaining action_undo branches | 2 | none |

## Read-back

This batch delivers Track 3 Linux portability and hardening on a dedicated branch off synced main without changing visual layouts or keybindings. Increment inc13a harvests the three remaining Linux fixes from open PR 8 and prevents POSIX FIFOs or non-regular paths from blocking board loading or startup home peek reads. Increment inc13b prevents malformed markup notifications from crashing Textual toast rendering and completes atomic save coverage across every remaining undo branch in TaskboardApp.action_undo.

## Assumptions

| Assumption | Probe | Observed output | Verdict | Ruling |
|---|---|---|---|---|
| Pre-commit hook is not executable and invokes bare python | `ls -la .githooks/pre-commit && cat .githooks/pre-commit` | Mode `-rw-r--r--` (0644) and `exec python` while `which python` fails and `python3` is present | TRUE | none |
| Local image open crashes on Linux while other startfile sites are guarded | `taskboard/app.py:7678` | Census shows 3 `startfile` sites (`4624`, `7678`, `7950`); only `7678` raises `AttributeError` on Linux | TRUE | none |
| File lock swallows POSIX PermissionError for two seconds | `taskboard/boards.py:119-121` | Unwritable mode `0555` directory raised `OSError` after `2.00s` reporting board busy | TRUE | none |
| Both peek_board and Board.load open non-regular files like POSIX FIFOs | `taskboard/boards.py:626-637` and `taskboard/models.py:1590-1618` | FIFO probe gave `exists: True`, `ISFIFO: True`, `ISREG: False`; neither checks `stat.S_ISREG` before `read_text` | TRUE | none |
| B8-2 first-outcome status room and Plan keep undo atomic save are still open | `taskboard/app.py:3726-3730` and `taskboard/app.py:6197` | Both already landed in Batch 10 `inc10A` (`US-6002`, `LLR-6004.1` and `save_atomic` at line `6197`) | FALSE | Drop B8-2 from Batch 13 and scope US-6306 exclusively to the seven remaining non-atomic undo branches. |
| Malformed notification markup crashes Textual toast render in message and title | `.venv/bin/python -c` with `notifications=True` on `[bold]hi[/dim]` message and `[/]` title | Message raised `MarkupError` in `_toast.py:115`; title `[/]` rendered with `OK, notices: 3` (`_toast.py:119` passes title as plain tuple) | FALSE | Guard `message` markup parsing in `TaskboardApp.notify` before `super().notify` without altering `title` semantics. |
| Remaining undo branches in action_undo still call non-atomic save and delete_task | `taskboard/app.py:5969-6305` and `taskboard/models.py:2002-2007` | Seven undo branches call `board.save()` or `board.delete_task()` (`models.py:2007` calls `self.save()`) | TRUE | none |
