# Requirements — taskboard — incR2, the metrics engine (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R2, US-5904, US-5905; PLAN-A §"project
postmortem metrics, as batch 9"); pinned interfaces: `.dev-flow/2026-12-18-batch-02/interfaces.md`
§R1→R2 and §R2→R3 (I-R2-1..I-R2-5 as ruled in `00-e1-rulings.md`; I-R2-4 withdrawn by
R-E3-B9-13). Base `489c32c` at E1. The E3 correction (`e3-corrections.md`; rulings R-E3-B9-9..15
of `00-e3-rulings.md`) is written against `d6d9681`, the tree with R0a, R0b and R1 integrated.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5904..US-5905, HLR-5930..HLR-5942, LLR-5930.1..LLR-5942.5, AT-5930..AT-5942,
>   TC-7200..TC-7258. E3 adds LLR-5930.9/TC-7259, LLR-5930.10/TC-7260, LLR-5931.8/TC-7261,
>   LLR-5932.7/TC-7262, LLR-5932.8/TC-7263, LLR-5934.7/TC-7264, LLR-5938.6/TC-7265,
>   LLR-5939.4/TC-7266, LLR-5939.5/TC-7267, the route case TC-7268 and the tray cross-check
>   TC-7269. LLR-5931.5 (TC-7212) and LLR-5931.7 (TC-7214) are withdrawn. The R2 integration
>   adds LLR-5932.9/TC-7270 (R-E3-B9-19, `StageRow.size_end`).
> - Every computed value, day, count, label and exact message in this file is read from
>   `incR2/examples/examples.json`, produced by `examples/compute_examples.py`.
>   - Run it with `/home/javierg/github/taskboard/.venv/bin/python` from the worktree root. The
>     script forces a throwaway HOME before importing `taskboard` and is a reference engine
>     written to the rules below.
>   - It imports the shipped `history.append_records`, `history.read`, `history.history_path`,
>     `history.KIND_KEYS`, `models.project_stages`, `models.parse_iso`,
>     `models.normalise_stage_id`, `models._board_holidays`, `models.Board`, `models.Project`,
>     `models.Task`, `entries.project_entries`, `entries.open_roadblocks`,
>     `entries.ENTRY_KINDS`, `plan.finished_stages`, `plan._real_days`, `plan._median`,
>     `plan.EDGE_DAYS`, `plan.SIZE_MAX`, `views.silent_wd`, `dates.workdays_between`,
>     `dates.add_workdays` and `dates.last_workday_on_or_before` (the size end's oracle,
>     R-E3-B9-19), `dates.LIMIT_DAYS` and `dates.Calendar`.
>   - It writes its board and history files under that HOME, and nothing else but
>     `examples.json`. Each threshold names its `examples.json` key; none is typed by hand.
> - TODAY for every threshold is Friday 2026-12-18 (`today`, `today_weekday`). The board
>   calendar of every example is weekend {5, 6} plus Mexico's national holidays (`calendar`), as
>   the fixture board's `settings.calendar` names.
> - The fixture (`fixture`) is compiled as the shipped `Board.load` reads it back from its file
>   (`fixture.round_trip_equal`). It is the board «Desarrollo» of a small Mexican studio, with
>   phases `Backlog`, `Doing`, `Revisión`, `Done`, 20 tasks (`fixture.board_json`) and five
>   projects:
>   - «Portal Acme» (completed, its whole life in the action log);
>   - «App móvil» (completed before the action log began: partial history);
>   - «Campaña Globex» (cancelled);
>   - «Sitio Initech» (open);
>   - «Hostil» (hostile stored values).
> - The fixture's history file (`fixture.history_jsonl`, 135 lines) holds 118 lines written by
>   R1's real writer (`history.append_records`, one call per board write, `undo=True` for an
>   undo's write) and 17 damaged lines. R1's every-kind reader returns 120 records and skips 15
>   (`fixture.reader`). Every compilation below reads those 120 records (R-E3-B9-11).
> - The rulings this file applies are R-E1-R2-1..R-E1-R2-16 of `e1-notes.md`, as accepted by
>   `00-e1-rulings.md` (R-E1-B9-n) and amended by `00-e3-rulings.md` (R-E3-B9-9..15 and the
>   owner's verdict on the R3 round). The record shapes R2 reads are R1's, pinned in
>   `incR1/01-requirements.md` §1 "Every-kind record".

## 1. Scope

**In:**
- `taskboard/postmortem.py` (new, pure): `compile_postmortem(board, records, project_id, cal,
  today) -> Postmortem | None` and the result's types (I-R2-3 as amended by R-E3-B9-15).
  - The six sections of US-5904: stages planned against actual, roadblocks and their owners,
    entries by kind per ISO week, the unforeseen tasks, the date slips and the phase lead times.
  - The closed project, its end day and its start day; the project's plan against actual and
    its summary row (the «Closed projects» table of the `H` report).
  - Every working-day count R3 draws, so R3 counts none (R-E3-B9-15): a stage's start shift and
    an active stage's days so far, each roadblock's follow-up days and silent spans, each slip's
    chain of values, the p90 and the lead time.
  - The gap notes of a partial history; the records read and the ones skipped; the agreement
    with the Plan's sizing ladder (US-5905).
- `taskboard/plan.py`: `stage_days(stage, cal) -> int | None` becomes public, and
  `finished_stages` calls it for each stage (R-E3-B9-12). The ladder's results do not change.
- Hostile input, through R1's reader: damaged lines (the reader's to skip and count), records
  whose moment is out of reach, stored days out of reach or at the edge of the date range,
  markup and control characters in names, titles and texts, an unknown project id, a board
  with no projects; a 2,000-task, 50,000-record board and 1,000 entries spread over 40 years,
  each timed.

**Not in:**
- Writing any record. R1 owns `history.py`, the record kinds and `history.read`.
  - R2 reads R1's records exactly as R1's every-kind reader returns them (R-E3-B9-9), through
    one table, so a renamed kind or field changes one line.
  - A legacy line carries no `project` (R-E3-B9-10); R2 finds its task's project on that day
    itself (LLR-5931.8).
  - The task's `blocked` records are read by R1 and ignored here: the roadblocks of US-5904 are
    the entry log's (`entries.py`), the only ones with an owner and a follow-up.
- Reading any file. The caller reads `history.jsonl` with `history.read(board_path,
  every_kind=True)` (R1) and passes the records.
  - That reader never raises: a file it cannot read gives `[]` and its own skipped count, and
    the postmortem then says "no data" (R-E3-B9-13; I-R2-4 withdrawn).
  - The caller builds the calendar with `models.board_calendar(board)` and passes
    `date.today()`. An inaccessible board is never compiled: the caller has no board to pass.
  - The view, its key, the palette entry and the `H` section (R3), including how a day, a delta
    or a handle is painted, are R3's.
- Changing the Plan's ladder results, `entries.py`, the tray or the FLOW view.
  - The tray counts its «no follow-up» in working days since R0b (R-OWN-9-2, R-E3-B9-3), the
    rule the compilation applies over a roadblock's whole life (TC-7269 checks one against the
    other).
  - FLOW's cycle time stays in calendar days with a `.5` median: flagged as R-E1-R2-8,
    unchanged.
- Deleted tasks and entries leave no trace on the board. A slip of a deleted task or a removed
  stage keeps its row with no title (LLR-5938.4); a deleted task is not counted as unforeseen; a
  deleted entry is gone.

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
- *Signed working days from a to b*: the working days from a to b when b is not before a, else
  minus the working days from b to a.
- *Record*: one dict of the list `history.read(board_path, every_kind=True)` returns (R1's
  "every-kind record"): a text `kind`, the kind's keys, `undo: true` only on a record an undo
  wrote, and `at`, a naive moment `datetime.fromisoformat` reads. R2 relies on R1's validation
  of every field (R-E3-B9-9); it checks only the reach of the moment.
