# Requirements — taskboard — incR1, the action log (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R1, US-5902, US-5903); pinned
interfaces: `.dev-flow/2026-12-18-batch-02/interfaces.md` §R1→R2 (changes proposed in
`e1-notes.md` as I-R1-1..I-R1-5, never made here). Base `489c32c` (`taskboard/` identical to
`6c7221d`, main with batch 8).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5902, US-5903, HLR-5910..HLR-5925, LLR-5910.1..LLR-5925.3, AT-5910..AT-5925,
>   TC-7100..TC-7165.
> - Every record line, date, size, count and exact message in this file is read from
>   `incR1/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the worktree root; the script forces a
>   throwaway HOME before importing `taskboard`, mirrors the rules below over real
>   `models.Board` objects mutated as each named handler mutates them, imports the shipped
>   `models.parse_iso`, `models.strip_controls`, `models.normalise_stage_id`,
>   `models.normalise_stages`, `models.set_milestone`, `models.apply_project_stages`,
>   `Board.rename_phase`/`delete_phase`, `entries.project_entries`, `history.read` and
>   `views.render_flow`; it writes nothing but `examples.json` and throwaway files under a temp
>   folder). Each threshold names its `examples.json` key; none is typed by hand.
> - TODAY is Friday 2026-12-18 (`today`); the log's clock reads `now` (2026-12-18T10:30:00) and a
>   task added in the examples carries `created` (2026-12-18T10:29:59).
> - The rulings this file applies are proposed in `e1-notes.md` as R-E1-R1-1..R-E1-R1-14.

## 1. Scope

**In:**
- `taskboard/history.py`: the record kinds and their exact keys; the tracked state of a board
  and the records between two states; the writer (one append per board write, line-safe,
  bounded values, the newline guard, the 32 MiB cap, the log's clock); the reader's two views
  (today's phase records for the existing readers; every kind, validated, for R2); damaged and
  hostile lines skipped and counted; the failure text and the failure count.
- `taskboard/models.py`: the recording hook — the baseline taken when a board is built or
  loaded, the records written by `Board.save`/`Board.save_atomic` after the file write
  returned, the explicit records `Board.log_next` queues for the next write (births, deletions,
  an undo's flag); `add_task` writes its birth after its write; `delete_task` writes its
  deletion; `set_task_phase` no longer writes before the caller's save; a phase rename or
  deletion moves the baseline with it.
- `taskboard/app.py`: `u` marks its write an undo and queues the deletions and the put-back it
  makes; the failure notice at the repaint, gated by the failure count.
- `taskboard/boards.py` (proposed, I-R1-1, in place of `entries.py`, which needs no change):
  the `board` record of a project or task move, and the project's own lines that follow it.
- Every route that changes a tracked value, wherever its handler lives (§3 HLR-5911..5916):
  `[`/`]`, the task editor, `d` (when strip), `+`/`-`, `w`/`W` (week shift) and the cascade, `M`, `b`,
  `<`/`>`, the capture filing (dump and append, open board or another), `P` → `e` (the project
  form: stages and the tasks it clears), `P` → `d` (a project deleted, its tasks to the Inbox),
  the Plan's `ctrl+s` keep, `E` (roadblock, note, task, follow-up, resolve), `del` (delete), `u`
  (every undo branch), `O` and `P` → `m` (moves between boards).
- Hostile input: the history file (size, line length, encoding, nesting, shape, unknown kinds,
  zone-aware times, a directory at its path); board values (ids too long or not text, repeated
  ids, dates that do not read, markup, control characters, line separators, huge names).

**Not in:**
- Fields outside the tracked set (R-E1-R1-4): title, notes, priority, pin, archive, milestone
  flag, links, URLs, images, `created`, `phase_changed`, a project's own fields (name, colour,
  status, dates, archive, presentation), the board's settings and phases (Q-R1-1 asks about the
  project's dates).
- Births for a template insert or a plan keep (as today, R-E1-R1-5) and a record of the
  capture's `alt+u` dump undo (its board write is `inbox.py`'s; the birth line stays; R-E1-R1-13).
- The postmortem compilation (R2), its screen and HTML section (R3); any change to `views.py`,
  `modals.py`, `inbox.py`, `lens.py`, `entries.py`, `keymap.py`; no new key, legend row or
  palette entry (R1 adds no command, so the owner's standing rule on `?` and `ctrl+p` has
  nothing to update).

**Definitions.**
- *Board write*: a call of `Board.save` or `Board.save_atomic` on any board object — the open
  board, a board loaded by the capture view or the move, a lens delegating to the open board —
  that returns without raising.
- *History file*: `history.jsonl` beside the board file (`history.history_path`).
- *Legacy line*: today's phase record, `{"task": <id>, "from": <phase> | null, "to": <phase>,
  "at": <time>}`, no other key; `from` null marks a birth.
- *Kind line*: a record whose first key is `kind`, one of the twelve kinds of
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
  | `stage_added` | kind, project, stage, from, to | null → `{name, start, end, state, solo}` |
  | `stage_removed` | kind, project, stage, from, to | `{name, start, end, state, solo}` → null |
  | `stage_changed` | kind, project, stage, field (`name`/`start`/`end`/`state`/`solo`), from, to | the field's value |
  | `entry_added` | kind, project, stage, entry, parent, from, to | null → entry kind |
  | `entry_removed` | kind, project, stage, entry, parent, from, to | entry kind → null |

  A task-level record's `project` is the task's project after the change (null for the Inbox).
- *Time*: `YYYY-MM-DDTHH:MM:SS`, local time, no zone (today's `at`).
- *Recordable id*: a `str` of 1 to 64 characters, none of them a C0 control (tab and newline
  included), DEL or a C1 control (`constants.id_max`).
- *Day value*: a stored date read by the shipped `models.parse_iso`, written as its canonical
  `YYYY-MM-DD`; a value that does not read is null.
- *Text value*: a stage name or board name after `models.strip_controls`, cut to 200 characters
  (`constants.text_max`); markup characters kept as typed.
- *Tracked state*: per task holding a recordable id (the first task holding it), its project,
  phase, start, due, blocked flag and stage as stored; per project holding a recordable id (the
  first), its stored stages and entries. A task's values are read as day values, recordable ids
  and `models.normalise_stage_id`; a project's stages through the shipped stage reader
  (`models.normalise_stages`: id, name, start, end, state, solo; `closed` is not tracked) and
  its entries through the shipped entry reader (`entries.project_entries`: id, kind, stage,
  parent).
- *Baseline*: a board object's tracked state when it was built or loaded, then after each of its
  successful board writes.
- *Failure text*: `history.HISTORY_ERROR` — `<exception type>: <message>` (the shipped format),
  or the full message `constants.full_message`; None after a successful append.
- *Failure count*: `history.FAILURES`, an integer raised by one at each failed append.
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

### HLR-5913 — stage changes
- **Traceability:** US-5902 (stage changes, the Plan's keep) · US-5904 (planned against actual,
  R2) · LLR-5848.3 (amended, F-2).
- **Statement:** The system shall record, at each board write, every stage added, removed or
  changed (name, start, end, state, solo) in a project held at the baseline and now, as the
  stage reader reads them.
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

### HLR-5915 — moves between boards (I-R1-1)
- **Traceability:** US-5902 (reassignments of board) · HLR-2206, LLR-2206.1 (amended, F-3) ·
  the hotfix 2026-11-05 task move.
- **Statement:** The system shall record a project or task move in the target board's history
  as one `board` record after the moved lines, and move with a project every line of the
  source's history that belongs to the project and to no task.
- **Validation:** `test` — `boards.move_project`/`move_task` under `tmp_path`.
- **Numeric pass threshold:** all LLR-5915.n thresholds.
- **Acceptance test(s):** AT-5915.
- **Negative control:** keep the shipped task-only matcher: the target holds
  `moves.project_move.nc_task_only_target` (2 lines), not `target_after` (4) → TC-7126 RED.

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
  written, write none for a write that raised, and never let recording raise, change the board
  file or fail the board write.
- **Validation:** `test` — save failures injected, recording failures injected.
- **Numeric pass threshold:** all LLR-5917.n thresholds.
- **Acceptance test(s):** AT-5917.
- **Negative control:** let a recording error propagate: a `ValueError` in building the records
  raises out of `Board.save` → TC-7133 RED.

### HLR-5918 — the writer
- **Traceability:** US-5903 · the brief (one append per action, no read on the write path,
  hostile values, the clock, two writers) · R-E1-R1-9, R-E1-R1-11.
- **Statement:** The system shall append all the records of one board write with one open and
  one write of the history file, reading none of its records, each record on exactly one line,
  each value bounded, stamped by one read of the log's clock.
- **Validation:** `test` — spies on `open`, the file's bytes, a frozen clock.
- **Numeric pass threshold:** all LLR-5918.n thresholds.
- **Acceptance test(s):** AT-5918.
- **Negative control:** append each record with its own `open` (the shipped `history.append` per
  record): `routes.week_shift` opens the file 4 times → TC-7136 RED.

### HLR-5919 — the file's bound
- **Traceability:** US-5903 ("stays readable when it is large") · the brief (size cap, rotation
  or not) · R-E1-R1-7.
- **Statement:** The system shall keep the history file at or under 32 MiB, refusing with the
  full message an append that would pass it and never rotating or cutting the file.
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
- **Traceability:** US-5904 (R2's input) · interfaces §R1→R2 · I-R1-2.
- **Statement:** The system shall give `history.read(board_path, every_kind=True)` every valid
  record of every kind with exactly its kind's keys, legacy lines as `phase` records, and skip
  and count every record whose keys or values break the record table.
- **Validation:** `test`.
- **Numeric pass threshold:** all LLR-5922.n thresholds.
- **Acceptance test(s):** AT-5922.
- **Negative control:** accept a record with a zone-aware `at`: R2's comparison of a naive and
  an aware time raises `TypeError` → TC-7158 RED.

### HLR-5923 — the failure notice
- **Traceability:** US-5903 · the shipped `_warn_history_error` (title `Transition log`) ·
  AT-A3 (`tests/test_history.py`, kept) · R-E1-R1-10.
- **Statement:** The system shall tell the owner once, at the repaint after a history write
  failed, with the failure text, and never show a failure counted before the app started.
- **Validation:** `test` — pilot.
- **Numeric pass threshold:** all LLR-5923.n thresholds.
- **Acceptance test(s):** AT-5923.
- **Negative control:** warn only after `]` (the shipped seats): the project form's failed
  append is never said → TC-7159 RED.

### HLR-5924 — nothing leaves the machine
- **Traceability:** US-5903 ("nothing is ever sent anywhere").
- **Statement:** The system shall keep the log in the history file beside the board, write no
  free text of the owner's into it, and open no network connection or process.
- **Validation:** `inspection` (imports) + `test` (planted strings).
- **Numeric pass threshold:** all LLR-5924.n thresholds.
- **Acceptance test(s):** AT-5924.
- **Negative control:** write the entry's text in `entry_added`: `privacy.found` holds
  `Escribí a soporte` → TC-7162 RED.

### HLR-5925 — the log costs little
- **Traceability:** US-5903 · the brief (one append per action, no read on the write path).
- **Statement:** The system shall build a write's records, take a baseline and read the
  one-year file within the thresholds of LLR-5925.1..3.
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
    (with the two exceptions stated); 12/12 kinds seen (`reader_mixed.every_kind.kinds` ∪
    `routes`).
  - *NC:* write `undo: false` on ordinary records: the keys differ: RED. (TC-7101)
- **LLR-5910.3 — Ubiquitous.** The system shall write a phase change that no undo made, and a
  task's birth, as a legacy line with exactly the keys `task`, `from`, `to`, `at`.
  - Threshold: `routes.phase_move.lines`, `routes.add_strip.lines`, `routes.capture_dump.lines`,
    `routes.editor_three_fields.lines[0]`, `routes.entry_task.lines[0]`; 5/5; the shipped
    `tests/test_task_created.py::test_TC_4305…` exact-dict check stays green.
  - *NC:* add `project` to the legacy line: TC-4305's exact dict differs: RED. (TC-7102)
- **LLR-5910.4 — Ubiquitous.** The system shall order one write's records as: the queued
  records in the order queued; then, per task in board order, its phase, start, due, blocked,
  project and stage records; then, per project in board order, its removed, added and changed
  stages (fields name, start, end, state, solo) and its added and removed entries.
  - Threshold: `routes.week_shift`, `routes.editor_three_fields`, `routes.project_form`,
    `routes.plan_keep_undo`, `routes.entry_task`, `routes.entry_task_undo` line for line; 6/6.
  - *NC:* projects before tasks: `routes.project_form` line 1 moves to the end: RED. (TC-7103)
- **LLR-5910.5 — Ubiquitous.** The system shall record no change of a field outside the tracked
  set (a task's phase, start, due, blocked flag, project and stage; a project's stages and
  entries).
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
  - Threshold: `routes.when_strip` (1 line), `routes.due_bump_cascade` (3),
    `routes.week_shift` (4), `routes.milestone` (1), `routes.editor_three_fields.lines[1]`;
    5/5 routes, through `_commit_when`, `action_due_bump`, `action_week_later`,
    `action_milestone_toggle`, `_on_task_edited`.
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
  board holds the same id, then the system shall write no record of that task's changes.
  - Threshold: the 65-character id's due change writes nothing
    (`writer.hostile_ids_dates.long_id_task_due_change`); `duplicate_id_second_holder` `[]` and
    `duplicate_id_first_holder` one line; 3/3.
  - *NC:* key by id, last holder wins: the twin's change is recorded under `t-api`: RED.
    (TC-7111)
- **LLR-5911.8 — Unwanted.** If a task's project is not a recordable id, then the system shall
  record that project as null.
  - Threshold: `writer.hostile_ids_dates.list_project_and_word_due` (a list project:
    `p-acme` → null); 1/1; no raise.
  - *NC:* write the stored list: the line holds `["p-acme"]`: RED. (TC-7112)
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

### 4.4 Stage changes (HLR-5913)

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
  also move every line whose record holds no task (the key absent or null) and whose `project`
  is the moved project's id.
  - Threshold: `moves.project_move.source_after` (2 lines) and `target_after` (4); 2/2; a
    legacy line of another task and a line of another project stay.
  - *NC:* the shipped matcher: `nc_task_only_target`: RED. (TC-7126)

### 4.7 The undo (HLR-5916)

- **LLR-5916.1 — Event.** When `u` undoes a change and its board write succeeds, the system
  shall mark every record of that write `"undo": true`.
  - Threshold: `routes.due_undo`, `routes.phase_undo`, `routes.plan_keep_undo`,
    `routes.entry_task_undo`, `routes.add_strip_undo`, `routes.delete_undo`; 6/6 undo branches
    (cascade, plain, plan, entry, created, plain-deleted).
  - *NC:* the mark left out: no record carries `undo`: RED. (TC-7127)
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
    write carries); 3/3.
  - *NC:* take the baseline on a failed write: `no_rollback_next_write` is `[]`: RED. (TC-7132)
- **LLR-5917.3 — Unwanted.** If building or appending the records raises, then the system shall
  return from the board write without raising, set the failure text to `<exception type>:
  <message>` and raise the failure count by one.
  - Threshold: a directory at the history path (AT-A3's setup) and an injected `ValueError` in
    building the records: `Board.save` returns, the board file holds the change, the failure
    count rose by 1 each; 2/2.
  - *NC:* catch `OSError` only: the `ValueError` propagates: RED. (TC-7133)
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
    `routes.plan_keep_undo` (3) → 1 open, 1 write each; 2/2.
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
- **LLR-5918.4 — Ubiquitous.** The system shall write U+0085, U+2028 and U+2029 as the JSON
  escapes `\u0085`, `\u2028`, `\u2029`, so every record is one line under `str.splitlines`.
  - Threshold: `writer.phase_breaker` (`splitlines` 1, the value read back equal); 2/2.
  - *NC:* `json.dumps(ensure_ascii=False)` alone: `unescaped_splitlines` 2 (the board move's
    `splitlines()` then cuts the record): RED. (TC-7139)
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
  larger than 33,554,432 bytes, then the system shall append none of them and set the failure
  text to `history.jsonl is full (32 MiB): this change was not logged — rename the file to
  start a new log. The board is saved.`
  - Threshold: `writer.cap` (a 142-byte record fits at `fits_at` and the file reaches exactly
    33,554,432 bytes; the next is refused with `one_more` and the size stays); 2/2; the board
    write succeeds both times.
  - *NC:* `>=` for `>`: the fitting append is refused: RED. (TC-7143)
- **LLR-5919.2 — Ubiquitous.** The system shall never rotate, truncate, rewrite or delete the
  history file outside the board move's rewrite of the source (HLR-2206).
  - Threshold: after a refused append at the cap and 10 more board writes, the history file's
    size and its first and last 4,096 bytes are unchanged and the folder holds no new file; 1/1.
  - *NC:* rotate at the cap to `history-<date>.jsonl`: a second file appears: RED. (TC-7144)
  - The bound holds `bound.years_to_cap` (9.5) years at `bound.records_per_working_day` (100)
    records per working day of `bound.avg_line_bytes` (140.9) bytes.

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
  - Threshold: `reader_mixed.legacy.records` (2 records, 0 skipped over the 15 lines of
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
  return every valid record with exactly its kind's keys, a legacy line as `{"kind": "phase",
  "task", "project": null, "from", "to", "at"}`, a project move's `board` record with `task`
  null.
  - Threshold: `reader_mixed.every_kind.kinds` (15 records, 0 skipped), `first`,
    `undo_phase`; `reader_hostile.markup_kept` (`[red]QA[/red]`, as stored); 4/4.
  - *NC:* return legacy lines without `kind`: R2 cannot dispatch on `kind`: RED. (TC-7155)
- **LLR-5922.2 — Unwanted.** If a record's `kind` is not one of the twelve kinds, then the
  system shall skip it and count it in the every-kind view.
  - Threshold: `reader_hostile.per_line.unknown_kind.every_kind` `[0, 1]`; 1/1.
  - *NC:* return unknown kinds: `[1, 0]`: RED. (TC-7156)
- **LLR-5922.3 — Unwanted.** If a record lacks a key of its kind or holds a value the record
  table does not allow (an id that is not recordable, a day that is not canonical, a text over
  200 characters, a flag that is not a boolean, an `undo` other than `true`), then the system
  shall skip it and count it in the every-kind view.
  - Threshold: `reader_hostile.per_line.kind_bad_type`, `kind_long_id`, `kind_undo_false`,
    `kind_torn` each `[0, 1]`; 4/4.
  - *NC:* check types only: `kind_long_id` returned: RED. (TC-7157)
- **LLR-5922.4 — Unwanted.** If a record's `at` does not read as a time with no zone, then the
  system shall skip it and count it in the every-kind view.
  - Threshold: `reader_hostile.per_line.kind_aware_at.every_kind` `[0, 1]`; 1/1.
  - *NC:* accept a zone: `[1, 0]`: RED. (TC-7158)

### 4.14 The failure notice (HLR-5923)

- **LLR-5923.1 — Event.** When the view is repainted after the failure count rose since the
  previous repaint, the system shall show one warning notice titled `Transition log` with the
  failure text and markup off, unless that text is the last one it showed.
  - Threshold: AT-A3 (`]` with a directory at the path: 1 notice); `P` → `e` (a stage renamed)
    with a directory at the path: 1 notice; ten more writes at the cap: still 1 notice with
    `constants.full_message`; 3/3.
  - *NC:* the shipped seats (after `]` and the editor only): the project form's failure shows
    no notice: RED. (TC-7159)
- **LLR-5923.2 — Unwanted.** If the failure text was set before this app started, then the
  system shall show no notice for it.
  - Threshold: `history.HISTORY_ERROR` set and the failure count raised before the app is
    built, then a repaint and a board switch (`B`): 0 notices; 1/1.
  - *NC:* gate on the text alone: the stale text shows at the first repaint and again after the
    switch: RED. (TC-7160)

### 4.15 Privacy (HLR-5924)

- **LLR-5924.1 — Ubiquitous.** The system shall keep the log's module free of any network,
  socket, HTTP, process or subprocess import, writing no file but the history file beside its
  board.
  - Threshold: the import table of `taskboard/history.py` (AST) ⊆ {`json`, `os`, `re`,
    `datetime`, `pathlib`, `__future__`, `taskboard.models`, `taskboard.entries`}; a run of every
    route writes only `history.jsonl` and the board files under `tmp_path`; 2/2.
  - *NC:* `import urllib.request`: RED. (TC-7161)
- **LLR-5924.2 — Ubiquitous.** The system shall write no task title, notes, URL, image name,
  entry text, owner or stakeholder into a record.
  - Threshold: `privacy.found` `[]` over the 15 planted strings of `privacy.planted` in every
    line of `routes`; 1/1.
  - *NC:* `entry_added` with `text`: `found` holds `Escribí a soporte`: RED. (TC-7162)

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

## 5. Exact texts

| Where | Text |
|---|---|
| failure text, the cap | `history.jsonl is full (32 MiB): this change was not logged — rename the file to start a new log. The board is saved.` (`constants.full_message`) |
| failure text, any other error | `<exception type>: <message>` (shipped format, e.g. `IsADirectoryError: [Errno 21] Is a directory: '<path>'`) |
| notice title | `Transition log` (`constants.notice_title`, shipped) |

The notice is a warning, markup off, its body the failure text exactly.

## 6. Slice — functions to change or add (24 in 4 files: 7 + 11 + 4 + 2)

| # | File | Function | New/changed | Requirements |
|---|---|---|---|---|
| 1 | `taskboard/history.py` | `now()` | NEW — the log's clock | LLR-5918.6 |
| 2 | `taskboard/history.py` | `snapshot(board)` | NEW — the tracked state as raw keys | LLR-5910.5, 5911.7, 5913.4, 5925.2 |
| 3 | `taskboard/history.py` | `changes(before, after)` | NEW — the records between two states, read only where keys differ | LLR-5910.4, 5911.1–.8, 5913.1–.4, 5914.1–.2, 5925.1 |
| 4 | `taskboard/history.py` | `deleted(task, back=False)` | NEW — a `deleted` record | LLR-5912.3, 5916.3, 5916.4 |
| 5 | `taskboard/history.py` | `rephase(baseline, moves)` | NEW — the baseline follows a phase rename or deletion | LLR-5911.9 |
| 6 | `taskboard/history.py` | `append_records(board_path, records, undo=False)` | NEW — the writer | LLR-5910.1–.3, 5916.1–.2, 5917.3, 5917.5, 5918.1–.6, 5919.1–.2, 5924.1 |
| 7 | `taskboard/history.py` | `read(board_path, every_kind=False)` | CHANGED — two views, total, bounded | LLR-5920.1–.7, 5921.1–.2, 5922.1–.4, 5925.3 |
| 8 | `taskboard/models.py` | `Board.__init__` | CHANGED — the baseline, the queue | LLR-5917.4, 5918.7 |
| 9 | `taskboard/models.py` | `Board.load` | CHANGED — the baseline after the phase spelling | LLR-5911.1 |
| 10 | `taskboard/models.py` | `Board.save` | CHANGED — records after the write | LLR-5917.1–.5 |
| 11 | `taskboard/models.py` | `Board.save_atomic` | CHANGED — the same | LLR-5917.1–.5 |
| 12 | `taskboard/models.py` | `Board._log_write()` | NEW — the hook both writes call | LLR-5917.1–.4 |
| 13 | `taskboard/models.py` | `Board.log_next(records=(), undo=False)` | NEW — what the next write also carries | LLR-5912.1, 5912.3, 5916.1, 5916.3–.4 |
| 14 | `taskboard/models.py` | `Board.set_task_phase` | CHANGED — no append | LLR-5911.1, 5917.1 |
| 15 | `taskboard/models.py` | `Board.add_task` | CHANGED — the birth queued, written after | LLR-5912.1–.2 |
| 16 | `taskboard/models.py` | `Board.delete_task` | CHANGED — the deletion queued | LLR-5912.3 |
| 17 | `taskboard/models.py` | `Board.rename_phase` | CHANGED — the baseline follows | LLR-5911.9 |
| 18 | `taskboard/models.py` | `Board.delete_phase` | CHANGED — the baseline follows | LLR-5911.9 |
| 19 | `taskboard/app.py` | `TaskboardApp.__init__` | CHANGED — the failure count seen | LLR-5923.2 |
| 20 | `taskboard/app.py` | `TaskboardApp._warn_history_error` | CHANGED — gated by the count | LLR-5923.1–.2 |
| 21 | `taskboard/app.py` | `TaskboardApp.refresh_view` | CHANGED — the one notice seat | LLR-5923.1 |
| 22 | `taskboard/app.py` | `TaskboardApp.action_undo` | CHANGED — `log_next(undo)` at each branch's write; the deletions and put-back queued | LLR-5916.1–.4 |
| 23 | `taskboard/boards.py` | `move_project`, `move_task` | CHANGED — the board record; the project's lines (I-R1-1) | LLR-5915.1–.3 |

Callers kept unchanged and relied on: `app.action_phase_move`, `_on_task_edited`,
`_commit_when`, `action_due_bump`, `_week_shift`, `_apply_cascade`, `action_milestone_toggle`,
`action_toggle_blocked`, `action_stage_move`, `_commit_entry`, `_commit_add_strip`,
`_on_task_added`, `_create_and_link`, `_on_delete`, `keep_plan`, `_on_template_picked`;
`modals.ProjectPicker._on_edited`, `_on_delete`, `PhaseEditor`; `inbox._dump_open`,
`_dump_other` (its own birth via the kept `history.append`), `_append_open`, `_append_other`;
`lens.LensBoard.save`/`save_atomic`/`add_task`/`delete_task` (delegating); `views.render_flow`,
`views.added_rows` and the flow legend (the legacy view). `history.append` is kept unchanged for
`inbox._dump_other` and the test fixtures.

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
  "a record matched only when its task is text"). Amended by LLR-5915.1–.3 if I-R1-1 is
  approved: the project's own lines follow it and one `board` record closes the target's lines.
  TC-2206's exact target lines gain the `board` line in E4.
- **F-4 — the shipped `history.read` can raise** (`UnicodeDecodeError`, `RecursionError`,
  `IsADirectoryError`: `reader_hostile.per_line.*.shipped.raises`) though its module promises
  it never does; `views.render_flow` and the flow legend call it unguarded, so one stray byte in
  `history.jsonl` crashes the flow view today. No canon row covered the reader; LLR-5920.1–.7
  do now. LLR-4304.12 (the added list's guard) stays as defence in depth.
- **F-5 — the shipped writers run before the save**: `Board.set_task_phase` appends before its
  caller saves and `Board.add_task` before its own save (`shipped.*` true). No canon row states
  the order; LLR-5917.1 does now.

## 8. Requirement count

16 HLR + 66 LLR = 82, two over the ~80 bound. If the conductor wants a split, the seam is
I-R1-1's group: HLR-5915 and LLR-5915.1–.3 (4 requirements, all in `boards.py`), which no other
requirement depends on; R1 would keep 78.
