# Requirements — taskboard — incR2, the metrics engine (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R2, US-5904, US-5905; PLAN-A §"project
postmortem metrics, as batch 9"); pinned interfaces: `.dev-flow/2026-12-18-batch-02/interfaces.md`
§R1→R2 and §R2→R3 (changes proposed in `e1-notes.md` as I-R2-1..I-R2-5, never made here). Base
`489c32c` (`taskboard/` identical to `main` 6c7221d, batch 8 merged).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5904..US-5905, HLR-5930..HLR-5942, LLR-5930.1..LLR-5942.5, AT-5930..AT-5942,
>   TC-7200..TC-7258.
> - Every computed value, day, count, label and exact message in this file is read from
>   `incR2/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the worktree root; the script forces a
>   throwaway HOME before importing `taskboard`, is a reference engine written to the rules below,
>   and imports the shipped `models.project_stages`, `models.parse_iso`,
>   `models.normalise_stage_id`, `models._board_holidays`, `models.Board`, `models.Project`,
>   `models.Task`, `entries.project_entries`, `entries.open_roadblocks`, `entries.ENTRY_KINDS`,
>   `plan.finished_stages`, `plan._median`, `plan.EDGE_DAYS`, `plan.SIZE_MAX`,
>   `dates.workdays_between`, `dates.LIMIT_DAYS` and `dates.Calendar`; it writes nothing but
>   `examples.json`). Each threshold names its `examples.json` key; none is typed by hand.
> - TODAY for every threshold is Friday 2026-12-18 (`today`, `today_weekday`). The board
>   calendar of every example is weekend {5, 6} plus Mexico's national holidays (`calendar`), as
>   the fixture board's `settings.calendar` names.
> - The fixture (`fixture`), compiled as the shipped `Board.load` reads it back from its file
>   (`fixture.round_trip_equal`): the board «Desarrollo» of a small Mexican studio, phases `Backlog`,
>   `Doing`, `Revisión`, `Done`, five projects — «Portal Acme» (completed, its whole life in the
>   action log), «App móvil» (completed before the action log began: partial history), «Campaña
>   Globex» (cancelled), «Sitio Initech» (open), «Hostil» (hostile stored values) — 20 tasks and
>   122 history records in R1's drafted shapes (`fixture.history_jsonl`, `fixture.board_json`).
> - The rulings this file applies are proposed in `e1-notes.md` as R-E1-R2-1..R-E1-R2-16; the
>   record shapes R2 reads from R1 as I-R2-1 and I-R2-2.

## 1. Scope

**In:**
- `taskboard/postmortem.py` (new, pure): `compile_postmortem(board, records, project_id, cal,
  today) -> Postmortem | None` and the result's types (I-R2-3); the six sections of US-5904 —
  stages planned against actual, roadblocks and their owners, entries by kind per ISO week, the
  unforeseen tasks, the due-date slips, the phase lead times —; the closed project, its end day
  and its start day; the gap notes of a partial history; the records read and the ones skipped;
  the agreement with the Plan's sizing ladder (US-5905).
- Hostile input: records that are not objects, unreadable or out-of-reach moments, damaged kinds
  and fields, unknown kinds, a history that could not be read (`None`, not a list); stored days
  out of reach or at the edge of the date range; markup and control characters in names, titles
  and texts; an unknown project id, a board with no projects; a 2,000-task, 50,000-record board
  and 1,000 entries spread over 40 years, each timed.

**Not in:**
- Writing any record (R1 owns `history.py`, the record kinds and `history.read`). R2 reads
  R1's records only through the shapes of I-R2-1 (proposed; R2 reads them through one table, so a
  renamed kind or field changes one line). The task's `blocked` on/off records are read by R1 and
  ignored here: the roadblocks of US-5904 are the entry log's (`entries.py`), the only ones with
  an owner and a follow-up.
- Reading any file: the caller reads `history.jsonl` with `history.read(board_path,
  every_kind=True)` (R1) and passes the records, or `None` when the read raised (I-R2-4); it
  builds the calendar with `models.board_calendar(board)` and passes `date.today()`. An
  inaccessible board is never
  compiled: the caller has no board to pass. The view, its key, the palette entry and the `H`
  section (R3) — including how a day, a delta or a handle is painted — are R3's.
- Changing `plan.py`, the Plan's ladder, `entries.py`, the tray or the FLOW view. Two of them count
  differently (the tray's «no follow-up» in calendar days, LLR-5712.2; FLOW's cycle time in
  calendar days with a `.5` median): flagged in `e1-notes.md` (R-E1-R2-4, R-E1-R2-8), unchanged.
- Deleted tasks and entries leave no trace on the board: a slip of a deleted task keeps its row
  with no title (LLR-5938.4); a deleted task is not counted as unforeseen; a deleted entry is gone.

**Definitions.**
- *Board*: a `models.Board` in memory (`projects`, `tasks`, `phases`); *project*: one of its
  `projects`, matched by `id`; a *task of the project*: a task whose `project_id` is the project's
  id. The project's *stages* are `models.project_stages(project)` (the stage loader); its
  *entries* are `entries.project_entries(project)` (the entry log's reader).
- *Calendar*: the `dates.Calendar` given (`cal`); every count below is on it. A *working day* is
  a day `cal.is_workday` accepts.
- *Working days from a to b* (an elapsed count, for intervals between two events):
  `dates.workdays_between(a, b, cal)` when `b` is after `a`, else 0 — the working days strictly
  after `a` and not after `b`. *Working days a through b* (a span of work, both ends worked):
  `dates.workdays_between(a − 1 day, b, cal)` when `b` is not before `a`, else 0 — the count the
  Plan's ladder uses (LLR-5822.1).
- *Within reach*: a day at most `dates.LIMIT_DAYS` (7,320, `constants.reach_days`) days from
  TODAY (P1's term, LLR-5112.8). A day out of reach is never counted: it reads as no day.
- *Stored day*: a stored text read by `models.parse_iso`, within reach; anything else is no day.
- *Moment* of a record: its `at`, a text that `datetime.fromisoformat` reads as a naive moment
  (no offset; the app writes local stamps, `models.stamp`) whose day is within reach. Its *day*
  is the moment's date.
- *Record kinds* (I-R2-1: the kinds and fields of R1's draft, `incR1/examples/compute_examples.py`
  `KIND_KEYS` as read on 2026-12-18; R2 reads exactly these through one table,
  `constants.kinds`; the fields below are the types R2 needs, R1's reader validates more):
  - *phase move* — a record with no `kind` key (today's shape `{"task", "from", "to", "at"}`,
    which R1 keeps for a phase change no undo made, `from` null at a task's birth), or `kind`
    `phase` (R1: one an undo made); fields `task` text, `to` text, `from` null or text, `project`
    absent, null or text (I-R2-1 asks R1 to write `project` on the kind-less line too);
  - *date change* — `kind` `date`; fields `task` text, `field` text (`due`, `start`), `from` and
    `to` null or text, `project` absent, null or text;
  - *project move* — `kind` `project` (a task moved to another project); fields `task` text,
    `to` null or text (the project it moved to), `project` absent, null or text;
  - *stage added* — `kind` `stage_added`; fields `project` text, `stage` text, `to` an object
    (the new stage: `name`, `start`, `end`, `state`, `solo`);
  - *stage changed* — `kind` `stage_changed`; fields `project` text, `stage` text, `field` text
    (`name`, `start`, `end`, `state`, `solo`), `from`, `to`;
  - *status change* — `kind` `status` (I-R2-2: not in R1's draft nor US-5902's list; proposed);
    fields `project` text, `to` text.
  A record of any kind may carry `"undo": true` (R1: written by an undo). Any other text `kind`
  (R1's `blocked`, `stage` — a task's stage —, `deleted`, `board`, `entry_added`, …) is a kind R2
  does not read.
- *The project's records*: a phase move or date change whose `project` is the project's id, or,
  with `project` absent or null, whose `task` is a task of the project on the board; a stage
  added, stage changed or status change whose `project` is the project's id; a project move whose
  `to` is the project's id. They are read in the order of their moments, ties by file order.
- *The action log's first day*: the earliest day of a readable record that carries a text `kind`
  (R1's era); *the phase moves' first day*: the earliest day of a readable phase move. Both are
  taken over the whole board (the log began for the board, not per project); `None` with none.
- *Closed project*: one whose `status` is `completed` or `cancelled` (`constants.closed_statuses`,
  two of `models.PROJECT_STATUSES`). `archived` hides a project; it does not close it.
- *End day*: the day the compilation counts open things up to (LLR-5930.3–.6); its *basis* is
  `closed`, `last activity` or `today` (`constants.basis`).
- *Start day* of the project: the earliest stored start of its stages that is not after its end
  day, else its own stored `start_date` under the same condition, else none (LLR-5930.7). It is
  the day "the project's first stage started" of US-5904.
- *Ladder days* of a stage: the `days` of the record the shipped `plan.finished_stages` lists for
  that stage alone (start through closed day on `cal`, LLR-5822.1–.6), none when it lists none.
- *First set* value of a stage's `start` (or `end`): the first stored day, in the order of the
  project's records of that stage — the `to` object's value of a stage added, the `from` then
  `to` of a stage changed of that field.
- *Median*: the shipped rule of the Plan (LLR-5823.6, `plan._median`): the middle value, for an
  even count the mean of the two middle values rounded half up.
- *ISO week* of a day: `date.isocalendar()`'s year and week, written `YYYY-Www` (the FLOW view's
  key, `%G-W%V`); a week starts on Monday.
- *Result* (I-R2-3, refining interfaces §R2→R3): `Postmortem(project_id, name, status, closed,
  end, end_basis, start, stages, roadblocks, entries, unforeseen, slips, phases,
  skipped_records, skipped_entries)` with the sections
  - `Stages(rows, since, notes)`, `StageRow(stage_id, name, state, planned_start, planned_end,
    planned_days, planned_from, start, closed, actual_days, delta, why)`;
  - `Roadblocks(rows, owners, notes)`, `RoadblockRow(entry_id, stage_id, text, owner, opened,
    resolved, days_open, days_silent)`, `OwnerRow(owner, label, count, open, days_open,
    days_silent)`;
  - `EntryWeeks(kinds, weeks, totals, notes)`, `WeekRow(week, monday, counts)`;
  - `Unforeseen(start, total, foreseen, rows, unknown, notes)`, `AddedRow(task_id, title, added,
    source)`;
  - `Slips(rows, tasks, slips, days, since, notes)`, `SlipRow(task_id, title, slips, days,
    first_due, due)`;
  - `Phases(rows, left_out, since, notes)`, `PhaseRow(phase, count, median, max, open)`.
  Days are `date` or `None`; `notes` is a tuple of exact texts, empty when the section is whole.
- *Messages and labels (exact; plain text, `messages`):* `no owner` (= `views.STAGE_OWNERLESS`),
  `@<handle>`, `no data before <YYYY-MM-DD>`, `no data — the history holds no <stage changes |
  date changes | phase moves> yet`, `no data — the history could not be read`, `no start day —
  no stage of this project has started`, `1 task has no known added day`, `<n> tasks have no
  known added day`, and the six reasons a stage has no actual days: `not done`, `no start day`,
  `no closed day`, `closed before it started`, `a day at the calendar's edge`, `over 260 working
  days`.

## 2. Source user stories

- **US-5904 (R2).** When a project closes, I get its compilation: planned against actual, per
  stage; roadblocks — count, days open, days without follow-up, by owner; entries by kind over
  time; tasks added after the start (the unforeseen); date slips (how many times, how many days);
  phase lead times.
- **US-5905 (R2).** Finished stages, with their real working days, feed the Plan's sizing ladder
  as they do today. The compilation and the ladder agree on every stage's days.

## 3. High-level requirements

### HLR-5930 — one project's compilation, its end day and its start
- **Traceability:** US-5904 · interfaces §R2→R3 · R-E1-R2-1 (closed, end day) · R-E1-R2-6
  (start).
- **Statement:** The system shall compile one project of the board given, closed or not, from the
  board, its history records, its calendar and TODAY given as arguments, reading the project as
  closed exactly when its status is `completed` or `cancelled`, and counting open things up to its
  end day from its start day.
- **Validation:** `test` — `postmortem.compile_postmortem` at layer 0 over the fixture board.
- **Numeric pass threshold:** all LLR-5930.n thresholds.
- **Acceptance test(s):** AT-5930.
- **Negative control:** read an archived open project as closed: `end_day.initech_archived`
  reads closed `true` → TC-7201, AT-5930 RED.

### HLR-5931 — the history records read and skipped
- **Traceability:** US-5903 (the log stays readable when damaged) · interfaces §R1→R2 · I-R2-1 ·
  R-E1-R2-11, R-E1-R2-12.
- **Statement:** The system shall read the project's records of the five kinds in the order of
  their moments, today's phase moves included, ignore the kinds it does not read, and leave out
  and count every record it cannot read, never raising.
- **Validation:** `test` — `compile_postmortem` over the fixture's records, reversed, one by one
  and as a non-list.
- **Numeric pass threshold:** all LLR-5931.n thresholds.
- **Acceptance test(s):** AT-5931.
- **Negative control:** read the records in file order: the reversed records give `Backlog` no
  closed stay and 10 open (`order.file_order_mutant.phases`), not `acme`'s 10 closed → TC-7208
  RED.

### HLR-5932 — stages, planned against actual
- **Traceability:** US-5904 "planned against actual, per stage" · R-E1-R2-5 (first set) ·
  R-E1-R2-2 (one unit).
- **Statement:** The system shall give one row per stage of the project with its plan as first
  set — from the history when it holds one, else the stored plan — its planned working days, its
  actual working days, the difference, and the reason when it has no actual days.
- **Validation:** `test` — `compile_postmortem(...).stages`.
- **Numeric pass threshold:** all LLR-5932.n thresholds.
- **Acceptance test(s):** AT-5932.
- **Negative control:** take the last value set as the plan: `Desarrollo` reads planned end
  2026-11-20, not 2026-11-06 (`mutants.last_set`) → TC-7216 RED.

### HLR-5933 — the compilation and the ladder agree
- **Traceability:** US-5905 · HLR-5822 (canon, unchanged) · R-E1-R2-3.
- **Statement:** The system shall read every stage's actual working days from the count the Plan's
  sizing ladder uses, so the compilation and the ladder give each stage the same days, and leave
  the ladder as it is.
- **Validation:** `test` — every stage of every fixture project against `plan.finished_stages`
  of the same board and calendar; batch 8's ladder tests unchanged.
- **Numeric pass threshold:** all LLR-5933.n thresholds.
- **Acceptance test(s):** AT-5933.
- **Negative control:** count the actual to the stage's end instead of its closed day:
  `Descubrimiento` reads 10, the ladder 11 (`mutants.actual_to_end`) → TC-7221, AT-5933 RED.

### HLR-5934 — the roadblocks
- **Traceability:** US-5904 "roadblocks: count, days open, days without follow-up" · HLR-5712 /
  LLR-5712.2 (batch 7's «no follow-up» rule) · R-E1-R2-4.
- **Statement:** The system shall list every roadblock of the project's entry log with the
  working days it stayed open and the working days it went without follow-up under batch 7's
  rule, applied over its whole life, up to its resolution or the project's end day.
- **Validation:** `test` — `compile_postmortem(...).roadblocks.rows`.
- **Numeric pass threshold:** all LLR-5934.n thresholds.
- **Acceptance test(s):** AT-5934.
- **Negative control:** count only the silence after the last note: `El proveedor no entrega la
  API` reads 2, not 5 (`mutants.silent_last_only`) → TC-7227 RED.

### HLR-5935 — the roadblocks by owner
- **Traceability:** US-5904 "by owner" · the tray's and strip's `@<handle>` / `no owner`.
- **Statement:** The system shall total the roadblocks per owner, `no owner` included, with their
  count, the ones still open, their days open and their days without follow-up, the busiest
  owner first.
- **Validation:** `test` — `compile_postmortem(...).roadblocks.owners`.
- **Numeric pass threshold:** all LLR-5935.n thresholds.
- **Acceptance test(s):** AT-5935.
- **Negative control:** sort owners by name: `@jorge` comes first (`mutants.owner_alpha`) →
  TC-7231 RED.

### HLR-5936 — the entries by kind per ISO week
- **Traceability:** US-5904 "entries by kind over time" · the FLOW view's week key · R-E1-R2-9.
- **Statement:** The system shall count the project's entries per kind in each ISO week from the
  first week holding one to the last, empty weeks included.
- **Validation:** `test` — `compile_postmortem(...).entries`.
- **Numeric pass threshold:** all LLR-5936.n thresholds.
- **Acceptance test(s):** AT-5936.
- **Negative control:** start weeks on Sunday: the Sunday note of 2026-11-29 moves from
  `2026-W48` to the next week (`mutants.sunday_weeks`) → TC-7233 RED.

### HLR-5937 — the unforeseen tasks
- **Traceability:** US-5904 "tasks added after the start (the unforeseen)" · LLR-4304.2 (the
  birth record) · R-E1-R2-6.
- **Statement:** The system shall list the tasks of the project added to it after its start day —
  created there, born there in the history, or moved into it — and count those whose added day is
  unknown.
- **Validation:** `test` — `compile_postmortem(...).unforeseen`.
- **Numeric pass threshold:** all LLR-5937.n thresholds.
- **Acceptance test(s):** AT-5937.
- **Negative control:** count a task added on the start day: `Checklist de lanzamiento` (kickoff
  2026-09-07) is listed (`mutants.on_start_day`) → TC-7237 RED.

### HLR-5938 — the due-date slips
- **Traceability:** US-5904 "date slips (how many times, how many days)" · R-E1-R2-7.
- **Statement:** The system shall count, per task of the project, the times its due date moved
  later by at least one working day and the working days it moved, from the history's date
  changes, a move undone not counted.
- **Validation:** `test` — `compile_postmortem(...).slips`.
- **Numeric pass threshold:** all LLR-5938.n thresholds.
- **Acceptance test(s):** AT-5938.
- **Negative control:** count every move, earlier ones too: `Pruebas de carga` reads 2 slips
  (`mutants.any_move`) → TC-7240 RED.

### HLR-5939 — the phase lead times
- **Traceability:** US-5904 "phase lead times" · the FLOW view's interval rule · LLR-5823.6 ·
  R-E1-R2-8.
- **Statement:** The system shall give, per phase of the board, the working days the project's
  tasks spent in it between two phase moves — their count, median and maximum — and the stays
  still open.
- **Validation:** `test` — `compile_postmortem(...).phases`.
- **Numeric pass threshold:** all LLR-5939.n thresholds.
- **Acceptance test(s):** AT-5939.
- **Negative control:** the FLOW view's `.5` median: `Doing` reads 6.5, not 7
  (`mutants.float_median`) → TC-7245 RED.

### HLR-5940 — a partial history says so
- **Traceability:** interfaces §R2→R3 "each section says when its data is missing" · the brief
  "each section says «no data before <date>»" · R-E1-R2-10.
- **Statement:** The system shall give each section fed by the history a note when the history
  began after the project started, or holds nothing the section reads, with the exact text and
  the day its data begins.
- **Validation:** `test` — the notes of `App móvil` (partial), `Portal Acme` (whole) and the empty
  history.
- **Numeric pass threshold:** all LLR-5940.n thresholds.
- **Acceptance test(s):** AT-5940.
- **Negative control:** compare against the section's own first record of the project instead of
  the board's: `App móvil` reads no note (`app.stages.notes` lost) → TC-7248 RED.

### HLR-5941 — hostile stored values
- **Traceability:** E1 card "hostile input: size, control characters, markup, dates" ·
  LLR-5729.4 / R-E3-B8-7 (edge days) · R-E1-R2-11, R-E1-R2-13.
- **Statement:** The system shall return stored names, titles and texts as the board holds them,
  read a stored day out of reach or at the edge of the date range as no day, and compile any board
  and any records without raising.
- **Validation:** `test` — the `Hostil` project and the hostile records.
- **Numeric pass threshold:** all LLR-5941.n thresholds.
- **Acceptance test(s):** AT-5941.
- **Negative control:** read stored days with no reach: the due moved to `9999-12-31` raises
  `IndexError` (`mutants.no_reach`) → TC-7251 RED.

### HLR-5942 — pure and bounded
- **Traceability:** interfaces §R2→R3 ("pure: no I/O, no app, no clock read") · the brief
  ("2,000 tasks and 50,000 history records compile in ≤ 200 ms") · R-E1-R2-16.
- **Statement:** The system shall compile from its arguments alone, reading no file, no clock and
  no app, changing none of its inputs, with every working-day count equal to the shipped count,
  within 0.2 s on the bound cases.
- **Validation:** `test` — patched clock and file seams; the inputs compared before and after;
  timed runs (best of 3) on Linux and on the CI's windows-latest.
- **Numeric pass threshold:** all LLR-5942.n thresholds.
- **Acceptance test(s):** AT-5942.
- **Negative control:** count each interval day by day with `dates.workdays_between`: the load
  case passes 0.2 s → TC-7256 RED.

## 4. Low-level requirements

### 4.1 The compilation, the end day and the start (HLR-5930)

- **LLR-5930.1 — Ubiquitous.** The system shall return, for a project of the board, a
  `Postmortem` carrying the project's id, name and status, whether it is closed, its end day and
  basis, its start day, the six sections of I-R2-3 and the counts `skipped_records` and
  `skipped_entries`.
  - Threshold: `compile_postmortem(<fixture board>, <fixture records>, "p-acme", <MX calendar>,
    TODAY)` equals `acme` field by field (dates as ISO text); the same for `app`, `globex`,
    `initech`, `hostil`; 5/5.
  - *NC:* leave a section out (the interface's five headings without `entries`) → the field is
    missing: RED. (TC-7200)
- **LLR-5930.2 — Ubiquitous.** The system shall read the project as closed exactly when its status
  is `completed` or `cancelled`, whatever its `archived` flag.
  - Threshold: `acme.closed` and `globex.closed` true; `initech.closed`, `end_day.initech_archived`
    (archived, on track) and `end_day.acme_reopened` (status `on_track`) false; 5/5.
  - *NC:* read `archived` as closed → `initech_archived` closed true: RED. (TC-7201)
- **LLR-5930.3 — Event.** When the project compiled is closed and the project's records hold a
  status change to `completed` or `cancelled`, the system shall take the day of the latest one,
  at most TODAY, as its end day, basis `closed`.
  - Threshold: `end_day.acme` 2026-12-11 `closed`; `end_day.globex` 2026-11-27 `closed`; 2/2.
  - *NC:* ignore the status record → `acme` reads `end_day.acme_without_status_record`
    2026-12-10: RED. (TC-7202)
- **LLR-5930.4 — Event.** When the project compiled is closed and its records hold no such status
  change, the system shall take as its end day the latest of its stages' closed days, its
  entries' days and its records' days, at most TODAY, basis `last activity`.
  - Threshold: `end_day.app` 2026-09-07 (a phase move after its last stage closed on 2026-09-04);
    `end_day.acme_without_status_record` 2026-12-10; `empty_history` end 2026-12-10; 3/3.
  - *NC:* take the last stage's closed day only → `app` reads 2026-09-04: RED. (TC-7203)
- **LLR-5930.5 — Event.** When the project compiled is closed and neither a status change nor any
  dated activity is found, the system shall take TODAY as its end day, basis `today`.
  - Threshold: `end_day.globex_no_activity` (records `[]`, an active stage, no entry):
    2026-12-18, `today`, closed true; 1/1.
  - *NC:* return no end day → `end` is `None`: RED. (TC-7204)
- **LLR-5930.6 — Event.** When the project compiled is not closed, the system shall take TODAY as
  its end day, basis `today`.
  - Threshold: `end_day.initech`, `end_day.acme_reopened`, `hostil.end`: 2026-12-18 `today`;
    3/3.
  - *NC:* take the last activity for an open project → `initech` reads 2026-12-10: RED. (TC-7205)
- **LLR-5930.7 — Ubiquitous.** The system shall take as the project's start day the earliest
  stored start of its stages not after its end day, else its own stored `start_date` not after its
  end day, else none.
  - Threshold: `project_start.initech` 2026-11-02 (its `start_date` 2026-10-26 is not used while
    a stage has a start); `initech_no_stages` 2026-10-26; `no_start` none; `after_end` none (a
    cancelled project whose only stage starts 2026-12-01, after its end day 2026-11-27);
    `acme.start` 2026-09-07; `hostil.start` 2020-01-06; 6/6.
  - *NC:* the project's `start_date` first → `initech` reads 2026-10-26
    (`mutants.start_date_first`): RED. (TC-7206)
- **LLR-5930.8 — Unwanted.** If the project id is not text, or names no project of the board, or
  the board holds no projects, then the system shall return `None`, never raising.
  - Threshold: `unknown_project` `p-nada`, `list_id` (`["p-acme"]`), `none_id`, `board_none`,
    `board_no_projects` all `None`, no exception; 5/5.
  - *NC:* look the project up by `board.project_by_id` with no guard → `board_none` raises
    `AttributeError`: RED. (TC-7207)

### 4.2 The records (HLR-5931)

- **LLR-5931.1 — Ubiquitous.** The system shall read the project's records in the order of their
  moments, ties by file order, whatever their order in the file.
  - Threshold: the fixture's records reversed compile to `acme` exactly
    (`order.reversed_equal` true); 1/1.
  - *NC:* read in file order → the reversed records give `Backlog` 0 closed stays and 10 open,
    and `Migrar cuentas heredadas` 2 slips (`order.file_order_mutant`): RED. (TC-7208)
- **LLR-5931.2 — Event.** When a readable record has no `kind` key, or its `kind` is `phase`, the
  system shall read it as a phase move.
  - Threshold: `app.phases.rows` (`Backlog` 4 stays, median 20, max 68; `Doing` 4, median 15,
    max 29; `Revisión` 1; `Done` 4 open) from `App móvil`'s kind-less moves; `hostil.phases.rows`
    `Doing` 1 stay of 0 closed by the undo's `phase` line; `acme.unforeseen` foreseen 7 and
    unknown 1, `Bitácora heredada` (no `created`) foreseen by its kind-less birth of 2026-08-28;
    3/3.
  - *NC:* skip records with no `kind` → `app.phases.rows` empty; or skip `kind` `phase` → the
    `hostil` `Doing` stay stays open: RED. (TC-7209)
- **LLR-5931.3 — Ubiquitous.** The system shall take a record as the project's when it is a phase
  move or date change whose `project` is the project's id (or, with `project` absent or null,
  whose task is a task of the project), a stage added, stage changed or status change whose
  `project` is the project's id, or a project move whose `to` is the project's id.
  - Threshold: `acme.phases.rows` `Backlog` count 10 (the birth of `Integrar pasarela de pagos`
    with `project` `p-initech` is not Portal Acme's) and `acme.unforeseen` `Integrar pasarela de
    pagos` `moved` 2026-10-14; `app.phases` counts `App móvil`'s moves with no `project`; 3/3.
  - *NC:* take every task record by the task's current project → `Backlog` count 11
    (`mutants.by_current_project`): RED. (TC-7210)
- **LLR-5931.4 — Unwanted.** If a record is not an object, or its `at` is missing, not text, not
  an ISO moment, carries an offset, or names a day out of reach, then the system shall leave it out
  of every section and count it in `skipped_records`.
  - Threshold: the 8 such rows of `skipped.cases` (a list, a text, `null`, `7`, no `at`,
    `ayer`, `…Z`, `0001-01-01T00:00:00`) each give `skipped` 1 alone; 8/8.
  - *NC:* read `…Z` by dropping the offset → that row gives 0: RED. (TC-7211)
- **LLR-5931.5 — Unwanted.** If a readable record's `kind` is present and not text, or a record of
  a kind the system reads has a field of the wrong type (I-R2-1), then the system shall leave it
  out of every section and count it in `skipped_records`.
  - Threshold: `skipped.cases` `"to": 12`, `"stage": 7` (a `stage_changed`), `"project":
    ["p-hostil"]` and `"kind": ["phase"]` each give 1 alone; `skipped.total` (=
    `hostil.skipped_records`) 12; 5/5.
  - *NC:* hash the `kind` with no type check → `"kind": ["phase"]` raises `TypeError`: RED.
    (TC-7212)
- **LLR-5931.6 — Event.** When a readable record's `kind` is text the system does not read, the
  system shall leave it out of every section without counting it as skipped.
  - Threshold: `skipped.cases` `blocked` and `comment` each 0; `acme.skipped_records` 12 with
    both on the board; 3/3.
  - *NC:* count them → 14 (`mutants.unknown_kind_skipped`): RED. (TC-7213)
- **LLR-5931.7 — Unwanted.** If the records given are not a list (`None` included: the history
  could not be read, I-R2-4), then the system shall compile the sections fed by the board and give
  each section fed by the history the note `no data — the history could not be read`.
  - Threshold: `unreadable` (records `None`): `stages.notes`, `slips.notes`, `phases.notes` and
    the first of `unforeseen.notes` equal `messages.unreadable`; its roadblocks equal `acme`'s;
    `unreadable_int` (records `7`) equals `unreadable`; 3/3.
  - *NC:* read `None` as an empty list → `slips.notes` reads `no data — the history holds no date
    changes yet` (`mutants.none_as_empty`): RED. (TC-7214)

### 4.3 Stages, planned against actual (HLR-5932)

- **LLR-5932.1 — Ubiquitous.** The system shall give one stage row per stage of the project, in
  stored order, as the stage loader reads them, with its id, name, state, stored start and closed
  day.
  - Threshold: `acme.stages.rows` 5 rows `Descubrimiento` … `Lanzamiento` (`s1`…`s5`);
    `hostil.stages.rows` 7 rows in stored order; 2/2.
  - *NC:* list only `done` stages → `globex.stages.rows` empty: RED. (TC-7215)
- **LLR-5932.2 — Event.** When the project's records of a stage (stage added, stage changed of
  that field) hold a stored day for its `start` (or `end`), the system shall take as its planned
  start (or end) the first set value, and mark the row's plan `history`.
  - Threshold: `acme.stages.rows` planned 2026-09-07–2026-09-18, 2026-09-21–2026-10-02,
    2026-10-05–2026-11-06, 2026-11-09–2026-11-13, 2026-11-16–2026-11-18, each `history`;
    `hostil` `[bold]Diseño[/bold]` planned start 2026-12-01 (the `to` after an unreadable
    `from` `mañana`) and end 2026-12-03 (`9999-12-31` out of reach); 2/2.
  - *NC:* the last value set → `Desarrollo` planned end 2026-11-20 (`mutants.last_set`): RED.
    (TC-7216)
- **LLR-5932.3 — Event.** When the project's records of a stage hold no stored day for its
  `start` (or `end`), the system shall take its stored start (or end) as planned, and mark the
  row's plan `stored` when neither came from the history.
  - Threshold: `app.stages.rows` 4 rows planned as stored (`Diseño` 2026-06-15–2026-06-26),
    each `stored`; `unreadable.stages.rows` each `stored`; 2/2.
  - *NC:* leave the plan empty with no record → `app` planned days `None`: RED. (TC-7217)
- **LLR-5932.4 — Ubiquitous.** The system shall count a stage's planned working days as its
  planned start through its planned end, both included, 1 when that holds no working day, and none
  when either day is missing or the end is before the start.
  - Threshold: `acme.stages.rows` planned days 9, 10, 25, 5, 2 (2026-09-16 and 2026-11-16 are
    holidays); `hostil` `Borde` (start out of reach) and `Al revés` (no end) none; 3/3.
  - *NC:* an elapsed count → `Descubrimiento` 8 (`mutants.planned_exclusive`): RED. (TC-7218)
- **LLR-5932.5 — Ubiquitous.** The system shall give a stage's difference as its actual working
  days minus its planned working days when both are known, and none otherwise.
  - Threshold: `acme.stages.rows` deltas 2, 3, 7, 5, 2; `app` 0, 1, 5, 0; `globex` none; 3/3.
  - *NC:* planned minus actual → −2: RED. (TC-7219)
- **LLR-5932.6 — Unwanted.** If a stage has no actual working days, then the system shall give the
  first reason that applies, in this order: `not done`, `no start day`, `no closed day`, `closed
  before it started`, `a day at the calendar's edge` (its start, end or closed day is
  `0001-01-01` or `9999-12-31`), `over 260 working days`; and `""` when it has actual days.
  - Threshold: `agreement.rows` `why`: `Estrategia` and Initech's `Diseño` `not done`;
    `Sin inicio`, `Sin cierre`, `Al revés`, `Borde`, `Borde fin`, `Larguísima` the five other
    reasons (`messages.why`); every row with actual days `""`; 7/7.
  - *NC:* test the length before the edge → `Borde` reads `over 260 working days`
    (`mutants.why_long_first`): RED. (TC-7220)