- *Moment* of a record: its `at`; its *day* is the moment's date.
- *Kinds R2 reads* (`constants.kinds`, R1's names, one table):
  - *phase move*, `phase`: a legacy line (no `undo`, `project` null; `from` null marks a birth)
    or an undo's phase change (`undo: true`, `project` the task's project or null); fields
    `task`, `from`, `to`;
  - *date change*, `date`: `task`, `project` (the task's project after the change, null for
    the Inbox), `field` (`start`, `due`), `from` and `to` (days or null);
  - *project move*, `project`: `task`, `from` (the earlier project, null for the Inbox), `to`
    (the new one, equal to `project`);
  - *project date*, `project_date`: `project`, `field` (`start`, `due`), `from`, `to`;
  - *stage added*, `stage_added`: `project`, `stage`, `to` (the five-key stage);
  - *stage changed*, `stage_changed`: `project`, `stage`, `field` (`name`, `start`, `end`,
    `state`, `solo`), `from`, `to`;
  - *status change*, `status` (R-E3-B9-6): `project`, `from`, `to`.

  Every other kind R1 writes (`blocked`, `stage`, `deleted`, `board`, `entry_added`,
  `entry_removed`, `stage_removed`) is a kind R2 does not read.
- *R1-era record* (R-E3-B9-11): a record whose kind is not `phase`, or a `phase` record with
  `undo: true`. A legacy line is not one: R1 writes every phase change no undo made in today's
  shape (R1's LLR-5911.1, LLR-5916.2).
- *A task's project at a moment* (R-E3-B9-10): the `to` of the task's latest project move not
  later than that moment; before its first project move, that move's `from`; with no project
  move, the task's current project on the board.
- *The project's records*:
  - a phase move or date change whose `project` is the project's id, or, with `project` null,
    whose task was in the project at its moment;
  - a project date, stage added, stage changed or status change whose `project` is the
    project's id;
  - a project move whose `to` is the project's id.

  They are read in the order of their moments, ties by file order.
- *The action log's first day*: the earliest day of an R1-era record. *The phase moves' first
  day*: the earliest day of a phase move. Both are taken over the whole board (the log began
  for the board, not per project); `None` with none.
- *Closed project*: one whose `status` is `completed` or `cancelled` (`constants.closed_statuses`,
  two of `models.PROJECT_STATUSES`). `archived` hides a project; it does not close it.
- *End day*: the day the compilation counts open things up to (LLR-5930.3–.6); its *basis* is
  `closed`, `last activity` or `today` (`constants.basis`). An open project ends TODAY (the
  owner's «sí» to an open project's postmortem).
- *Start day* of the project: the earliest stored start of its stages that is not after its end
  day, else its own stored `start_date` under the same condition, else none (LLR-5930.7). It is
  the day "the project's first stage started" of US-5904.
- *Ladder days* of a stage: `plan.stage_days(stage, cal)` (R-E3-B9-12), the count
  `plan.finished_stages` keeps for that stage (start through closed day on `cal`,
  LLR-5822.1–.6); none for a stage the ladder leaves out.
- *First set* value of a stage's `start` (or `end`): the first stored day, in the order of the
  project's records of that stage — the `to` object's value of a stage added, the `from` then
  `to` of a stage changed of that field. This is "the plan as kept" of the round's definitions
  (R-E3-B9-14): the Plan's keep and the project form write a new stage as `stage_added` with
  its days (R1's LLR-5913.1), and a stage older than the log takes the value before its first
  recorded change, else its stored day.
- *Slip item*: a task's due (`date`, field `due`), a stage's end (`stage_changed`, field `end`)
  or the project's own due (`project_date`, field `due`); its *scope* is `task`, `stage` or
  `project` (`constants.scopes`).
- *Slip* (R-E3-B9-14): a change of a slip item, not an undo, from a stored day to a stored day
  at least one working day later, a cascaded move included. A change of a start is never a
  slip: the round shows a late start as «started N wd late» (the start shift).
- *Silent span* of a roadblock: the days after the follow-up date in force through the day the
  silence ended (the next note's day, or the end of the roadblock's life). Its working days are
  the tray's working-day count on that day (R-OWN-9-2, R0b's `views.silent_wd`).
- *Lead time* of a task (R-E3-B9-14, "from Next to Done"): the working days from the day of its
  first phase move into a phase between the board's first and last (the work began: `Next` on
  the round's board, `Doing` or `Revisión` on the fixture's) to the day of its first later move
  into the board's last phase (`Board.is_done`'s phase).
- *Median*: the shipped rule of the Plan (LLR-5823.6, `plan._median`): the middle value, for an
  even count the mean of the two middle values rounded half up.
- *p90*: the nearest-rank 90th percentile, the value at index ⌈0.9 k⌉ − 1 of the k sorted
  values, computed in integers as `(9k + 9) // 10 − 1`.
- *ISO week* of a day: `date.isocalendar()`'s year and week, written `YYYY-Www` (the FLOW view's
  key, `%G-W%V`); a week starts on Monday.
- *Result* (I-R2-3 as amended by R-E3-B9-15): `Postmortem(project_id, name, status, closed, end,
  end_basis, start, summary, stages, roadblocks, entries, unforeseen, slips, phases,
  skipped_records, skipped_entries)` with
  - `Summary(planned_start, planned_end, planned_days, actual_days, delta, roadblocks,
    days_open, days_silent, slips, slip_days, unforeseen, tasks, lead_median)`;
  - `Stages(rows, since, notes)`, `StageRow(stage_id, name, state, planned_start, planned_end,
    planned_days, planned_from, start, closed, start_shift, actual_days, so_far, delta, why,
    size_end)` (`size_end` added at the R2 integration, R-E3-B9-19);
  - `Roadblocks(rows, owners, notes)`, `RoadblockRow(entry_id, stage_id, text, owner, opened,
    resolved, days_open, days_silent, followups, silent)`, `SilentSpan(start, end, days)`,
    `OwnerRow(owner, label, count, open, days_open, days_silent)`;
  - `EntryWeeks(kinds, weeks, totals, notes)`, `WeekRow(week, monday, counts)`;
  - `Unforeseen(start, total, foreseen, rows, unknown, notes)`, `AddedRow(task_id, title, added,
    source)`;
  - `Slips(rows, slips, days, since, notes)`, `SlipRow(scope, ref_id, title, slips, days,
    values, current)`;
  - `Phases(rows, lead, left_out, since, notes)`, `PhaseRow(phase, count, median, p90, max,
    open)`, `LeadRow(count, median, p90, max)`.

  Days are `date` or `None`; `notes` is a tuple of exact texts, empty when the section is whole.
  The final shape, with one example per field, is in `e3-corrections.md` "For R3".
- *Messages and labels (exact; plain text, `messages`):* `no owner` (= `views.STAGE_OWNERLESS`),
  `@<handle>`, `no data before <YYYY-MM-DD>`, `no data — the history holds no <stage changes |
  date changes | phase moves> yet`, `no start day — no stage of this project has started`,
  `1 task has no known added day`, `<n> tasks have no known added day`, and the six reasons a
  stage has no actual days: `not done`, `no start day`, `no closed day`, `closed before it
  started`, `a day at the calendar's edge`, `over 260 working days`.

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
  (start) · R-E3-B9-15 (plan against actual, the summary row, an open project to today).
- **Statement:** The system shall compile one project of the board given, closed or not, from the
  board, its history records, its calendar and TODAY given as arguments, reading the project as
  closed exactly when its status is `completed` or `cancelled`, counting open things up to its
  end day from its start day, and giving its plan against actual and its summary row.
- **Validation:** `test` — `postmortem.compile_postmortem` at layer 0 over the fixture board.
- **Numeric pass threshold:** all LLR-5930.n thresholds.
- **Acceptance test(s):** AT-5930.
- **Negative control:** read an archived open project as closed: `end_day.initech_archived`
  reads closed `true` → TC-7201, AT-5930 RED.

### HLR-5931 — the history records read and skipped
- **Traceability:** US-5903 (the log stays readable when damaged) · interfaces §R1→R2 · I-R2-1 ·
  R-E1-R2-11, R-E1-R2-12 · R-E3-B9-9, R-E3-B9-10, R-E3-B9-11, R-E3-B9-13.
- **Statement:** The system shall read the project's records of the seven kinds as R1's
  every-kind reader returns them, in the order of their moments, legacy lines included, each
  task record by the project its task was in at that moment, ignore the kinds it does not read,
  and leave out and count every record whose moment is out of reach, never raising.
- **Validation:** `test` — `compile_postmortem` over the records `history.read(board_path,
  every_kind=True)` returns for the fixture's lines, the lines reversed, and each damaged line
  alone.
