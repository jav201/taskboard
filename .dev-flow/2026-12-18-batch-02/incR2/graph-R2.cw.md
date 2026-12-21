# Code-Wire prototype — incR2 (postmortem.py new, plan.stage_days public) — the metrics engine

Only the differences from `graph-baseline-R2.cw.md`: every node below is NEW in
`taskboard/postmortem.py`, except `stage_days` (NEW, public, `taskboard/plan.py`) and
`finished_stages` (CHANGED: it calls `stage_days`), as R-E3-B9-12 rules. The design honours
`interfaces.md` §R2→R3 with the result shape of I-R2-3 as amended by R-E3-B9-15, and reads
exactly the records R1's every-kind reader returns (`history.read(board_path,
every_kind=True)`, the shapes of `incR1/01-requirements.md` §1; R-E3-B9-9): a legacy line as a
`phase` record with `project` null, every other kind as R1 writes it. `records` is always a
list (R-E3-B9-13: R1's reader never raises; I-R2-4 withdrawn). TODAY is Friday 2026-12-18
(`examples.json` `today`); the calendar is weekend {5, 6} plus Mexico's national holidays; every
value below is a value of `incR2/examples/examples.json`, computed by
`examples/compute_examples.py`, whose reference engine is this graph function by function and
whose fixture is written by R1's writer and read by R1's reader. `postmortem.py` is pure: it
imports `models`, `dates`, `entries` and `plan` only, and reads no file, no clock, no
environment and no app (LLR-5942.1).

> Reused seats kept as guards, unchanged: `plan._real_days`, `plan._median`, `plan.EDGE_DAYS`,
> `plan.SIZE_MAX`, `entries.project_entries`, `entries.ENTRY_KINDS`, `models.project_stages`,
> `models.parse_iso`, `models.normalise_stage_id`, `dates.Calendar`, `dates.workdays_between`
> (the oracle of the index), `dates.LIMIT_DAYS`. `history.read` is R1's: R3 and the tests call
> it, `postmortem.py` never does. The tray's `views.silent_wd` (R0b) is the oracle of the last
> silence (TC-7269).

> Node names follow the code (R-E4-B9-I7, applied at the batch end, record only): the helpers
> the E2 graph named `_summary`, `_moment`, `_Days`, `_project_on`, `_read`, `_end_day`,
> `_start`, `_notes`, `_why`, `_stages`, `_roadblocks`, `_entry_weeks`, `_unforeseen`, `_slips`,
> `_p90` and `_phases` are `summary`, `moment`, `Days`, `project_on`, `read_records`,
> `end_day`, `project_start`, `notes_for`, `why_not`, `stage_section`, `roadblock_section`,
> `entry_weeks`, `unforeseen_section`, `slip_section`, `p90` and `phase_section` in
> `postmortem.py`; `_Workdays` keeps its name. Behaviour, inputs and examples are unchanged.
>
> Inputs follow the code too (R-E2X-B9-8, applied at the batch-end corrective pass, record
> only): `summary`'s `stages_`, `rb`, `unf`, `sl`, `ph`; `es` for the entries of `end_day`,
> `roadblock_section` and `entry_weeks`; `kind` in `notes_for`; `m` in `project_on`; `pid` in
> `read_records` and `unforeseen_section`; `xs` in `p90`; `stage_section` takes no `project`
> (E5-B9-11 dropped the unused input). Behaviour and examples are unchanged.

## Nodes

compile_postmortem
req: HLR-5930, LLR-5930.1, LLR-5930.8, LLR-5941.3, LLR-5942.1, LLR-5942.2
in: object board; list[dict] records; object project_id; Calendar cal; date today
out: Postmortem? postmortem
func: NEW: the one public call (interfaces §R2→R3): `None` when `project_id` is not text or names no project of `board.projects` (absent or empty included); else the project's tasks map, one `Days` and one `_Workdays` for this call, one `read_records` of the records, the stages and entries through their loaders, the end day, the start day, the six sections and the summary, with `skipped_records` and `skipped_entries`; changes none of its inputs; never raises on what R1's reader returns
module: taskboard/postmortem.py
examples: (TC-7200) fixture board, the 120 records R1's reader returns (`fixture.reader`), `"p-acme"`, MX, 2026-12-18 → `acme` (closed, end 2026-12-11 `closed`, start 2026-09-07, skipped 2 / 0)
examples: (TC-7207) `"p-nada"`, `["p-acme"]`, `None`, board `None`, a board with no `projects` → `None` (`unknown_project`)
examples: (TC-7254) inputs before and after → equal (`purity.inputs_unchanged` true)

Postmortem
req: LLR-5930.1
in: str project_id; str name; str status; bool closed; date end; str end_basis; date? start; Summary summary; Stages stages; Roadblocks roadblocks; EntryWeeks entries; Unforeseen unforeseen; Slips slips; Phases phases; int skipped_records; int skipped_entries
out: Postmortem postmortem
func: NEW (I-R2-3 as amended by R-E3-B9-15): one project's compilation, frozen; `end_basis` one of `closed`, `last activity`, `today`; an open project ends TODAY
module: taskboard/postmortem.py
examples: (TC-7200) `acme`, `app`, `globex`, `initech`, `hostil` field by field

summary
req: LLR-5930.9, LLR-5930.10
in: Stages stages_; date? start; date end; _Workdays wd; Roadblocks rb; Unforeseen unf; Slips sl; Phases ph
out: Summary summary
func: NEW (R-E3-B9-15): the project's plan against actual — the earliest planned start through the latest planned end of the stage rows, `through` at least 1; actual `through(start, end)`; delta — and the row of the «Closed projects» table: roadblocks, days open, days without follow-up, slips, slip days, unforeseen against tasks, lead median, each its section's total; R3 counts no working day
module: taskboard/postmortem.py
examples: (TC-7259) `acme.summary` 2026-09-07–2026-11-18, 51 → 68, +17; `initech.summary` 29 → 34 (to TODAY)
examples: (TC-7260) `acme.summary` 4 roadblocks, 26 open, 14 silent, 14 slips / 89, 4 of 12, lead 8

_Workdays
req: LLR-5942.3, LLR-5942.4
in: Calendar cal; date today
out: _Workdays index
func: NEW: cumulative working days of `cal` over TODAY ± 7,320 days (clipped to the date range), built once per compile (about 14,641 `is_workday` calls); no state outside the instance
module: taskboard/postmortem.py
examples: (TC-7255) window `2006-12-03`–`2047-01-02` (`workdays_check.window`)

_Workdays.between
req: LLR-5934.2, LLR-5934.4, LLR-5938.1, LLR-5939.1, LLR-5942.3
in: date a; date b
out: int n
func: NEW: the working days strictly after `a` and not after `b` (two lookups), 0 when `b` is not after `a`; both days within reach
module: taskboard/postmortem.py
examples: (TC-7225) `2026-10-13`, `2026-10-26` → `9`; `2026-12-11`, `2026-12-14` → `1` (`workdays_check.examples`)
examples: (TC-7255) 852 pairs → equal to `dates.workdays_between` (0 mismatches)

_Workdays.through
req: LLR-5932.4, LLR-5942.3
in: date a; date b
out: int n
func: NEW: the working days from `a` through `b`, both included, 0 when `b` is before `a`
module: taskboard/postmortem.py
examples: (TC-7218) `2026-09-07`, `2026-09-18` → `9` (2026-09-16 a holiday; `workdays_check.examples`)

_Workdays.signed
req: LLR-5932.7, LLR-5942.3
in: date a; date b
out: int n
func: NEW: `between(a, b)` when `b` is not before `a`, else `−between(b, a)`
module: taskboard/postmortem.py
examples: (TC-7262) `2026-11-09`, `2026-11-23` → `9`; `2026-11-23`, `2026-11-09` → `-9` (`workdays_check.examples`)

_Workdays.size_end
req: LLR-5932.9
in: date a; int n
out: date? d
func: NEW (R-E3-B9-19, added at the R2 integration): the earliest day `d` not before `a` with `through(a, d) == n` — one bisection of the cumulative counts from `a`'s next slot; the day a size of `n` working days counted from `a` ends on, equal to R3's `dates.add_workdays(a, n − 1)` when `a` is a working day, else `dates.add_workdays(a, n)`; `None` when that day is past the window (out of reach)
module: taskboard/postmortem.py
examples: (TC-7270) `2026-09-07`, `9` → `2026-09-18`; `2047-01-02`, `1` → `2047-01-02`; `2047-01-02`, `2` → `None` (`size_end.rows.acme`, `size_end.window_last_workday`, `size_end.past_window`)

moment
req: LLR-5937.1, LLR-5937.3
in: object at
out: datetime? moment
func: NEW: a task's `created` stamp read as a naive moment (`datetime.fromisoformat`, no offset); else `None`; a record's `at` needs no guard (R1's reader checked it) and is read in `read_records`
module: taskboard/postmortem.py
examples: (TC-7238) `"2026-12-14T09:00:00"` → that moment; `"2026-12-15T09:00:00+02:00"` → `None` (`hostil.unforeseen` unknown 2)

Days
req: LLR-5941.2, LLR-5938.3, LLR-5932.1
in: date today
out: Days days
func: NEW: one per compile (E3-R2-13: the memo lives in the instance, so two compiles in two threads share nothing); `days(value)` is a stored day: text read by `models.parse_iso`, within 7,320 days of `today`; else `None`; each distinct text read once per compile
module: taskboard/postmortem.py
examples: (TC-7251) `"2026-11-27"` → `2026-11-27`; `"9999-12-31"`, `"0001-01-01"`, `"mañana"`, `None` → `None`

project_on
req: LLR-5931.8
in: str task; datetime m; dict timeline; dict task_project
out: str? project_id
func: NEW (R-E3-B9-10): the project a task was in at the moment `m`: the `to` of its latest project move not later than it (a bisect over the task's moves), else the `from` of its first one, else its current project
module: taskboard/postmortem.py
examples: (TC-7261) `a09` at 2026-09-10 (its move of 2026-10-14 from `p-initech` to `p-acme`) → `p-initech`; `b04` (no move) → `p-app`; `acme.phases.rows` `Backlog` 10, not 11 (`mutants.by_current_project`)

read_records
req: HLR-5931, LLR-5931.1, LLR-5931.2, LLR-5931.3, LLR-5931.4, LLR-5931.6, LLR-5931.8, LLR-5937.1, LLR-5940.1
in: list[dict] records; str pid; dict task_project; date today
out: tuple(dict own, dict births, int skipped, dict since)
func: NEW: one pass over [Data: every-kind records] in file order: a record whose moment's day is out of reach is skipped and counted; an R1-era record (a kind other than `phase`, or a `phase` with `undo`) moves `since` `log`; a `phase` record moves `since` `phase` and gives the first birth (`from` null) in file order of each of the project's tasks; a kind not in the table (`blocked`, `stage`, `deleted`, `board`, `entry_*`, `stage_removed`) is ignored, not counted; a `project` move is kept per task for `project_on` and is the project's when its `to` is; a `phase` or `date` record is the project's by its `project`, or with `project` null by `project_on`; the other kinds by `project`; the project's records kept per kind as (moment, file index, kind, record), sorted by moment then file index
module: taskboard/postmortem.py
examples: (TC-7208) the fixture's lines reversed, read by R1's reader → `acme` unchanged (`order.reversed_equal` true)
examples: (TC-7211) `skipped.cases` `0001-01-01T00:00:00`, `9999-12-31T23:59:59` → `skipped` 1 each; `hostil.skipped_records` 2
examples: (TC-7213) `skipped.cases` `blocked`, `deleted` → 0
examples: (TC-7247) since `log` 2026-09-01, `phase` 2026-05-25

end_day
req: LLR-5930.2, LLR-5930.3, LLR-5930.4, LLR-5930.5, LLR-5930.6
in: Project project; dict own; tuple[Stage, ...] stages; tuple[Entry, ...] es; Days days; date today
out: tuple(bool closed, date end, str basis)
func: NEW: closed when the status is `completed` or `cancelled`; not closed → TODAY `today`; closed → the day of the latest own status change to `completed`/`cancelled`, at most TODAY, `closed`; else the latest of the stages' closed days, the entries' days and the own records' days, at most TODAY, `last activity`; else TODAY `today`
module: taskboard/postmortem.py
examples: (TC-7202) `acme` → `(True, 2026-12-11, "closed")`; `globex` → `(True, 2026-11-27, "closed")`
examples: (TC-7203) `app` → `(True, 2026-09-07, "last activity")`; `end_day.acme_without_status_record` → 2026-12-10
examples: (TC-7204) `end_day.globex_no_activity` → `(True, 2026-12-18, "today")`
examples: (TC-7201) `end_day.initech_archived` → `(False, 2026-12-18, "today")`

project_start
req: LLR-5930.7
in: Project project; tuple[Stage, ...] stages; date end; Days days
out: date? start
func: NEW: the earliest stored start of the stages not after `end`, else the project's stored `start_date` not after `end`, else `None`
module: taskboard/postmortem.py
examples: (TC-7206) `Sitio Initech` → 2026-11-02 (not its `start_date` 2026-10-26); with no stages → 2026-10-26; with neither → `None`; `project_start.after_end` → `None`

notes_for
req: LLR-5940.2, LLR-5940.3
in: str kind; dict since; date? start
out: tuple[str, ...] notes
func: NEW: `("no data — the history holds no <what> yet",)` with no `since` for the section's `kind` (`log` for stage and date changes, `phase` for phase moves); `("no data before <since>",)` when `start` is before it; else `()`
module: taskboard/postmortem.py
examples: (TC-7248) `App móvil` stages → `("no data before 2026-09-01",)`; `Portal Acme` → `()`
examples: (TC-7268) the route: lines → `history.read(every_kind=True)` → compile → `route.app_stages_notes`
examples: (TC-7249) records `[]` → `("no data — the history holds no stage changes yet",)`, `… date changes yet`, `… phase moves yet`

stage_days
req: HLR-5933, LLR-5933.1, LLR-5933.3
in: Stage stage; Calendar cal
out: int? days
func: NEW, public (R-E3-B9-12, I-R2-5): the count the ladder keeps for one stage, extracted from `finished_stages`: `None` unless `done`, with a readable start and a closed day not before it, none of start, end or closed an edge day, and `_real_days` at most 260; else `_real_days(start, closed, cal)`
module: taskboard/plan.py
examples: (TC-7223) the 19 fixture stages → equal to the shipped `finished_stages` on each, 11 days and 8 `None` (`stage_days`, 0 mismatches)
examples: (TC-7221) `Portal Acme` `s1` (2026-09-07 to closed 2026-09-22) → `11`; `Hostil` `Larguísima` → `None`

finished_stages
req: LLR-5933.1, LLR-5933.3
in: Iterable[tuple[str, str, Board, Calendar]] boards
out: list[Finished] finished
func: CHANGED: the same list as before, each stage's days now `stage_days(stage, cal)` (a stage with `None` left out); no behaviour change: batch 8's ladder tests (TC-6726..TC-6736, TC-6765, TC-6769) unchanged
module: taskboard/plan.py
examples: (TC-7221) the fixture board «Desarrollo», MX → 11 records, `Portal Acme` `Descubrimiento` 11 … `Hostil` `[bold]Diseño[/bold]` 4 (`agreement.rows`)

why_not
req: LLR-5932.6
in: Stage stage
out: str reason
func: NEW: the first that applies: `not done`, `no start day`, `no closed day`, `closed before it started`, `a day at the calendar's edge`, `over 260 working days`
module: taskboard/postmortem.py
examples: (TC-7220) `Estrategia` → `not done`; `Sin inicio`, `Sin cierre`, `Al revés`, `Borde`, `Larguísima` → the five others (`agreement.rows`)

