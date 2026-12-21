# Requirements — taskboard — incR1, the action log (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R1, US-5902, US-5903); pinned
interfaces: `.dev-flow/2026-12-18-batch-02/interfaces.md` §R1→R2 (I-R1-1..I-R1-5 accepted at E1,
`00-e1-rulings.md`). Base `489c32c` (`taskboard/` identical to `6c7221d`, main with batch 8).
E3 corrections applied: `e3-corrections.md` (rulings R-E3-B9-6..9 of `00-e3-rulings.md`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5902, US-5903, HLR-5910..HLR-5925, LLR-5910.1..LLR-5925.4, AT-5910..AT-5925,
>   TC-7100..TC-7168 (E3: LLR-5913.5/TC-7166, LLR-5913.6/TC-7167, LLR-5925.4/TC-7168).
> - Every record line, date, size, count and exact message in this file is read from
>   `incR1/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the worktree root; the script forces a
>   throwaway HOME before importing `taskboard`, mirrors the rules below over real
>   `models.Board` objects mutated as each named handler mutates them, imports the shipped
>   `models.parse_iso`, `models.strip_controls`, `models.normalise_stage_id`,
>   `models.normalise_stages`, `models.set_milestone`, `models.apply_project_stages`,
>   `models.PROJECT_STATUSES`, `Board.rename_phase`/`delete_phase`, `entries.project_entries`,
>   `history.read`, `history.append`, `views.render_flow` and `views.legend_entries`; it writes
>   nothing but `examples.json` and throwaway files under a temp folder, and runs two child
>   processes of the same interpreter for the two-writer case). Each threshold names its
>   `examples.json` key; none is typed by hand.
> - TODAY is Friday 2026-12-18 (`today`); the log's clock reads `now` (2026-12-18T10:30:00) and a
>   task added in the examples carries `created` (2026-12-18T10:29:59).
> - The rulings this file applies are proposed in `e1-notes.md` as R-E1-R1-1..R-E1-R1-14, as
>   the conductor amended them (R-E1-B9-2/3/4, R-E3-B9-6..9).

## 1. Scope

**In:**
- `taskboard/history.py`: the record kinds and their exact keys; the tracked state of a board
  and the records between two states; the writer (one append per board write, ASCII-only
  lines, bounded values, the newline guard, the 32 MiB cap and the stop after a refusal, the
  log's clock); the kept `history.append` as a thin wrapper over the writer; the reader's two
  views (today's phase records for the existing readers, an unchanged file not opened again;
  every kind, validated, in the shapes R2 reads); damaged and hostile lines skipped and
  counted; the failure texts and the failure count, one seat for every refusal and failure.
- `taskboard/models.py`: the recording hook — the baseline taken when a board is built or
  loaded, the records written by `Board.save`/`Board.save_atomic` after the file write
  returned, the explicit records `Board.log_next` queues for the next write (births, deletions,
  an undo's flag); `add_task` writes its birth after its write; `delete_task` writes its
  deletion; `set_task_phase` no longer writes before the caller's save; a phase rename or
  deletion moves the baseline with it.
- `taskboard/app.py`: `u` marks its write an undo and queues the deletions and the put-back it
  makes; the failure notice at the repaint, gated by the failure count, showing the last
  failure text.
- `taskboard/boards.py` (I-R1-1, accepted by R-E1-B9-2, in place of `entries.py`, which needs
  no change): the `board` record of a project or task move, and the project's kind lines that
  follow it.
- Every route that changes a tracked value, wherever its handler lives (§3 HLR-5911..5916):
  `[`/`]`, the task editor, `d` (when strip), `+`/`-`, `w`/`W` (week shift) and the cascade, `M`, `b`,
  `<`/`>`, the capture filing (dump and append, open board or another), `P` → `e` (the project
  form: its status, start and due, its stages and the tasks it clears), `P` → `d` (a project
  deleted, its tasks to the Inbox), the Plan's `ctrl+s` keep (its stages and the due it sets on
  an empty due), `E` (roadblock, note, task, follow-up, resolve), `del` (delete), `u` (every undo
  branch, the plan's due given back included), `O` and `P` → `m` (moves between boards), and a
  team sync's change of a shared project's status, start or due (recorded at the owner's next
  board write, LLR-5913.5).
- Hostile input: the history file (size, line length, encoding, nesting, shape, unknown kinds,
  zone-aware times, a directory at its path); board values (ids too long or not text, repeated
  ids, dates that do not read, markup, control characters, line separators, huge names).

**Not in:**
- Fields outside the tracked set (R-E1-R1-4 as amended by R-E1-B9-3 and R-E3-B9-6): title,
  notes, priority, pin, archive, milestone flag, links, URLs, images, `created`,
  `phase_changed`, a project's own fields other than its status, start and due (name, colour,
  pin, tags, archive, presentation), the board's settings and phases.
- Births for a template insert or a plan keep (as today, R-E1-R1-5) and a record of the
  capture's `alt+u` dump undo (its board write is `inbox.py`'s; the birth line stays; R-E1-R1-13).
- The postmortem compilation (R2), its screen and HTML section (R3); any change to `views.py`,
  `modals.py`, `inbox.py`, `lens.py`, `entries.py`, `keymap.py`, `team_sync.py` (the flow view's
  second read per paint is made free inside `history.read`, LLR-5925.4); no new key, legend row or
  palette entry (R1 adds no command, so the owner's standing rule on `?` and `ctrl+p` has
  nothing to update).

**Definitions.**
- *Board write*: a call of `Board.save` or `Board.save_atomic` on any board object — the open
  board, a board loaded by the capture view or the move, a lens delegating to the open board —
  that returns without raising.
- *History file*: `history.jsonl` beside the board file (`history.history_path`).
- *Legacy line*: today's phase record, `{"task": <id>, "from": <phase> | null, "to": <phase>,
  "at": <time>}`, no other key; `from` null marks a birth. R1 never writes `project` or `undo`
  on it (E3-R1-10, read under R-E1-B9-5 "R2 reads R1's kinds as R1 has them now" and
  R-E3-B9-9).
- *Kind line*: a record whose first key is `kind`, one of the fourteen kinds of
  `constants.kinds`; it begins with the characters `{"kind":` (`constants.kind_prefix`).
- *Record table* (`constants.kinds`; every record ends with `at`, preceded by `undo` when an
  undo wrote it):

  | kind | keys before `at` | `from` → `to` |
  |---|---|---|
  | `phase` (an undo's phase change only) | kind, task, project, from, to | phase → phase |
  | `date` | kind, task, project, field (`start`/`due`), from, to | day or null |
  | `blocked` | kind, task, project, from, to | `true`/`false` |
  | `project` | kind, task, project, from, to | project id or null (the Inbox); `project` = `to` |
  | `stage` | kind, task, project, from, to | stage id or null |
  | `deleted` | kind, task, project, from, to | phase → null; null → phase when `u` puts it back |
  | `board` | kind, task (a task move only), project, from, to | board name → board name |
  | `project_date` | kind, project, field (`start`/`due`), from, to | day or null |
  | `status` | kind, project, from, to | a status of `models.PROJECT_STATUSES` → another |
  | `stage_added` | kind, project, stage, from, to | null → `{name, start, end, state, solo}` |
  | `stage_removed` | kind, project, stage, from, to | `{name, start, end, state, solo}` → null |
  | `stage_changed` | kind, project, stage, field (`name`/`start`/`end`/`state`/`solo`), from, to | the field's value |
  | `entry_added` | kind, project, stage, entry, parent, from, to | null → entry kind |
  | `entry_removed` | kind, project, stage, entry, parent, from, to | entry kind → null |

  A task-level record's `project` is the task's project after the change (null for the Inbox).
  A project-level record's `project` is the project's id.
- *Every-kind record* (the output of `history.read(board_path, every_kind=True)`; R-E3-B9-9: R2
  reads exactly these shapes and builds its fixtures from them, one of each in
  `reader_shapes.by_name.*.every_kind`, all 14 kinds in `reader_shapes.kinds_seen`):
  - a fresh dict whose keys are, in order, `constants.kinds[kind]` without `at`, then `undo`
    (present only as `true`, only on a record an undo wrote), then `at`;
  - `at`: the stored text, a time with no zone that `datetime.fromisoformat` reads (R1 writes
    `YYYY-MM-DDTHH:MM:SS`);
  - a legacy line → `{"kind": "phase", "task", "project": null, "from", "to", "at"}`, never with
    `undo`; `task` and `to` text and `from` null or text, as stored (today's rule); `from` null
    is a birth (`reader_shapes.by_name.legacy_phase_move`, `legacy_birth`);
  - a `phase` kind line is read only with `undo: true` (only an undo writes one, LLR-5916.2), so
    a `phase` record without `undo` is always a legacy line and one with `undo` always an
    undo's (`phase_undo`);
  - `task`, `project`, `stage`, `entry`, `parent`: recordable ids, or null where the table
    allows it (a task-level record's `project` for the Inbox; an entry's `stage` and `parent`);
    a project move's `board` record has `task` null (`board_project_move`), a task move's a
    task (`board_task_move`);
  - day values (`date`, `project_date`, a stage's `start`/`end`): canonical `YYYY-MM-DD` or
    null; `field`: `start`/`due` on `date` and `project_date`, a stage field on
    `stage_changed`;
  - `blocked`: booleans; `status`: both values in `models.PROJECT_STATUSES`; `deleted`: one of
    `from`/`to` null, the phase on the other side (`deleted`, `deleted_put_back`); `project`
    and `stage` kinds: recordable ids or null; `board` and a `name` field: text of at most 200
    characters; entry `from`/`to`: an entry kind of `entries.ENTRY_KINDS` or null;
  - a stage value (`stage_added.to`, `stage_removed.from`): a fresh dict of exactly `name`,
    `start`, `end`, `state` (`models.STAGE_STATES`), `solo` (boolean), whatever else the line
    held (`reader_hostile.stage_extra_key_returned_keys`).
- *Time*: `YYYY-MM-DDTHH:MM:SS`, local time, no zone (today's `at`).
- *Recordable id*: a `str` of 1 to 64 characters, none of them a C0 control (tab and newline
  included), DEL or a C1 control (`constants.id_max`).
- *Day value*: a stored date read by the shipped `models.parse_iso`, written as its canonical
  `YYYY-MM-DD`; a value that does not read is null.
- *Text value*: a stage name or board name after `models.strip_controls`, cut to 200 characters
  (`constants.text_max`); markup characters kept as typed.
- *Tracked state*: per task holding a recordable id (the first task holding it), its project,
  phase, start, due, blocked flag and stage as stored; per project holding a recordable id (the
  first), its stored start, due, status, stages and entries. A task's values are read as day
  values, recordable ids and `models.normalise_stage_id`; a project's start and due as day
  values and its status as one of `models.PROJECT_STATUSES` (any other value as none, so no
  `status` record names it); a project's stages through the shipped stage reader
  (`models.normalise_stages`: id, name, start, end, state, solo; `closed` is not tracked) and
  its entries through the shipped entry reader (`entries.project_entries`: id, kind, stage,
  parent).
- *Baseline*: a board object's tracked state when it was built or loaded, then after each of its
  successful board writes.
- *Failure texts*: `<exception type>: <message>` (the shipped format), or the full message
  `constants.full_message` for a refusal at the cap. Two holders (E3-R1-3, R-E3-B9-8):
  `history.HISTORY_ERROR`, the shipped meaning, None after a successful append (the shipped
  `tests/test_history.py` relies on it); `history.LAST_FAILURE`, the latest refusal's or
  failure's text in this process, which a success never clears.
- *Failure count*: `history.FAILURES`, an integer raised by one at each refusal and each failure:
  an append refused at the cap, an append that raised, records that could not be built, a
  baseline that could not be taken. *Noting a failure* (`history.note_failure`, the one seat):
  both failure texts set to its text and the count raised by one.
- *Stopped log*: a history file an append was refused for at the cap in this process; it stays
  stopped while its size is at least its size at that refusal, so renaming the file (the full
  message's advice) starts a new log, and a successful append clears the stop
  (`history.STOPPED`, per history path).
- *Unchanged file*: a history file whose size and `st_mtime_ns`, read before the read, equal
  those of the previous read of the same path with no option.
- *Large board*: 2,000 tasks, 50 projects of 32 stages and 200 entries each
  (`performance.board`). *One-year file*: 25,000 records, one in ten a legacy line
  (`performance.year_file`, 3,377,500 bytes).

## 2. Source user stories

- **US-5902 (commission R1).** As the owner, every change I make to a task, a stage or an entry
  is recorded in the board's history with its day and what changed: date changes; blocked on
  and off; log entries and their follow-ups; reassignments of project, stage and board; stage
  changes; phase moves, as today.
- **US-5903 (commission R1).** The history never loses or corrupts the board. It stays readable
  when it is large or partly damaged, and nothing is ever sent anywhere.

## 3. High-level requirements

### HLR-5910 — the record format
- **Traceability:** US-5902 · interfaces §R1→R2 (one JSON object per line, `at`, `kind`, ids,
  `from`/`to`) · R-E1-R1-2 (phase moves as today).
- **Statement:** The system shall write each record as one JSON object on one line of the
  history file — a phase move or birth in today's legacy shape, every other change as a kind
  line with exactly its kind's keys — limited to the tracked fields, in one fixed order per
  board write.
- **Validation:** `test` — record lines under a frozen clock.
- **Numeric pass threshold:** all LLR-5910.n thresholds.
- **Acceptance test(s):** AT-5910.
- **Negative control:** write the phase move as a kind line: `routes.phase_move.lines` gains
  `kind` and `project` → TC-7102, AT-5910 RED.

### HLR-5911 — task changes
- **Traceability:** US-5902 (dates, blocked, reassignments of project and stage, phase moves)
  · R-E1-R1-1 (recorded at the board write) · R-E1-R1-6.
- **Statement:** The system shall record, at each board write, every difference between the
  baseline and the board in a task's phase, start, due, blocked flag, project and stage, for
  every route that writes the board.
- **Validation:** `test` — routes driven in the app (pilot) and at the model layer.
- **Numeric pass threshold:** all LLR-5911.n thresholds.
- **Acceptance test(s):** AT-5911.
- **Negative control:** record at the handler instead of the write (the shipped
  `set_task_phase`): the project form's cleared stage (`routes.project_form` line 1) and the
  capture filing's blocked (`routes.capture_waiting_append`) are never written → AT-5911 RED.

### HLR-5912 — births and deletions
- **Traceability:** US-5902 · R-E1-R1-3 · R-E1-R1-5 · LLR-4301.5, LLR-4404.32 (kept) ·
  LLR-5719.4 (amended, F-1).
- **Statement:** The system shall write a task's birth after the board write that adds it and a
  task's deletion after the board write that removes it, for the routes that add or delete
  through the board, and none for a failed write.
- **Validation:** `test`.
- **Numeric pass threshold:** all LLR-5912.n thresholds.
- **Acceptance test(s):** AT-5912.
- **Negative control:** the shipped `add_task` (birth before the save): a failed save leaves one
  birth line (`shipped.add_task_appends_before_save` true) → TC-7115 RED.

### HLR-5913 — stage and project changes
- **Traceability:** US-5902 (stage changes, the Plan's keep) · US-5904 (planned against actual,
  date slips, R2) · LLR-5848.3 (amended, F-2) · R-E1-B9-3 (the project's start and due) ·
  R-E1-B9-5 / I-R2-2 (the `status` kind, R1's) · R-E3-B9-6 (E3-R1-1).
- **Statement:** The system shall record, at each board write, every stage added, removed or
  changed (name, start, end, state, solo), as the stage reader reads them, and every change of
  the project's status, start and due, in a project held at the baseline and now.
- **Validation:** `test`.
- **Numeric pass threshold:** all LLR-5913.n thresholds.
- **Acceptance test(s):** AT-5913.
- **Negative control:** compare stored dicts without the reader: a stored stage the reader
  rejects is recorded as added → TC-7121 RED.

### HLR-5914 — entries
- **Traceability:** US-5902 (log entries and their follow-ups) · US-5904 (roadblocks, entries by
  kind, R2).
- **Statement:** The system shall record, at each board write, every entry added to or removed
  from a project held at the baseline and now, with its stage, parent and entry kind.
- **Validation:** `test`.
- **Numeric pass threshold:** all LLR-5914.n thresholds.
- **Acceptance test(s):** AT-5914.
- **Negative control:** leave `parent` out: a follow-up cannot be tied to its roadblock
  (`routes.entry_followup` parent `e-rb1`) → TC-7122 RED.

### HLR-5915 — moves between boards (I-R1-1, accepted by R-E1-B9-2)
- **Traceability:** US-5902 (reassignments of board) · HLR-2206, LLR-2206.1 (amended, F-3) ·
  the hotfix 2026-11-05 task move · E3-R1-7 (a deleted task's records follow its project).
- **Statement:** The system shall record a project or task move in the target board's history
  as one `board` record after the moved lines, and move with a project every kind line of the
  source's history whose `project` is the project, with a task or without one.
- **Validation:** `test` — `boards.move_project`/`move_task` under `tmp_path`.
- **Numeric pass threshold:** all LLR-5915.n thresholds.
- **Acceptance test(s):** AT-5915.
- **Negative control:** keep the shipped task-only matcher: the target holds
  `moves.project_move.nc_task_only_target` (2 lines), not `target_after` (7) → TC-7126 RED.

### HLR-5916 — the undo writes its own records
- **Traceability:** US-5902 · the brief ("an undo writes its own record") · HLR-5719/LLR-5719.3,
  HLR-5850 (the undo branches, kept).
- **Statement:** The system shall record the changes an undo makes as any write's records,
  each marked `"undo": true`, including the tasks it removes or puts back.
- **Validation:** `test` — pilot `u` after each route.
- **Numeric pass threshold:** all LLR-5916.n thresholds.
- **Acceptance test(s):** AT-5916.
- **Negative control:** no undo mark: `routes.due_undo` reads as an ordinary date change, a
  slip pulled back that R2 cannot tell from a new one → TC-7127 RED.

### HLR-5917 — after the board write, never against it
- **Traceability:** US-5903 ("never loses or corrupts the board") · the brief ("after the
  board write succeeded, never before") · shipped module docstring ("the board mutation always
  wins").
- **Statement:** The system shall write a board write's records only after the board file is
  written, write none for a write that raised, and never let recording or taking a baseline
  raise, change the board file or fail the board's load or write (E3-R1-6).
- **Validation:** `test` — save failures injected, recording failures injected.
- **Numeric pass threshold:** all LLR-5917.n thresholds.
- **Acceptance test(s):** AT-5917.
- **Negative control:** let a recording error propagate: a `ValueError` in building the records
  raises out of `Board.save` → TC-7133 RED.

### HLR-5918 — the writer
- **Traceability:** US-5903 · the brief (one append per action, no read on the write path,
  hostile values, the clock, two writers) · R-E1-R1-9, R-E1-R1-11 · R-E3-B9-7 (E3-R1-2,
  ASCII-only) · E3-R1-9 (two processes, tested).
- **Statement:** The system shall append all the records of one board write with one open and
  one write of the history file, reading none of its records, each record on exactly one line
  of ASCII-only JSON, each value bounded, stamped by one read of the log's clock.
- **Validation:** `test` — spies on `open`, the file's bytes, a frozen clock.
- **Numeric pass threshold:** all LLR-5918.n thresholds.
- **Acceptance test(s):** AT-5918.
- **Negative control:** append each record with its own `open` (the shipped `history.append` per
  record): `routes.week_shift` opens the file 4 times → TC-7136 RED.

### HLR-5919 — the file's bound
- **Traceability:** US-5903 ("stays readable when it is large") · the brief (size cap, rotation
  or not) · R-E1-R1-7 · R-E1-B9-4 (the log stops at its cap and says so; no rotation) ·
  R-E3-B9-8 (E3-R1-3).
- **Statement:** The system shall keep the history file at or under 32 MiB by its own appends,
  refusing with the full message an append that would pass it and every later append to that
  stopped log, and never rotating or cutting the file.
- **Bound stated (E3-R1-5, accepted):** the board move's copy of the moved lines (HLR-2206)
  appends without the cap, so a target's file can pass 32 MiB; R1's writer then refuses every
  append to it, and the reader reads the whole lines of its first 64 MiB, so past 64 MiB the
  newest lines are the ones not read. Accepted: the cap is about 9 years away (`bound`).
- **Validation:** `test` — a sparse file at the edge.
- **Numeric pass threshold:** all LLR-5919.n thresholds.
- **Acceptance test(s):** AT-5919.
- **Negative control:** no cap: the refused append of `writer.cap.one_more` lands and the file
  passes 33,554,432 bytes → TC-7143 RED.

### HLR-5920 — the reader never fails
- **Traceability:** US-5903 ("readable when large or partly damaged") · interfaces §R1→R2 ("a
  damaged line is skipped and counted") · F-4 (the shipped reader raises).
- **Statement:** The system shall read any history file to the end of its first 64 MiB without
  raising, skipping and counting each line it cannot read.
- **Validation:** `test` — `examples.json` `reader_hostile`.
- **Numeric pass threshold:** all LLR-5920.n thresholds.
- **Acceptance test(s):** AT-5920.
- **Negative control:** the shipped reader: a non-UTF-8 byte raises `UnicodeDecodeError`
  (`reader_hostile.per_line.non_utf8.shipped.raises`) → TC-7147 RED.

### HLR-5921 — the existing readers keep seeing today's records
- **Traceability:** US-5902 ("phase moves, as today") · interfaces ("today's phase-move records
  stay readable as they are") · the flow view (`views.render_flow`), its legend, the added list
  (`views.added_rows`), the board move's line matcher.
- **Statement:** The system shall give `history.read(board_path)` with no option exactly
  today's records, so the flow view, its legend and the added list draw the same whether or not
  the file also holds kind lines.
- **Validation:** `test`.
- **Numeric pass threshold:** all LLR-5921.n thresholds.
- **Acceptance test(s):** AT-5921.
- **Negative control:** the shipped reader over `reader_mixed.lines`: it returns 4 kind lines
  (3 `date`, the undo's `phase`) as phase moves (`reader_mixed.shipped.non_phase_returned`) and
  the flow view changes (`existing_readers.flow_shipped_reader_on_mixed_differs` true) →
  TC-7154 RED.

### HLR-5922 — every kind, validated (for R2)
- **Traceability:** US-5904 (R2's input) · interfaces §R1→R2 · I-R1-2 · R-E3-B9-9 (R2 reads
  exactly these shapes).
- **Statement:** The system shall give `history.read(board_path, every_kind=True)` every valid
  record of every kind as an every-kind record (§1), legacy lines as `phase` records, and skip
  and count every record whose keys or values break the record table.
- **Validation:** `test`.
- **Numeric pass threshold:** all LLR-5922.n thresholds.
- **Acceptance test(s):** AT-5922.
- **Negative control:** accept a record with a zone-aware `at`: R2's comparison of a naive and
  an aware time raises `TypeError` → TC-7158 RED.

### HLR-5923 — the failure notice
- **Traceability:** US-5903 · the shipped `_warn_history_error` (title `Transition log`) ·
  AT-A3 (`tests/test_history.py`, kept) · R-E1-R1-10 · R-E1-B9-4 ("says so once") · R-E3-B9-8
  (E3-R1-3: every refusal and failure told, a later success never hides it).
- **Statement:** The system shall tell the owner, at the first repaint after a history append
  was refused or failed, the latest failure text, once per distinct text in each app session,
  and never show a failure counted before the app started.
- **Validation:** `test` — pilot.
- **Numeric pass threshold:** all LLR-5923.n thresholds.
- **Acceptance test(s):** AT-5923.
- **Negative control:** warn only after `]` (the shipped seats): the project form's failed
  append is never said → TC-7159 RED; show the shipped `HISTORY_ERROR`: a failure followed by a
  success before the repaint is never said (`notice.failure_then_success.nc_shipped_gate_notices`
  0) → TC-7159 RED.

### HLR-5924 — nothing leaves the machine
- **Traceability:** US-5903 ("nothing is ever sent anywhere") · E3-R1-8.
- **Statement:** The system shall keep the log in the history file beside the board, write no
  free text of the owner's into it other than stage, phase and board names, and open no network
  connection or process.
- **Stated (E3-R1-8):** stage, phase and board names stay in the log after a rename or a
  deletion, and a project move carries its lines into the target's folder.
- **Validation:** `inspection` (imports) + `test` (planted strings).
- **Numeric pass threshold:** all LLR-5924.n thresholds.
- **Acceptance test(s):** AT-5924.
- **Negative control:** write the entry's text in `entry_added`: the decoded search finds
  `Escribí a soporte` (`privacy.nc_entry_text.decoded_search_finds`) → TC-7162 RED.

### HLR-5925 — the log costs little
- **Traceability:** US-5903 · the brief (one append per action, no read on the write path) ·
  E3-R1-5 (the flow view's reads; ruled "fixed" in `00-e3-rulings.md`).
- **Statement:** The system shall build a write's records, take a baseline and read the
  one-year file within the thresholds of LLR-5925.1..3, and serve a read of an unchanged file
  with no option without opening it (LLR-5925.4).
- **Validation:** `test` — timed, best of 3 (`time.perf_counter`), on the CI's windows-latest
  and Linux.
- **Numeric pass threshold:** all LLR-5925.n thresholds.
- **Acceptance test(s):** AT-5925.
- **Negative control:** read every project's stages and entries through their readers at every
  write (the script's first prototype, over 100 ms on the large board) → TC-7163 RED.

## 4. Low-level requirements

### 4.1 The record format (HLR-5910)

- **LLR-5910.1 — Ubiquitous.** The system shall write every record other than a legacy line as
  one JSON object whose first key is `kind` and whose last key is `at`, on one line ending in a
  newline.
  - Threshold: every kind line the routes write (`routes.*.lines`, `moves.*`; the test counts
    them from the examples) starts with `constants.kind_prefix`, parses to one dict whose last
    key is `at`, and is followed by one newline in the file; all of them.
  - *NC:* `at` first (the order of `{"at": …, **record}`): RED. (TC-7100)
- **LLR-5910.2 — Ubiquitous.** The system shall give each kind line exactly the keys
  `constants.kinds` lists for its kind, in that order, with `undo` before `at` only on a record
  an undo wrote and `task` on a `board` record only for a task move.
  - Threshold: the keys of every kind line in `routes` and `moves` equal `constants.kinds[kind]`
    (with the two exceptions stated); 14/14 kinds seen (`reader_shapes.kinds_seen`).
  - *NC:* write `undo: false` on ordinary records: the keys differ: RED. (TC-7101)
- **LLR-5910.3 — Ubiquitous.** The system shall write a phase change that no undo made, and a
  task's birth, as a legacy line with exactly the keys `task`, `from`, `to`, `at`.
  - Threshold: `routes.phase_move.lines`, `routes.add_strip.lines`, `routes.capture_dump.lines`,
    `routes.editor_three_fields.lines[0]`, `routes.entry_task.lines[0]`; 5/5; the shipped
    `tests/test_task_created.py::test_TC_4305…` exact-dict check stays green.
  - A legacy line never carries `project` or `undo` (E3-R1-10, R-E1-B9-5, R-E3-B9-9): R2 maps
    its task to a project itself.
  - *NC:* add `project` to the legacy line: TC-4305's exact dict differs: RED. (TC-7102)
- **LLR-5910.4 — Ubiquitous.** The system shall order one write's records as: the queued
  records in the order queued; then, per task in board order, its phase, start, due, blocked,
  project and stage records; then, per project in board order, its start and due
  (`project_date`), its status, its removed, added and changed stages (fields name, start,
  end, state, solo) and its added and removed entries.
  - Threshold: `routes.week_shift`, `routes.editor_three_fields`, `routes.project_form`,
    `routes.plan_keep_undo`, `routes.entry_task`, `routes.entry_task_undo`,
    `routes.project_form_status_due` (due, then status), `routes.plan_keep_deadline_undo` (the
    queued deletion, the due, then the stages), `routes.team_config_next_write` (the task's
    `blocked`, then the project's `status`) line for line; 9/9.
  - *NC:* projects before tasks: `routes.project_form` line 1 moves to the end: RED. (TC-7103)
- **LLR-5910.5 — Ubiquitous.** The system shall record no change of a field outside the tracked
  set (a task's phase, start, due, blocked flag, project and stage; a project's status, start,
  due, stages and entries).
  - Threshold: `routes.untracked_fields.lines` (priority, title, archive, pin) and
    `routes.template_insert.lines` are `[]`; 2/2.
  - *NC:* track `archived`: one line appears: RED. (TC-7104)

### 4.2 Task changes (HLR-5911)

- **LLR-5911.1 — Event.** When a board write succeeds, the system shall write one phase change
  for each task held at the baseline and now whose phase differs, from the baseline's phase to
  the current one.
  - Threshold: `routes.phase_move.lines` (`]`) and `routes.editor_three_fields.lines[0]` (the
    editor); 2/2, through `action_phase_move` and `_on_task_edited`.
  - *NC:* the shipped `set_task_phase` append kept as well: two lines for one `]`: RED.
    (TC-7105)
- **LLR-5911.2 — Event.** When a board write succeeds, the system shall write one `date` record
  for each start or due of a task held at the baseline and now whose day value differs.
  - Threshold: `routes.when_strip` (3 lines: the default cascade moves Checkout too, R-E4-B9-1,
    as the regenerated examples read), `routes.due_bump_cascade` (3), `routes.week_shift` (4),
    `routes.milestone` (1), `routes.editor_three_fields.lines[1]`; 5/5 routes, through
    `_commit_when`, `action_due_bump`, `action_week_later`, `action_milestone_toggle`,
    `_on_task_edited`.
  - *NC:* record the moved task only (not the cascade's dependents): `due_bump_cascade` has 1
    line, not 3: RED. (TC-7106)
- **LLR-5911.3 — Event.** When a board write succeeds, the system shall write one `blocked`
  record for each task held at the baseline and now whose blocked flag differs.
  - Threshold: `routes.blocked_on`, `routes.blocked_off` (`b`) and
    `routes.capture_waiting_append` (the capture filing of a waiting note); 3/3.
  - *NC:* record `b` at its handler only: the capture filing writes nothing: RED. (TC-7107)
- **LLR-5911.4 — Event.** When a board write succeeds, the system shall write one `project`
  record for each task held at the baseline and now whose project differs, with `project` and
  `to` both the task's project now.
  - Threshold: `routes.editor_three_fields.lines[2]` (Inbox → Sitio Initech) and
    `routes.project_deleted.lines` (`P` → `d`: Sitio Initech → Inbox, `project` null); 2/2.
  - *NC:* `project` = the old project: the deleted route's line differs: RED. (TC-7108)
- **LLR-5911.5 — Event.** When a board write succeeds, the system shall write one `stage` record
  for each task held at the baseline and now whose stage differs.
  - Threshold: `routes.stage_move.lines` (`>`) and `routes.project_form.lines[0]` (the stage the
    form removed, cleared on its task); 2/2.
  - *NC:* skip tasks the form changed (only `<`/`>` recorded): `project_form` loses line 0: RED.
    (TC-7109)
- **LLR-5911.6 — Unwanted.** If a task's stored start or due does not read as a day, then the
  system shall record that value as null, writing no `date` record when the value is null both
  at the baseline and now.
  - Threshold: `writer.hostile_ids_dates.list_project_and_word_due` (due `mañana` from none:
    no date line) and `word_to_word_due` (`mañana` → `pasado mañana`: `[]`); 2/2.
  - *NC:* compare raw strings: `word_to_word_due` gains a line: RED. (TC-7110)
- **LLR-5911.7 — Unwanted.** If a task's id is not a recordable id, or an earlier task on the
  board holds the same id, then the system shall write no record of that task's changes — its
  birth, its deletion and a move's `board` record included (E5-B9-1).
  - Threshold: the 65-character id's due change writes nothing
    (`writer.hostile_ids_dates.long_id_task_due_change`); `duplicate_id_second_holder` `[]` and
    `duplicate_id_first_holder` one line; 3/3. E5 fix pass (E5-B9-1, `00-e5-rulings.md`): a
    task whose id is a list beside `t-api` → `t-api`'s due change writes what it writes without
    the odd task, no failure noted; a `constants.id_max` + 1 character id added and the hostile
    65-character task deleted → no line, the every-kind view `([], 0)`; the writer handed a
    `board` record of a 70,000-character task → 0 written; 3/3 more.
  - *NC:* key by id, last holder wins: the twin's change is recorded under `t-api`: RED.
    (TC-7111). E5: test membership before the id rule: the snapshot raises `TypeError` on the
    list id and the board logs nothing; write the explicit records verbatim: a birth and a
    `deleted` line holding the long ids, a 70 KB `board` line: RED. (TC-E5-B9-1)
- **LLR-5911.8 — Unwanted.** If a task's project is not a recordable id, then the system shall
  record that project as null.
  - Threshold: `writer.hostile_ids_dates.list_project_and_word_due` (a list project:
    `p-acme` → null); 1/1; no raise. E5 fix pass (E5-B9-1): a `board` record handed to the
    writer whose project is a dict holding text → `project` null, the text in no line; 1/1 more.
  - *NC:* write the stored list: the line holds `["p-acme"]`: RED. (TC-7112). E5: pass an
    explicit record's project through verbatim: `Secret plan for client X` in the file: RED.
    (TC-E5-B9-1)
- **LLR-5911.9 — Event.** When a phase is renamed or deleted, the system shall write no phase
  change for the tasks the rename or deletion moves.
  - Threshold: `routes.phase_rename.lines` and `routes.phase_delete.lines` are `[]`; 2/2.
  - *NC:* the baseline not moved with the rename: `routes.phase_rename.nc_without_rule` (one
    legacy line, the flow view then closes every Doing interval): RED. (TC-7113)

### 4.3 Births and deletions (HLR-5912)

- **LLR-5912.1 — Event.** When a task is added through `Board.add_task` (the add strip, the
  task editor, a `t:` entry, the link picker's create row, a capture dump into the open board)
  and its board write succeeds, the system shall write its birth as a legacy line whose `at` is
  the task's `created`.
  - Threshold: `routes.add_strip.lines`, `routes.entry_task.lines[0]` (`at` = `created`, one
    second before `now`), `routes.capture_dump.lines`; 3/3.
  - *NC:* stamp the birth with the log's clock: `at` reads `now`, not `created`: RED. (TC-7114)
- **LLR-5912.2 — Unwanted.** If the board write of `Board.add_task` raises, then the system
  shall write no birth line.
  - Threshold: the add strip and a `t:` entry with `Board.save` raising `PermissionError`: the
    history file gains 0 lines; 2/2 (LLR-5719.4 as amended, F-1).
  - *NC:* the shipped order (`shipped.add_task_appends_before_save`): 1 line: RED. (TC-7115)
- **LLR-5912.3 — Event.** When a task is deleted through `Board.delete_task` and its board write
  succeeds, the system shall write one `deleted` record from the task's phase to null.
  - Threshold: `routes.delete.lines` (`del`); `routes.add_strip_undo` and
    `routes.entry_task_undo` (its line 0) through the undo; 3/3.
  - *NC:* no deletion record: `routes.delete.lines` is `[]`: RED. (TC-7116)
- **LLR-5912.4 — Ubiquitous.** The system shall write no birth for a task a template insert or a
  plan keep adds.
  - Threshold: `routes.template_insert.lines` `[]`; `routes.plan_keep.lines` holds no legacy
    line; the shipped TC-4303 ("the insert still writes no history line") stays green; 3/3.
  - *NC:* queue births in `_on_template_picked`: TC-4303 RED. (TC-7117)

### 4.4 Stage and project changes (HLR-5913)

- **LLR-5913.1 — Event.** When a board write succeeds, the system shall write one
  `stage_added` record to `{name, start, end, state, solo}` for each stage a project held at the
  baseline and now holds that its baseline did not.
  - Threshold: `routes.plan_keep.lines` (2, the keep), `routes.project_form.lines[2]` (UAT, the
    form); 2/2 routes.
  - *NC:* `to` without `solo`: the keep's QA loses `"solo": true`: RED. (TC-7118)
- **LLR-5913.2 — Event.** When a board write succeeds, the system shall write one
  `stage_removed` record from its baseline values for each stage of such a project that is gone.
  - Threshold: `routes.project_form.lines[1]` (QA removed), `routes.plan_keep_undo.lines[1..2]`;
    2/2 routes.
  - *NC:* `from` read from the board now (gone): `from` null: RED. (TC-7119)
- **LLR-5913.3 — Event.** When a board write succeeds, the system shall write one
  `stage_changed` record for each field (name, start, end, state, solo) of a stage held at the
  baseline and now whose value differs.
  - Threshold: `routes.project_form.lines[3..4]` (name, end), `routes.stage_done.lines` (state
    `active` → `done`, `closed` not recorded); 3/3.
  - *NC:* track `closed`: `stage_done` gains a line: RED. (TC-7120)
- **LLR-5913.4 — Ubiquitous.** The system shall read a project's stages and entries for
  recording only through the shipped stage reader and entry reader, so a stored value a reader
  rejects is no stage or entry.
  - Threshold: `writer.readers_decide`: `stages_not_a_list` (3 `stage_removed`),
    `stage_without_usable_id` `[]`, `entry_unknown_kind` `[]`, `entries_over_max` (a list of
    1,001 reads as none: the one entry `e-rb1` removed); 4/4.
  - *NC:* compare the raw lists: the bad stage is `stage_added`: RED. (TC-7121)
- **LLR-5913.5 — Event.** When a board write succeeds, the system shall write one `status` record
  for each project held at the baseline and now whose status differs, when both statuses are
  statuses of `models.PROJECT_STATUSES`.
  - Threshold: `routes.project_form_status_due.lines[1]` (`P` → `e`: `on_track` →
    `completed`); `routes.team_config_next_write.lines[1]` (two team sync ticks set the status
    in memory: one `status` record, at the owner's next write, no `undo`);
    `routes.project_hostile.lines` (a status outside the statuses: no `status` record); 3/3.
  - Stated (E3-R1-4, accepted as stated by `00-e3-rulings.md`): a teammate's `team.json`
    change of a shared project's status, start or due (`apply_config_to_board`, no board
    write) is recorded at the owner's next board write, stamped with that write's `at`; when
    that write is an undo, its records carry `undo: true`, the team's change included
    (`routes.team_config_next_write_is_undo`).
  - *NC:* status not tracked: `routes.project_form_status_due` holds 1 line, not 2: RED.
    (TC-7166)
- **LLR-5913.6 — Event.** When a board write succeeds, the system shall write one
  `project_date` record for each start or due of a project held at the baseline and now whose
  day value differs.
  - Threshold: `routes.project_form_status_due.lines[0]` (`P` → `e`: due Jan 29 → Feb 12),
    `routes.plan_keep_deadline.lines[0]` (the keep sets the empty due to the deadline),
    `routes.plan_keep_deadline_undo.lines[1]` (`u` gives the due back, `undo: true`),
    `routes.project_hostile.lines[0]` (a due that does not read: to null); 4/4.
  - *NC:* write it as a `date` record with `task` null: the every-kind view skips and counts it
    (its `task` is not a recordable id), so R2 never sees the project's slip: RED. (TC-7167)

### 4.5 Entries (HLR-5914)

- **LLR-5914.1 — Event.** When a board write succeeds, the system shall write one `entry_added`
  record, with the entry's stage, parent and kind, for each entry a project held at the
  baseline and now holds that its baseline did not.
  - Threshold: `routes.entry_roadblock`, `routes.entry_followup` (parent `e-rb1`),
    `routes.entry_resolve`, `routes.entry_task.lines[1]` (with its birth, one write); 4/4,
    through `_commit_entry`.
  - *NC:* no `parent`: the follow-up's line differs: RED. (TC-7122)
- **LLR-5914.2 — Event.** When a board write succeeds, the system shall write one
  `entry_removed` record from its kind for each entry of such a project that is gone.
  - Threshold: `routes.entry_task_undo.lines[1]`; 1/1.
  - *NC:* entries compared by count, not id: nothing written when one leaves and one arrives:
    RED. (TC-7123)

### 4.6 Moves between boards (HLR-5915, I-R1-1)

- **LLR-5915.1 — Event.** When a project move has written both boards and handled the history
  lines, the system shall append to the target's history file one `board` record
  `{project, from: <source board name>, to: <target board name>}`.
  - Threshold: `moves.project_move.target_after[-1]`; 1/1; the steps of HLR-2206 unchanged.
  - *NC:* the record in the source's file: the target's last line differs: RED. (TC-7124)
- **LLR-5915.2 — Event.** When a task move has written both boards and handled the history
  lines, the system shall append to the target's history file one `board` record
  `{task, project: <the target project or null>, from, to}`.
  - Threshold: `moves.task_move.record_line`; 1/1.
  - *NC:* `project` = the source project: RED. (TC-7125)
- **LLR-5915.3 — Event.** When a project move moves the source's history lines, the system shall
  also move every kind line whose `project` is the moved project's id, with a task or without
  one (E3-R1-7); a legacy line moves by its task, as today.
  - Threshold: `moves.project_move.source_after` (2 lines) and `target_after` (7: 6 moved and
    the `board` record); `deleted_task_lines_follow` (a deleted task's due slip and its
    deletion) in the target; a kind line of an Inbox task and a line of another project stay;
    3/3.
  - *NC:* the shipped matcher (`nc_task_only_target`, 2 lines) or E1's task-less rule
    (`nc_taskless_only_target`, 5 lines: the deleted task's lines stay behind): RED. (TC-7126)

### 4.7 The undo (HLR-5916)

- **LLR-5916.1 — Event.** When `u` undoes a change and its board write succeeds, the system
  shall mark every record of that write, and of no other write, `"undo": true`.
  - Threshold: `routes.due_undo`, `routes.phase_undo`, `routes.plan_keep_undo`,
    `routes.entry_task_undo`, `routes.add_strip_undo`, `routes.delete_undo`; 6/6 undo branches
    (cascade, plain, plan, entry, created, plain-deleted); `routes.undo_stale_then_phase_move`
    (`u` over a stack of only stale entries writes nothing, then `]` writes the legacy line,
    no `undo` anywhere, E3-R1-11); 7/7.
  - *NC:* the mark left out: no record carries `undo`: RED; the mark set before the stale
    check: the `]` after it is written as a `phase` kind line with `undo`: RED. (TC-7127)
- **LLR-5916.2 — Event.** When `u` changes a task's phase back, the system shall write that
  change as a `phase` kind line, never as a legacy line.
  - Threshold: `routes.phase_undo.lines`; 1/1; `history.read(board_path)` then returns the `]`
    line only (`reader_mixed.legacy.records`).
  - *NC:* a legacy line with `undo`: the flow view sees a Done → Doing move: RED. (TC-7128)
- **LLR-5916.3 — Event.** When `u` puts a deleted task back, the system shall write one
  `deleted` record from null to the task's phase.
  - Threshold: `routes.delete_undo.lines`; 1/1.
  - *NC:* a birth line instead: the added list takes it as the birth of an older task: RED.
    (TC-7129)
- **LLR-5916.4 — Event.** When `u` removes the tasks a template insert or a plan keep added, the
  system shall write one `deleted` record per task removed.
  - Threshold: `routes.plan_keep_undo.lines[0]` and `routes.template_insert_undo.lines` (3);
    2/2.
  - *NC:* rely on the difference (no task existence in it): 0 deletions: RED. (TC-7130)

### 4.8 After the board write (HLR-5917)

- **LLR-5917.1 — Ubiquitous.** The system shall append a board write's records only after the
  board file's write has returned.
  - Threshold: a spy on the file writes sees the board file written before the history file in
    `routes.when_strip`, `routes.add_strip`, `routes.plan_keep`; 3/3.
  - *NC:* the shipped `set_task_phase`, `add_task` (`shipped.*` true): history first: RED.
    (TC-7131)
- **LLR-5917.2 — Unwanted.** If a board write raises, then the system shall write no record and
  keep the baseline.
  - Threshold: `routes.failed_write.lines` `[]`; `after_rollback_next_write` `[]` (the app's
    rollback leaves nothing to record); `no_rollback_next_write` one line (the change the next
    write carries); `routes.form_failed_save_rollback` (`P` → `e` with `Board.save` raising
    `PermissionError`, the form's own rollback, then a write: `lines` `[]`, `next_write` `[]`,
    E3-R1-12); 4/4.
  - *NC:* take the baseline on a failed write: `no_rollback_next_write` is `[]`: RED. (TC-7132)
- **LLR-5917.3 — Unwanted.** If taking a baseline, or building or appending the records, raises,
  then the system shall complete the board's load or write without raising, note the failure
  as `<exception type>: <message>` and, when it was the baseline, take an empty baseline.
  - Threshold: a directory at the history path (AT-A3's setup) and an injected `ValueError` in
    building the records: `Board.save` returns, the board file holds the change, the failure
    count rose by 1 each; `history.snapshot` raising at `Board.load`
    (`routes.baseline_failed`: the board loads, `counted` 1, `failure_text`, the next write
    `lines` `[]`, the one after `write_after`, E3-R1-6); 3/3.
  - *NC:* catch `OSError` only: the `ValueError` propagates: RED; the baseline unguarded:
    `Board.load` raises and the board does not open: RED. (TC-7133)
- **LLR-5917.4 — Event.** When a board write succeeds, the system shall take the board's tracked
  state as its baseline, whether or not the records were appended.
  - Threshold: after a failed append (a directory at the path) the directory is removed and the
    next write with no change appends nothing; 1/1.
  - *NC:* keep the old baseline after a failed append: the next write repeats the record, a
    second time misdated: RED. (TC-7134)
- **LLR-5917.5 — Unwanted.** If a board write carries no record, then the system shall neither
  create nor open the history file.
  - Threshold: `routes.untracked_fields`, `routes.template_insert`: the history file absent
    before stays absent; an existing one keeps its bytes and `st_mtime_ns`; 2/2.
  - *NC:* open in append mode always: the file is created empty: RED. (TC-7135)

### 4.9 The writer (HLR-5918)

- **LLR-5918.1 — Ubiquitous.** The system shall append all the records of one board write with
  one open and one write call on the history file.
  - Threshold: a spy on `open` and on the file's `write`: `routes.week_shift` (4 records) and
    `routes.plan_keep_undo` (3) → 1 open, 1 write each; two processes appending 500
    one-record writes each to one file (`writer.two_processes`: 1,000 records, 0 skipped
    through the every-kind view; a blank line the guard may add when it reads the other
    process's half-written last line is passed over), on windows-latest and on Linux
    (E3-R1-9); 3/3.
  - *NC:* one `history.append` per record: 4 opens: RED. (TC-7136)
- **LLR-5918.2 — Ubiquitous.** The system shall read no record of the history file while
  appending, reading at most its last byte.
  - Threshold: a spy on the file's reads during the 3 writes of TC-7136: total bytes read ≤ 1
    per write; `history.read` never called; 2/2.
  - *NC:* read the file to check its last line: bytes read = the file's size: RED. (TC-7137)
- **LLR-5918.3 — Unwanted.** If the history file's last byte is not a newline, then the system
  shall begin the append with a newline.
  - Threshold: `writer.newline_guard.after_lines` (the torn line kept, the record whole on its
    own line); 1/1.
  - *NC:* no guard: `nc_without_guard_lines` (both lost in one line): RED. (TC-7138)
- **LLR-5918.4 — Ubiquitous.** The system shall write every line it appends to the history
  file, through the writer or the kept `history.append`, as ASCII-only JSON
  (`json.dumps(…, ensure_ascii=True)`, encoded ASCII) ending in one LF byte.
  - Threshold: `writer.ascii_only` — the task id `t\ud800`, the stage name `QA\ud800` and the
    phase `En\u2028curso` each give one line that is ASCII (`ascii` true), one line under
    `str.splitlines` (`splitlines` 1) and the value back (`reads_back_equal` true);
    `writer.append_wrapper` (`history.append` with a lone surrogate writes `line` and returns
    its record, where the shipped one raises `shipped_raises` out of `inbox._dump_other`);
    every line of `routes` and `moves` ASCII; 5/5 (E3-R1-2, R-E3-B9-7).
  - *NC:* `ensure_ascii=False`: the surrogates raise `nc_ensure_ascii_false`
    (`UnicodeEncodeError`: every record of that write lost) and the phase splits in
    `nc_ensure_ascii_false_splitlines` 2 (the board move's `splitlines()` then cuts it): RED.
    (TC-7139)
- **LLR-5918.5 — Ubiquitous.** The system shall write every stage name and board name as a text
  value: control characters removed, cut to 200 characters, markup characters kept as typed.
  - Threshold: `writer.stage_name_markup_controls.line` (`[bold]QA[/bold] final v2`) and
    `writer.board_name_cut` (10,008 → 200 characters, a 293-byte line); 2/2.
  - *NC:* escape the markup: `\[bold]`: RED. (TC-7140)
- **LLR-5918.6 — Ubiquitous.** The system shall stamp every record of one board write with one
  read of the log's clock, to the second, except a birth, which keeps its task's `created`.
  - Threshold: under a clock that moves one second per call, the 4 records of
    `routes.week_shift` share one `at`; `routes.entry_task` keeps `created` on its birth and
    `now` on its entry; 2/2.
  - *NC:* one clock read per record: 4 distinct `at`: RED. (TC-7141)
- **LLR-5918.7 — Ubiquitous.** The system shall record, for each board object, only the
  differences from that object's own baseline, never from the file read back.
  - Threshold: `routes.two_writers` (process A one date line, process B one blocked line, the
    two in order, no line of the other's change); 1/1.
  - *NC:* diff against the file on disk: process B also records A's due change reversed: RED.
    (TC-7142)

### 4.10 The file's bound (HLR-5919)

- **LLR-5919.1 — Unwanted.** If appending a board write's records would make the history file
  larger than 33,554,432 bytes, or the file is a stopped log, then the system shall append none
  of them and note the failure as `history.jsonl is full (32 MiB): this change was not logged —
  rename the file to start a new log. The board is saved.`
  - Threshold: `writer.cap` (a 142-byte record fits at `fits_at` and the file reaches exactly
    33,554,432 bytes; the next is refused with `one_more`, the size stays, `refusal_counted` 1);
    `writer.cap.stop` (a 2-record batch refused, then a 1-record batch that fits by size
    (`smaller_fits_by_size` true) refused too, ten more refused: `refusals_counted` 12 and
    `size_after` equal to `size_before`); after the owner renames the file the next append
    writes 1 line (`after_rename_lines`), and `HISTORY_ERROR` reads null while `LAST_FAILURE`
    keeps the full message; 4/4; the board write succeeds every time (E3-R1-3, R-E1-B9-4,
    R-E3-B9-8).
  - *NC:* `>=` for `>`: the fitting append is refused: RED; no stop: the smaller batch lands
    after a refused one and the log resumes with a silent gap: RED; the refusal not counted: no
    notice ever says the log stopped: RED. (TC-7143)
- **LLR-5919.2 — Ubiquitous.** The system shall never rotate, truncate, rewrite or delete the
  history file outside the board move's rewrite of the source (HLR-2206).
  - Threshold: after a refused append at the cap and 10 more board writes, the history file's
    size and its first and last 4,096 bytes are unchanged and the folder holds no new file; 1/1.
  - *NC:* rotate at the cap to `history-<date>.jsonl`: a second file appears: RED. (TC-7144)
  - The bound holds `bound.years_to_cap` (9.5) years at `bound.records_per_working_day` (100)
    records per working day of `bound.avg_line_bytes` (141.5) bytes, measured on the ASCII
    lines (an accented letter costs 6 bytes instead of 2).

### 4.11 The reader never fails (HLR-5920)

- **LLR-5920.1 — Unwanted.** If the history file is missing, then the system shall return no
  record and 0 skipped.
  - Threshold: `reader_hostile.missing.proposed` `[[], 0]`, both views; 2/2.
  - *NC:* count a missing file as one skipped: RED. (TC-7145)
- **LLR-5920.2 — Unwanted.** If the history file cannot be opened or read, then the system
  shall return the records read before the failure and 1 skipped.
  - Threshold: `reader_hostile.directory_at_path.proposed` `[[], 1]`; 1/1, both views.
  - *NC:* the shipped reader: `IsADirectoryError` raised (`…shipped.raises`): RED. (TC-7146)
- **LLR-5920.3 — Unwanted.** If a line is not valid UTF-8, then the system shall skip it, count
  it and read the lines after it.
  - Threshold: `reader_hostile.per_line.non_utf8` `[0, 1]` in both views; in the all-lines file
    (`reader_hostile.all`) the lines after it are read; 2/2.
  - *NC:* the shipped text-mode read: `UnicodeDecodeError` (and the flow view, unguarded,
    crashes): RED. (TC-7147)
- **LLR-5920.4 — Unwanted.** If a line is longer than 65,536 bytes, then the system shall skip
  it and count it.
  - Threshold: `reader_hostile.per_line.long_line` `[0, 1]` (70,000 characters); 1/1.
  - *NC:* no line bound: the shipped reader returns it (`…shipped.records` 1): RED. (TC-7148)
- **LLR-5920.5 — Unwanted.** If a line is not JSON, nests deeper than the parser allows, or is
  not a JSON object, then the system shall skip it and count it.
  - Threshold: `reader_hostile.per_line.not_json`, `deep`, `not_object` each `[0, 1]`; 3/3.
  - *NC:* the shipped reader on `deep`: `RecursionError`: RED. (TC-7149)
- **LLR-5920.6 — Unwanted.** If the history file is larger than 67,108,864 bytes, then the
  system shall read the whole lines within its first 67,108,864 bytes and count the rest as one
  skipped line.
  - Threshold: `reader_hostile.over_read_max` (`lines_in_file` 828,514: `records` 828,504,
    `skipped` 1); 1/1.
  - *NC:* read the file whole: 828,514 records and 0 skipped: RED. (TC-7150)
- **LLR-5920.7 — Ubiquitous.** The system shall pass over a blank line without counting it.
  - Threshold: `reader_hostile.per_line.blank` `[0, 0]` both views; `crlf_legacy` `[1, 0]`;
    2/2.
  - *NC:* count blank lines: `[0, 1]`: RED. (TC-7151)

### 4.12 The existing readers (HLR-5921)

- **LLR-5921.1 — Ubiquitous.** The system shall return from `history.read(board_path)` exactly
  the lines today's reader accepts — a dict whose `task` and `to` and `at` are text and whose
  `from` is null or text — as parsed, in file order.
  - Threshold: `reader_mixed.legacy.records` (2 records, 0 skipped over the 17 lines of
    `reader_mixed.lines`); the shipped
    `tests/test_history.py::test_read_skips_malformed_lines_and_counts_them` (2 records, 2
    skipped) green; 2/2.
  - *NC:* normalise the records (add `kind`): the flow view's dicts differ: RED. (TC-7152)
- **LLR-5921.2 — Ubiquitous.** The system shall pass over, unparsed and uncounted, every line
  that begins with `{"kind":` when read with no option.
  - Threshold: `reader_hostile.per_line.unknown_kind`, `kind_bad_type`, `kind_torn` each
    `[0, 0]` in the legacy view; 3/3.
  - *NC:* parse and judge them by today's shape: `reader_mixed.shipped` (4 wrong records): RED.
    (TC-7153)
- **LLR-5921.3 — Ubiquitous.** The system shall draw the flow view, its legend rows and the
  added list over a history file holding kind lines exactly as over the same file without them.
  - Threshold: `existing_readers.flow_identical` true (`render_flow` at 68 columns on the
    fixture); the legend rows of `flow` and the `N` list rows equal; 3/3.
  - *NC:* the shipped reader: `existing_readers.flow_shipped_reader_on_mixed_differs` true: RED.
    (TC-7154)

### 4.13 Every kind (HLR-5922)

- **LLR-5922.1 — Event.** When the history is read with `every_kind=True`, the system shall
  return each valid record as an every-kind record (§1): a fresh dict with exactly its kind's
  keys in order, `undo` only as `true` before `at`, a legacy line as `{"kind": "phase", "task",
  "project": null, "from", "to", "at"}`, a project move's `board` record with `task` null, a
  stage value with exactly its five keys.
  - Threshold: `reader_shapes.by_name` (23 lines, all 14 kinds: each `every_kind` record equal,
    keys and order included; `every_kind_skipped` 0); `reader_mixed.every_kind.kinds` (17
    records, 0 skipped), `first`, `undo_phase`; `reader_hostile.markup_kept` (`[red]QA[/red]`,
    as stored); `reader_hostile.stage_extra_key_returned_keys` (the five keys, the line's
    `owner` dropped); 6/6.
  - *NC:* return legacy lines without `kind`: R2 cannot dispatch on `kind`: RED; return the
    stored stage dict: `owner` reaches R2: RED. (TC-7155)
- **LLR-5922.2 — Unwanted.** If a record's `kind` is not one of the fourteen kinds, then the
  system shall skip it and count it in the every-kind view.
  - Threshold: `reader_hostile.per_line.unknown_kind.every_kind` `[0, 1]`; 1/1.
  - *NC:* return unknown kinds: `[1, 0]`: RED. (TC-7156)
- **LLR-5922.3 — Unwanted.** If a record lacks a key of its kind or holds a value the record
  table does not allow (an id that is not recordable, a day that is not canonical, a text over
  200 characters, a flag that is not a boolean, an `undo` other than `true`, a status outside
  `models.PROJECT_STATUSES`, a `phase` kind line without `undo: true`), then the system shall
  skip it and count it in the every-kind view.
  - Threshold: `reader_hostile.per_line.kind_bad_type`, `kind_long_id`, `kind_undo_false`,
    `kind_torn`, `kind_status_unknown`, `kind_project_date_word`, `kind_phase_without_undo`
    each `[0, 1]` in the every-kind view; 7/7.
  - *NC:* check types only: `kind_long_id` returned: RED. (TC-7157)
- **LLR-5922.4 — Unwanted.** If a record's `at` does not read as a time with no zone, then the
  system shall skip it and count it in the every-kind view.
  - Threshold: `reader_hostile.per_line.kind_aware_at.every_kind` `[0, 1]`; 1/1.
  - *NC:* accept a zone: `[1, 0]`: RED. (TC-7158)

### 4.14 The failure notice (HLR-5923)

- **LLR-5923.1 — Event.** When the view is repainted after the failure count rose since the
  previous repaint, the system shall show one warning notice titled `Transition log` with the
  last failure text (`history.LAST_FAILURE`) and markup off, unless that text is the last one
  this app showed.
  - Threshold: AT-A3 (`]` with a directory at the path: 1 notice); `P` → `e` (a stage renamed)
    with a directory at the path: 1 notice; `notice.failure_then_success` (board A's history a
    directory, a write on A, then a write on B, then one repaint: 1 notice naming A, though
    `HISTORY_ERROR` reads null); `notice.eleven_refusals_one_session` (a refusal at the cap and
    ten more: 1 notice, `constants.full_message`); `notice.next_session` (a new launch: its
    first refusal says it again, 1 notice: "once" is once per app session); 5/5.
  - *NC:* the shipped seats (after `]` and the editor only): the project form's failure shows
    no notice: RED; the shipped `HISTORY_ERROR` as the text: `failure_then_success` shows 0
    (`nc_shipped_gate_notices`): RED. (TC-7159)
- **LLR-5923.2 — Unwanted.** If the failure text was set before this app started, then the
  system shall show no notice for it.
  - Threshold: a failure noted (both failure texts set, the count raised) before the app is
    built, then a repaint and a board switch (`B`): 0 notices (`notice.before_the_app`); 1/1.
  - *NC:* gate on the text alone: the stale text shows at the first repaint and again after the
    switch: RED. (TC-7160)

### 4.15 Privacy (HLR-5924)

- **LLR-5924.1 — Ubiquitous.** The system shall keep the log's module free of any network,
  socket, HTTP, process or subprocess import, writing no file but the history file beside its
  board.
  - Threshold: the import table of `taskboard/history.py` (AST) ⊆ {`json`, `os`, `re`,
    `datetime`, `pathlib`, `__future__`, `msvcrt`, `time`, `taskboard.models`,
    `taskboard.entries`} (`msvcrt`, `time` added for Windows cross-process append locking,
    R-CI-B9-1, CI run 50834369625); a run of every route writes only `history.jsonl` and the
    board files under `tmp_path`; 2/2.
  - *NC:* `import urllib.request`: RED. (TC-7161)
- **LLR-5924.2 — Ubiquitous.** The system shall write no task title, notes, URL, image name,
  entry text, owner or stakeholder into a record.
  - Threshold: `privacy.found` `[]` over the 15 planted strings of `privacy.planted` in the
    `privacy.lines_searched` (63) lines of `routes`, each line decoded (`json.loads`) before the
    search and every text in it searched, keys and nested values included (R-E3-B9-7: the
    writer escapes every non-ASCII character, so a raw search would miss `Escrib\u00ed a
    soporte`); 1/1.
  - *NC:* `entry_added` with `text`: the decoded search finds `Escribí a soporte`
    (`privacy.nc_entry_text.decoded_search_finds`), where the raw search does not
    (`raw_search_finds` false): RED. (TC-7162)

### 4.16 Cost (HLR-5925)

- **LLR-5925.1 — Ubiquitous.** The system shall build the records of one board write of the
  large board within 25 ms (best of 3).
  - Threshold: `performance.threshold_record_ms` 25, for one due change and for one entry
    added to a project of 200 entries; 2/2 (reference timings in `e1-notes.md`, check 1).
  - *NC:* re-read every project through its readers at each write (the script's first
    prototype, over 100 ms): RED. (TC-7163)
- **LLR-5925.2 — Ubiquitous.** The system shall take the large board's baseline within 25 ms
  (best of 3).
  - Threshold: `performance.threshold_baseline_ms` 25; 1/1.
  - *NC:* normalise every stage and entry in the baseline (the script's second prototype, over
    100 ms): RED. (TC-7164)
- **LLR-5925.3 — Ubiquitous.** The system shall read the one-year file within 100 ms with no
  option and within 800 ms with `every_kind=True` (best of 3).
  - Threshold: `performance.threshold_legacy_read_ms` 100 and
    `threshold_every_kind_read_ms` 800; 2/2.
  - *NC:* open the file again for each line (quadratic I/O over 25,000 lines): RED. (TC-7165)
- **LLR-5925.4 — Event.** When the history is read with no option and the file is unchanged
  since the previous such read of the same path, the system shall return a new list of that
  read's records without opening the file.
  - Threshold: `existing_readers.opens_per_paint` — one paint of the flow view and its legend
    (`render_flow`, `legend_entries("flow", …)`) opens the history `first_paint` 1 time; a
    repaint over the unchanged file `unchanged_repaint` 0; after an append `after_an_append`
    1; the records equal a fresh read (`records_equal_a_fresh_read` true); 4/4 (E3-R1-5, ruled
    fixed). The every-kind view is always read from the file.
  - *NC:* no reuse: the shipped `shipped_reads_per_paint` 2 opens per paint and 1 on the
    unchanged repaint: RED. (TC-7168)

## 5. Exact texts

| Where | Text |
|---|---|
| failure text, the cap | `history.jsonl is full (32 MiB): this change was not logged — rename the file to start a new log. The board is saved.` (`constants.full_message`) |
| failure text, any other error | `<exception type>: <message>` (shipped format, e.g. `IsADirectoryError: [Errno 21] Is a directory: '<path>'`) |
| notice title | `Transition log` (`constants.notice_title`, shipped) |

Both failure texts hold the same text when a failure is noted; `HISTORY_ERROR` reads None after
a successful append, `LAST_FAILURE` keeps it. The notice is a warning, markup off, its body
`LAST_FAILURE` exactly.

## 6. Slice — functions to change or add (26 in 4 files: 9 + 11 + 4 + 2)

| # | File | Function | New/changed | Requirements |
|---|---|---|---|---|
| 1 | `taskboard/history.py` | `now()` | NEW — the log's clock | LLR-5918.6 |
| 2 | `taskboard/history.py` | `snapshot(board)` | NEW — the tracked state as raw keys (the project's start, due and status included); never raises: an empty state and the failure noted | LLR-5910.5, 5911.7, 5913.4, 5913.5, 5913.6, 5917.3, 5925.2 |
| 3 | `taskboard/history.py` | `changes(before, after)` | NEW — the records between two states, read only where keys differ | LLR-5910.4, 5911.1–.8, 5913.1–.6, 5914.1–.2, 5925.1 |
| 4 | `taskboard/history.py` | `deleted(task, back=False)` | NEW — a `deleted` record | LLR-5912.3, 5916.3, 5916.4 |
| 5 | `taskboard/history.py` | `rephase(baseline, moves)` | NEW — the baseline follows a phase rename or deletion; never raises | LLR-5911.9, 5917.3 |
| 6 | `taskboard/history.py` | `append_records(board_path, records, undo=False)` | NEW — the writer: ASCII lines, the cap and the stopped logs | LLR-5910.1–.3, 5916.1–.2, 5917.3, 5917.5, 5918.1–.6, 5919.1–.2, 5924.1 |
| 7 | `taskboard/history.py` | `note_failure(text)` | NEW — the one seat of every refusal and failure: both texts, the count | LLR-5917.3, 5919.1, 5923.1 |
| 8 | `taskboard/history.py` | `append(board_path, record, at=None)` | CHANGED — a thin wrapper over the writer (signature and return value kept) | LLR-5918.4, 5919.1 |
| 9 | `taskboard/history.py` | `read(board_path, every_kind=False)` | CHANGED — two views, total, bounded; an unchanged file reused by the legacy view; every-kind records in the pinned shapes | LLR-5920.1–.7, 5921.1–.2, 5922.1–.4, 5925.3, 5925.4 |
| 10 | `taskboard/models.py` | `Board.__init__` | CHANGED — the baseline, the queue | LLR-5917.3, 5917.4, 5918.7 |
| 11 | `taskboard/models.py` | `Board.load` | CHANGED — the baseline after the phase spelling | LLR-5911.1, 5917.3 |
| 12 | `taskboard/models.py` | `Board.save` | CHANGED — records after the write | LLR-5917.1–.5 |
| 13 | `taskboard/models.py` | `Board.save_atomic` | CHANGED — the same | LLR-5917.1–.5 |
| 14 | `taskboard/models.py` | `Board._log_write()` | NEW — the hook both writes call | LLR-5917.1–.4 |
| 15 | `taskboard/models.py` | `Board.log_next(records=(), undo=False)` | NEW — what the next write also carries | LLR-5912.1, 5912.3, 5916.1, 5916.3–.4 |
| 16 | `taskboard/models.py` | `Board.set_task_phase` | CHANGED — no append | LLR-5911.1, 5917.1 |
| 17 | `taskboard/models.py` | `Board.add_task` | CHANGED — the birth queued, written after | LLR-5912.1–.2 |
| 18 | `taskboard/models.py` | `Board.delete_task` | CHANGED — the deletion queued | LLR-5912.3 |
| 19 | `taskboard/models.py` | `Board.rename_phase` | CHANGED — the baseline follows | LLR-5911.9 |
| 20 | `taskboard/models.py` | `Board.delete_phase` | CHANGED — the baseline follows | LLR-5911.9 |
| 21 | `taskboard/app.py` | `TaskboardApp.__init__` | CHANGED — the failure count seen | LLR-5923.2 |
| 22 | `taskboard/app.py` | `TaskboardApp._warn_history_error` | CHANGED — gated by the count; shows `LAST_FAILURE` | LLR-5923.1–.2 |
| 23 | `taskboard/app.py` | `TaskboardApp.refresh_view` | CHANGED — the one notice seat | LLR-5923.1 |
| 24 | `taskboard/app.py` | `TaskboardApp.action_undo` | CHANGED — `log_next(undo)` at each branch's write; the deletions and put-back queued | LLR-5916.1–.4 |
| 25 | `taskboard/boards.py` | `move_project`, `move_task` | CHANGED — the board record; the project's kind lines (I-R1-1, E3-R1-7) | LLR-5915.1–.3 |

Callers kept unchanged and relied on: `app.action_phase_move`, `_on_task_edited`,
`_commit_when`, `action_due_bump`, `_week_shift`, `_apply_cascade`, `action_milestone_toggle`,
`action_toggle_blocked`, `action_stage_move`, `_commit_entry`, `_commit_add_strip`,
`_on_task_added`, `_create_and_link`, `_on_delete`, `keep_plan`, `_on_template_picked`;
`modals.ProjectPicker._on_edited`, `_on_delete`, `PhaseEditor`; `inbox._dump_open`,
`_dump_other` (its own birth via the kept `history.append`), `_append_open`, `_append_other`;
`lens.LensBoard.save`/`save_atomic`/`add_task`/`delete_task` (delegating); `views.render_flow`,
`views.added_rows` and the flow legend `views.legend_entries` (the legacy view);
`team_sync.apply_config_to_board` and `app._run_team_sync` (their in-memory changes of a shared
project reach the log at the owner's next board write, LLR-5913.5). `history.append` keeps its
signature and return value for `inbox._dump_other` and the test fixtures
(`tests/test_history.py`, `tests/kg_board.py`), now a thin wrapper over the writer
(LLR-5918.4).

## 7. Findings on the canon (fixed in place; rulings in `e1-notes.md`)

- **F-1 — LLR-5719.4** says the birth line `Board.add_task` appended before a failed save stays.
  With R1 the birth is written after the write (LLR-5912.2). Amended: "…; no birth line is
  written: the birth is written only after the board write succeeds (LLR-5912.2)." The shipped
  TC-6375 `task` arm ("exactly one birth line") becomes "no birth line" in E4.
- **F-2 — LLR-5848.3** ("write the open board's file exactly once, atomically, and write no
  other file"). The keep now records its stages (LLR-5913.1). Amended: "…, append its records to
  its `history.jsonl` in one write (LLR-5918.1), and write no other file." TC-6849's spy gains
  `history.append_records` in E4.
- **F-3 — HLR-2206 / LLR-2206.1** ("move its tasks' lines of the source's history.jsonl";
  "a record matched only when its task is text"). Amended by LLR-5915.1–.3 (I-R1-1 accepted,
  R-E1-B9-2): the project's kind lines follow it, with or without a task (E3-R1-7), and one
  `board` record closes the target's lines. TC-2206's exact target lines gain the `board` line
  in E4.
- **F-4 — the shipped `history.read` can raise** (`UnicodeDecodeError`, `RecursionError`,
  `IsADirectoryError`: `reader_hostile.per_line.*.shipped.raises`) though its module promises
  it never does; `views.render_flow` and the flow legend call it unguarded, so one stray byte in
  `history.jsonl` crashes the flow view today. No canon row covered the reader; LLR-5920.1–.7
  do now. LLR-4304.12 (the added list's guard) stays as defence in depth.
- **F-5 — the shipped writers run before the save**: `Board.set_task_phase` appends before its
  caller saves and `Board.add_task` before its own save (`shipped.*` true). No canon row states
  the order; LLR-5917.1 does now.
- **F-6 — the shipped `history.append` raises on a lone surrogate** (`UnicodeEncodeError`,
  `writer.append_wrapper.shipped_raises`): it writes `ensure_ascii=False` text and catches only
  `OSError`, so a task id or phase holding a lone surrogate (a hand-edited board, a teammate's
  `team.json`) raises out of `inbox._dump_other` after the other board was saved. No canon row
  covered it; LLR-5918.4 does now (E3-R1-2).

## 8. Requirement count

16 HLR + 69 LLR = 85.
- E1: 82 (16 + 66), two over the ~80 bound, accepted by R-E1-B9-2.
- E3: +2 for the `status` and `project_date` kinds (LLR-5913.5, .6), 84 accepted by
  R-E3-B9-6; +1 for the MINOR ruled "fixed" in `00-e3-rulings.md` (the flow view reads an
  unchanged file once, LLR-5925.4), which no existing requirement could carry with one
  `shall`. The other E3 corrections are amendments of existing rows (E3-R1-6 folded into
  LLR-5917.3, the stop into LLR-5919.1, the wrapper into LLR-5918.4).
- If the conductor wants a split, the seam is still I-R1-1's group: HLR-5915 and
  LLR-5915.1–.3 (4 requirements, all in `boards.py`), which no other requirement depends on;
  R1 would keep 81.
