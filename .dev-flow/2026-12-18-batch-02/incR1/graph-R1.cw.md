# Code-Wire prototype — incR1 (history.py, models.py, app.py, boards.py) — the action log

Only the differences from `graph-baseline-R1.cw.md`. The design honours `interfaces.md` §R1→R2
with the changes proposed in `e1-notes.md`: I-R1-1 (`boards.py` in place of `entries.py`),
I-R1-2 (`read(board_path, every_kind=False)`), I-R1-3 (the record table: `from`/`to` on every
kind, `field`, `parent`, phase moves and births in today's shape, `undo`), I-R1-4 (no marker:
the first kind line is where R1's data begins), I-R1-5 (`Board.log_next`; `save` and
`save_atomic` keep their signatures). Every value below is a value of
`incR1/examples/examples.json`; the log's clock reads `now` (2026-12-18T10:30:00) and a birth
keeps `created` (2026-12-18T10:29:59). E3 corrections (`e3-corrections.md`): the `status` and
`project_date` kinds (E3-R1-1), ASCII-only lines in both writers (E3-R1-2), every refusal and
failure noted in one seat with a last-failure text a success never clears and the log stopped
after a refusal (E3-R1-3), the legacy view reusing an unchanged file (E3-R1-5), the baseline
guarded (E3-R1-6), the project's kind lines following a move (E3-R1-7), the every-kind shapes
pinned for R2 (R-E3-B9-9).

The one recording seat is the board write (R-E1-R1-1): every `Board.save`/`save_atomic` that
returns runs `Board._log_write`, which appends the queued records and the differences between
the board's baseline and its state now, then takes that state as the baseline. No action
handler records anything itself; `u` only marks its write (`log_next(undo=True)`) and queues
the task removals and the put-back the difference cannot see (R-E1-R1-3).

