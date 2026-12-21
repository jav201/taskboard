# E1/E2 notes — incR1, the action log (batch 2026-12-18-batch-02)

Author: Claude (Opus 5.5), E1 + E2 for R1. Inputs read: `COMMISSION.md`, `interfaces.md`, the
brief; batch 8's model records (`2026-12-18-batch-01/incP1/*`, `00-e1-rulings.md`); the code in
scope and every caller of the log (`taskboard/history.py`; `models.Board` and its mutations;
`app.py`'s handlers, `action_undo`, `_warn_history_error`, `refresh_view`; `modals.ProjectPicker`,
`PhaseEditor`; `inbox._dump_*`, `_append_*`, `undo_*`; `boards.move_project`, `move_task`;
`lens.LensBoard`; `team_sync.apply_config_to_board`; the readers `views.render_flow`, the flow
legend, `views.added_rows`); the canon rows that name the log; the shipped tests that read or
spy on it.

Deliverables: `01-requirements.md` (16 HLR, 66 LLR, 16 AT, 66 TC), `examples/compute_examples.py`
+ `examples/examples.json`, `graph-baseline-R1.cw.md`, `graph-R1.cw.md`, `02-test-cases-R1.md`
(163 rows), this file. **Amended at E3** (`e3-corrections.md`): 16 HLR, 69 LLR, 69 TC, 193 rows;
the rulings below carry an "E3:" line where the conductor's rulings changed them.

## Proposed rulings

- **R-E1-R1-1 — one recording seat: the board write.** Records are the differences between a
  board object's baseline and its state at each `Board.save`/`save_atomic` that returns, plus the
  records queued for that write. No handler records anything itself. Reasons: (1) several routes
  that change tracked values live in files R1 may not edit — the project form and the project
  delete (`modals.py`), the capture filing and its undo (`inbox.py`), the lens (`lens.py`) — and
  every one of them ends in a board write; (2) "after the board write succeeded, never before"
  then holds by construction (F-5: today it does not); (3) the undo records itself, its
  changes being differences like any other; (4) one append per write. Cost measured (check 1):
  2.8 ms per write on the large board against its 58 ms serialisation.
- **R-E1-R1-2 — phase moves and births keep today's shape.** `{"task", "from", "to", "at"}`, no
  `kind`, no `project` — "phase moves, as today" (US-5902); the shipped exact-dict check
  `test_TC_4305` stays green; the flow view, its legend and the added list keep reading exactly
  their records (LLR-5921.3). Only an undo's phase change is a `phase` kind line, which the
  legacy view passes over, so the flow view never sees an undone move as two moves. R2 maps a
  legacy line's task to its project through the board (I-R1-3).
- **R-E1-R1-3 — births and deletions are queued, not differenced.** The difference compares only
  objects held at the baseline and now. A board move's copies lose and gain tasks (the source
  must not write "deleted", the target must not write a birth), and `inbox._dump_other` writes
  its own birth after its save; so a birth comes from `add_task`, a deletion from `delete_task`,
  and `u`'s bulk removals and put-back are queued by `action_undo`.
- **R-E1-R1-4 — the tracked set.** Tasks: phase, start, due, blocked, project, stage. Projects:
  stages (name, start, end, state, solo; not `closed`, which the state change dates) and entries
  (added, removed: entries are never edited in place). Nothing else (title, notes, priority, pin,
  archive, milestone flag, links, URLs, images, project fields, settings, phases). Reason:
  US-5902's list and US-5904's needs; everything else is noise for the postmortem.
  E3: the project's status, start and due are tracked too (R-E1-B9-3, I-R2-2, R-E3-B9-6), as
  the `status` and `project_date` kinds (LLR-5913.5, .6); a team sync's in-memory change of them
  is recorded at the owner's next write (E3-R1-4, accepted as stated).