### 4.4 The compilation and the ladder agree (HLR-5933)

- **LLR-5933.1 — Ubiquitous.** The system shall take a stage's actual working days from the
  shipped count of the Plan's ladder — the days `plan.finished_stages` gives that stage on the
  calendar given — so that every stage the ladder lists reads the same days in the compilation.
  - Threshold: `agreement` over the 5 fixture projects (19 stages): `ladder_records` 11,
    `matched` 11, `mismatches` 0 (`Portal Acme` 11, 13, 32, 10, 4; `App móvil` 10, 11, 40, 10;
    `Sitio Initech` 10; `Hostil` `[bold]Diseño[/bold]` 4); 1/1.
  - *NC:* count to the stage's end → `Descubrimiento` 10 against the ladder's 11
    (`mutants.actual_to_end`): RED. (TC-7221)
- **LLR-5933.2 — Unwanted.** If the ladder lists no record for a stage, then the system shall give
  the stage no actual working days.
  - Threshold: the 8 `agreement.rows` with `ladder` `null` read `compilation` `null` (among them
    `Larguísima`, 1,788 working days on its stored span, and the edge days); 8/8.
  - *NC:* count every `done` stage with a start and a closed day → `Larguísima` reads a number:
    RED. (TC-7222)
- **LLR-5933.3 — Ubiquitous.** The system shall keep the Plan's finished stages and sizing ladder
  as they are: `plan.py` is not changed by this increment.
  - Threshold: `git diff 489c32c -- taskboard/plan.py` empty at E4; batch 8's
    `tests/test_plan_ladder.py` (TC-6726..TC-6736, TC-6765, TC-6769) green on the R2 tree; 2/2.
  - *NC:* move the count into `postmortem.py` and change `plan._real_days` to call it with an
    elapsed count → TC-6726 RED. (TC-7223)