- **Numeric pass threshold:** all LLR-5931.n thresholds.
- **Acceptance test(s):** AT-5931.
- **Negative control:** read the records in file order: the reversed records give `Backlog` no
  closed stay and 10 open (`order.file_order_mutant.phases`), not `acme`'s 10 closed → TC-7208
  RED.

### HLR-5932 — stages, planned against actual
- **Traceability:** US-5904 "planned against actual, per stage" · R-E1-R2-5 (first set) ·
  R-E1-R2-2 (one unit) · R-E3-B9-14 (the plan as kept, over measured against the planned size) ·
  R-E3-B9-15 (start shift, days so far) · R-E3-B9-19 (size end).
- **Statement:** The system shall give one row per stage of the project with its plan as first
  set — from the history when it holds one, else the stored plan — its planned working days, its
  actual working days, the difference, its start shift, an active stage's days so far, the
  day its planned size ends, and the reason when it has no actual days.
- **Validation:** `test` — `compile_postmortem(...).stages`.
- **Numeric pass threshold:** all LLR-5932.n thresholds.
- **Acceptance test(s):** AT-5932.
- **Negative control:** take the last value set as the plan: `Desarrollo` reads planned end
  2026-11-20, not 2026-11-06 (`mutants.last_set`) → TC-7216 RED.

### HLR-5933 — the compilation and the ladder agree
- **Traceability:** US-5905 · HLR-5822 (canon, its results unchanged) · R-E1-R2-3 · R-E3-B9-12
  (I-R2-5: `plan.stage_days` public).
- **Statement:** The system shall read every stage's actual working days from the one count the
  Plan's sizing ladder uses, so the compilation and the ladder give each stage the same days,
  and leave the ladder's results as they are.
- **Validation:** `test` — every stage of every fixture project against `plan.finished_stages`
  and `plan.stage_days` of the same board and calendar; batch 8's ladder tests unchanged.
- **Numeric pass threshold:** all LLR-5933.n thresholds.
- **Acceptance test(s):** AT-5933.
- **Negative control:** count the actual to the stage's end instead of its closed day:
  `Descubrimiento` reads 10, the ladder 11 (`mutants.actual_to_end`) → TC-7221, AT-5933 RED.

### HLR-5934 — the roadblocks
- **Traceability:** US-5904 "roadblocks: count, days open, days without follow-up" · HLR-5712 /
  LLR-5712.2 (batch 7's «no follow-up» rule) · R-E1-R2-4 · R-OWN-9-2 and R-E3-B9-3 (the tray in
  working days) · R-E3-B9-14 (silent days use the tray's rule) · R-E3-B9-15 (follow-ups and
  silent spans).
- **Statement:** The system shall list every roadblock of the project's entry log with the
  working days it stayed open, its follow-up days, and its silent spans and working days without
  follow-up under the tray's rule, applied over its whole life, up to its resolution or the
  project's end day.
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

### HLR-5938 — the date slips
- **Traceability:** US-5904 "date slips (how many times, how many days)" · R-E1-R2-7 ·
  R-E1-B9-3 and E3-R2-4 (the project's own due) · R-E3-B9-14 (a later end or due, cascades
  included) · R-E3-B9-15 (the chain of values).
- **Statement:** The system shall count, per slip item of the project — a task's due, a stage's
  end, the project's own due — the times it moved later by at least one working day and the
  working days it moved, from the history's changes, a change undone not counted, and give the
  item's chain of values.
- **Validation:** `test` — `compile_postmortem(...).slips`.
- **Numeric pass threshold:** all LLR-5938.n thresholds.
- **Acceptance test(s):** AT-5938.
- **Negative control:** count every move, earlier ones too: `Pruebas de carga` reads 2 slips
  (`mutants.any_move`) → TC-7240 RED.

### HLR-5939 — the phase lead times
- **Traceability:** US-5904 "phase lead times" · the FLOW view's interval rule · LLR-5823.6 ·
  R-E1-R2-8 · E3-R2-5 (an undone move cancels) · R-E3-B9-14 (median and p90 per phase; the lead
  time from Next to Done).
- **Statement:** The system shall give, per phase of the board, the working days the project's
  tasks spent in it between two phase moves — their count, median, p90 and maximum — and the
  stays still open, a move undone cancelled, and the project's lead time from the start of work
  to done.
- **Validation:** `test` — `compile_postmortem(...).phases`.
- **Numeric pass threshold:** all LLR-5939.n thresholds.
- **Acceptance test(s):** AT-5939.
- **Negative control:** the FLOW view's `.5` median: `Doing` reads 6.5, not 7
  (`mutants.float_median`) → TC-7245 RED.

### HLR-5940 — a partial history says so
- **Traceability:** interfaces §R2→R3 "each section says when its data is missing" · the brief
  "each section says «no data before <date>»" · R-E1-R2-10 · R-E3-B9-11 (E3-R2-1: the R1-era
  rule, the notes in the app).
- **Statement:** The system shall give each section fed by the history a note when the history
  began after the project started, or holds nothing the section reads, with the exact text and
  the day its data begins.
- **Validation:** `test` — the notes of `App móvil` (partial), `Portal Acme` (whole) and the empty
  history, through R1's reader (TC-7268).
- **Numeric pass threshold:** all LLR-5940.n thresholds.
- **Acceptance test(s):** AT-5940.
- **Negative control:** take any record's day as the log's first day, legacy lines included:
  `App móvil` reads `since` 2026-05-25 and no note (`mutants.since_any_kind`) → TC-7247,
  TC-7268 RED.

### HLR-5941 — hostile stored values
- **Traceability:** E1 card "hostile input: size, control characters, markup, dates" ·
  LLR-5729.4 / R-E3-B8-7 (edge days) · R-E1-R2-11, R-E1-R2-13.
- **Statement:** The system shall return stored names, titles and texts as the board holds them,
  read a stored day out of reach or at the edge of the date range as no day, and compile any board
  and whatever R1's reader returns for any history file without raising.
- **Validation:** `test` — the `Hostil` project and each damaged line through R1's reader.
- **Numeric pass threshold:** all LLR-5941.n thresholds.
- **Acceptance test(s):** AT-5941.
- **Negative control:** read stored days with no reach: `Hostil` raises `IndexError`
  (`mutants.no_reach`) → TC-7251 RED.

### HLR-5942 — pure and bounded
- **Traceability:** interfaces §R2→R3 ("pure: no I/O, no app, no clock read") · the brief
  ("2,000 tasks and 50,000 history records compile in ≤ 200 ms") · R-E1-R2-16.
- **Statement:** The system shall compile from its arguments alone, reading no file, no clock and
  no app, changing none of its inputs, with every working-day count equal to the shipped count,
  within 0.2 s on the bound cases.
  - Stated for R3 (E3-R2-11): the cost is linear in the records; the reference engine took
    0.27 s for 250,000 records (`performance.cap_size`; timing in `e3-corrections.md`), so R3
    decides whether to compile in a worker.
- **Validation:** `test` — patched clock and file seams; the inputs compared before and after;
  timed runs (`tests/plan_fixture.timed` and `assert_within`: a warm-up, the best of 5, the GC
  paused, a printed `TIMING` line; R-E4-B8-12) on Linux and on the CI's windows-latest.
- **Numeric pass threshold:** all LLR-5942.n thresholds.
- **Acceptance test(s):** AT-5942.
- **Negative control:** count each interval day by day with `dates.workdays_between`: the load
  case passes 0.2 s → TC-7256 RED.

## 4. Low-level requirements

### 4.1 The compilation, the end day and the start (HLR-5930)

- **LLR-5930.1 — Ubiquitous.** The system shall return, for a project of the board, a
  `Postmortem` carrying the project's id, name and status, whether it is closed, its end day and
  basis, its start day, its summary, the six sections of I-R2-3 and the counts
  `skipped_records` and `skipped_entries`.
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
- **LLR-5930.9 — Ubiquitous.** The system shall give the project's plan against actual as the
  earliest planned start through the latest planned end of its stage rows, the planned working
  days on that span (at least 1), the actual working days from its start day through its end
  day, and their difference.
  - Threshold: `acme.summary` planned 2026-09-07–2026-11-18, 51 against 68, delta 17;
    `initech.summary` 29 against 34 (to TODAY: an open project), delta 5; `globex.summary` 10
    against 19; `project_start.no_start.summary` actual none, delta none; 4/4.
  - *NC:* the last value set as the plan → `acme.summary.planned_end` 2026-12-09, not
    2026-11-18 (`mutants.last_set_summary`): RED. (TC-7259)