stage_section
req: HLR-5932, LLR-5932.1, LLR-5932.2, LLR-5932.3, LLR-5932.4, LLR-5932.5, LLR-5932.7, LLR-5932.8, LLR-5932.9
in: tuple[Stage, ...] stages; dict own; Calendar cal; _Workdays wd; Days days; date end; dict since; date? start
out: Stages stages
func: NEW: the first set start and end of each stage from its records in order (a `stage_added`'s `to` value of the field; a `stage_changed` of the field, its `from` then `to`; the first stored day: the plan as kept, R-E3-B9-14), else its stored days; `planned_from` `history` when one came from a record; planned days `through`, at least 1, `None` when a day is missing or the end is before the start; `start` and `closed` through `days` (E3-R2-10); actual `plan.stage_days`; delta actual − planned; start shift `signed(planned start, start)` for an active or done stage; days so far `through(start, end)` for an active stage; size end `size_end(start, planned days)` when both are known, else `None` (R-E3-B9-19: R3 reads it, never `dates.add_workdays`); `why` when there is no actual; `since` `log`; notes from `notes_for`
module: taskboard/postmortem.py
examples: (TC-7216) `acme.stages.rows` planned 9, 10, 25, 5, 2 (`history`) against actual 11, 13, 32, 10, 4; deltas 2, 3, 7, 5, 2
examples: (TC-7262) `acme.stages.rows` start shift 0, 2, 5, 9, 15
examples: (TC-7263) `initech` `Diseño` so far 24 (to TODAY); `globex` `Estrategia` 19 (to 2026-11-27)
examples: (TC-7270) `acme.stages.rows` size end 2026-09-18, 2026-10-06, 2026-11-13, 2026-11-27, 2026-12-08; on the 8 stages over their size, the working days after it through the closed day equal the delta (`size_end.over_size`)
examples: (TC-7217) `app.stages.rows` planned from the stored plan (`stored`), deltas 0, 1, 5, 0; notes `("no data before 2026-09-01",)`

Stages
req: LLR-5932.1
in: tuple[StageRow, ...] rows; date? since; tuple[str, ...] notes
out: Stages stages
func: NEW (I-R2-3): the stage section; a row is [Data: StageRow]
module: taskboard/postmortem.py
examples: (TC-7215) `acme.stages` 5 rows, since 2026-09-01, notes `()`

roadblock_section
req: HLR-5934, HLR-5935, LLR-5934.1, LLR-5934.2, LLR-5934.3, LLR-5934.4, LLR-5934.5, LLR-5934.6, LLR-5934.7, LLR-5935.1, LLR-5935.2, LLR-5935.3
in: tuple[Entry, ...] es; date end; _Workdays wd; Days days
out: Roadblocks roadblocks
func: NEW: resolved days (the earliest) and follow-ups grouped by parent in one pass; per roadblock entry within reach: days open `between(opened, resolved or end)`; days without follow-up summed note by note under the tray's rule in working days (the roadblock, then its follow-ups by day and stored order, up to the end of its life; the date in force the latest follow-up's `next` so far, else its own; counted from that date to the next note's day when the note was written before it), each counted interval a [Data: SilentSpan]; the follow-up days in the life; owners totalled and ordered by count, days open, first appearance, labelled `@<handle>` or `no owner`
module: taskboard/postmortem.py
examples: (TC-7227) `acme.roadblocks.rows` → `e03` 9 / 5, `e07` 7 / 2, `e09` 6 / 5, `e12` 4 / 2 (unresolved, to 2026-12-11)
examples: (TC-7264) `e03` follow-ups `[2026-10-20]`, spans 2026-10-16–2026-10-20 (3), 2026-10-23–2026-10-26 (2)
examples: (TC-7269) `initech` `i01` last span 4 = the tray's `views.silent_wd` 4 (`tray_check.initech`)
examples: (TC-7231) `acme.roadblocks.owners` → `@maria` 2 / 1 / 13 / 7, `@jorge` 1 / 0 / 7 / 2, `no owner` 1 / 0 / 6 / 5
examples: (TC-7228) `hostil` `x02` resolved before it opened → 0 / 0

Roadblocks
req: LLR-5934.1, LLR-5935.1
in: tuple[RoadblockRow, ...] rows; tuple[OwnerRow, ...] owners; tuple[str, ...] notes
out: Roadblocks roadblocks
func: NEW (I-R2-3): the roadblock section; rows are [Data: RoadblockRow], owners [Data: OwnerRow]; notes always `()` (the entry log is on the board)
module: taskboard/postmortem.py
examples: (TC-7224) `acme.roadblocks` 4 rows, 3 owners

entry_weeks
req: HLR-5936, LLR-5936.1, LLR-5936.2, LLR-5936.3
in: tuple[Entry, ...] es; Days days
out: EntryWeeks weeks
func: NEW: each entry within reach counted in its ISO week (Monday first) per kind in `entries.ENTRY_KINDS` order; every week from the first holding one to the last, keyed `YYYY-Www` with its Monday, empty weeks zero; totals per kind
module: taskboard/postmortem.py
examples: (TC-7233) `acme.entries.weeks` `2026-W48` (Monday 2026-11-23) → `[1, 1, 1, 1, 0]`, its Sunday note of 2026-11-29 included
examples: (TC-7234) `acme` → 14 weeks `2026-W37` … `2026-W50`; totals `[4, 4, 2, 2, 3]`
examples: (TC-7257) `performance.wide` → 1,999 weeks

EntryWeeks
req: LLR-5936.1
in: tuple[str, ...] kinds; tuple[WeekRow, ...] weeks; tuple[int, ...] totals; tuple[str, ...] notes
out: EntryWeeks weeks
func: NEW (I-R2-3): the entries section; a week is [Data: WeekRow]; notes always `()`
module: taskboard/postmortem.py
examples: (TC-7235) `acme.entries.kinds` `["roadblock", "note", "task", "followup", "resolved"]`

unforeseen_section
req: HLR-5937, LLR-5937.1, LLR-5937.2, LLR-5937.3, LLR-5937.4
in: Board board; str pid; dict births; dict own; date? start; date today
out: Unforeseen unforeseen
func: NEW: per task of the project, its added day: the latest own `project` move into it that is not an undo (`moved`), else its `created` moment within reach (`created`), else its first birth (`history`), else unknown; listed when after `start`, by added day then board order; foreseen when on or before it; with no `start` nothing listed or foreseen; notes: `no start day — no stage of this project has started`, `1 task has no known added day` / `<n> tasks have no known added day`
module: taskboard/postmortem.py
examples: (TC-7237) `acme.unforeseen` → start 2026-09-07, total 12, foreseen 7, rows `a09` `moved` 2026-10-14, `a06` 2026-10-20, `a07` 2026-11-03, `a08` 2026-11-24; unknown 1, note `1 task has no known added day`
examples: (TC-7239) `project_start.no_start.unforeseen` → rows `()`, foreseen 0, note `no start day — no stage of this project has started`

Unforeseen
req: LLR-5937.2
in: date? start; int total; int foreseen; tuple[AddedRow, ...] rows; int unknown; tuple[str, ...] notes
out: Unforeseen unforeseen
func: NEW (I-R2-3): the unforeseen section; a row is [Data: AddedRow]
module: taskboard/postmortem.py
examples: (TC-7238) `hostil.unforeseen` unknown 2, notes `("2 tasks have no known added day",)`

slip_section
req: HLR-5938, LLR-5938.1, LLR-5938.2, LLR-5938.3, LLR-5938.4, LLR-5938.5, LLR-5938.6
in: Project project; tuple[Stage, ...] stages; Board board; dict own; _Workdays wd; Days days; dict since; date? start
out: Slips slips
func: NEW: per slip item — a task's due (`date`), a stage's end (`stage_changed`), the project's own due (`project_date`); a start never — its changes in order: an undo (`"undo": true`) withdraws the item's latest remaining change whose `from`/`to` are its `to`/`from`, with its slip; a slip when not an undo, `from` and `to` stored days and `between(from, to)` ≥ 1, cascaded moves included; the chain: the first remaining change's `from` when a day, then each remaining `to` that is a day; rows for items with a slip, by working days, then slips (highest first), then project, stages, tasks, then stored order, an item not on the board last with no title and no current day; totals; `since` `log`; notes from `notes_for`
module: taskboard/postmortem.py
examples: (TC-7240) `acme.slips.rows` → `s5` 1 / 15, `s4` 1 / 14, `a03` 2 / 10, `s3` 2 / 9, `a04` 1 / 9, `a05` 1 / 9, `p-acme` 2 / 8, `s2` 1 / 5, `a13` 1 / 5 (title `None`), `a07` 1 / 4, `s1` 1 / 1; slips 14, days 89
examples: (TC-7265) `p-acme` chain `[2026-11-18, 2026-11-25, 2026-11-30]` («the project's due 2× (+8 wd)»)
examples: (TC-7242) `hostil` `h-t1`: null → 12-18, 12-18 → `9999-12-31`, `9999-12-31` → 12-16 no slip; 12-16 → 12-18 one slip of 2
examples: (TC-7258) `a07` 2026-11-20 → 2026-11-27 then its undo → withdrawn: `a07` 1 / 4, not 2 / 9 (`mutants.undo_ignored`)

Slips
req: LLR-5938.2
in: tuple[SlipRow, ...] rows; int slips; int days; date? since; tuple[str, ...] notes
out: Slips slips
func: NEW (I-R2-3): the slip section; a row is [Data: SlipRow]
module: taskboard/postmortem.py
examples: (TC-7248) `app.slips` rows `()`, notes `("no data before 2026-09-01",)`

p90
req: LLR-5939.2, LLR-5939.5
in: list[int] xs
out: int p90
func: NEW: the nearest-rank 90th percentile of the sorted values, index `(9k + 9) // 10 − 1`, integers only
module: taskboard/postmortem.py
examples: (TC-7245) `acme` `Backlog`'s 10 stays → `54` (not the max 63: `mutants.p90_floor_index`)

phase_section
req: HLR-5939, LLR-5939.1, LLR-5939.2, LLR-5939.3, LLR-5939.4, LLR-5939.5
in: Board board; dict own; _Workdays wd; dict since; date? start
out: Phases phases
func: NEW: per task, its own phase moves in order; an undo's move (`"undo": true`) cancels the task's latest remaining move whose `from`/`to` are its `to`/`from` (E3-R2-5: a stay is never split); each remaining move opens a stay in its `to` phase that the next closes, lead time `between(open day, close day)`; per board phase in board order with a stay: closed count, `plan._median`, `p90`, max, open count; a stay in a phase not on the board counted in `left_out`; the lead time per task from its first move into a phase between the board's first and last to its first later move into the last, with count, median, p90 and max; `since` `phase`; notes from `notes_for`
module: taskboard/postmortem.py
examples: (TC-7245) `acme.phases.rows` → `Backlog` 10 / 9 / 54 / 63 / 0, `Doing` 10 / 7 / 11 / 22 / 0, `Revisión` 5 / 4 / 5 / 5 / 0, `Done` 0 / `None` / `None` / `None` / 11
examples: (TC-7266) `a07`'s mistaken `]` and its undo → the rows above; read as a move → `Doing` 11 / 6, `Revisión` 6 / 3
examples: (TC-7267) `acme.phases.lead` 10 / 8 / 15 / 27
examples: (TC-7246) `hostil.phases` → `left_out` 1 (`Fase borrada`)

Phases
req: LLR-5939.2
in: tuple[PhaseRow, ...] rows; LeadRow lead; int left_out; date? since; tuple[str, ...] notes
out: Phases phases
func: NEW (I-R2-3): the lead-time section; a row is [Data: PhaseRow], the lead [Data: LeadRow]
module: taskboard/postmortem.py
examples: (TC-7247) `acme.phases.since` 2026-05-25

## Entities

[Data: every-kind records]
in: list
desc: R1's (E3-R2-14): the list `history.read(board_path, every_kind=True)` returns, read by R3 and passed in; each a fresh dict of R1's table — a legacy line as `{"kind": "phase", "task", "project": null, "from", "to", "at"}`, never with `undo`; an undo's records with `"undo": true` before `at`; `at` a naive ISO moment; damaged lines already skipped and counted by the reader

[Data: postmortem kind table]
in: tuple
desc: NEW: R1's names `phase`, `date`, `project`, `project_date`, `stage_added`, `stage_changed`, `status` (R-E3-B9-6, R-E3-B9-9); `DUE` = `due`, `END` = `end`, `START` = `start`; the slip scopes `project`, `stage`, `task`; one table, so a kind R1 renames changes one line

[Data: postmortem messages]
in: str
desc: NEW, exact, plain: `no owner`, `no data before {day}`, `no data — the history holds no {what} yet` (`stage changes`, `date changes`, `phase moves`), `no start day — no stage of this project has started`, `1 task has no known added day`, `{n} tasks have no known added day`, `not done`, `no start day`, `no closed day`, `closed before it started`, `a day at the calendar's edge`, `over 260 working days`

[Data: Summary]
in: dataclass
desc: NEW (R-E3-B9-15): `planned_start`, `planned_end`, `planned_days`, `actual_days`, `delta`, `roadblocks`, `days_open`, `days_silent`, `slips`, `slip_days`, `unforeseen`, `tasks`, `lead_median`

[Data: StageRow]
in: dataclass
desc: NEW: `stage_id`, `name`, `state`, `planned_start`, `planned_end`, `planned_days`, `planned_from` (`history`/`stored`), `start`, `closed`, `start_shift`, `actual_days`, `so_far`, `delta`, `why`, `size_end` (the working day the planned size ends, counted from `start`; R-E3-B9-19)

[Data: RoadblockRow]
in: dataclass
desc: NEW: `entry_id`, `stage_id`, `text`, `owner`, `opened`, `resolved`, `days_open`, `days_silent`, `followups` (days), `silent` (a tuple of [Data: SilentSpan])

[Data: SilentSpan]
in: dataclass
desc: NEW (R-E3-B9-15): `start` (the day after the follow-up date in force), `end` (the day the silence ended), `days` (its working days, the tray's count that day)

[Data: OwnerRow]
in: dataclass
desc: NEW: `owner` (handle or `None`), `label` (`@<handle>` or `no owner`), `count`, `open`, `days_open`, `days_silent`

[Data: WeekRow]
in: dataclass
desc: NEW: `week` (`YYYY-Www`), `monday`, `counts` (in `entries.ENTRY_KINDS` order)

[Data: AddedRow]
in: dataclass
desc: NEW: `task_id`, `title`, `added`, `source` (`moved`, `created`, `history`)

[Data: SlipRow]
in: dataclass
desc: NEW: `scope` (`project`, `stage`, `task`), `ref_id`, `title` (`None` for an item no longer on the board), `slips`, `days`, `values` (the chain), `current`

[Data: PhaseRow]
in: dataclass
desc: NEW: `phase`, `count`, `median`, `p90`, `max`, `open`

[Data: LeadRow]
in: dataclass
desc: NEW (R-E3-B9-14): `count`, `median`, `p90`, `max`

## Edges

compile_postmortem ──▶ read_records
compile_postmortem ──▶ Days
compile_postmortem ──▶ _Workdays
compile_postmortem ──▶ project_stages
compile_postmortem ──▶ project_entries
compile_postmortem ──▶ end_day
compile_postmortem ──▶ project_start
compile_postmortem ──▶ stage_section
compile_postmortem ──▶ roadblock_section
compile_postmortem ──▶ entry_weeks
compile_postmortem ──▶ unforeseen_section
compile_postmortem ──▶ slip_section
compile_postmortem ──▶ phase_section
compile_postmortem ──▶ summary
compile_postmortem ──▶ Postmortem
summary ──▶ _Workdays.through
summary ──▶ [Data: Summary]
_Workdays ──▶ Calendar
_Workdays.signed ──▶ _Workdays.between
read_records ──▶ [Data: every-kind records]
read_records ──▶ [Data: postmortem kind table]
read_records ──▶ project_on
end_day ──▶ Days
project_start ──▶ Days
Days ──▶ parse_iso
stage_section ──▶ normalise_stage_id
stage_section ──▶ Days
stage_section ──▶ _Workdays.through
stage_section ──▶ _Workdays.signed
stage_section ──▶ _Workdays.size_end
stage_section ──▶ stage_days
stage_section ──▶ why_not
stage_section ──▶ notes_for
stage_section ──▶ Stages
stage_section ──▶ [Data: StageRow]
finished_stages ──▶ project_stages
finished_stages ──▶ stage_days
stage_days ──▶ parse_iso
stage_days ──▶ _real_days
why_not ──▶ parse_iso
roadblock_section ──▶ Days
roadblock_section ──▶ _Workdays.between
roadblock_section ──▶ Roadblocks
roadblock_section ──▶ [Data: RoadblockRow]
roadblock_section ──▶ [Data: SilentSpan]
roadblock_section ──▶ [Data: OwnerRow]
roadblock_section ──▶ [Data: postmortem messages]
entry_weeks ──▶ Days
entry_weeks ──▶ EntryWeeks
entry_weeks ──▶ [Data: WeekRow]
unforeseen_section ──▶ moment
unforeseen_section ──▶ Unforeseen
unforeseen_section ──▶ [Data: AddedRow]
unforeseen_section ──▶ [Data: postmortem messages]
slip_section ──▶ normalise_stage_id
slip_section ──▶ Days
slip_section ──▶ _Workdays.between
slip_section ──▶ notes_for
slip_section ──▶ Slips
slip_section ──▶ [Data: SlipRow]
phase_section ──▶ _Workdays.between
phase_section ──▶ _median
phase_section ──▶ p90
phase_section ──▶ notes_for
phase_section ──▶ Phases
phase_section ──▶ [Data: PhaseRow]
phase_section ──▶ [Data: LeadRow]
notes_for ──▶ [Data: postmortem messages]