### 4.5 The roadblocks (HLR-5934)

- **LLR-5934.1 — Ubiquitous.** The system shall give one roadblock row per entry of kind
  `roadblock` of the project, in stored order, with its id, stage, text, owner, opened day and
  resolved day — the earliest day of an entry of kind `resolved` whose parent is it, none when it
  has none.
  - Threshold: `acme.roadblocks.rows` `e03`, `e07`, `e09`, `e12`, resolved 2026-10-26,
    2026-12-03, 2026-12-08 and none; 1/1.
  - *NC:* take the roadblock's `next` as its resolution → `e03` resolved 2026-10-15: RED.
    (TC-7224)
- **LLR-5934.2 — Ubiquitous.** The system shall count a roadblock's days open as the working days
  from its opened day to its resolved day.
  - Threshold: `acme.roadblocks.rows` days open 9, 7, 6 (the three resolved); `app` `m02` 7;
    2/2.
  - *NC:* calendar days → `e03` 13 (`mutants.calendar_days`); or both ends counted → 10
    (`mutants.open_inclusive`): RED. (TC-7225)
- **LLR-5934.3 — Event.** When a roadblock has no resolved day, the system shall count its days
  open to the project's end day.
  - Threshold: `acme` `e12` 4 (opened 2026-12-07, end day 2026-12-11); `initech` `i01` 6 (to
    TODAY); `end_day.acme_reopened` `e12` 9; 3/3.
  - *NC:* count to TODAY for a closed project → `acme` `e12` 9 (`mutants.end_today`): RED.
    (TC-7226)