- **LLR-5930.10 — Ubiquitous.** The system shall give the project's summary row as its count of
  roadblocks with their days open and days without follow-up, its slips with their working
  days, its unforeseen tasks against its tasks, and its median lead time, each the total of its
  section.
  - Threshold: `acme.summary` 4 roadblocks, 26 days open, 14 silent, 14 slips of 89 working
    days, 4 of 12 tasks unforeseen, lead median 8; for each of `acme`, `app`, `globex`,
    `initech`, `hostil` every figure equals its section's total (`roadblocks.rows`,
    `slips.slips`/`days`, `unforeseen.rows`/`total`, `phases.lead.median`); 2/2.
  - *NC:* total the open roadblocks only → `acme` days open 4 (`e12` alone,
    `acme.roadblocks.rows`), not 26: RED. (TC-7260)

### 4.2 The records (HLR-5931)

- **LLR-5931.1 — Ubiquitous.** The system shall read the project's records in the order of their
  moments, ties by file order, whatever their order in the file.
  - Threshold: the fixture's lines reversed, written to a file and read by R1's reader, compile
    to `acme` exactly (`order.reversed_equal` true); 1/1.
  - *NC:* read in file order → the reversed records give `Backlog` 0 closed stays and 10 open,
    and `Migrar cuentas heredadas` 2 slips of 9 days (`order.file_order_mutant`): RED. (TC-7208)
- **LLR-5931.2 — Event.** When a record's `kind` is `phase`, the system shall read it as a phase
  move, a legacy line and an undo's phase change alike.
  - Threshold: `app.phases.rows` (`Backlog` 4 stays, median 20, max 68; `Doing` 4, median 15,
    max 29; `Revisión` 1; `Done` 4 open) from `App móvil`'s legacy lines
    (`route.legacy_line_as_read`); `acme.unforeseen` foreseen 7 and unknown 1, `Bitácora
    heredada` (no `created`) foreseen by its legacy birth of 2026-08-28; the undo's phase change
    `route.phase_undo_as_read` read and cancelling its move (LLR-5939.4); 3/3.
  - *NC:* skip legacy lines (a `phase` record without `undo`) → `app.phases.rows` empty, every
    one of `App móvil`'s moves being one: RED. (TC-7209)
- **LLR-5931.3 — Ubiquitous.** The system shall take a record as the project's when it is a phase
  move or date change whose `project` is the project's id (or, with `project` null, whose task
  was in the project at its moment, LLR-5931.8), a project date, stage added, stage changed or
  status change whose `project` is the project's id, or a project move whose `to` is the
  project's id.
  - Threshold: `acme.unforeseen` `Integrar pasarela de pagos` `moved` 2026-10-14 (its project
    move's `to`); `acme.slips.rows` `project` `p-acme` (`project_date`) and `stage` `s3`
    (`stage_changed`); `acme.end` 2026-12-11 `closed` (`status`); `acme.slips.rows` `a03`
    (`date`, `project` `p-acme`); 4/4.
  - *NC:* take a project move by its `from` → `Integrar pasarela de pagos` reads `created`
    2026-09-10 (`mutants.reassign_by_from`): RED. (TC-7210)
- **LLR-5931.4 — Unwanted.** If a record's moment names a day out of reach, then the system shall
  leave it out of every section and count it in `skipped_records`.
  - Threshold: the `skipped.cases` lines `0001-01-01T00:00:00` and `9999-12-31T23:59:59`, each
    kept by R1's reader (`reader_skipped` 0) and given `skipped` 1 alone; `hostil.skipped_records`
    (= `skipped.total`) 2; 3/3.
  - *NC:* keep a far moment → `Hostil` raises `IndexError` (`mutants.moment_no_reach`): RED.
    (TC-7211)
- **LLR-5931.5 — Withdrawn** (R-E3-B9-9, R-E3-B9-13). A damaged kind or field never reaches R2:
  R1's every-kind reader skips and counts it (R1's HLR-5922). The 15 such lines of
  `skipped.cases` give `reader_skipped` 1 and `skipped` 0 (LLR-5941.3); R3 shows the reader's
  count beside `skipped_records`. TC-7212 is withdrawn with it.
- **LLR-5931.6 — Event.** When a record's kind is one the system does not read, the system shall
  leave it out of every section without counting it as skipped.
  - Threshold: `skipped.cases` `blocked` and `deleted` (R1 kinds), each kept by the reader and
    given `skipped` 0; `acme.skipped_records` 2 with both on the board; 3/3.
  - *NC:* count them → 4 (`mutants.unknown_kind_skipped`): RED. (TC-7213)
- **LLR-5931.7 — Withdrawn** (R-E3-B9-13; I-R2-4 withdrawn). R1's reader never raises, so R3
  always passes a list; a file the reader cannot read gives `[]` and the sections say `no data —
  the history holds no … yet` (LLR-5940.3). The message `no data — the history could not be
  read` is gone. TC-7214 is withdrawn with it.
- **LLR-5931.8 — Event.** When a phase move or date change has `project` null, the system shall
  take it as a record of the project its task was in at its moment: the `to` of the task's
  latest project move not later than it, else the `from` of its first project move, else the
  task's current project.
  - Threshold: `acme.phases.rows` `Backlog` count 10 (the birth of `Integrar pasarela de pagos`
    on 2026-09-10 came before its project move of 2026-10-14 from `p-initech`: not Portal
    Acme's); `app.phases.rows` counted (no project move: the current project); 2/2.
  - *NC:* take the task's current project → `Backlog` count 11, median 13
    (`mutants.by_current_project`): RED. (TC-7261)

### 4.3 Stages, planned against actual (HLR-5932)

- **LLR-5932.1 — Ubiquitous.** The system shall give one stage row per stage of the project, in
  stored order, as the stage loader reads them, with its id, name, state, and stored start and
  closed day read as stored days (within reach, E3-R2-10).
  - Threshold: `acme.stages.rows` 5 rows `Descubrimiento` … `Lanzamiento` (`s1`…`s5`);
    `hostil.stages.rows` 7 rows in stored order, `Borde`'s start (`0001-01-01`) none; 3/3.
  - *NC:* list only `done` stages → `globex.stages.rows` empty: RED. (TC-7215)
- **LLR-5932.2 — Event.** When the project's records of a stage (stage added, stage changed of
  that field) hold a stored day for its `start` (or `end`), the system shall take as its planned
  start (or end) the first set value, and mark the row's plan `history`.
  - Threshold: `acme.stages.rows` planned 2026-09-07–2026-09-18, 2026-09-21–2026-10-02,
    2026-10-05–2026-11-06, 2026-11-09–2026-11-13, 2026-11-16–2026-11-18, each `history`;
    `hostil` `[bold]Diseño[/bold]` planned start 2026-12-01 (the `to` after a null `from`: R1
    records a stored start that did not read as null) and end 2026-12-03 (`9999-12-31` out of
    reach); 2/2.
  - *NC:* the last value set → `Desarrollo` planned end 2026-11-20 (`mutants.last_set`): RED.
    (TC-7216)
- **LLR-5932.3 — Event.** When the project's records of a stage hold no stored day for its
  `start` (or `end`), the system shall take its stored start (or end) as planned, and mark the
  row's plan `stored` when neither came from the history.
  - Threshold: `app.stages.rows` 4 rows planned as stored (`Diseño` 2026-06-15–2026-06-26),
    each `stored`; `empty_history.stages.rows` each `stored`; 2/2.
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
- **LLR-5932.7 — Ubiquitous.** The system shall give a stage that is active or done its start
  shift, the signed working days from its planned start to its stored start, and none for a
  planned stage or when either day is missing.
  - Threshold: `acme.stages.rows` start shift 0, 2, 5, 9, 15 (`QA` started 9 working days late,
    `Lanzamiento` 15); `initech` `Diseño` 1; `app` 0 on each row; `hostil` `Borde` none;
    `workdays_check.examples` `signed_2026-11-09_2026-11-23` 9 and `signed_2026-11-23_2026-11-09`
    −9; 3/3.
  - *NC:* both ends counted → 1, 3, 6, 10, 15 (`mutants.shift_through`): RED. (TC-7262)