> Unchanged seats kept as guards: `history_path`, `render_flow`, `added_rows` and the flow
> legend (fed by the legacy view of `read`; `render_flow`'s seat is unchanged, its unnamed
> helpers are not: `_flow_heatmap` walks only the 8-week window, so an edge day is never a
> raise, R-E4-B9-16 F2, and `_flow_parse_at` ignores a time with a UTC offset, E5-B9-9),
> `team_sync.apply_config_to_board` (its in-memory
> changes reach the log at the owner's next write), `entries.project_entries` and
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
req: LLR-5910.5, LLR-5911.7, LLR-5913.4, LLR-5913.5, LLR-5913.6, LLR-5917.3, LLR-5925.2
in: Board board
out: dict tracked
func: NEW: the tracked state as raw keys, nothing normalised: `tasks` — per task whose id is recordable (1..64 characters, no C0 including tab and newline, DEL or C1), the first holder only, the tuple (project_id, phase, start_date, due_date, bool(blocked), stage) as stored; `projects` — per project whose id is recordable, the first holder only, the triple (the stored stages as tuples (id, name, start, end, state, closed, solo), the stored entries as tuples (id, kind, at, stage, parent), the raw (start_date, due_date, status)); a non-list value keyed by its type name; never raises: any exception → `note_failure("<type>: <message>")` and the empty state `{"tasks": {}, "projects": {}}`, so `Board.__init__`, `Board.load`, `peek_board`, the tray and `lens.compose` always get their board (E3-R1-6)
module: taskboard/history.py
examples: (TC-7111) a task with a 65-character id → not in `tasks` (`writer.hostile_ids_dates.long_id_task_due_change`)
examples: (TC-7133) raising inside at `Board.load` → the board loads, `routes.baseline_failed.counted` 1, the next write `[]`, the one after `write_after`
examples: (TC-7164) the large board (`performance.board`) → within `performance.threshold_baseline_ms` 25 ms

changes
req: LLR-5910.4, LLR-5910.5, LLR-5911.1, LLR-5911.2, LLR-5911.3, LLR-5911.4, LLR-5911.5, LLR-5911.6, LLR-5911.7, LLR-5911.8, LLR-5913.1, LLR-5913.2, LLR-5913.3, LLR-5913.4, LLR-5914.1, LLR-5914.2, LLR-5925.1
in: dict before; dict after
out: list[dict] records
func: NEW: pure; only objects held in both; values read only where the raw keys differ — a task's days through `models.parse_iso` (canonical or null), its project as a recordable id or null, its stage through `models.normalise_stage_id`; a project's start and due as day values and its status as one of `models.PROJECT_STATUSES` (else none); a project's stages rebuilt from both keys through `models.normalise_stages` and its entries through `entries.project_entries`; per task in board order: `phase`, `date` (start then due), `blocked`, `project` (its `project` = `to`), `stage`; per project in board order: `project_date` (start then due), `status` (only when both sides are statuses), `stage_removed` (baseline order), `stage_added`, `stage_changed` (name, start, end, state, solo), `entry_added` (stored order), `entry_removed`; a stage text value cut to 200 characters after `strip_controls`
module: taskboard/history.py
examples: (TC-7106) `routes.due_bump_cascade` → 3 `date` records (API pagos due; Checkout start, due)
examples: (TC-7103) `routes.project_form` → `stage` (Pruebas cleared), `stage_removed` QA, `stage_added` UAT, `stage_changed` name, `stage_changed` end
examples: (TC-7110) due `mañana` → `pasado mañana` → `[]` (`writer.hostile_ids_dates.word_to_word_due`)
examples: (TC-7121) stages `"no es una lista"` → 3 `stage_removed` (`writer.readers_decide.stages_not_a_list`); an entry of kind `chisme` → `[]`
examples: (TC-7122) `routes.entry_followup` → `entry_added` `e-fu1`, parent `e-rb1`, to `followup`
examples: (TC-7166) `routes.project_form_status_due` → `project_date` due 2027-01-29 → 2027-02-12, then `status` `on_track` → `completed`; `routes.project_hostile` (status `terminado`, due `mañana`) → one `project_date` to null, no `status`
examples: (TC-7167) `routes.plan_keep_deadline` → `project_date` due null → 2026-12-30 before the two `stage_added`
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
req: LLR-5911.9, LLR-5917.3
in: dict baseline; dict[str, str] moves
out: None
func: NEW: sets the phase element of each named task's baseline tuple to its new phase, so a phase rename or deletion is not read as a move; other elements untouched; a task not in the baseline skipped; never raises: any exception → `note_failure(…)` and the baseline emptied
module: taskboard/history.py
examples: (TC-7113) `{"t-api": "En curso"}` after `Doing` → `En curso` → the next write appends `routes.phase_rename.lines` (`[]`), not `nc_without_rule`

append_records
req: LLR-5910.1, LLR-5910.2, LLR-5910.3, LLR-5911.7, LLR-5911.8, LLR-5916.1, LLR-5916.2, LLR-5917.3, LLR-5917.5, LLR-5918.1, LLR-5918.2, LLR-5918.3, LLR-5918.4, LLR-5918.5, LLR-5918.6, LLR-5919.1, LLR-5919.2, LLR-5924.1
in: str|Path board_path; list[dict] records; bool undo = False
out: int written
func: NEW: nothing to write → returns 0 without touching the file; else each record finished (E5-B9-1: a record whose `task` is not a recordable id dropped, LLR-5911.7; a kind line's `project` that is not one written null, LLR-5911.8; every record dropped → returns 0 before the folder is made or the file opened) — a `phase` record not from an undo, or a record with no `kind` (a queued birth, `append`'s record), as the legacy line `{task, from, to, at}`; every other record as a kind line with exactly its table keys, `undo: true` before `at` when `undo`, `at` last (a record's own `at` kept, else one read of `now()` to the second); board and stage names cut to 200 characters after `strip_controls`; each line `json.dumps(record, ensure_ascii=True)` plus `\n`, encoded ASCII: every non-ASCII character escaped, so a lone surrogate encodes, U+0085/U+2028/U+2029 need no special case and the bytes are the same on every platform (E3-R1-2); then the folder made and ONE `open(path, "a+b")`: its size from the end, its last byte read when the size is positive (a newline prepended when it is not `\n`); refused when size + bytes > 33,554,432 or the path is a stopped log whose size is at least its size at the refusal → nothing written, `STOPPED[path]` kept at that size, `note_failure(full message)`, returns 0; else ONE `write`, `STOPPED` cleared for the path, `HISTORY_ERROR` None (`LAST_FAILURE` kept), returns the count; any exception → `note_failure("<type>: <message>")`, returns 0
module: taskboard/history.py
examples: (TC-7136) the 4 records of `routes.week_shift` → 1 open, 1 write, 4 lines; two processes × 500 one-record appends → `writer.two_processes` (1,000 records, 0 skipped)
examples: (TC-7138) after the torn line `writer.newline_guard.before` → `writer.newline_guard.after_lines`
examples: (TC-7139) the id `t\ud800`, the stage `QA\ud800`, the phase `En\u2028curso` → `writer.ascii_only.*.line` (ASCII, one line under `splitlines`, the value back)
examples: (TC-7140) a board name of 10,008 characters → `to` of 200 (`writer.board_name_cut`)
examples: (TC-7143) a 142-byte record at `writer.cap.fits_at` → written (size 33,554,432); one more → `writer.cap.one_more`, size unchanged, `refusal_counted` 1; `writer.cap.stop` → a smaller batch after a refused one refused too, 12 refusals counted; after a rename, 1 line
examples: (TC-7135) no record → the history file not created (`routes.untracked_fields`)

note_failure
req: LLR-5917.3, LLR-5919.1, LLR-5923.1
in: str text
out: None
func: NEW: the one seat of every refusal and failure (R-E3-B9-8): `HISTORY_ERROR` = text, `LAST_FAILURE` = text, `FAILURES` + 1; called by `append_records` (refusal, exception), `snapshot`, `rephase`, `Board._log_write`; never raises
module: taskboard/history.py
examples: (TC-7143) the eleven refusals of `writer.cap.stop` after the batch → `refusals_counted` 12, `last_failure` the full message
examples: (TC-7159) a failure on board A then a success on B → `HISTORY_ERROR` None, `LAST_FAILURE` A's text (`notice.failure_then_success`)

append
req: LLR-5918.4, LLR-5919.1
in: str|Path board_path; dict record; datetime? at = None
out: dict? line_record
func: CHANGED: a thin wrapper over the writer, signature and return value kept: `line_record = {**record, "at": (at or now()).isoformat(timespec="seconds")}`; `append_records(board_path, [line_record])`; returns `line_record` when written, None when refused or failed; so it gains the ASCII line, LF bytes, the newline guard, the cap and the catch-all (the shipped one writes text mode, CRLF on Windows, and raises `UnicodeEncodeError` out of `inbox._dump_other`, `writer.append_wrapper.shipped_raises`)
module: taskboard/history.py
examples: (TC-7139) `{"task": "t\ud800", "from": null, "to": "Backlog"}` at `now` → `writer.append_wrapper.line`
examples: (AT-A3) a directory at the path → None, `HISTORY_ERROR` set; the directory removed → the record, `HISTORY_ERROR` None (`tests/test_history.py`, kept)

read
req: LLR-5920.1, LLR-5920.2, LLR-5920.3, LLR-5920.4, LLR-5920.5, LLR-5920.6, LLR-5920.7, LLR-5921.1, LLR-5921.2, LLR-5922.1, LLR-5922.2, LLR-5922.3, LLR-5922.4, LLR-5925.3, LLR-5925.4
in: str|Path board_path; bool every_kind = False
out: tuple[list[dict], int] records_skipped
func: CHANGED: never raises; `os.stat` first: missing → `([], 0)`, another `OSError` → `([], 1)`; with no option, when `MEMO[path]` holds the same `st_size` and `st_mtime_ns` → a new list of its records and its skipped count, the file not opened (E3-R1-5); else reads at most 67,108,864 + 1 bytes in binary, an `OSError` → the records so far and 1 skipped; past the bound, the whole lines before it and 1 skipped for the rest; split on `\n`; each line stripped, blank passed over; over 65,536 bytes, not UTF-8, not JSON, too deep (`RecursionError`) or not an object → skipped and counted; with no option a line beginning `{"kind":` is passed over unparsed and uncounted and every other dict is judged by today's rule (`task`, `to`, `at` text; `from` null or text) and returned as parsed, and a full read is kept in `MEMO[path]` with the size and time taken before it; with `every_kind` (never memoised) every dict is validated against the record table (recordable ids, canonical days, texts ≤ 200, booleans, statuses of `models.PROJECT_STATUSES`, the stage dict, `undo` absent or `true`, a `phase` kind line only with `undo: true`, `at` a time with no zone; an unknown kind fails) and returned as an every-kind record: a fresh dict with exactly its kind's keys in order, `undo: true` before `at` when present, a legacy line as `{"kind": "phase", "task", "project": null, "from", "to", "at"}`, a project move's `board` record with `task` null, a stage value as a fresh dict of its five keys
module: taskboard/history.py
examples: (TC-7152) `reader_mixed.lines` → `reader_mixed.legacy` (2 records, 0 skipped)
examples: (TC-7155) `reader_mixed.lines`, `every_kind` → 17 records of `reader_mixed.every_kind.kinds`, 0 skipped; first `reader_mixed.every_kind.first`; `reader_shapes.by_name.*.line` → `reader_shapes.by_name.*.every_kind`, all 14 kinds
examples: (TC-7157) `kind_status_unknown`, `kind_project_date_word`, `kind_phase_without_undo` → `[0, 1]` in the every-kind view
examples: (TC-7168) a flow paint and its legend → `existing_readers.opens_per_paint` (1 open, then 0 on an unchanged repaint, 1 after an append)
examples: (TC-7147) `reader_hostile.per_line.non_utf8` → `[0, 1]` both views
examples: (TC-7149) `deep` → `[0, 1]`; (TC-7146) a directory at the path → `[[], 1]`
examples: (TC-7150) `reader_hostile.over_read_max` → 828,504 records, 1 skipped
examples: (TC-7158) `kind_aware_at`, `every_kind` → `[0, 1]`; with no option → `[0, 0]`
examples: (TC-7165) the one-year file → within 100 ms with no option, 800 ms with `every_kind`

Board.__init__
req: LLR-5917.3, LLR-5917.4, LLR-5918.7
in: list[Project] projects; list[Task] tasks; Path path; dict? settings = None; list[str]? phases = None; bool _baseline = True
out: Board board
func: CHANGED: also the baseline of this board object, `self._logged = self._take_baseline()` (`history.snapshot` guarded: an exception noted as `<type>: <message>` and the empty baseline), or with the keyword-only `_baseline=False` the empty baseline `{"tasks": {}, "projects": {}}` taken by no snapshot (`Board.load` takes it itself, R-E4-B9-2); and the empty queue `self._log_queue = []`, `self._log_undo = False`; a deep copy carries both
module: taskboard/models.py
examples: (TC-7142) two board objects loaded from one file → two baselines; `routes.two_writers.process_a` and `process_b` each hold only their own change

Board.load
req: LLR-5911.1, LLR-5917.3, LLR-5917.4
in: str|Path path
out: Board board
func: CHANGED: builds the board with `_baseline=False`, snaps the phase spelling, then takes the baseline ONCE through `_take_baseline()`, so the spelling is never read as a move and a failing snapshot is noted once per load (R-E4-B9-2, LLR-5917.3)
module: taskboard/models.py
examples: (TC-7105) a task stored `doing` → loaded `Doing`, then a write with no change → no line

Board._log_write
req: LLR-5917.1, LLR-5917.2, LLR-5917.3, LLR-5917.4
in: Board self; bool wrote
out: None
func: NEW: the hook both writes call in a `finally`; takes and clears the queue and the undo mark first; when the file write raised (`wrote` false) it does nothing more and keeps the baseline; else `now = snapshot(self)`, `records = queue + changes(self._logged, now)`, `self._logged = now`, then `append_records(self.path, records, undo)`; every exception inside it caught → `history.note_failure("<type>: <message>")`; never raises
module: taskboard/models.py
examples: (TC-7132) a failed write → `routes.failed_write.lines` `[]`; the next write → `no_rollback_next_write` (one line)
examples: (TC-7133) a `ValueError` injected in `changes` → `Board.save` returns, `FAILURES` + 1
examples: (TC-7134) the append fails (a directory at the path) → the baseline still moves: the next write with no change appends nothing

Board.log_next
req: LLR-5912.1, LLR-5912.3, LLR-5916.1, LLR-5916.3, LLR-5916.4
in: Board self; list[dict] records = (); bool undo = False
out: None
func: NEW: appends `records` to what the next write carries, before its differences; `undo` true marks that write an undo (sticky until the write); cleared by the write whether it succeeds or raises; called only right before a write the caller makes, so a `u` that writes nothing marks nothing (E3-R1-11)
module: taskboard/models.py
examples: (TC-7130) `log_next([deleted(t) for t in the 3 inserted], undo=True)` then `save()` → `routes.template_insert_undo.lines`
examples: (TC-7127) `u` over only stale entries (no `log_next`, no write), then `]` → `routes.undo_stale_then_phase_move.lines` (the legacy line, no `undo`)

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
examples: (TC-7160) a failure noted before the app is built → 0 notices after a repaint and a `B` switch (`notice.before_the_app`)

TaskboardApp._warn_history_error
req: LLR-5923.1, LLR-5923.2
in: TaskboardApp self
out: None
func: CHANGED: does nothing while `history.FAILURES` equals the count it saw; else takes the new count and, when `history.LAST_FAILURE` is set and differs from the last text this app showed, notifies it (title `Transition log`, warning, markup off); a later success, which clears only `HISTORY_ERROR`, never hides a failure (E3-R1-3); "once" is once per app session: a new launch starts with no text shown
module: taskboard/app.py
examples: (TC-7159) AT-A3 → 1 notice; `notice.failure_then_success` → 1 notice naming board A; `notice.eleven_refusals_one_session` → 1 notice, the text `constants.full_message`; `notice.next_session` → 1 notice again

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
func: CHANGED: each branch, right before its board write, calls `board.log_next(…, undo=True)` on the real board — `created` and `entry` (then `delete_task`, which queues the deletion), `milestones`, `migration`, `cascade`, `project_order`, plain fields: no records; `templates` and `plan`: one `history.deleted(t)` per task it removes (the plan's due given back reaches the log as a `project_date` difference); plain with a deleted task: `history.deleted(task, back=True)`; nothing else changes (a stale entry still writes nothing and calls no `log_next`)
module: taskboard/app.py
examples: (TC-7127) `u` after a due move through the cascade → `routes.due_undo.lines`
examples: (TC-7128) `u` after `]` → `routes.phase_undo.lines` (a `phase` kind line)
examples: (TC-7129) `u` after `del` on Pruebas → `routes.delete_undo.lines`
examples: (TC-7130) `u` after the keep → `routes.plan_keep_undo.lines`; after the keep with a deadline → `routes.plan_keep_deadline_undo.lines` (the due given back, `undo: true`)

move_project
req: LLR-5915.1, LLR-5915.3
in: Board src; Board dst; str project_id; MovePlan plan; str day; tuple[str, str] names
out: tuple[Board, list[str]] new_src_steps
func: CHANGED (I-R1-1): a line moves when its record's `task` is a moved task, or when it is a kind line (a text `kind`) whose `project` is the moved project, with a task or without one (E3-R1-7: a deleted task's records follow); after the history step, `history.append_records(dst.path, [{"kind": "board", "project": project_id, "from": names[0], "to": names[1]}])`; a refused or failed append is noted (`note_failure`) and adds no step; the steps and their texts unchanged
module: taskboard/boards.py
examples: (TC-7126) `moves.source_history` → source `moves.project_move.source_after` (2), target `target_after` (7), `deleted_task_lines_follow` among them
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
desc: CHANGED: legacy lines (phase moves and births, as today, never with `project` or `undo`) and kind lines (`{"kind": …, …, "at": …}`, the fourteen kinds of `constants.kinds`), one per line, ASCII-only JSON ending in LF; at most 33,554,432 bytes by R1's writers; never rotated; the board move's copy of moved lines is the one append outside the cap

[Data: record table]
in: dict
desc: NEW: `constants.kinds`, each kind's keys in order (the fourteen kinds, `project_date` and `status` among them); `undo` before `at` only on an undo's record; `task` on a `board` record only for a task move; the every-kind record shapes R2 reads (`incR1/01-requirements.md` §1)

[Data: HISTORY_ERROR]
in: str?
desc: CHANGED: the shipped meaning kept (None after a successful append); also `constants.full_message` at a refusal and `<type>: <message>` for any recording error, set by `note_failure`

[Data: LAST_FAILURE]
in: str?
desc: NEW: the latest refusal's or failure's text in this process, set by `note_failure`; a success never clears it; the text the notice shows

[Data: FAILURES]
in: int
desc: NEW: the count of refusals and failures in this process (appends refused or failed, records not built, baselines not taken), raised only by `note_failure`; the app shows only failures counted after it started

[Data: STOPPED]
in: dict[str, int]
desc: NEW: per history path, its size when an append was refused at the cap in this process; an append is refused while the file's size is at least that size; cleared by a successful append (after the owner renames the file)

[Data: read memo]
in: dict[str, tuple]
desc: NEW: `history.MEMO`, per history path, the last full read with no option: (`st_size`, `st_mtime_ns` taken before the read, the records, the skipped count); one entry per history file read in the process; the every-kind view never uses it

[Data: board baseline]
in: dict
desc: NEW: `Board._logged`, the board object's tracked state at its build, load or last successful write; `Board._log_queue` and `Board._log_undo`, what its next write also carries

## Edges

append_records ──▶ now
append_records ──▶ history_path
append_records ──▶ [Data: history.jsonl]
append_records ──▶ [Data: HISTORY_ERROR]
append_records ──▶ [Data: STOPPED]
append_records ──▶ note_failure
append_records ──▶ [Data: record table]
note_failure ──▶ [Data: HISTORY_ERROR]
note_failure ──▶ [Data: LAST_FAILURE]
note_failure ──▶ [Data: FAILURES]
append ──▶ now
append ──▶ append_records
snapshot ──▶ note_failure
rephase ──▶ note_failure
changes ──▶ [Data: record table]
read ──▶ [Data: record table]
read ──▶ [Data: history.jsonl]
read ──▶ [Data: read memo]
Board.__init__ ──▶ snapshot
Board.__init__ ──▶ [Data: board baseline]
Board.load ──▶ snapshot
Board.save ──▶ Board._log_write
Board.save_atomic ──▶ Board._log_write
Board._log_write ──▶ snapshot
Board._log_write ──▶ changes
Board._log_write ──▶ append_records
Board._log_write ──▶ [Data: board baseline]
Board._log_write ──▶ note_failure
Board.log_next ──▶ [Data: board baseline]
Board.add_task ──▶ Board.log_next
Board.delete_task ──▶ deleted
Board.delete_task ──▶ Board.log_next
Board.rename_phase ──▶ rephase
Board.delete_phase ──▶ rephase
rephase ──▶ [Data: board baseline]
TaskboardApp.__init__ ──▶ [Data: FAILURES]
TaskboardApp._warn_history_error ──▶ [Data: FAILURES]
TaskboardApp._warn_history_error ──▶ [Data: LAST_FAILURE]
TaskboardApp.refresh_view ──▶ TaskboardApp._warn_history_error
TaskboardApp.action_undo ──▶ Board.log_next
TaskboardApp.action_undo ──▶ deleted
move_project ──▶ append_records
move_task ──▶ append_records