- **LLR-5934.4 — Ubiquitous.** The system shall count a roadblock's days without follow-up as the
  sum, over its notes — the roadblock, then its follow-ups by day and stored order, each up to the
  end of its life (its resolved day, else the end day) — of the working days from the follow-up
  date in force to the day the next note was written (or the end of its life), each counted only
  when that note was written before that date and the date is before that day; the date in force
  after a note is the `next` of the latest follow-up so far carrying one, else the roadblock's own
  (batch 7's rule, LLR-5712.2, note by note).
  - Threshold: `acme.roadblocks.rows` days without follow-up 5 (3 before the follow-up of
    2026-10-20, 2 before the resolution), 2, 5, 2; `initech` `i01` 4; `app` `m02` 5; 3/3.
  - *NC:* the last interval only (the tray's current silence) → `e03` 2
    (`mutants.silent_last_only`): RED. (TC-7227)
- **LLR-5934.5 — Unwanted.** If a roadblock's resolved day is before its opened day, then the
  system shall count 0 days open and 0 days without follow-up for it.
  - Threshold: `hostil.roadblocks.rows` `x02` (opened 2026-12-14, resolved 2026-12-01): 0 and 0;
    1/1.
  - *NC:* ignore an early resolution and count to the end day → 4
    (`mutants.resolved_ignored_when_early`): RED. (TC-7228)
- **LLR-5934.6 — Unwanted.** If an entry's day is out of reach, then the system shall leave it out
  of every section and count it in `skipped_entries`.
  - Threshold: `hostil.skipped_entries` 2 (`x01` 0001-01-01, `x05` 9999-12-31); neither in
    `hostil.roadblocks.rows` nor `hostil.entries.weeks` (3 weeks); `acme.skipped_entries` 0; 3/3.
  - *NC:* bucket `x05` → the weeks run to year 9999 and raise `OverflowError`: RED. (TC-7229)

### 4.6 The roadblocks by owner (HLR-5935)

- **LLR-5935.1 — Ubiquitous.** The system shall total the roadblock rows per owner handle (none
  for an entry with no owner) as their count, the ones with no resolved day, the sum of their days
  open and the sum of their days without follow-up.
  - Threshold: `acme.roadblocks.owners` `maria` 2 / 1 open / 13 / 7, `jorge` 1 / 0 / 7 / 2, none
    1 / 0 / 6 / 5; `initech` none 1 / 1 / 6 / 4; 2/2.
  - *NC:* leave out the roadblocks with no owner → `acme` has 2 owner rows, not 3: RED.
    (TC-7230)
- **LLR-5935.2 — Ubiquitous.** The system shall order the owners by count, highest first, then by
  days open, highest first, then by the order of their first roadblock.
  - Threshold: `acme.roadblocks.owners` labels `@maria`, `@jorge`, `no owner`; 1/1.
  - *NC:* by name → `@jorge`, `@maria`, `no owner` (`mutants.owner_alpha`): RED. (TC-7231)
- **LLR-5935.3 — Ubiquitous.** The system shall label an owner `@<handle>`, and the roadblocks
  with no owner `no owner` (`messages.no_owner`, equal to `views.STAGE_OWNERLESS`).
  - Threshold: `acme.roadblocks.owners` labels; `messages.no_owner` equals the shipped
    `views.STAGE_OWNERLESS`; 2/2.
  - *NC:* format every owner as `@<handle>` → the last row reads `@None`: RED. (TC-7232)

### 4.7 The entries by kind per ISO week (HLR-5936)

- **LLR-5936.1 — Ubiquitous.** The system shall count each entry of the project in the ISO week of
  its day, Monday first, per kind in the order `roadblock`, `note`, `task`, `followup`,
  `resolved` (`entries.ENTRY_KINDS`), each week keyed `YYYY-Www` with its Monday.
  - Threshold: `acme.entries.weeks` `2026-W48` (Monday 2026-11-23) counts [1, 1, 1, 1, 0] — its
    Sunday note of 2026-11-29 included —, `2026-W49` [1, 0, 0, 0, 1]; 1/1.
  - *NC:* weeks from Sunday → `2026-W48` [1, 1, 0, 0, 1] (`mutants.sunday_weeks`): RED.
    (TC-7233)
- **LLR-5936.2 — Ubiquitous.** The system shall give every week from the first week holding an
  entry of the project through the last, a week with none counting zeros.
  - Threshold: `acme.entries.weeks` 14 weeks `2026-W37` … `2026-W50`, `2026-W38` all zeros;
    `app` 7 weeks `2026-W23` … `2026-W29`; `globex` none; 3/3.
  - *NC:* only weeks with entries → 7 (`mutants.sparse_weeks`): RED. (TC-7234)
- **LLR-5936.3 — Ubiquitous.** The system shall total the project's counted entries per kind.
  - Threshold: `acme.entries.totals` [4, 4, 2, 2, 3]; `hostil` [1, 0, 0, 1, 1]; 2/2.
  - *NC:* total over the stored entries, out-of-reach ones included → `hostil` [2, 1, 0, 1, 1]:
    RED. (TC-7235)

### 4.8 The unforeseen tasks (HLR-5937)

- **LLR-5937.1 — Ubiquitous.** The system shall take a task's added day as the day of the latest
  project move into the project that is not an undo (source `moved`), else the day of its
  `created` stamp when that reads as a moment (source `created`), else the day of its first birth
  record in file order (source `history`, LLR-4304.2), else unknown.
  - Threshold: `acme.unforeseen.rows` `Integrar pasarela de pagos` `moved` 2026-10-14 (created
    2026-09-10 in Sitio Initech), the others `created`; `Bitácora heredada` added 2026-08-28 from
    history (foreseen); `unreadable.unforeseen.rows` `Integrar pasarela de pagos` `created`
    2026-09-10 (no record read); 3/3.
  - *NC:* the created stamp first → `Integrar pasarela de pagos` `created` 2026-09-10 in `acme`:
    RED. (TC-7236)
- **LLR-5937.2 — Ubiquitous.** The system shall list as unforeseen each task of the project whose
  added day is after the start day, by added day then board order, and count the others with a
  known added day as foreseen.
  - Threshold: `acme.unforeseen` start 2026-09-07, total 12, foreseen 7, rows `Integrar pasarela
    de pagos` 2026-10-14, `Ajustar contraste del botón` 2026-10-20, `Migrar cuentas heredadas`
    2026-11-03, `Corregir textos legales` 2026-11-24; `app` `Notificaciones push` 2026-07-20;
    2/2.
  - *NC:* on or after the start → `Checklist de lanzamiento` (2026-09-07) listed
    (`mutants.on_start_day`): RED. (TC-7237)
- **LLR-5937.3 — Unwanted.** If a task's added day is unknown, then the system shall count it in
  `unknown` and give the note `1 task has no known added day`, or `<n> tasks have no known added
  day` for more than one.
  - Threshold: `acme.unforeseen` unknown 1 (`Nota sin fecha`), note `messages.unknown_one`;
    `hostil` unknown 2 (`Con zona`, created with an offset; `Del año 9999`), note `2 tasks have no
    known added day`; 2/2.
  - *NC:* read the offset stamp → `hostil` unknown 1: RED. (TC-7238)
- **LLR-5937.4 — Unwanted.** If the project has no start day, then the system shall list no
  unforeseen task, count none as foreseen and give the note `no start day — no stage of this
  project has started`.
  - Threshold: `project_start.no_start.unforeseen` rows `[]`, foreseen 0, notes
    [`messages.no_start`]; `project_start.after_end` the same; 2/2.
  - *NC:* count every task as foreseen → foreseen 1: RED. (TC-7239)

### 4.9 The due-date slips (HLR-5938)

- **LLR-5938.1 — Ubiquitous.** The system shall count a slip for each of the project's date
  changes of field `due`, not an undo, whose `from` and `to` are stored days with `to` at least one
  working day later, its working days the working days from `from` to `to`.
  - Threshold: `acme.slips.rows` `Maquetar home` 2 slips 10 days (5 + 5), `API de pagos` 1 / 9,
    `Pruebas de carga` 1 / 9 (its pull-in of 2026-11-20 not a slip), `Migrar cuentas heredadas`
    1 / 4 (its Friday-to-Saturday move not a slip); `initech` `Wireframes` 1 / 10; 2/2.
  - *NC:* any move → `Pruebas de carga` 2 slips (`mutants.any_move`); a later move of 0 working
    days counted → `Migrar cuentas heredadas` 2 (`mutants.zero_slips`): RED. (TC-7240)
- **LLR-5938.2 — Ubiquitous.** The system shall give one slip row per task with at least one slip
  — its slips, working days, first due (the first stored day among its due changes' `from` then
  `to`, in order) and current stored due — ordered by working days, then slips, highest first,
  then by board order, and total the tasks, slips and working days.
  - Threshold: `acme.slips` rows `a03`, `a04`, `a05`, `a13`, `a07`; `tasks` 5, `slips` 6, `days`
    37; `Maquetar home` first due 2026-10-02, due 2026-10-16; 2/2.
  - *NC:* tie-break by file order → `a04`/`a05` swap on the reversed records
    (`order.reversed_equal` false): RED. (TC-7241)
- **LLR-5938.3 — Unwanted.** If a due change's `from` or `to` is null, not a day, or out of reach,
  then the system shall not count it as a slip.
  - Threshold: `acme` `Ajustar contraste del botón` (set from null) and `Corregir textos legales`
    (cleared to null) have no row; `hostil` `h-t1`: `mañana` → 2026-12-18 and 2026-12-18 →
    `9999-12-31` not slips, 2026-12-16 → 2026-12-18 one slip of 2 (`hostil.slips.rows`); 2/2.
  - *NC:* no reach → `9999-12-31` raises `IndexError` (`mutants.no_reach`): RED. (TC-7242)
- **LLR-5938.4 — Event.** When a slipped task is no longer on the board, the system shall keep its
  row with no title and no current due.
  - Threshold: `acme.slips.rows` `a13` (deleted «Banner navideño»): title `null`, due `null`, 1
    slip, 5 days; 1/1.
  - *NC:* drop rows of tasks not on the board → `tasks` 4: RED. (TC-7243)
- **LLR-5938.5 — Event.** When a date change of field `due` carries `"undo": true`, the system
  shall withdraw the latest slip counted for that task whose `from` and `to` are the undo's `to`
  and `from`.
  - Threshold: `acme.slips.rows` `Migrar cuentas heredadas` 1 slip, 4 days — its move of
    2026-11-16 from 2026-11-20 to 2026-11-27, undone a minute later, withdrawn; 1/1.
  - *NC:* ignore `undo` → 2 slips, 9 days (`mutants.undo_ignored`): RED. (TC-7258)

### 4.10 The phase lead times (HLR-5939)

- **LLR-5939.1 — Ubiquitous.** The system shall read, per task, the project's phase moves in
  order, each opening a stay in its `to` phase that the task's next phase move closes, its lead
  time the working days from the opening day to the closing day.
  - Threshold: `acme.phases.rows` `Backlog` max 63 (`Checklist de lanzamiento`, 2026-09-07 to
    2026-12-07), `Revisión` median 4; 2/2.
  - *NC:* both ends counted → `Backlog` median 10, max 64 (`mutants.lead_inclusive`): RED.
    (TC-7244)
- **LLR-5939.2 — Ubiquitous.** The system shall give, per phase of the board in the board's order
  that holds at least one stay, the count of closed stays, their median and maximum (none with no
  closed stay) and the count of stays still open.
  - Threshold: `acme.phases.rows` `Backlog` 10 / 9 / 63 / 0, `Doing` 10 / 7 / 22 / 0, `Revisión`
    5 / 4 / 5 / 0, `Done` 0 / none / none / 11; `initech` `Backlog` 1 / 9 / 9 / 1, `Doing` 0 open
    1; 2/2.
  - *NC:* FLOW's median → `Doing` 6.5 (`mutants.float_median`): RED. (TC-7245)
- **LLR-5939.3 — Unwanted.** If a stay's phase is not a phase of the board, then the system shall
  leave it out of the rows and count it in `left_out`.
  - Threshold: `hostil.phases` `left_out` 1 (`Fase borrada`), rows `Backlog` 2 / 1 / 1 / 1 and
    `Doing` 1 / 0 / 0 / 0; `acme.phases.left_out` 0; 2/2.
  - *NC:* a row for `Fase borrada` → rows 2: RED. (TC-7246)

### 4.11 A partial history (HLR-5940)

- **LLR-5940.1 — Ubiquitous.** The system shall give the stage and slip sections the action log's
  first day as their `since`, and the phase section the phase moves' first day, both over the
  whole board.
  - Threshold: `acme.stages.since` and `acme.slips.since` 2026-09-01 (the plan kept that day, the
    board's first record with a `kind`), `acme.phases.since` 2026-05-25 (`App móvil`'s first
    kind-less move); the same three days in `app`, `globex`, `initech`, `hostil`; 2/2.
  - *NC:* the first record of the section's own kind → `slips.since` 2026-09-03: RED. (TC-7247)
- **LLR-5940.2 — Event.** When the project's start day is before a history-fed section's `since`,
  the system shall give that section the note `no data before <since as YYYY-MM-DD>`.
  - Threshold: `app.stages.notes` and `app.slips.notes` [`no data before 2026-09-01`],
    `app.phases.notes` empty (its start 2026-06-01 is after 2026-05-25); `hostil.phases.notes`
    [`no data before 2026-05-25`]; `acme` notes empty; 3/3.
  - *NC:* compare with the project's own first record → `app.stages.notes` empty: RED. (TC-7248)
- **LLR-5940.3 — Unwanted.** If a history-fed section has no `since` — no readable record
  carrying a text `kind` on the board for the stage and slip sections, no readable phase move for
  the phase section —, then the system shall give it the note `no data — the history holds no
  <what> yet`, `<what>` being `stage changes`, `date changes` or `phase moves`.
  - Threshold: `empty_history` (records `[]`): `stages.notes`, `slips.notes`, `phases.notes` the
    three texts of `messages.no_records` with `messages.what`; `since` none in each; 3/3.
  - *NC:* no note → empty notes: RED. (TC-7249)

### 4.12 Hostile stored values (HLR-5941)

- **LLR-5941.1 — Ubiquitous.** The system shall return names, titles, entry texts and handles as
  the board holds them, markup and control characters included; painting them as plain text is
  the view's (R3).
  - Threshold: `hostil` stage `[bold]Diseño[/bold]`, roadblock text `[red]Rojo[/red]`, task title
    `[red]Alerta[/red][2J` (as the loader leaves it) in `unforeseen.rows` and `slips.rows`; the
    same title held in memory with its ESC byte comes back with it (`texts.in_memory_title`);
    4/4.
  - *NC:* escape the markup → `\[bold]Diseño[/bold]`: RED. (TC-7250)
- **LLR-5941.2 — Unwanted.** If a stored day (a stage's start, end or closed day, a project's start
  date, a due date in a record, a task's `created`) is out of reach or not a day, then the system
  shall read it as no day, never raising.
  - Threshold: `hostil` `Borde` planned start none, `Del año 9999` unknown, `h-t1` due to
    `9999-12-31` not a slip; no exception; 3/3.
  - *NC:* no reach → `IndexError` (`mutants.no_reach`): RED. (TC-7251)
- **LLR-5941.3 — Unwanted.** If the board or the records hold any value of any type, then the
  system shall return a result or `None` without raising.
  - Threshold: `hostil`, `unreadable`, `unreadable_int`, `unknown_project` (5), each
    `skipped.cases` record alone (14) compile with no exception; 4/4.
  - *NC:* read `r["at"]` with no type guard → `"texto"` raises `TypeError`: RED. (TC-7252)

### 4.13 Pure and bounded (HLR-5942)

- **LLR-5942.1 — Ubiquitous.** The system shall compile without opening a file, reading the clock
  or the environment, or importing the app, the views or Textual.
  - Threshold: with `builtins.open`, `pathlib.Path.open`, `pathlib.Path.read_text` and the
    `date.today`/`datetime.now` seams of `taskboard.postmortem`, `taskboard.models`,
    `taskboard.entries`, `taskboard.plan` and `taskboard.dates` made to raise, `acme` and
    `hostil` come out equal; a fresh interpreter importing `taskboard.postmortem` has no
    `textual`, `taskboard.app`, `taskboard.views` in `sys.modules`; 2/2.
  - *NC:* read `date.today()` for an open project's end day → the patched run raises: RED.
    (TC-7253)
- **LLR-5942.2 — Ubiquitous.** The system shall leave the board, its projects, tasks and entries,
  and the records list as they were.
  - Threshold: `purity.inputs_unchanged` true (the records' JSON and `Board._serialized()` equal
    before and after); the records list's order unchanged; 2/2.
  - *NC:* sort the records list in place → its order changes: RED. (TC-7254)
- **LLR-5942.3 — Ubiquitous.** The system shall count working days equal to `dates.workdays_between`
  on the calendar given for every pair of days within reach.
  - Threshold: `workdays_check` 852 pairs (every pair of the fixture's stage days, 400 seeded
    pairs across the window `2006-12-03`–`2047-01-02`, the window's ends), 0 mismatches, both
    counts (elapsed and both ends); 1/1.
  - *NC:* index the window one day off → mismatches: RED. (TC-7255)
- **LLR-5942.4 — Unwanted.** If the board holds 2,000 tasks of the project, 32 stages and 1,000
  entries, and the records number 50,000, then the system shall compile within 0.2 s (best of 3
  runs, on Linux and on the CI's windows-latest).
  - Threshold: `performance.load` (`recipe`) within `threshold_seconds`, its result shaped as
    `performance.load_result` (32 stage rows, 200 roadblocks, 4 owners, 101 weeks, 2,000
    unforeseen); the reference engine took 0.118–0.127 s on Linux (`e1-notes.md`); 1/1.
  - *NC:* count each interval with `dates.workdays_between` day by day, or sort and scan the
    whole record list per section → over 0.2 s: RED. (TC-7256)
- **LLR-5942.5 — Unwanted.** If the project's 1,000 entries spread over the whole reach window
  (40 years), then the system shall compile within 0.2 s (best of 3 runs) with every week of that
  span.
  - Threshold: `performance.wide` → `performance.wide_result` 1,999 weeks `2006-W48` …
    `2045-W11`, totals [0, 1000, 0, 0, 0], against the 50,000 load records; 2/2.
  - *NC:* step weeks day by day through the span → over 0.2 s: RED. (TC-7257)

## 5. Acceptance tests (black-box, through `compile_postmortem`)

Every AT calls `taskboard.postmortem.compile_postmortem` at layer 0 over the fixture board built
from `examples.json` `fixture.board_json` (written to `tmp_path` and loaded with
`models.Board.load`, so the board is the one a user's file gives), the fixture records
`fixture.history_jsonl`, the MX calendar of `calendar` and TODAY frozen to `today`; every
expected value is read from `examples.json`.

- **AT-5930** — Portal Acme, closed. Compile `p-acme` → `acme` (closed, end 2026-12-11 `closed`,
  start 2026-09-07); `p-app` → end 2026-09-07 `last activity`; `p-initech` → end TODAY `today`;
  `p-nada` → `None`.
  - Covers HLR-5930, LLR-5930.1–.8.
- **AT-5931** — a damaged log. The fixture records, reversed, compile to `acme`; `hostil` reads
  `skipped_records` 12; `None` gives the unreadable notes.
  - Covers HLR-5931, LLR-5931.1–.7.
- **AT-5932** — planned against actual. `acme.stages.rows` (planned as first set, 9/10/25/5/2
  against 11/13/32/10/4) and `app.stages.rows` (stored plan).
  - Covers HLR-5932, LLR-5932.1–.6.
- **AT-5933** — the ladder agrees. Every fixture stage against `plan.finished_stages` of the
  board → `agreement`, 0 mismatches.
  - Covers HLR-5933, LLR-5933.1–.3.
- **AT-5934** — roadblocks. `acme.roadblocks.rows` (9/5, 7/2, 6/5, 4/2), `initech` (6/4).
  - Covers HLR-5934, LLR-5934.1–.6.
- **AT-5935** — by owner. `acme.roadblocks.owners` `@maria`, `@jorge`, `no owner`.
  - Covers HLR-5935, LLR-5935.1–.3.
- **AT-5936** — entries per week. `acme.entries` (14 weeks, totals [4, 4, 2, 2, 3]).
  - Covers HLR-5936, LLR-5936.1–.3.
- **AT-5937** — the unforeseen. `acme.unforeseen` (4 rows, 7 foreseen, 1 unknown).
  - Covers HLR-5937, LLR-5937.1–.4.
- **AT-5938** — slips. `acme.slips` (5 tasks, 6 slips, 37 working days).
  - Covers HLR-5938, LLR-5938.1–.5.
- **AT-5939** — lead times. `acme.phases`.
  - Covers HLR-5939, LLR-5939.1–.3.
- **AT-5940** — partial history. `app` notes `no data before 2026-09-01`; `empty_history` notes.
  - Covers HLR-5940, LLR-5940.1–.3.
- **AT-5941** — hostile. `hostil`, `unknown_project`, each `skipped.cases` record: no exception,
  the values of `hostil`.
  - Covers HLR-5941, LLR-5941.1–.3.
- **AT-5942** — pure and bounded. AT-5930's compilations rerun under the patched clock and file
  seams give the same results; the two timed cases return in time.
  - Covers HLR-5942, LLR-5942.1–.5.

## 6. Slice of functions to change (verified at file:line on `489c32c`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/postmortem.py` (new) | constants `CLOSED_STATUSES`, `REACH = dates.LIMIT_DAYS`, the kind table `KINDS` (`phase`, `date`, `project`, `stage_added`, `stage_changed`, `status`), `DUE = "due"`, `LOG`, `WHAT`, the messages `NO_OWNER`, `GAP_BEFORE`, `NO_RECORDS`, `UNREADABLE`, `NO_START`, `UNKNOWN_ONE`, `UNKNOWN_MANY`, the six `WHY_*` | new | LLR-5930.2, LLR-5931.2, LLR-5931.6, LLR-5932.6, LLR-5935.3, LLR-5937.3, LLR-5937.4, LLR-5940.2, LLR-5940.3, LLR-5931.7 |
| 2 | `taskboard/postmortem.py` | the result types `Postmortem`, `Stages`/`StageRow`, `Roadblocks`/`RoadblockRow`/`OwnerRow`, `EntryWeeks`/`WeekRow`, `Unforeseen`/`AddedRow`, `Slips`/`SlipRow`, `Phases`/`PhaseRow` (frozen dataclasses, I-R2-3) | new | LLR-5930.1 |
| 3 | `taskboard/postmortem.py` | `_Workdays(cal, today)` with `between(a, b)` and `through(a, b)` | new: cumulative working days over TODAY ± `REACH`, two lookups a count | LLR-5942.3, LLR-5942.4 |
| 4 | `taskboard/postmortem.py` | `_moment(at)`, `_day(value, today)` | new: a naive ISO moment; a stored day within reach through `models.parse_iso` | LLR-5931.4, LLR-5941.2 |
| 5 | `taskboard/postmortem.py` | `_read(records, project_id, task_project, today)`, `_fields_read(kind, record)`, `_belongs(kind, record, project_id, task_project)` | new: one pass in file order; the project's records per kind sorted by moment then file index; its tasks' first births; `skipped`; the two `since` days | LLR-5931.1–.7, LLR-5937.1, LLR-5940.1 |
| 6 | `taskboard/postmortem.py` | `_end_day(project, own, stages, entries, today)`, `_start(project, stages, end, today)` | new | LLR-5930.3–.7 |
| 7 | `taskboard/postmortem.py` | `_ladder_days(project, stage, cal)`, `_why(stage)`, `_stages(...)` | new: the shipped `plan.finished_stages` over a one-stage view (R-E1-R2-3); the first set; planned through count | LLR-5932.1–.6, LLR-5933.1, LLR-5933.2 |
| 8 | `taskboard/postmortem.py` | `_roadblocks(entries, end, wd, today)` | new: resolved and follow-ups grouped by parent in one pass; the note-by-note silence; the owners | LLR-5934.1–.6, LLR-5935.1–.3 |
| 9 | `taskboard/postmortem.py` | `_entry_weeks(entries, today)` | new | LLR-5936.1–.3 |
| 10 | `taskboard/postmortem.py` | `_unforeseen(board, project_id, births, own, start, today, read_ok)` | new: a project move that is not an undo | LLR-5937.1–.4 |
| 11 | `taskboard/postmortem.py` | `_slips(board, own, wd, today, read_ok, since, start)` | new: field `due`; an undo withdraws the slip it reverses | LLR-5938.1–.5 |
| 12 | `taskboard/postmortem.py` | `_phases(board, own, wd, read_ok, since, start)` | new: stays per task; `plan._median` (LLR-5823.6) | LLR-5939.1–.3 |
| 13 | `taskboard/postmortem.py` | `_notes(source, read_ok, since, start)` | new | LLR-5931.7, LLR-5940.2, LLR-5940.3 |
| 14 | `taskboard/postmortem.py` | `compile_postmortem(board, records, project_id, cal, today)` | new: the one public call (interfaces §R2→R3) | LLR-5930.1, LLR-5930.8, LLR-5941.3, LLR-5942.1, LLR-5942.2 |
| — | `taskboard/plan.py` | `finished_stages` (`plan.py:290-311`), `_median` (`plan.py:323-327`), `EDGE_DAYS` (`plan.py:41`), `SIZE_MAX` (`plan.py:33`) | reused, unchanged | LLR-5933.1–.3, LLR-5939.2, LLR-5932.6 |
| — | `taskboard/entries.py` | `project_entries` (`entries.py:129-163`), `ENTRY_KINDS` (`entries.py:34`) | reused, unchanged | LLR-5934.1, LLR-5936.1 |
| — | `taskboard/models.py` | `project_stages` (`models.py:1260`), `parse_iso` (`models.py:782`), `normalise_stage_id` (`models.py:1175`), `PROJECT_STATUSES` (`models.py:59`) | reused, unchanged | LLR-5932.1, LLR-5941.2, LLR-5930.2 |
| — | `taskboard/dates.py` | `Calendar`, `workdays_between` (`dates.py:173`), `LIMIT_DAYS` (`dates.py:33`) | reused, unchanged | LLR-5942.3 |

**Count:** 14 slice units (about 30 names) in 1 source file, `taskboard/postmortem.py` (new),
inside the increment's budget of one file (COMMISSION.md R2 row). No other source file changes:
`plan.py`, `entries.py`, `models.py` and `dates.py` are reused as they are. `postmortem.py` imports
`models`, `dates`, `entries` and `plan` only, which import no Textual, app or views at module level
(checked: `sys.modules` after `import taskboard.plan, taskboard.entries` holds `taskboard`,
`boards`, `dates`, `entries`, `history`, `models`, `people`, `plan`, `suggest`).

## 7. Windows-first record

No key, terminal feature or system call is added: the engine is pure. `datetime.fromisoformat`,
`date.isocalendar` and `date.toordinal` behave the same on Windows; the only Windows risk is time,
so LLR-5942.4–.5 run on the CI's windows-latest too (R-E1-R2-16).

## 8. Counts

13 HLR (HLR-5930..HLR-5942), 59 LLR (LLR-5930.1..LLR-5942.5, LLR-5938.5 included), 13 AT
(AT-5930..AT-5942), 59 TC (TC-7200..TC-7258); 1 source file, 14 slice units. Every LLR has one
exact negative control. 72 requirements, under the ~80 bound: no split needed.

## Amended canon requirements

None. Checked and left unchanged: `HLR-5822` / `LLR-5822.1`–`.6` (the ladder's count, reused as
the actual days, LLR-5933.1); `LLR-5823.6` (the median, reused); `HLR-5712` / `LLR-5712.1`–`.2`
(the open roadblocks and `silent_days` stay calendar days for the tray and the stage strip; the
compilation applies the same rule in working days over a roadblock's whole life, a divergence
recorded as R-E1-R2-4, not a change); `LLR-4304.2` (the first birth record in file order, reused
for the added day); `LLR-5112.8` (the 20-year bound, reused as "within reach"); `LLR-5729.4` /
R-E3-B8-7 (the edge days, reused); `HLR-5121` / `LLR-5121.3` (the working-day count, matched by
the index, LLR-5942.3). No canon requirement is superseded. R1 owns the canon rows of
`history.read` and the record kinds.

## Cross-increment seams

- **R1 (the action log)** writes the records R2 reads. I-R2-1 lists the five kinds and their
  fields as R2 reads them; I-R2-2 asks R1 to record a project's status change (`completed`,
  `cancelled`), which US-5902's list does not name — without it, a closed project's end day falls
  back to its last activity (LLR-5930.4). The shipped `history.read` skips every record whose
  `task` or `to` is not text; R1's every-kind view (`history.read(board_path, every_kind=True)`,
  R1's HLR-5922) keeps every kind of its table and gives a legacy line `"project": null`, which
  R2 reads as "the task's current project" (I-R2-1 asks R1 to keep a legacy line's `project`
  when it carries one); a `status` record needs a row in R1's table (I-R2-2).
- **R3 (the view and the `H` section)** calls `compile_postmortem(board, records, project_id,
  models.board_calendar(board), date.today())`, with `records` from
  `history.read(board.path, every_kind=True)` or `None` when that read raises `OSError`,
  `ValueError` or `RecursionError` (I-R2-4, the guard of LLR-4304.12). It paints every name, title, text and note as plain text (`markup=False` or
  escaped), the days and deltas in its own format, `OwnerRow.label` as given, a `None` title as
  its own words for a deleted task, and states the unit: every count is in working days.
- **The Plan (batch 8)** is unchanged: its ladder and the compilation read the same count
  (LLR-5933.1).
