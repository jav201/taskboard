# Code-Wire prototype — incR1 (history.py, models.py, app.py, boards.py) — the action log

Only the differences from `graph-baseline-R1.cw.md`. The design honours `interfaces.md` §R1→R2
with the changes proposed in `e1-notes.md`: I-R1-1 (`boards.py` in place of `entries.py`),
I-R1-2 (`read(board_path, every_kind=False)`), I-R1-3 (the record table: `from`/`to` on every
kind, `field`, `parent`, phase moves and births in today's shape, `undo`), I-R1-4 (no marker:
the first kind line is where R1's data begins), I-R1-5 (`Board.log_next`; `save` and
`save_atomic` keep their signatures). Every value below is a value of
`incR1/examples/examples.json`; the log's clock reads `now` (2026-12-18T10:30:00) and a birth
keeps `created` (2026-12-18T10:29:59).

The one recording seat is the board write (R-E1-R1-1): every `Board.save`/`save_atomic` that
returns runs `Board._log_write`, which appends the queued records and the differences between
the board's baseline and its state now, then takes that state as the baseline. No action
handler records anything itself; `u` only marks its write (`log_next(undo=True)`) and queues
the task removals and the put-back the difference cannot see (R-E1-R1-3).

> Unchanged seats kept as guards: `history_path`, `append` (kept for `inbox._dump_other` and the
> test fixtures; it bypasses the cap, R-E1-R1-7), `render_flow`, `added_rows` and the flow
> legend (fed by the legacy view of `read`), `entries.project_entries` and
> `models.normalise_stages` (the readers the difference reads through), every action handler of
> `app.py`, `modals.py` and `inbox.py` that ends in a board write.

## Nodes

now
req: LLR-5918.6
in: none
out: datetime moment
func: NEW: the log's one clock seam, `datetime.now()`; read once per board write (a test freezes it)
module: taskboard/history.py
examples: (TC-7141) frozen at `now` → every record of `routes.week_shift` stamped `2026-12-18T10:30:00`

snapshot
req: LLR-5910.5, LLR-5911.7, LLR-5913.4, LLR-5925.2
in: Board board
out: dict tracked
func: NEW: the tracked state as raw keys, nothing normalised: `tasks` — per task whose id is recordable (1..64 characters, no C0 including tab and newline, DEL or C1), the first holder only, the tuple (project_id, phase, start_date, due_date, bool(blocked), stage) as stored; `projects` — per project whose id is recordable, the first holder only, the pair (the stored stages as tuples (id, name, start, end, state, closed, solo), the stored entries as tuples (id, kind, at, stage, parent)); a non-list value keyed by its type name
module: taskboard/history.py
examples: (TC-7111) a task with a 65-character id → not in `tasks` (`writer.hostile_ids_dates.long_id_task_due_change`)
examples: (TC-7164) the large board (`performance.board`) → within `performance.threshold_baseline_ms` 25 ms

changes
req: LLR-5910.4, LLR-5910.5, LLR-5911.1, LLR-5911.2, LLR-5911.3, LLR-5911.4, LLR-5911.5, LLR-5911.6, LLR-5911.7, LLR-5911.8, LLR-5913.1, LLR-5913.2, LLR-5913.3, LLR-5913.4, LLR-5914.1, LLR-5914.2, LLR-5925.1
in: dict before; dict after
out: list[dict] records
func: NEW: pure; only objects held in both; values read only where the raw keys differ — a task's days through `models.parse_iso` (canonical or null), its project as a recordable id or null, its stage through `models.normalise_stage_id`; a project's stages rebuilt from both keys through `models.normalise_stages` and its entries through `entries.project_entries`; per task in board order: `phase`, `date` (start then due), `blocked`, `project` (its `project` = `to`), `stage`; per project in board order: `stage_removed` (baseline order), `stage_added`, `stage_changed` (name, start, end, state, solo), `entry_added` (stored order), `entry_removed`; a stage text value cut to 200 characters after `strip_controls`
module: taskboard/history.py
examples: (TC-7106) `routes.due_bump_cascade` → 3 `date` records (API pagos due; Checkout start, due)
examples: (TC-7103) `routes.project_form` → `stage` (Pruebas cleared), `stage_removed` QA, `stage_added` UAT, `stage_changed` name, `stage_changed` end
examples: (TC-7110) due `mañana` → `pasado mañana` → `[]` (`writer.hostile_ids_dates.word_to_word_due`)
examples: (TC-7121) stages `"no es una lista"` → 3 `stage_removed` (`writer.readers_decide.stages_not_a_list`); an entry of kind `chisme` → `[]`
examples: (TC-7122) `routes.entry_followup` → `entry_added` `e-fu1`, parent `e-rb1`, to `followup`
examples: (TC-7163) the large board, one due change → within `performance.threshold_record_ms` 25 ms

