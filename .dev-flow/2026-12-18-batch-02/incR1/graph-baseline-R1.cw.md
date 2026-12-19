# Code-Wire baseline — incR1 — the transition log as the code stands

The code incR1 builds on or touches, as it stands on `489c32c` (branch
`feat/ux-a-batch9-postmortem`, `taskboard/` identical to `6c7221d`): the log module
`history.py`, the board's writes and the mutations that log in `models.py`, the app's notice and
undo in `app.py`, the board moves in `boards.py`, and the three readers in `views.py` that R1
must keep fed exactly as today. Only phase moves and births are logged; the birth is appended
before the board write and a phase move before its caller's save
(`examples.json` `shipped.add_task_appends_before_save`, `set_task_phase_appends_before_caller_save`);
the reader raises on a non-UTF-8 byte, a deep nesting or a directory at its path
(`reader_hostile.per_line.non_utf8.shipped`, `deep.shipped`, `directory_at_path.shipped`).

## Nodes

history_path
req: LLR-5924.1
in: str|Path board_path
out: Path path
func: the sidecar `history.jsonl` beside the board file
module: taskboard/history.py
examples: (LLR-5924.1) `<tmp>/main/board.json` → `<tmp>/main/history.jsonl`

append
req: LLR-5910.3, LLR-5917.3
in: str|Path board_path; dict record; datetime? at = None
out: dict? line_record
func: one record plus `at` (ISO to the second, `datetime.now()` when not given) appended as one JSON line in text append mode; the parent folder made; on `OSError` sets `HISTORY_ERROR` to `<type>: <message>` and returns None; clears it on success; no newline guard, no cap, no escape of U+2028
module: taskboard/history.py
examples: (LLR-5910.3) `{"task": "t-api", "from": "Doing", "to": "Done"}` → the line `routes.phase_move.lines[0]` (with `at` the clock's second)
examples: (LLR-5917.3) a directory at the path → None, `HISTORY_ERROR` `IsADirectoryError: …`

read
req: LLR-5920.1, LLR-5920.2, LLR-5920.3, LLR-5920.4, LLR-5920.5, LLR-5921.1, LLR-5921.2
in: str|Path board_path
out: tuple[list[dict], int] records_skipped
func: missing file → `([], 0)`; text-mode, strict UTF-8 line iteration; blank lines passed over; a line that is not JSON, not a dict, or whose `task`/`to`/`at` are not text or whose `from` is neither null nor text is skipped and counted; every other dict returned as parsed — any kind of record that has those four keys included; raises `UnicodeDecodeError`, `RecursionError` and `OSError`
module: taskboard/history.py
examples: (LLR-5920.3) the line `reader_hostile.per_line.non_utf8` → raises `UnicodeDecodeError`
examples: (LLR-5920.5) the line `deep` → raises `RecursionError`
examples: (LLR-5921.2) `reader_mixed.lines` → 6 records (`reader_mixed.shipped`), 4 of them not phase moves (`non_phase_returned`)

Board.__init__
req: LLR-5917.4, LLR-5918.7
in: list[Project] projects; list[Task] tasks; Path path; dict? settings = None; list[str]? phases = None
out: Board board
func: holds projects, tasks, path, settings, phases (default `Backlog`, `Doing`, `Done`), label, people, marks and the write counter; no baseline of any kind
module: taskboard/models.py
examples: (LLR-5917.4) `Board([], [], <tmp>/b/board.json)` → `writes` 0

Board.load
req: LLR-5911.1
in: str|Path path
out: Board board
func: seeds and saves a missing file; quarantines an unreadable one; rescues bad entries one by one; builds the board, then snaps every task's phase to the board's spelling (`canonical_phase`)
module: taskboard/models.py
examples: (LLR-5911.1) a task stored with phase `doing` on a board whose phases hold `Doing` → `Doing` after the load, set after `__init__`

Board.save
req: LLR-5917.1, LLR-5917.2
in: Board self
out: None
func: counts the write, makes the folder, writes the serialised board with `write_text`; writes no history
module: taskboard/models.py
examples: (LLR-5917.2) a read-only file → raises `PermissionError`, `writes` raised by one

Board.save_atomic
req: LLR-5917.1, LLR-5917.2
in: Board self
out: None
func: counts the write and writes the serialised board through `write_atomic` (old bytes or new, never half); writes no history
module: taskboard/models.py
examples: (LLR-5917.2) `write_atomic` raising `OSError` → raised to the caller, the file unchanged

Board.set_task_phase
req: LLR-5911.1, LLR-5917.1
in: Task task; str phase; date? today = None
out: bool moved
func: canonical phase; no-op when unchanged; sets `phase` and `phase_changed`, then appends `{"task", "from", "to"}` to the history file BEFORE the caller saves
module: taskboard/models.py
examples: (LLR-5917.1) `]` on API pagos → the legacy line written, then the board (`shipped.set_task_phase_appends_before_caller_save` true)

Board.add_task
req: LLR-5912.1, LLR-5912.2
in: Task task
out: None
func: one clock read (`models.datetime.now`): `created` stamped when None, the task appended, the birth `{"task", "from": null, "to": <phase>}` appended to the history with `at` = that moment, THEN the board saved; a failed save leaves the birth line
module: taskboard/models.py
examples: (LLR-5912.2) `Board.save` raising `PermissionError` on a `t:` commit → one birth line left (TC-6375 as shipped; `shipped.add_task_appends_before_save` true)

Board.delete_task
req: LLR-5912.3
in: str tid
out: None
func: removes every task with the id and saves; logs nothing
module: taskboard/models.py
examples: (LLR-5912.3) `del` on Pruebas → the board written, no history line

Board.rename_phase
req: LLR-5911.9
in: str old; str new
out: bool renamed
func: renames the phase and moves every task in it to the new name, its WIP limit with it; the caller saves; logs nothing
module: taskboard/models.py
examples: (LLR-5911.9) `Doing` → `En curso` → `True`; API pagos's phase `En curso`

Board.delete_phase
req: LLR-5911.9
in: str name; str? reassign_to = None
out: bool deleted
func: removes the phase; its tasks move to the target (the previous phase, or the next for the first); refuses the last phase; the caller saves; logs nothing
module: taskboard/models.py
examples: (LLR-5911.9) `En curso` deleted → API pagos in `Backlog`

TaskboardApp._warn_history_error
req: LLR-5923.1, LLR-5923.2
in: TaskboardApp self
out: None
func: when `history.HISTORY_ERROR` is set and differs from the last text shown, notify it (title `Transition log`, warning, markup off) and remember it; called only after `]` (`action_phase_move`) and after the task editor's save (`_on_task_edited`)
module: taskboard/app.py
examples: (LLR-5923.1) AT-A3: a directory at the path, `]` → one notice whose text is `HISTORY_ERROR`

TaskboardApp.refresh_view
req: LLR-5923.1
in: TaskboardApp self
out: None
func: validates the focus and the stage selection, selects the first row, and paints `#board` through `render_view`; no history check
module: taskboard/app.py
examples: (LLR-5923.1) a repaint after the project form's save → no notice of any history failure

TaskboardApp.action_undo
req: LLR-5916.1, LLR-5916.3, LLR-5916.4
in: TaskboardApp self
out: None
func: pops the newest entry and restores by its shape — `created` (delete_task), `entry` (the entry out, its task by delete_task, else save), `milestones`, `migration`, `cascade`, `templates` (tasks filtered out, save), `plan` (stages and tasks out, the due back, save), `project_order` (save_atomic), plain (fields set back, or the deleted task re-inserted, save); a failed write re-pushes the entry and rolls back; logs nothing
module: taskboard/app.py
examples: (LLR-5916.1) `u` after `+` on API pagos → the due back, no history line

move_project
req: LLR-5915.1, LLR-5915.3
in: Board src; Board dst; str project_id; MovePlan plan; str day; tuple[str, str] names
out: tuple[Board, list[str]] new_src_steps
func: on deep copies: backups, the target then the source written atomically, the image folders, then the source's `history.jsonl` read (undecodable bytes replaced) and split: lines whose `task` is one of the moved tasks appended to the target's (a newline first when its last byte is not one), the rest rewritten atomically in the source; the move logs; no record of the move in either history
module: taskboard/boards.py
examples: (LLR-5915.3) `moves.source_history` → the target holds `moves.project_move.nc_task_only_target` minus its last line (the project's stage and entry lines stay behind)

move_task
req: LLR-5915.2
in: Board src; Board dst; str task_id; str? target_pid; MovePlan plan; str day; tuple[str, str] names
out: tuple[Board, list[str]] new_src_steps
func: the project move's order for one task: lines whose `task` is the task move to the target's history; no record of the move
module: taskboard/boards.py
examples: (LLR-5915.2) `O` on Llamar a Globex to `Client · Retail RAG` → no `board` line anywhere

render_flow
req: LLR-5921.3
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None
out: Text text
func: reads `history.read(board.path)` unguarded, keeps records whose `task` is a visible task, opens an interval in each record's `to` phase, and draws cycle times, the heatmap and the throughput
module: taskboard/views.py
examples: (LLR-5921.3) the fixture with `reader_mixed.lines` as its history, the shipped reader → a different drawing from the legacy-only file (`existing_readers.flow_shipped_reader_on_mixed_differs` true)

added_rows
req: LLR-5921.3
in: list[tuple] lanes
out: list[AddedRow] rows
func: per board the FIRST birth (`from` null, `task` text, a valid `at`) of each task from `history.read`, guarded for `OSError`, `ValueError`, `RecursionError`; a task's added moment is its `created`, else that birth, else unknown
module: taskboard/views.py
examples: (LLR-5921.3) a task with no `created` and the birth `routes.capture_dump.lines[0]` → source `h`

## Entities

[Data: history.jsonl]
in: lines
desc: one JSON object per line beside the board file; today only phase moves and births, `{"task", "from", "to", "at"}`; appended by `history.append`, rewritten only by a board move's source step

[Data: HISTORY_ERROR]
in: str?
desc: the module-level failure text of the last append, None after a success; read by the app's notice

## Edges

append ──▶ history_path
append ──▶ [Data: history.jsonl]
append ──▶ [Data: HISTORY_ERROR]
read ──▶ history_path
read ──▶ [Data: history.jsonl]
Board.set_task_phase ──▶ append
Board.add_task ──▶ append
Board.add_task ──▶ Board.save
Board.delete_task ──▶ Board.save
Board.load ──▶ Board.__init__
TaskboardApp._warn_history_error ──▶ [Data: HISTORY_ERROR]
TaskboardApp.action_undo ──▶ Board.delete_task
TaskboardApp.action_undo ──▶ Board.save
TaskboardApp.action_undo ──▶ Board.save_atomic
move_project ──▶ Board.save_atomic
move_project ──▶ [Data: history.jsonl]
move_task ──▶ Board.save_atomic
move_task ──▶ [Data: history.jsonl]
render_flow ──▶ read
added_rows ──▶ read