- **R-E1-R1-5 — no births for template inserts and plan keeps.** As today: their tasks carry
  `created`, which R2 reads for "added after the start"; the shipped TC-4303 ("the insert still
  writes no history line") stays green.
- **R-E1-R1-6 — a phase rename or deletion records nothing.** As today. The baseline follows
  the tasks the rename or deletion moves (`history.rephase`), so the flow view never sees every
  task of a renamed phase "move" (`routes.phase_rename.nc_without_rule`).
- **R-E1-R1-7 — the bound: 32 MiB, then stop and say so; no rotation.** At the measured mix
  (`bound`: 140.9 bytes per record) and a busy 100 records per working day, the file reaches
  the cap in 9.5 years. Rotation would break the four single-file consumers (the flow view, its
  legend, the added list, the board move's line handover) and race two writers on a rename. At
  the cap the board write still succeeds and the owner sees `constants.full_message` once; he
  renames the file to start a new log. `history.append` (kept for `inbox._dump_other`) is left
  outside the cap: one birth per dump to another board.
  E3: confirmed by R-E1-B9-4 (Q-R1-2). `history.append` becomes a thin wrapper over the writer,
  inside the cap (E3-R1-2). Once an append is refused, every later append to that file in this
  process is refused while the file is no smaller (the log stops, no silent gap; a rename starts a
  new log), and every refusal is counted (E3-R1-3, R-E3-B9-8).
- **R-E1-R1-8 — reader bounds.** 65,536 bytes per line, 67,108,864 bytes per file (twice the
  write cap, so a move's appended lines never trip it), whole lines only, the rest one skipped
  line; strict UTF-8 per line; never raises (F-4).
- **R-E1-R1-9 — two writers: no lock, as today.** Each board object differences against its own
  baseline (two taskboards on one file each log only their own changes, `routes.two_writers`);
  one `write` per append; the newline guard keeps a torn last line from swallowing the next
  record; the reader skips and counts a torn or merged line. A lock per action would cost a file
  create and delete on a synced folder for every key. Residual risk below.
- **R-E1-R1-10 — the failure notice: one seat, gated by a count.** `refresh_view` calls
  `_warn_history_error`, so a failed append from any screen is said at the next repaint; the
  module-level `FAILURES` count, read when the app starts, keeps a failure from an earlier app
  (or, in the test process, an earlier test) from being shown, and a board switch does not show
  the previous board's failure again. Title and format as shipped.
  E3: the notice shows `history.LAST_FAILURE`, which a success never clears; `HISTORY_ERROR`
  keeps its shipped meaning; every refusal and failure goes through `history.note_failure`;
  "once" is once per app session (E3-R1-3, R-E3-B9-8).
- **R-E1-R1-11 — values.** Ids recordable (1–64 characters, no control character) or the
  object is not logged (a from/to id that is not recordable is null); days canonical or null;
  stage and board names `strip_controls` then cut to 200; phase names in legacy lines as stored
  (as today); markup kept (R3 paints with markup off); U+0085, U+2028, U+2029 escaped because
  `json.dumps(ensure_ascii=False)` leaves them raw and the board move's `splitlines()` would cut
  the record (`writer.phase_breaker.unescaped_splitlines` 2).
  E3: replaced by ASCII-only lines, `ensure_ascii=True` in both writers (R-E3-B9-7): a lone
  surrogate no longer drops a write's records, the three breakers need no special case
  (`writer.ascii_only`).
- **R-E1-R1-12 — board names in `board` records.** As the move log `move-<day>.json` does; the
  registry ids are not passed to `boards.move_*`.
- **R-E1-R1-13 — the capture's `alt+u` dump undo is not recorded as a deletion.** Its board write
  is in `inbox.py`; the task's birth line stays; R2 counts only tasks still on the board. The
  append undo's `blocked` change back is recorded by the difference, without the undo mark.
- **R-E1-R1-14 — `Board.log_next(records, undo)`, not new parameters on `save`.** The shipped
  suites replace `Board.save(self)`, `save_atomic(self)` and `delete_task(board, tid)` with spies
  of those exact signatures (`tests/entries_fixture.py:601`, `plan_keep_fixture.py:304`,
  `test_capture_view.py:1060`, `test_inbox_store.py:705`, …); a keyword argument would raise
  `TypeError` inside them. The queue is consumed by the next write whether it succeeds or raises;
  `action_undo` calls it on the real board right before each branch's write.

## Interface changes proposed (`interfaces.md` §R1→R2 and the shared-file table)

- **I-R1-1 — R1's fourth file is `boards.py`, not `entries.py`.** (Accepted, R-E1-B9-2. E3: the
  project's kind lines follow it with or without a task, E3-R1-7.) `entries.py` needs no change
  (the difference reads it through `project_entries`). `boards.py` is where a move is the only
  code that knows both boards: `move_project` and `move_task` write the `board` record, and the
  project's own lines (stage and entry records, no task) follow it (LLR-5915.1–.3). The table
  row becomes `boards.py | — | the board record and the project's lines | —`. If refused: HLR-5915
  and its three LLRs are withdrawn, a task move is recorded by the app after `move_task`
  returns (`_task_move_confirmed` knows the task and both names), a project move made from the
  projects modal is not recorded, and R2 states the gap for a project that changed board.
- **I-R1-2 — `history.read(board_path, every_kind=False) -> (records, skipped)`.** With no
  option it is today's reader (the existing callers unchanged); R2 calls `every_kind=True` and
  gets validated, normalised records, a legacy line as `phase` with `project` null.
- **I-R1-3 — the record table** (`01-requirements.md` §1, `constants.kinds`): `from`/`to` on
  every kind, null on the missing side of an addition or removal (`stage_added`,
  `stage_removed`, `entry_added`, `entry_removed`, `deleted`); `field` on `date` and
  `stage_changed`; `parent` on entry records; phase moves and births in today's shape, without
  `project` (R-E1-R1-2); `undo: true` on an undo's records. E3: the table holds 14 kinds
  (`project_date`, `status`); the every-kind reader's output shapes are pinned in
  `01-requirements.md` §1 (R-E3-B9-9); a legacy line never carries `project` (E3-R1-10, read
  under R-E1-B9-5).
- **I-R1-4 — no "history began" marker.** R2's "data missing" rule: a board's R1 data begins at
  its first kind line; before it only phase moves and births exist.
- **I-R1-5 — `Board.log_next(records=(), undo=False)`; `Board.save`/`save_atomic` keep their
  signatures.** Shared `models.py` edit, R1's.

## Findings on the canon (fixed in place in `01-requirements.md` §7)

- F-1 LLR-5719.4 (birth before a failed save) — amended by LLR-5912.2.
- F-2 LLR-5848.3 (the keep writes no other file) — amended: one append to its history.
- F-3 HLR-2206 / LLR-2206.1 (task-only line matching) — amended by LLR-5915.1–.3 (if I-R1-1).
- F-4 the shipped reader raises; the flow view is unguarded (one stray byte in `history.jsonl`
  crashes the flow view today) — LLR-5920.1–.7.
- F-5 the shipped writers run before the board write — LLR-5917.1.

## Open questions for the owner

Both answered at E1: Q-R1-1 by R-E1-B9-3 (yes: `project_date`), Q-R1-2 by R-E1-B9-4 (stop and
say so; no rotation).

- **Q-R1-1 — the project's own dates.** US-5904 asks for "date slips". R1 records the slips of
  tasks and stages. Should it also record a project's start and due changes (the project form,
  the Plan's keep setting an empty due)? They are one more kind (`project_date`) caught by the
  same board-write seat at almost no cost. Proposed: yes, if the owner reads "date slips" as
  including the project's delivery date; otherwise not in R1.
- **Q-R1-2 — confirm the bound (R-E1-R1-7).** At 32 MiB (about 9.5 years at 100 changes a
  working day) the log stops and says so until the file is renamed. The alternative is a
  rotation to `history-<date>.jsonl`, which every reader and the board move would then have to
  follow. Proposed: stop and say so.

## Risks

- Two taskboards appending to one `history.jsonl` at the same instant on Windows (the CRT's
  append mode seeks then writes) can lose one write's bytes; on a synced folder (Drive) two
  machines can produce a conflict copy. The reader skips a torn line; the board is never
  affected. Same as today, more likely only in proportion to the extra records.
- The board move's rewrite of the source history (`write_atomic`) can drop a record another
  taskboard appended between its read and its swap — today's rule, unchanged.
- A test that replaces `Board.save` with a function that never calls the real one leaves the
  queue of `log_next` unconsumed; a later real write then writes those records. Only in tests;
  E4 should reset the queue where such a spy is used with births or deletions.
- The difference reads a project's entries by id: an entry edited in place (no route does it)
  would not be seen.
- E3 (E3-R1-9): under "open twice" (`app.py:3258`: "the last save wins") each window logs its
  own differences, so the history can hold a change the board file lost. Accepted; a diff
  against the file read back would cost a read per write. Two processes appending to one file
  are now tested on windows-latest (TC-7136/3); on Linux a guard can add a blank line when it
  reads the other process's half-written last line, which the reader passes over.
- E3 (E3-R1-4, accepted): a team sync's change of a shared project's status, start or due is
  recorded at the owner's next write, stamped with that write's time, and carries `undo: true`
  when that write is an undo (`routes.team_config_next_write_is_undo`).
- E3 (E3-R1-5): the legacy view reuses an unchanged file by its size and `st_mtime_ns`. A
  rewrite to the same size within the file system's time resolution would be missed; only the
  board move rewrites the file, and it removes lines, so the size changes.

## Checks run

1. **Examples.** From the worktree root:
   `TMPDIR=~/.cache/incr1-tmp HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python
   .dev-flow/2026-12-18-batch-02/incR1/examples/compute_examples.py`

   ```
   reference timings (not stored): record (snapshot+changes) 2.8 ms (a snapshot with no baseline, as at load: 2.4 ms; an entry added to a project of 200: 4.8 ms) vs the board's serialisation 58.4 ms; legacy read 11.2 ms; every-kind read 128.6 ms; shipped read of the same file 65.3 ms
   wrote /home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR1/examples/examples.json
   ```

   `/tmp` (a 7.5 GB tmpfs) was 99 % full with other processes' files; the script's 64 MiB and
   32 MiB edge files therefore run under a disk `TMPDIR`, and the script now removes its own
   throwaway folders when it ends. The design changed twice on these numbers: the first
   prototype normalised every project's stages and entries at each write (129.8 ms), the second
   kept normalised values in the baseline (4.0 ms per write but 111 ms per baseline); the third,
   specified here, keeps raw keys and reads values only where keys differ (2.8 ms, 2.4 ms).
   Those two NCs are LLR-5925.1's and LLR-5925.2's.
2. **Deterministic.** A second run gives a byte-identical `examples.json` (`cmp`: equal).
3. **Lint, baseline:** `/home/javierg/github/taskboard/.venv/bin/python
   /home/javierg/github/code-wire/tools/codewire_lint.py graph-baseline-R1.cw.md`

   ```
   not read=0 nodes=19 entities=2 edges=20
   ```
4. **Lint, prototype:** `… codewire_lint.py graph-R1.cw.md`

   ```
   not read=0 nodes=24 entities=5 edges=34
   ```
5. **Baseline against the code (E2 extraction, not a gate).** Throwaway clone under
   `~/.cache/incr1-tmp/` (`git clone --branch feat/ux-a-batch9-postmortem` of this worktree; the
   worktree untouched; the clone removed after the run), marked with `graph-baseline-R1.cw.md`
   (`codewire_marks.py --repo <clone> --layered --graph <baseline>`: `19 marks written, 0 nodes
   without code`), extracted per path:

   ```
   taskboard/history.py  marks=3 graph_nodes=19 calls=3 findings=18 parse_failures=0
   taskboard/models.py   marks=9 graph_nodes=19 calls=3 findings=10 parse_failures=0
   taskboard/app.py      marks=3 graph_nodes=19 calls=1 findings=16 parse_failures=0
   taskboard/boards.py   marks=2 graph_nodes=19 calls=0 findings=17 parse_failures=0
   taskboard/views.py    marks=2 graph_nodes=19 calls=0 findings=25 parse_failures=0
   ```

   The findings are nodes outside each path and unannotated parameters (`board_path`, the
   flow view's arguments) plus one loose type (`added_rows`' `lanes`); no contract drift. The
   name-based call `read → append` is `records.append`, a false match. Ruling: the baseline
   describes the code; the earlier graphs of this code (batch 7's G1/G2) do not cover
   `history.py` or the board's writes, so none was layered.
6. **trace_check:** `/home/javierg/github/taskboard/.venv/bin/python
   /home/javierg/.claude/skills/dev-flow/trace_check.py --req
   .dev-flow/2026-12-18-batch-02/incR1/01-requirements.md --base 489c32c --src taskboard`

   ```
   trace_check: 2 US, 82 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 74 gap(s)
   ```

   73 TEST + 1 EVID, the expected mid-batch gaps; US, CASE and SLICE are 0. Nine requirements
   show no TEST gap only because their blocks name ids the shipped tests already name
   (HLR-5912, HLR-5913, HLR-5915, HLR-5916, HLR-5923, LLR-5910.3, LLR-5912.4, LLR-5917.3,
   LLR-5923.1 cite LLR-5719.4, LLR-5848.3, HLR-2206, HLR-5850, AT-A3, TC-4303, TC-4305): they
   have no test of their own yet (E4).
7. **EARS self-check.** A script over `01-requirements.md` (one `shall` per statement; Event =
   `When …, the system shall`; Unwanted = `If …, then the system shall`; Ubiquitous = `The
   system shall`; an NC and a threshold in every block): `bad 0` after making the system the subject
   of 11 rows that read `the reader shall`, removing HLR-5919's second `shall` and fixing
   LLR-5924.1's subject.
8. **The shipped behaviour the requirements change** (all in `examples.json`):
   `shipped.add_task_appends_before_save` true, `shipped.set_task_phase_appends_before_caller_save`
   true; the shipped reader raises `UnicodeDecodeError`, `RecursionError`, `IsADirectoryError`
   (`reader_hostile.per_line.*.shipped.raises`, `directory_at_path.shipped`) and returns 4 kind
   lines as phase moves over the mixed file (`reader_mixed.shipped`), which changes the flow view
   (`existing_readers.flow_shipped_reader_on_mixed_differs`); the proposed legacy view keeps it
   identical (`existing_readers.flow_identical`).
9. **The shipped suites that read or spy on the log** (`grep -rn history tests/`): AT-A1..A4
   (`test_history.py`) stay green under the design (one line per `]`, one birth per `add_task`,
   one notice, 2 records / 2 skipped); TC-4303 and TC-4305 (`test_task_created.py`) stay green
   (no birth for a template insert; the exact birth dict, `models.datetime` as the created
   clock); TC-6375's `task` arm, TC-6849's spy and TC-2206's two exact-line checks change with
   F-1, F-2, F-3 (listed in `02-test-cases-R1.md`). The spies of `save(self)` and
   `delete_task(board, tid)` are the reason for R-E1-R1-14.
10. **Inputs reach the app on the target platform.** R1 adds no key, no terminal feature and no
    legend or palette row. The file calls are `open(path, "a+b")`, `seek`, a one-byte `read`,
    one `write` and `os.fstat`/`tell`, all available on Windows (the CRT's append mode writes at
    the end after a read) and Linux; the reader opens in binary and decodes per line, so the
    Windows default encoding plays no part.