deleted
req: LLR-5912.3, LLR-5916.3, LLR-5916.4
in: Task task; bool back = False
out: dict record
func: NEW: `{"kind": "deleted", "task", "project" (recordable or null), "from": <phase>, "to": null}`; with `back` the put-back, `from` null and `to` the phase
module: taskboard/history.py
examples: (TC-7116) Pruebas → `routes.delete.lines[0]` (without `at`)
examples: (TC-7129) Pruebas, back → `routes.delete_undo.lines[0]` (the undo mark added by the write)

rephase
req: LLR-5911.9
in: dict baseline; dict[str, str] moves
out: None
func: NEW: sets the phase element of each named task's baseline tuple to its new phase, so a phase rename or deletion is not read as a move; other elements untouched
module: taskboard/history.py
examples: (TC-7113) `{"t-api": "En curso"}` after `Doing` → `En curso` → the next write appends `routes.phase_rename.lines` (`[]`), not `nc_without_rule`

append_records
req: LLR-5910.1, LLR-5910.2, LLR-5910.3, LLR-5916.1, LLR-5916.2, LLR-5917.3, LLR-5917.5, LLR-5918.1, LLR-5918.2, LLR-5918.3, LLR-5918.4, LLR-5918.5, LLR-5918.6, LLR-5919.1, LLR-5919.2, LLR-5924.1
in: str|Path board_path; list[dict] records; bool undo = False
out: int written
func: NEW: nothing to write → returns 0 without touching the file; else each record finished — a `phase` record not from an undo, or a queued birth, as the legacy line `{task, from, to, at}`; every other record as a kind line with exactly its table keys, `undo: true` before `at` when `undo`, `at` last (a record's own `at` kept, else one read of `now()` to the second); board and stage names cut to 200 characters after `strip_controls`; each line `json.dumps(ensure_ascii=False)` with U+0085, U+2028, U+2029 escaped, plus a newline; then ONE `open(path, "a+b")`: its size from the end, its last byte read when the size is positive (a newline prepended when it is not `\n`), the cap checked (size + bytes > 33,554,432 → nothing written, `HISTORY_ERROR` = the full message), ONE `write`; any exception → `HISTORY_ERROR` = `<type>: <message>`, `FAILURES` + 1, returns 0; success → `HISTORY_ERROR` None, returns the count
module: taskboard/history.py
examples: (TC-7136) the 4 records of `routes.week_shift` → 1 open, 1 write, 4 lines
examples: (TC-7138) after the torn line `writer.newline_guard.before` → `writer.newline_guard.after_lines`
examples: (TC-7139) a phase `En\u2028curso` → `writer.phase_breaker.line` (one line under `splitlines`)
examples: (TC-7140) a board name of 10,008 characters → `to` of 200 (`writer.board_name_cut`)
examples: (TC-7143) a 142-byte record at `writer.cap.fits_at` → written (size 33,554,432); one more → `writer.cap.one_more`, size unchanged
examples: (TC-7135) no record → the history file not created (`routes.untracked_fields`)

read
req: LLR-5920.1, LLR-5920.2, LLR-5920.3, LLR-5920.4, LLR-5920.5, LLR-5920.6, LLR-5920.7, LLR-5921.1, LLR-5921.2, LLR-5922.1, LLR-5922.2, LLR-5922.3, LLR-5922.4, LLR-5925.3
in: str|Path board_path; bool every_kind = False
out: tuple[list[dict], int] records_skipped
func: CHANGED: never raises; missing → `([], 0)`; reads at most 67,108,864 + 1 bytes in binary, an `OSError` → the records so far and 1 skipped; past the bound, the whole lines before it and 1 skipped for the rest; split on `\n`; each line stripped, blank passed over; over 65,536 bytes, not UTF-8, not JSON, too deep (`RecursionError`) or not an object → skipped and counted; with no option a line beginning `{"kind":` is passed over unparsed and uncounted and every other dict is judged by today's rule (`task`, `to`, `at` text; `from` null or text) and returned as parsed; with `every_kind` every dict is validated against the record table (recordable ids, canonical days, texts ≤ 200, booleans, the stage dict, `undo` absent or `true`, `at` a time with no zone; an unknown kind fails) and returned as a fresh dict with exactly its kind's keys — a legacy line as `{"kind": "phase", "task", "project": null, "from", "to", "at"}`, a project move's `board` record with `task` null
module: taskboard/history.py
examples: (TC-7152) `reader_mixed.lines` → `reader_mixed.legacy` (2 records, 0 skipped)
examples: (TC-7155) `reader_mixed.lines`, `every_kind` → 15 records of `reader_mixed.every_kind.kinds`, 0 skipped; first `reader_mixed.every_kind.first`
examples: (TC-7147) `reader_hostile.per_line.non_utf8` → `[0, 1]` both views
examples: (TC-7149) `deep` → `[0, 1]`; (TC-7146) a directory at the path → `[[], 1]`
examples: (TC-7150) `reader_hostile.over_read_max` → 828,504 records, 1 skipped
examples: (TC-7158) `kind_aware_at`, `every_kind` → `[0, 1]`; with no option → `[0, 0]`
examples: (TC-7165) the one-year file → within 100 ms with no option, 800 ms with `every_kind`

Board.__init__
req: LLR-5917.4, LLR-5918.7
in: list[Project] projects; list[Task] tasks; Path path; dict? settings = None; list[str]? phases = None
out: Board board
func: CHANGED: also `self._logged = history.snapshot(self)` (the baseline of this board object) and the empty queue `self._log_queue = []`, `self._log_undo = False`; a deep copy carries both
module: taskboard/models.py
examples: (TC-7142) two board objects loaded from one file → two baselines; `routes.two_writers.process_a` and `process_b` each hold only their own change

Board.load
req: LLR-5911.1, LLR-5917.4
in: str|Path path
out: Board board
func: CHANGED: after the phase spelling is snapped, the baseline is taken again, so the spelling is never read as a move
module: taskboard/models.py
examples: (TC-7105) a task stored `doing` → loaded `Doing`, then a write with no change → no line

Board._log_write
req: LLR-5917.1, LLR-5917.2, LLR-5917.3, LLR-5917.4
in: Board self; bool wrote
out: None
func: NEW: the hook both writes call in a `finally`; takes and clears the queue and the undo mark first; when the file write raised (`wrote` false) it does nothing more and keeps the baseline; else `now = snapshot(self)`, `records = queue + changes(self._logged, now)`, `self._logged = now`, then `append_records(self.path, records, undo)`; every exception inside it caught (`HISTORY_ERROR`, `FAILURES` + 1); never raises
module: taskboard/models.py
examples: (TC-7132) a failed write → `routes.failed_write.lines` `[]`; the next write → `no_rollback_next_write` (one line)
examples: (TC-7133) a `ValueError` injected in `changes` → `Board.save` returns, `FAILURES` + 1
examples: (TC-7134) the append fails (a directory at the path) → the baseline still moves: the next write with no change appends nothing

Board.log_next
req: LLR-5912.1, LLR-5912.3, LLR-5916.1, LLR-5916.3, LLR-5916.4
in: Board self; list[dict] records = (); bool undo = False
out: None
func: NEW: appends `records` to what the next write carries, before its differences; `undo` true marks that write an undo (sticky until the write); cleared by the write whether it succeeds or raises
module: taskboard/models.py
examples: (TC-7130) `log_next([deleted(t) for t in the 3 inserted], undo=True)` then `save()` → `routes.template_insert_undo.lines`

Board.save
req: LLR-5917.1, LLR-5917.2, LLR-5917.3, LLR-5917.4, LLR-5917.5
in: Board self
out: None
func: CHANGED: the shipped write (count, folder, `write_text`), then `_log_write(wrote=True)`; on any exception from the write `_log_write(wrote=False)` and the exception re-raised; the signature unchanged (test spies replace `save(self)`)
module: taskboard/models.py
examples: (TC-7131) `routes.when_strip` → the board file written, then the one `date` line
examples: (TC-7132) `PermissionError` → raised as today; no line

Board.save_atomic
req: LLR-5917.1, LLR-5917.2, LLR-5917.3, LLR-5917.4, LLR-5917.5
in: Board self
out: None
func: CHANGED: the shipped `write_atomic`, then `_log_write` as `save`
module: taskboard/models.py
examples: (TC-7118) the keep's one `save_atomic` → `routes.plan_keep.lines` (2 `stage_added`)

Board.set_task_phase
req: LLR-5911.1, LLR-5917.1
in: Task task; str phase; date? today = None
out: bool moved
func: CHANGED: the `history.append` removed; the move reaches the log through the caller's write as a legacy line
module: taskboard/models.py
examples: (TC-7105) `]` on API pagos → `routes.phase_move.lines` written after the board, once

Board.add_task
req: LLR-5912.1, LLR-5912.2
in: Task task
out: None
func: CHANGED: one clock read (`models.datetime.now`) as today; `created` stamped when None; the task appended; the birth `{"task", "from": null, "to": <phase>, "at": <created>}` queued with `log_next`; then `self.save()`; a failed save writes no birth
module: taskboard/models.py
examples: (TC-7114) `routes.entry_task` → the birth at `2026-12-18T10:29:59`, the entry at `2026-12-18T10:30:00`, one write
examples: (TC-7115) `save` raising `PermissionError` → 0 lines

Board.delete_task
req: LLR-5912.3
in: str tid
out: None
func: CHANGED: the first task holding the id queued as `deleted(task)` with `log_next`, every holder removed as today, then `self.save()`; the signature unchanged (a test spy replaces `delete_task(board, tid)`)
module: taskboard/models.py
examples: (TC-7116) `del` on Pruebas → `routes.delete.lines`

Board.rename_phase
req: LLR-5911.9
in: str old; str new
out: bool renamed
func: CHANGED: the tasks it moves passed to `history.rephase(self._logged, …)`
module: taskboard/models.py
examples: (TC-7113) `Doing` → `En curso`, then the PhaseEditor's save → `routes.phase_rename.lines` `[]`

Board.delete_phase
req: LLR-5911.9
in: str name; str? reassign_to = None
out: bool deleted
func: CHANGED: the tasks it moves passed to `history.rephase(self._logged, …)`
module: taskboard/models.py
examples: (TC-7113) `En curso` deleted → `routes.phase_delete.lines` `[]`

TaskboardApp.__init__
req: LLR-5923.2
in: TaskboardApp self
out: TaskboardApp app
func: CHANGED: also `self._history_failures = history.FAILURES` — the failures counted before this app started are never shown
module: taskboard/app.py
examples: (TC-7160) `HISTORY_ERROR` set and `FAILURES` raised before the app is built → 0 notices after a repaint and a `B` switch

TaskboardApp._warn_history_error
req: LLR-5923.1, LLR-5923.2
in: TaskboardApp self
out: None
func: CHANGED: does nothing while `history.FAILURES` equals the count it saw; else takes the new count and, when `HISTORY_ERROR` is set and differs from the last text shown, notifies it (title `Transition log`, warning, markup off)
module: taskboard/app.py
examples: (TC-7159) AT-A3 → 1 notice; ten refused appends at the cap → still 1 notice, the text `constants.full_message`

TaskboardApp.refresh_view
req: LLR-5923.1
in: TaskboardApp self
out: None
func: CHANGED: calls `_warn_history_error()` first, so the board writes made by any screen (the project form, the capture view, the Plan) are said at the next repaint
module: taskboard/app.py
examples: (TC-7159) `P` → `e`, a stage renamed, a directory at the path → 1 notice at the form's repaint

TaskboardApp.action_undo
req: LLR-5916.1, LLR-5916.2, LLR-5916.3, LLR-5916.4
in: TaskboardApp self
out: None
func: CHANGED: each branch, right before its board write, calls `board.log_next(…, undo=True)` on the real board — `created` and `entry` (then `delete_task`, which queues the deletion), `milestones`, `migration`, `cascade`, `project_order`, plain fields: no records; `templates` and `plan`: one `history.deleted(t)` per task it removes; plain with a deleted task: `history.deleted(task, back=True)`; nothing else changes (a stale entry still writes nothing)
module: taskboard/app.py
examples: (TC-7127) `u` after a due move through the cascade → `routes.due_undo.lines`
examples: (TC-7128) `u` after `]` → `routes.phase_undo.lines` (a `phase` kind line)
examples: (TC-7129) `u` after `del` on Pruebas → `routes.delete_undo.lines`
examples: (TC-7130) `u` after the keep → `routes.plan_keep_undo.lines`

move_project
req: LLR-5915.1, LLR-5915.3
in: Board src; Board dst; str project_id; MovePlan plan; str day; tuple[str, str] names
out: tuple[Board, list[str]] new_src_steps
func: CHANGED (I-R1-1): a line moves when its `task` is a moved task, or when its record has no task (absent or null) and its `project` is the moved project; after the history step, `history.append_records(dst.path, [{"kind": "board", "project": project_id, "from": names[0], "to": names[1]}])`; a failed append sets `HISTORY_ERROR` and adds no step; the steps and their texts unchanged
module: taskboard/boards.py
examples: (TC-7126) `moves.source_history` → source `moves.project_move.source_after`, target `target_after`
examples: (TC-7124) the target's last line → `moves.project_move.target_after[-1]`

move_task
req: LLR-5915.2
in: Board src; Board dst; str task_id; str? target_pid; MovePlan plan; str day; tuple[str, str] names
out: tuple[Board, list[str]] new_src_steps
func: CHANGED (I-R1-1): after the history step, `history.append_records(dst.path, [{"kind": "board", "task": task_id, "project": target_pid, "from": names[0], "to": names[1]}])`
module: taskboard/boards.py
examples: (TC-7125) `O` on Llamar a Globex to the target's Inbox → `moves.task_move.record_line`

## Entities

[Data: history.jsonl]
in: lines
desc: CHANGED: legacy lines (phase moves and births, as today) and kind lines (`{"kind": …, …, "at": …}`, the twelve kinds of `constants.kinds`), one per line, U+0085/U+2028/U+2029 escaped; at most 33,554,432 bytes by R1's writer; never rotated

[Data: record table]
in: dict
desc: NEW: `constants.kinds`, each kind's keys in order; `undo` before `at` only on an undo's record; `task` on a `board` record only for a task move

[Data: HISTORY_ERROR]
in: str?
desc: CHANGED: also `constants.full_message` at the cap and `<type>: <message>` for any recording error

[Data: FAILURES]
in: int
desc: NEW: the count of failed appends in this process; the app shows only failures counted after it started

[Data: board baseline]
in: dict
desc: NEW: `Board._logged`, the board object's tracked state at its build, load or last successful write; `Board._log_queue` and `Board._log_undo`, what its next write also carries

## Edges

append_records ──▶ now
append_records ──▶ history_path
append_records ──▶ [Data: history.jsonl]
append_records ──▶ [Data: HISTORY_ERROR]
append_records ──▶ [Data: FAILURES]
append_records ──▶ [Data: record table]
changes ──▶ [Data: record table]
read ──▶ [Data: record table]
read ──▶ [Data: history.jsonl]
Board.__init__ ──▶ snapshot
Board.__init__ ──▶ [Data: board baseline]
Board.load ──▶ snapshot
Board.save ──▶ Board._log_write
Board.save_atomic ──▶ Board._log_write
Board._log_write ──▶ snapshot
Board._log_write ──▶ changes
Board._log_write ──▶ append_records
Board._log_write ──▶ [Data: board baseline]
Board._log_write ──▶ [Data: HISTORY_ERROR]
Board._log_write ──▶ [Data: FAILURES]
Board.log_next ──▶ [Data: board baseline]
Board.add_task ──▶ Board.log_next
Board.delete_task ──▶ deleted
Board.delete_task ──▶ Board.log_next
Board.rename_phase ──▶ rephase
Board.delete_phase ──▶ rephase
rephase ──▶ [Data: board baseline]
TaskboardApp.__init__ ──▶ [Data: FAILURES]
TaskboardApp._warn_history_error ──▶ [Data: FAILURES]
TaskboardApp.refresh_view ──▶ TaskboardApp._warn_history_error
TaskboardApp.action_undo ──▶ Board.log_next
TaskboardApp.action_undo ──▶ deleted
move_project ──▶ append_records
move_task ──▶ append_records