- **LLR-5932.8 — Event.** When a stage is active and its stored start is not after the end day,
  the system shall give its days so far as the working days from its start through the end day,
  kept apart from its actual days.
  - Threshold: `initech` `Diseño` 24 (to TODAY) against 19 planned; `globex` `Estrategia` 19 (to
    its end day 2026-11-27) against 10 planned; every done stage none; 3/3.
  - *NC:* count to TODAY for a closed project → `Estrategia` 34 (`mutants.so_far_today`): RED.
    (TC-7263)
- **LLR-5932.9 — Ubiquitous.** The system shall give each stage row its size end — the working
  day its planned size ends, counted from its stored start on the board's calendar: the earliest
  day not before the start whose working days from the start through it equal its planned
  working days — and none when the row has no start or no planned working days, or that day is
  out of reach (R-E3-B9-19: R3 reads it and counts no working day).
  - Threshold: `size_end.rows`: `acme` 2026-09-18, 2026-10-06, 2026-11-13, 2026-11-27,
    2026-12-08; `hostil` `h2` and `h3` (no start), `h5` and `h7` (no planned days) none; every
    row equal to R3's rule (`incR3/examples/compute_examples.py:366`: `dates.add_workdays(start,
    planned − 1)` when the start is a working day, else `dates.add_workdays(start, planned)`);
    `size_end.over_size`: on the 8 stages over their size, the working days after the size end
    through the closed day equal the delta (`acme` `s1` 2, `s3` 7). The index: 400 seeded
    starts and sizes across the reach window equal to that rule;
    `size_end.window_last_workday` 2047-01-02 for 1 day; `size_end.past_window` none; 3/3.
  - *NC:* leave the start uncounted (`dates.add_workdays(start, planned)` on a working day) →
    `acme` 2026-09-21, 2026-10-07, 2026-11-17, 2026-11-30, 2026-12-09
    (`mutants.size_end_elapsed`): RED. (TC-7270)

### 4.4 The compilation and the ladder agree (HLR-5933)

- **LLR-5933.1 — Ubiquitous.** The system shall take a stage's actual working days from the
  shipped count of the Plan's ladder — `plan.stage_days(stage, cal)`, the days
  `plan.finished_stages` gives that stage on the calendar given — so that every stage the ladder
  lists reads the same days in the compilation.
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
- **LLR-5933.3 — Ubiquitous.** The system shall count a finished stage's working days through one
  public `plan.stage_days(stage, cal) -> int | None` that `plan.finished_stages` calls for each
  stage (`None` for a stage the ladder leaves out), so the ladder and the compilation read one
  count (R-E3-B9-12).
  - Threshold: `stage_days` 19 fixture stages, `stage_days` equal to the shipped
    `finished_stages` on each (11 days, 8 none), `mismatches` 0; batch 8's
    `tests/test_plan_ladder.py` (TC-6726..TC-6736, TC-6765, TC-6769) green on the R2 tree; 2/2.
  - The E1 threshold `git diff 489c32c -- taskboard/plan.py` (TC-7223/1) is withdrawn: it fails
    on CI's shallow checkout and would pin `plan.py` against later batches (E3-R2-3).
  - *NC:* a second count in `postmortem.py`, to the stage's end → `Descubrimiento` 10 against
    `stage_days` 11 (`mutants.actual_to_end`): RED. (TC-7223)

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
  (the tray's rule, LLR-5712.2, in working days as R0b counts it, R-OWN-9-2, note by note).
  - Threshold: `acme.roadblocks.rows` days without follow-up 5 (3 before the follow-up of
    2026-10-20, 2 before the resolution), 2, 5, 2; `initech` `i01` 4; `app` `m02` 5; and the
    tray's own count for the open roadblock of an open project, `views.silent_wd` on the same
    calendar, equal to its last silence (`tray_check.initech`: `i01` 4 and 4, TC-7269); 4/4.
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
- **LLR-5934.7 — Ubiquitous.** The system shall give each roadblock row the days of its follow-ups
  counted in its life and its silent spans, each from the day after the follow-up date in force
  through the day the silence ended, with its working days, their sum its days without
  follow-up.
  - Threshold: `acme` `e03` follow-ups [2026-10-20], spans 2026-10-16–2026-10-20 (3) and
    2026-10-23–2026-10-26 (2); `e07` [2026-11-26], span 2026-12-02–2026-12-03 (2); `e12` span
    2026-12-10–2026-12-11 (2, to its project's end day); `initech` `i01` span
    2026-12-15–2026-12-18 (4); on every row of the five projects the spans' days sum to
    `days_silent`; 3/3.
  - *NC:* end each span the day before the next note (the round's throwaway engine) → `acme`
    days without follow-up 3, 1, 4, 1, not 5, 2, 5, 2 (`mutants.silent_day_before`): RED.
    (TC-7264)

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
    history (foreseen); `empty_history.unforeseen.rows` `Integrar pasarela de pagos` `created`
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

### 4.9 The date slips (HLR-5938)

- **LLR-5938.1 — Ubiquitous.** The system shall count a slip for each of the project's changes of
  a task's due (`date`), a stage's end (`stage_changed`) or the project's own due
  (`project_date`), not an undo, whose `from` and `to` are stored days with `to` at least one
  working day later, its working days the working days from `from` to `to`, and count no change
  of a start.
  - Threshold: `acme.slips.rows` `Maquetar home` 2 slips 10 days (5 + 5), `API de pagos` 1 / 9,
    `Pruebas de carga` 1 / 9 (its pull-in of 2026-11-20 not a slip), `Migrar cuentas heredadas`
    1 / 4 (its Friday-to-Saturday move not a slip), the project `p-acme` 2 / 8 (its own start
    moved later on 2026-09-04, not a slip), the stage `s3` 2 / 9 and `s5` 1 / 15 (cascaded
    moves included); `initech` `Wireframes` 1 / 10 and stage `i2` 1 / 8; `globex` stage `g1`
    1 / 4; 3/3.
  - *NC:* count a change of the project's start → `p-acme` 3 / 10 (`mutants.start_slips`); or a
    later move of 0 working days → `Migrar cuentas heredadas` 2 (`mutants.zero_slips`): RED.
    (TC-7240)
- **LLR-5938.2 — Ubiquitous.** The system shall give one slip row per item with at least one slip
  — its scope, id, title, slips, working days, chain of values and current stored day — ordered
  by working days, then slips, highest first, then project, stages, tasks, then stored order,
  and total the slips and the working days.
  - Threshold: `acme.slips` rows `s5`, `s4`, `a03`, `s3`, `a04`, `a05`, `p-acme`, `s2`, `a13`,
    `a07`, `s1`; `slips` 14, `days` 89; `Maquetar home` current due 2026-10-16; 2/2.
  - *NC:* order by slips first → `a03`, `s3`, `p-acme` lead (`mutants.slips_first`): RED.
    (TC-7241)
- **LLR-5938.3 — Unwanted.** If a change's `from` or `to` is null or out of reach, then the system
  shall not count it as a slip.
  - Threshold: `acme` `Ajustar contraste del botón` (set from null) and `Corregir textos legales`
    (cleared to null) have no row; `hostil` `h-t1`: null → 2026-12-18, 2026-12-18 →
    `9999-12-31` and `9999-12-31` → 2026-12-16 not slips, 2026-12-16 → 2026-12-18 one slip of
    2 (`hostil.slips.rows`); `hostil` stage `h6`'s end changes (null → `9999-12-31` →
    2026-12-03) no row; 3/3.
  - *NC:* no reach → `Hostil` raises `IndexError` (`mutants.no_reach`): RED. (TC-7242)
- **LLR-5938.4 — Event.** When a slipped task or stage is no longer on the board, the system shall
  keep its row with no title and no current day.
  - Threshold: `acme.slips.rows` `a13` (deleted «Banner navideño», R1's `deleted` record on the
    board): title `null`, current `null`, 1 slip, 5 days; 1/1.
  - *NC:* drop rows of items not on the board → 10 rows, not 11: RED. (TC-7243)
- **LLR-5938.5 — Event.** When a change carries `"undo": true`, the system shall withdraw the
  item's latest remaining change whose `from` and `to` are the undo's `to` and `from`, with its
  slip when it counted one.
  - Threshold: `acme.slips.rows` `Migrar cuentas heredadas` 1 slip, 4 days — its move of
    2026-11-16 from 2026-11-20 to 2026-11-27, undone a minute later, withdrawn; 1/1.
  - *NC:* ignore `undo` → 2 slips, 9 days (`mutants.undo_ignored`): RED. (TC-7258)
- **LLR-5938.6 — Ubiquitous.** The system shall give each slip row its chain of values: the first
  remaining change's `from` when it is a stored day, then the `to` of each remaining change that
  is a stored day, in order.
  - Threshold: `acme` `p-acme` [2026-11-18, 2026-11-25, 2026-11-30] (set from empty by the keep,
    then 2 slips: the round's «the project's due 2× (+8 wd)»), `a03` [2026-10-02, 2026-10-09,
    2026-10-16], `a05` [2026-11-13, 2026-11-27, 2026-11-25] (the pull-in shown, not counted),
    `a07` [2026-11-13, 2026-11-14, 2026-11-20]; `hostil` `h-t1` [2026-12-18, 2026-12-16,
    2026-12-18]; 2/2.
  - *NC:* keep the undone change → `a07` ends with 2026-11-27 (`mutants.chain_keeps_undone`):
    RED. (TC-7265)

### 4.10 The phase lead times (HLR-5939)

- **LLR-5939.1 — Ubiquitous.** The system shall read, per task, the project's phase moves in
  order, each opening a stay in its `to` phase that the task's next phase move closes, its lead
  time the working days from the opening day to the closing day.
  - Threshold: `acme.phases.rows` `Backlog` max 63 (`Checklist de lanzamiento`, 2026-09-07 to
    2026-12-07), `Revisión` median 4; 2/2.
  - *NC:* both ends counted → `Backlog` median 10, max 64 (`mutants.lead_inclusive`): RED.
    (TC-7244)
- **LLR-5939.2 — Ubiquitous.** The system shall give, per phase of the board in the board's order
  that holds at least one stay, the count of closed stays, their median, p90 and maximum (none
  with no closed stay) and the count of stays still open.
  - Threshold: `acme.phases.rows` (count / median / p90 / max / open) `Backlog` 10 / 9 / 54 /
    63 / 0, `Doing` 10 / 7 / 11 / 22 / 0, `Revisión` 5 / 4 / 5 / 5 / 0, `Done` 0 / none / none /
    none / 11; `initech` `Backlog` 1 / 9 / 9 / 9 / 1, `Doing` 0, open 1; 2/2.
  - *NC:* FLOW's median → `Doing` 6.5 (`mutants.float_median`); or the p90 at index ⌊0.9 k⌋ →
    `Backlog` 63, `Doing` 22 (`mutants.p90_floor_index`): RED. (TC-7245)
- **LLR-5939.3 — Unwanted.** If a stay's phase is not a phase of the board, then the system shall
  leave it out of the rows and count it in `left_out`.
  - Threshold: `hostil.phases` `left_out` 1 (`Fase borrada`), one row `Backlog` 1 / 1 / 1 / 1 /
    1; `acme.phases.left_out` 0; 2/2.
  - *NC:* a row for `Fase borrada` → rows 2: RED. (TC-7246)
- **LLR-5939.4 — Event.** When a phase move carries `"undo": true`, the system shall cancel the
  task's latest remaining phase move whose `from` and `to` are its `to` and `from`, so the stay
  that move closed continues and no stay is split.
  - Threshold: `acme.phases.rows` as in LLR-5939.2 with `Migrar cuentas heredadas`'s mistaken
    `]` of 2026-11-10 and its undo a minute later on the board; `hostil` (a move to `Doing` on
    2026-12-17 and its undo): no `Doing` row, `Backlog` 1 closed and 1 open; 2/2.
  - *NC:* read the undo as a move → `acme` `Doing` 11 / 6, `Revisión` 6 / 3
    (`mutants.phase_undo_ignored`): RED. (TC-7266)
- **LLR-5939.5 — Ubiquitous.** The system shall give the project's lead time as, per task, the
  working days from its first phase move into a phase between the board's first and last to its
  first later move into the board's last phase, with their count, median, p90 and maximum.
  - Threshold: `acme.phases.lead` 10 / 8 / 15 / 27; `app.phases.lead` 4 / 15 / 34 / 34;
    `initech.phases.lead` 0 / none (no task done); `acme.summary.lead_median` 8; 3/3.
  - *NC:* count from the task's birth → `acme` 11 / 14 / 61 / 65 (`mutants.lead_from_birth`):
    RED. (TC-7267)

### 4.11 A partial history (HLR-5940)

- **LLR-5940.1 — Ubiquitous.** The system shall give the stage and slip sections the action log's
  first day — the earliest R1-era record — as their `since`, and the phase section the phase
  moves' first day, both over the whole board.
  - Threshold: `acme.stages.since` and `acme.slips.since` 2026-09-01 (the plan kept that day, the
    board's first R1-era record), `acme.phases.since` 2026-05-25 (`App móvil`'s first legacy
    line); the same three days in `app`, `globex`, `initech`, `hostil`; 2/2.
  - *NC:* any record's day, legacy lines included (R1's reader gives them a `kind`) → `app`
    `since` 2026-05-25 (`mutants.since_any_kind`): RED. (TC-7247)
- **LLR-5940.2 — Event.** When the project's start day is before a history-fed section's `since`,
  the system shall give that section the note `no data before <since as YYYY-MM-DD>`.
  - Threshold: `app.stages.notes` and `app.slips.notes` [`no data before 2026-09-01`],
    `app.phases.notes` empty (its start 2026-06-01 is after 2026-05-25); `hostil.phases.notes`
    [`no data before 2026-05-25`]; `acme` notes empty; the route: `fixture.history_jsonl`
    written to `tmp_path/history.jsonl`, read by `history.read(board_path, every_kind=True)`
    and compiled gives `route.app_stages_notes` and `route.app_slips_notes` [`no data before
    2026-09-01`] (TC-7268); 4/4.
  - *NC:* compare with the project's own first record → `app.stages.notes` empty: RED. (TC-7248)
- **LLR-5940.3 — Unwanted.** If a history-fed section has no `since` — no R1-era record within
  reach on the board for the stage and slip sections, no phase move within reach for the phase
  section —, then the system shall give it the note `no data — the history holds no <what>
  yet`, `<what>` being `stage changes`, `date changes` or `phase moves`.
  - Threshold: `empty_history` (records `[]`, as R1's reader gives for a missing or unreadable
    file): `stages.notes`, `slips.notes`, `phases.notes` the three texts of
    `messages.no_records` with `messages.what`; `since` none in each; 3/3.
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
  - Threshold: `hostil` `Borde` planned start and start none, `Del año 9999` unknown, `h-t1`
    due to `9999-12-31` not a slip; no exception; 3/3.
  - *NC:* no reach → `IndexError` (`mutants.no_reach`): RED. (TC-7251)
- **LLR-5941.3 — Unwanted.** If the board holds any value of any type, or the history file holds
  any line, then the system shall return a result or `None` for what R1's reader returns,
  without raising.
  - Threshold: `hostil` and `unknown_project` (5) compile with no exception; each of the 19
    `skipped.cases` lines alone, written to a file and read by R1's reader, compiles with no
    exception (`reader_skipped` 1 for the 15 damaged ones, `skipped` 1 for the 2 far moments,
    0 otherwise); 3/3.
  - *NC:* read a record's `undo` by key (`r["undo"]`) → the first legacy line raises
    `KeyError`, a legacy line having no `undo` (`route.legacy_line_as_read`): RED. (TC-7252)

### 4.13 Pure and bounded (HLR-5942)

- **LLR-5942.1 — Ubiquitous.** The system shall compile without opening a file, reading the clock
  or the environment, or importing the app, the views or Textual.
  - Threshold: with `builtins.open`, `pathlib.Path.open`, `pathlib.Path.read_text` and the
    `date.today`/`datetime.now` seams of `taskboard.postmortem`, `taskboard.models`,
    `taskboard.entries`, `taskboard.plan` and `taskboard.dates` made to raise, `acme` and
    `hostil` come out equal; with `os.environ` replaced by a mapping whose every read raises
    (the sealed environment, R-E4-B9-13), `acme` and `hostil` come out equal; a fresh
    interpreter importing `taskboard.postmortem` has no `textual`, `taskboard.app`,
    `taskboard.views` in `sys.modules`; 3/3.
  - *NC:* read `date.today()` for an open project's end day, or `os.environ.get("TZ")` in the
    compile → the patched run raises: RED. (TC-7253)
- **LLR-5942.2 — Ubiquitous.** The system shall leave the board, its projects, tasks and entries,
  and the records list as they were.
  - Threshold: `purity.inputs_unchanged` true (the records' JSON and `Board._serialized()` equal
    before and after); the records list's order unchanged; 2/2.
  - *NC:* sort the records list in place → its order changes: RED. (TC-7254)
- **LLR-5942.3 — Ubiquitous.** The system shall count working days equal to `dates.workdays_between`
  on the calendar given for every pair of days within reach.
  - Threshold: `workdays_check` 852 pairs (every pair of the fixture's stage days, 400 seeded
    pairs across the window `2006-12-03`–`2047-01-02`, the window's ends), 0 mismatches, the
    three counts (elapsed, both ends, signed); 1/1.
  - *NC:* index the window one day off → mismatches: RED. (TC-7255)
- **LLR-5942.4 — Unwanted.** If the board holds 2,000 tasks of the project, 32 stages and 1,000
  entries, and the records number 50,000, then the system shall compile within 0.2 s (the best
  of 5 runs after a warm-up, GC paused, on Linux and on the CI's windows-latest).
  - Threshold: `performance.load` (`recipe`: written by R1's writer, read by R1's reader,
    `reader_skipped` 0) within `threshold_seconds`, its result shaped as
    `performance.load_result` (32 stage rows, 200 roadblocks, 4 owners, 101 weeks, 2,000
    unforeseen, a lead time over 2,000 tasks); measured by `plan_fixture.timed` and
    `assert_within`; the reference engine took 0.129–0.136 s on Linux (`e3-corrections.md`);
    1/1.
  - *NC:* count each interval with `dates.workdays_between` day by day, or sort and scan the
    whole record list per section → over 0.2 s: RED. (TC-7256)
- **LLR-5942.5 — Unwanted.** If the project's 1,000 entries spread over the whole reach window
  (40 years), then the system shall compile within 0.2 s (the best of 5 runs after a warm-up)
  with every week of that span.
  - Threshold: `performance.wide` → `performance.wide_result` 1,999 weeks `2006-W48` …
    `2045-W11`, totals [0, 1000, 0, 0, 0], against the 50,000 load records; 2/2.
  - *NC:* scan every entry for each week of the span → 713 ms against the 0.2 s bound
    (R-E4-B9-13): RED. (TC-7257)

## 5. Acceptance tests (black-box, through `compile_postmortem`)

Every AT calls `taskboard.postmortem.compile_postmortem` at layer 0 over:
- the fixture board built from `examples.json` `fixture.board_json`, written to `tmp_path` and
  loaded with `models.Board.load`, so the board is the one a user's file gives;
- the fixture records: `fixture.history_jsonl` written to `tmp_path/history.jsonl` and read by
  `history.read(board_path, every_kind=True)` (R-E3-B9-11; the reader skips 15,
  `fixture.reader.skipped`);
- the MX calendar of `calendar` and TODAY frozen to `today`.

Every expected value is read from `examples.json`.

- **AT-5930** — Portal Acme, closed. Compile `p-acme` → `acme` (closed, end 2026-12-11 `closed`,
  start 2026-09-07, summary 51 → 68 working days, +17); `p-app` → end 2026-09-07 `last
  activity`; `p-initech` → end TODAY `today`; `p-nada` → `None`.
  - Covers HLR-5930, LLR-5930.1–.10.
- **AT-5931** — a damaged log. The fixture's lines, reversed, compile to `acme`; `hostil` reads
  `skipped_records` 2; each damaged line alone compiles with no exception.
  - Covers HLR-5931, LLR-5931.1–.4, LLR-5931.6, LLR-5931.8.
- **AT-5932** — planned against actual. `acme.stages.rows` (planned as first set, 9/10/25/5/2
  against 11/13/32/10/4; start shift 0/2/5/9/15) and `app.stages.rows` (stored plan);
  `initech` `Diseño` 24 days so far; each row's size end (`size_end.rows`).
  - Covers HLR-5932, LLR-5932.1–.9.
- **AT-5933** — the ladder agrees. Every fixture stage against `plan.finished_stages` of the
  board → `agreement`, 0 mismatches; `plan.stage_days` on each → `stage_days`, 0 mismatches.
  - Covers HLR-5933, LLR-5933.1–.3.
- **AT-5934** — roadblocks. `acme.roadblocks.rows` (9/5, 7/2, 6/5, 4/2, with their follow-ups and
  silent spans), `initech` (6/4).
  - Covers HLR-5934, LLR-5934.1–.7.
- **AT-5935** — by owner. `acme.roadblocks.owners` `@maria`, `@jorge`, `no owner`.
  - Covers HLR-5935, LLR-5935.1–.3.
- **AT-5936** — entries per week. `acme.entries` (14 weeks, totals [4, 4, 2, 2, 3]).
  - Covers HLR-5936, LLR-5936.1–.3.
- **AT-5937** — the unforeseen. `acme.unforeseen` (4 rows, 7 foreseen, 1 unknown).
  - Covers HLR-5937, LLR-5937.1–.4.
- **AT-5938** — slips. `acme.slips` (11 rows, 14 slips, 89 working days; the project's due
  2 / 8 with its chain).
  - Covers HLR-5938, LLR-5938.1–.6.
- **AT-5939** — lead times. `acme.phases` (count, median, p90, max, open; lead 10 / 8 / 15 /
  27).
  - Covers HLR-5939, LLR-5939.1–.5.
- **AT-5940** — partial history. `app` notes `no data before 2026-09-01` through R1's reader
  (`route`); `empty_history` notes.
  - Covers HLR-5940, LLR-5940.1–.3.
- **AT-5941** — hostile. `hostil`, `unknown_project`, each `skipped.cases` line alone through
  R1's reader: no exception, the values of `hostil`.
  - Covers HLR-5941, LLR-5941.1–.3.
- **AT-5942** — pure and bounded. AT-5930's compilations rerun under the patched clock and file
  seams give the same results; the two timed cases return in time.
  - Covers HLR-5942, LLR-5942.1–.5.

## 6. Slice of functions to change (verified at file:line on `d6d9681`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/postmortem.py` (new) | constants `CLOSED_STATUSES`, `REACH = dates.LIMIT_DAYS`, the kind table `KINDS` (`phase`, `date`, `project`, `project_date`, `stage_added`, `stage_changed`, `status`: R1's names), `DUE`, `END`, `START`, `SCOPES`, `LOG`, `WHAT`, the messages `NO_OWNER`, `GAP_BEFORE`, `NO_RECORDS`, `NO_START`, `UNKNOWN_ONE`, `UNKNOWN_MANY`, the six `WHY_*` | new | LLR-5930.2, LLR-5931.2, LLR-5931.6, LLR-5932.6, LLR-5935.3, LLR-5937.3, LLR-5937.4, LLR-5938.1, LLR-5940.2, LLR-5940.3 |
| 2 | `taskboard/postmortem.py` | the result types `Postmortem`, `Summary`, `Stages`/`StageRow`, `Roadblocks`/`RoadblockRow`/`SilentSpan`/`OwnerRow`, `EntryWeeks`/`WeekRow`, `Unforeseen`/`AddedRow`, `Slips`/`SlipRow`, `Phases`/`PhaseRow`/`LeadRow` (frozen dataclasses, I-R2-3 as amended by R-E3-B9-15) | new | LLR-5930.1 |
| 3 | `taskboard/postmortem.py` | `_Workdays(cal, today)` with `between(a, b)`, `through(a, b)`, `signed(a, b)` and `size_end(a, n)` | new: cumulative working days over TODAY ± `REACH`, two lookups a count; the size end one bisection (R-E3-B9-19) | LLR-5932.7, LLR-5932.9, LLR-5942.3, LLR-5942.4 |
| 4 | `taskboard/postmortem.py` | `_Days(today)` (a stored day within reach through `models.parse_iso`, its memo held by the instance, one per compile) | new | LLR-5941.2 |
| 5 | `taskboard/postmortem.py` | `_read(records, project_id, task_project, today)`, `_project_on(task, moment, timeline, task_project)` | new: one pass in file order; a far moment skipped; R1-era and phase `since`; births; the project moves per task; a task record with `project` null by its task's project at its moment; the project's records per kind sorted by moment then file index | LLR-5931.1–.4, LLR-5931.6, LLR-5931.8, LLR-5937.1, LLR-5940.1 |
| 6 | `taskboard/postmortem.py` | `_end_day(project, own, stages, entries, days, today)`, `_start(project, stages, end, days)` | new | LLR-5930.3–.7 |
| 7 | `taskboard/postmortem.py` | `_why(stage)`, `_stages(...)` | new: the first set; planned through count; the actual from `plan.stage_days`; the start shift; the days so far; the size end | LLR-5932.1–.9, LLR-5933.1, LLR-5933.2 |
| 8 | `taskboard/postmortem.py` | `_roadblocks(entries, end, wd, days)` | new: resolved and follow-ups grouped by parent in one pass; the note-by-note silence, its spans and the follow-up days; the owners | LLR-5934.1–.7, LLR-5935.1–.3 |
| 9 | `taskboard/postmortem.py` | `_entry_weeks(entries, days)` | new | LLR-5936.1–.3 |
| 10 | `taskboard/postmortem.py` | `_unforeseen(board, project_id, births, own, start, today)` | new: a project move that is not an undo | LLR-5937.1–.4 |
| 11 | `taskboard/postmortem.py` | `_slips(project, stages, board, own, wd, days, since, start)` | new: the three slip items; an undo withdraws the change it reverses; the chain | LLR-5938.1–.6 |
| 12 | `taskboard/postmortem.py` | `_phases(board, own, wd, since, start)`, `_p90(values)` | new: stays per task, an undone move cancelled; `plan._median` (LLR-5823.6); the nearest-rank p90; the lead time | LLR-5939.1–.5 |
| 13 | `taskboard/postmortem.py` | `_notes(source, since, start)`, `_summary(...)` | new | LLR-5940.2, LLR-5940.3, LLR-5930.9, LLR-5930.10 |
| 14 | `taskboard/postmortem.py` | `compile_postmortem(board, records, project_id, cal, today)` | new: the one public call (interfaces §R2→R3) | LLR-5930.1, LLR-5930.8, LLR-5941.3, LLR-5942.1, LLR-5942.2 |
| 15 | `taskboard/plan.py` | `stage_days(stage, cal)`, returning an `int` or `None` (new, public), `finished_stages` (`plan.py:290-311`) | extracted: the per-stage checks and `_real_days` of `finished_stages` move into `stage_days`, which `finished_stages` calls; no behaviour change (R-E3-B9-12) | LLR-5933.1, LLR-5933.3 |
| — | `taskboard/plan.py` | `_real_days` (`plan.py:277`), `_median` (`plan.py:323-327`), `EDGE_DAYS` (`plan.py:41`), `SIZE_MAX` (`plan.py:33`) | reused, unchanged | LLR-5933.1–.3, LLR-5939.2, LLR-5932.6 |
| — | `taskboard/entries.py` | `project_entries` (`entries.py:129`), `ENTRY_KINDS` (`entries.py:34`) | reused, unchanged | LLR-5934.1, LLR-5936.1 |
| — | `taskboard/models.py` | `project_stages` (`models.py:1260`), `parse_iso` (`models.py:782`), `normalise_stage_id` (`models.py:1175`), `PROJECT_STATUSES` (`models.py:59`) | reused, unchanged | LLR-5932.1, LLR-5941.2, LLR-5930.2 |
| — | `taskboard/dates.py` | `Calendar` (`dates.py:137`), `workdays_between` (`dates.py:173`), `LIMIT_DAYS` (`dates.py:33`) | reused, unchanged | LLR-5942.3 |
| — | `taskboard/history.py` | `read(board_path, every_kind=True)` (`history.py:529`) | R1's, unchanged; called by R3 and by the tests, never by `postmortem.py` | LLR-5931.1, LLR-5940.2 |

**Count:** 15 slice units in 2 source files: `taskboard/postmortem.py` (new) and
`taskboard/plan.py` (`stage_days` made public, R-E3-B9-12, as `interfaces.md` I-R2-5 lets R2
own the edit). No other source file changes. `postmortem.py` imports `models`, `dates`,
`entries` and `plan` only, which import no Textual, app or views at module level (checked:
`sys.modules` after `import taskboard.plan, taskboard.entries` holds `taskboard`, `boards`,
`dates`, `entries`, `history`, `models`, `people`, `plan`, `suggest`).

## 7. Windows-first record

No key, terminal feature or system call is added: the engine is pure. `datetime.fromisoformat`,
`date.isocalendar` and `date.toordinal` behave the same on Windows; the only Windows risk is time,
so LLR-5942.4–.5 run on the CI's windows-latest too (R-E1-R2-16), printing their `TIMING` line.

## 8. Counts

13 HLR (HLR-5930..HLR-5942); 69 LLR defined (LLR-5930.1..LLR-5942.5), of which 2 are withdrawn
(LLR-5931.5, LLR-5931.7) and 67 are active; 13 AT (AT-5930..AT-5942); TC-7200..TC-7270, of which
TC-7212 and TC-7214 are withdrawn; 2 source files, 15 slice units. Every active LLR has one exact
negative control. 80 active requirements with LLR-5932.9 (R-E3-B9-19, added at the R2
integration), at the ~80 bound: no split needed. If a later
amendment passes 80, the seam is `_read` + `_Workdays` + `_Days` + `compile_postmortem` +
`plan.stage_days` (one builder) against the six section functions and `_summary` (another),
which share only `_read`'s output.

## Amended canon requirements

None. Checked and left unchanged:
- `HLR-5822` / `LLR-5822.1`–`.6`: the ladder's count, reused as the actual days (LLR-5933.1).
  Its seat moves into `plan.stage_days` (LLR-5933.3) with the same results.
- `LLR-5823.6`: the median, reused.
- `HLR-5712` / `LLR-5712.1`–`.2`: the open roadblocks and their silence. The tray and the stage
  strip count it in working days since R0b (R-OWN-9-2); the compilation applies the same rule
  over a roadblock's whole life (TC-7269), so R-E1-R2-4's divergence is gone.
- `LLR-4304.2`: the first birth record in file order, reused for the added day.
- `LLR-5112.8`: the 20-year bound, reused as "within reach".
- `LLR-5729.4` / R-E3-B8-7: the edge days, reused.
- `HLR-5121` / `LLR-5121.3`: the working-day count, matched by the index (LLR-5942.3).

No canon requirement is superseded. R1 owns the canon rows of `history.read` and the record
kinds.

## Cross-increment seams

- **R1 (the action log)** writes the records R2 reads, and its every-kind reader returns them in
  the shapes `incR1/01-requirements.md` §1 pins (R-E3-B9-9).
  - I-R2-1 is settled: legacy lines keep today's shape with `project` null (R-E3-B9-10), and R2
    finds a task's project on the day from R1's `project` records (LLR-5931.8).
  - I-R2-2 is settled: R1 writes `status` and `project_date` (R-E3-B9-6).
  - The reader skips and counts every damaged line; R2 counts only the records whose moment is
    out of reach (LLR-5931.4).
- **R3 (the view and the `H` section)** calls `compile_postmortem(board, records, project_id,
  models.board_calendar(board), date.today())`.
  - `records` are what `history.read(board.path, every_kind=True)` returns, always a list
    (R-E3-B9-13). R3 shows the reader's skipped count beside `skipped_records`.
  - R3 paints every name, title, text, handle and note as plain text: through
    `models.strip_controls` and with `markup=False` or escaped (E3-R2-15). `OwnerRow.label` is
    painted the same way.
  - It paints the days and deltas in its own format, a `None` title as its own words for a
    deleted task or a removed stage, and states the unit: every count is in working days.
  - R3 counts no working day itself (R-E3-B9-15): every count it draws is a field of the
    result (`e3-corrections.md` "For R3").
  - The «Closed projects» table of the all-projects `H` report compiles each closed project
    once: its cost is one compile per project (about 0.13 s at 50,000 records, linear in the
    records), so R3's E1 either accepts N times that cost within a stated bound or asks for a
    shared pass (E3-R2-16).
- **The Plan (batch 8)**: `plan.stage_days` becomes public and `finished_stages` calls it; the
  ladder's results are unchanged (LLR-5933.3), and the ladder and the compilation read one count
  (LLR-5933.1).
