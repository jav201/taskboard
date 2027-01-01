# Requirements, taskboard, increment inc13b

## User stories

**US-6305.** As an operator, I want notifications with malformed markup, control characters, or non-string messages to degrade safely to plain text inside the toolkit toast layer, so that bad notification inputs never crashes toast rendering while valid markup notifications and the notice tray continue working unchanged.

**US-6306.** As an operator, I want every remaining undo branch to persist the board file atomically and leave zero stale history-queue state on write failure, so that an interrupted or failed undo write never truncates the board file or corrupts subsequent history entries.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6305.1 | If a notification input with markup enabled carries malformed markup tags, control characters, or a non-string value, then the system shall coerce non-string inputs to text, downgrade the toolkit notification to plain text so toast rendering completes without raising an error, and record the notice in the tray and custom toast row. [US-6305] | 5/5 | a mutant that forwards malformed markup or non-string messages to the toolkit without downgrading |
| LLR-6305.2 | When a notification input with markup enabled carries valid markup text free of control characters, the system shall pass the message to the toolkit with markup enabled and record the parsed plain text in the tray and custom toast row. [US-6305] | 2/2 | a mutant that forces markup off for valid markup notifications |
| LLR-6306.1 | When an undo action restores a created task, an entry log commit, a milestone conversion, a link migration, a single-task date cascade, a template insert, or a task edit or deletion, the system shall persist the board file through an atomic write with zero non-atomic board saves. [US-6306] | 7/7 | a mutant that calls non-atomic board save in any of the seven undo branches |
| LLR-6306.2 | If an atomic board file write fails with an OS or permission error during any undo branch, then the system shall roll back the in-memory board state, clear pending history-log queue state, re-push the undo entry onto the undo stack, preserve the on-disk board bytes unchanged, and emit a plain-text warning. [US-6306] | 7/7 | a mutant that skips rollback, log-queue clearing, or undo stack restoration after an atomic save failure |
| LLR-6306.3 | When a task deletion requests atomic persistence on a board or lens board, the system shall remove the task and persist the board file through an atomic write without invoking the non-atomic save path. [US-6306] | 3/3 | a mutant that ignores the atomic flag during task deletion and calls non-atomic save |

## Slice

| Function | File | Requirements |
|---|---|---|
| TaskboardApp.notify | taskboard/app.py | LLR-6305.1, LLR-6305.2 |
| TaskboardApp.action_undo | taskboard/app.py | LLR-6306.1, LLR-6306.2 |
| Board.delete_task | taskboard/models.py | LLR-6306.1, LLR-6306.3 |
| LensBoard.delete_task | taskboard/lens.py | LLR-6306.3 |
