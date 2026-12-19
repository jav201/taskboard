# Code-Wire prototype — incR2 (postmortem.py new) — the metrics engine

Only the differences from `graph-baseline-R2.cw.md`: every node below is NEW, in
`taskboard/postmortem.py`; nothing in the baseline changes. The design honours `interfaces.md`
§R2→R3 with the result shape refined by I-R2-3, reads R1's records in the shapes of I-R2-1 and
I-R2-2 (R1's draft kinds as read on 2026-12-18, `incR1/examples/compute_examples.py` `KIND_KEYS`;
proposals in `e1-notes.md`), and takes `records=None` as "the history could not be read"
(I-R2-4). TODAY is Friday 2026-12-18 (`examples.json` `today`); the calendar is weekend {5, 6}
plus Mexico's national holidays; every value below is a value of `incR2/examples/examples.json`,
computed by `examples/compute_examples.py`, whose reference engine is this graph function by
function. `postmortem.py` is pure: it imports `models`, `dates`, `entries` and `plan` only, and
reads no file, no clock, no environment and no app (LLR-5942.1).

> Reused seats kept as guards, unchanged: `plan.finished_stages` (the actual days, US-5905),
> `plan._median`, `plan.EDGE_DAYS`, `plan.SIZE_MAX`, `entries.project_entries`,
> `entries.ENTRY_KINDS`, `models.project_stages`, `models.parse_iso`,
> `models.normalise_stage_id`, `dates.Calendar`, `dates.workdays_between` (the oracle of the
> index), `dates.LIMIT_DAYS`. `history.read` is R1's: it must keep the records of I-R2-1.

## Nodes

compile_postmortem
req: HLR-5930, LLR-5930.1, LLR-5930.8, LLR-5941.3, LLR-5942.1, LLR-5942.2
in: object board; object records; object project_id; Calendar cal; date today
out: Postmortem? postmortem
func: NEW: the one public call (interfaces §R2→R3): `None` when `project_id` is not text or names no project of `board.projects` (absent or empty included); else the project's tasks map, one `_read` of the records, the working-day index, the stages and entries through their loaders, the end day, the start day and the six sections, with `skipped_records` and `skipped_entries`; changes none of its inputs; never raises
module: taskboard/postmortem.py
examples: (TC-7200) fixture board, fixture records, `"p-acme"`, MX, 2026-12-18 → `acme` (closed, end 2026-12-11 `closed`, start 2026-09-07, skipped 12 / 0)
examples: (TC-7207) `"p-nada"`, `["p-acme"]`, `None`, board `None`, a board with no `projects` → `None` (`unknown_project`)
examples: (TC-7254) inputs before and after → equal (`purity.inputs_unchanged` true)

Postmortem
req: LLR-5930.1
in: str project_id; str name; str status; bool closed; date end; str end_basis; date? start; Stages stages; Roadblocks roadblocks; EntryWeeks entries; Unforeseen unforeseen; Slips slips; Phases phases; int skipped_records; int skipped_entries
out: Postmortem postmortem
func: NEW (I-R2-3): one project's compilation, frozen; `end_basis` one of `closed`, `last activity`, `today`
module: taskboard/postmortem.py
examples: (TC-7200) `acme`, `app`, `globex`, `initech`, `hostil` field by field

_Workdays
req: LLR-5942.3, LLR-5942.4
in: Calendar cal; date today
out: _Workdays index
func: NEW: cumulative working days of `cal` over TODAY ± 7,320 days (clipped to the date range), built once per compile (about 14,641 `is_workday` calls)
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

_moment
req: LLR-5931.4
in: object at
out: datetime? moment
func: NEW: a text `datetime.fromisoformat` reads with no offset; else `None`
module: taskboard/postmortem.py
examples: (TC-7211) `"2026-12-11T17:30:00"` → that moment; `"ayer"`, `"2026-12-15T10:00:00Z"`, `7` → `None`

_day
req: LLR-5941.2, LLR-5938.3
in: object value; date today
out: date? day
func: NEW: a stored day: text read by `models.parse_iso`, within 7,320 days of `today`; else `None`; each distinct text read once per compile
module: taskboard/postmortem.py
examples: (TC-7251) `"2026-11-27"` → `2026-11-27`; `"9999-12-31"`, `"0001-01-01"`, `"mañana"`, `None` → `None`

_fields_read
req: LLR-5931.5
in: str kind; dict record
out: bool ok
func: NEW: the field types R2 needs (I-R2-1): phase `task` text, `to` text, `from` null or text; `date` `task`, `field` text, `from`/`to` null or text; `project` (a move) `task` text, `to` null or text; `stage_added` `project`, `stage` text, `to` an object; `stage_changed` `project`, `stage`, `field` text; `status` `project`, `to` text; a task record's `project` absent, null or text
module: taskboard/postmortem.py
examples: (TC-7212) `{"task": "h-t1", "to": 12, ...}` → `False`; `{"kind": "date", "project": ["p-hostil"], ...}` → `False`; `{"kind": "stage_changed", "stage": 7, ...}` → `False`

_belongs
req: LLR-5931.3
in: str kind; dict record; str project_id; dict task_project
out: bool mine
func: NEW: a phase move or date change by its `project` when text, else (absent or null) by its task's current project; a `stage_added`, `stage_changed` or `status` by its `project`; a `project` move by its `to`
module: taskboard/postmortem.py
examples: (TC-7210) `{"task": "a09", "from": null, "to": "Backlog", "project": "p-initech", ...}` for `p-acme` → `False`; `{"task": "b01", "from": null, "to": "Backlog", ...}` (no `project`) for `p-app` → `True`; `{"kind": "project", "task": "a09", "to": "p-acme", ...}` for `p-acme` → `True`

_read
req: HLR-5931, LLR-5931.1, LLR-5931.2, LLR-5931.4, LLR-5931.5, LLR-5931.6, LLR-5931.7, LLR-5937.1, LLR-5940.1
in: object records; str project_id; dict task_project; date today
out: tuple(dict own, dict births, int skipped, dict since)?
func: NEW: `None` when `records` is not a list or tuple; else one pass in file order: a record not an object, with no readable naive moment within reach, a `kind` not text, or a read kind with a wrong field is skipped and counted; a text kind not in the table (`blocked`, `stage`, `deleted`, `board`, `entry_added`, …) is ignored; no `kind` key reads `phase`; the project's records kept per kind as (moment, file index, kind, record), each list sorted by moment then file index; the first birth (phase move, `from` null) in file order of each of the project's tasks; `since` `log` the earliest day of a record with a text `kind`, `phase` the earliest phase move, over the whole board
module: taskboard/postmortem.py
examples: (TC-7208) the fixture records reversed → `acme` unchanged (`order.reversed_equal` true)
examples: (TC-7211) each of the 14 `skipped.cases` alone → `skipped` 1 (8 unreadable + 4 damaged) or 0 (`blocked`, `comment`); the board → 12
examples: (TC-7247) since `log` 2026-09-01, `phase` 2026-05-25
examples: (TC-7214) `None`, `7` → `None`

_end_day
req: LLR-5930.2, LLR-5930.3, LLR-5930.4, LLR-5930.5, LLR-5930.6
in: Project project; dict own; tuple[Stage, ...] stages; tuple[Entry, ...] entries; date today
out: tuple(bool closed, date end, str basis)
func: NEW: closed when the status is `completed` or `cancelled`; not closed → TODAY `today`; closed → the day of the latest own status change to `completed`/`cancelled`, at most TODAY, `closed`; else the latest of the stages' closed days, the entries' days and the own records' days, at most TODAY, `last activity`; else TODAY `today`
module: taskboard/postmortem.py
examples: (TC-7202) `acme` → `(True, 2026-12-11, "closed")`; `globex` → `(True, 2026-11-27, "closed")`
examples: (TC-7203) `app` → `(True, 2026-09-07, "last activity")`; `end_day.acme_without_status_record` → 2026-12-10
examples: (TC-7204) `end_day.globex_no_activity` → `(True, 2026-12-18, "today")`
examples: (TC-7201) `end_day.initech_archived` → `(False, 2026-12-18, "today")`

_start
req: LLR-5930.7
in: Project project; tuple[Stage, ...] stages; date end; date today
out: date? start
func: NEW: the earliest stored start of the stages not after `end`, else the project's stored `start_date` not after `end`, else `None`
module: taskboard/postmortem.py
examples: (TC-7206) `Sitio Initech` → 2026-11-02 (not its `start_date` 2026-10-26); with no stages → 2026-10-26; with neither → `None`; `project_start.after_end` → `None`

_notes
req: LLR-5931.7, LLR-5940.2, LLR-5940.3
in: str source; bool read_ok; dict since; date? start
out: tuple[str, ...] notes
func: NEW: `("no data — the history could not be read",)` when not read; `("no data — the history holds no <what> yet",)` with no `since` for the source (`log` for stage and date changes, `phase` for phase moves); `("no data before <since>",)` when `start` is before it; else `()`
module: taskboard/postmortem.py
examples: (TC-7248) `App móvil` stages → `("no data before 2026-09-01",)`; `Portal Acme` → `()`
examples: (TC-7249) records `[]` → `("no data — the history holds no stage changes yet",)`, `… date changes yet`, `… phase moves yet`

_ladder_days
req: HLR-5933, LLR-5933.1, LLR-5933.2
in: Project project; Stage stage; Calendar cal
out: int? days
func: NEW (R-E1-R2-3): the `days` of the one record the shipped `plan.finished_stages` gives for a one-project, one-stage view of `stage` (its `asdict`), `None` when it gives none; the Plan's count, never a second one
module: taskboard/postmortem.py
examples: (TC-7221) `Portal Acme` `s1` (2026-09-07 to closed 2026-09-22) → `11`; `Hostil` `Larguísima` → `None`
examples: (TC-7221) every fixture stage → `agreement` (11 matched, 0 mismatches)

_why
req: LLR-5932.6
in: Stage stage
out: str reason
func: NEW: the first that applies: `not done`, `no start day`, `no closed day`, `closed before it started`, `a day at the calendar's edge`, `over 260 working days`
module: taskboard/postmortem.py
examples: (TC-7220) `Estrategia` → `not done`; `Sin inicio`, `Sin cierre`, `Al revés`, `Borde`, `Larguísima` → the five others (`agreement.rows`)

_stages
req: HLR-5932, LLR-5932.1, LLR-5932.2, LLR-5932.3, LLR-5932.4, LLR-5932.5
in: Project project; tuple[Stage, ...] stages; dict own; Calendar cal; _Workdays wd; date today; bool read_ok; dict since; date? start
out: Stages stages
func: NEW: the first set start and end of each stage from its records in order (a `stage_added`'s `to` value of the field; a `stage_changed` of the field, its `from` then `to`; the first stored day), else its stored days; `planned_from` `history` when one came from a record; planned days `through`, at least 1, `None` when a day is missing or the end is before the start; actual from `_ladder_days`; delta actual − planned; `why` when there is no actual; `since` `log`; notes from `_notes`
module: taskboard/postmortem.py
examples: (TC-7216) `acme.stages.rows` planned 9, 10, 25, 5, 2 (`history`) against actual 11, 13, 32, 10, 4; deltas 2, 3, 7, 5, 2
examples: (TC-7217) `app.stages.rows` planned from the stored plan (`stored`), deltas 0, 1, 5, 0; notes `("no data before 2026-09-01",)`

Stages
req: LLR-5932.1
in: tuple[StageRow, ...] rows; date? since; tuple[str, ...] notes
out: Stages stages
func: NEW (I-R2-3): the stage section; a row is [Data: StageRow]
module: taskboard/postmortem.py
examples: (TC-7215) `acme.stages` 5 rows, since 2026-09-01, notes `()`

_roadblocks
req: HLR-5934, HLR-5935, LLR-5934.1, LLR-5934.2, LLR-5934.3, LLR-5934.4, LLR-5934.5, LLR-5934.6, LLR-5935.1, LLR-5935.2, LLR-5935.3
in: tuple[Entry, ...] entries; date end; _Workdays wd; date today
out: Roadblocks roadblocks
func: NEW: resolved days (the earliest) and follow-ups grouped by parent in one pass; per roadblock entry within reach: days open `between(opened, resolved or end)`; days without follow-up summed note by note (the roadblock, then its follow-ups by day and stored order, up to the end of its life; the date in force the latest follow-up's `next` so far, else its own; counted from that date to the next note's day when the note was written before it); owners totalled and ordered by count, days open, first appearance, labelled `@<handle>` or `no owner`
module: taskboard/postmortem.py
examples: (TC-7227) `acme.roadblocks.rows` → `e03` 9 / 5, `e07` 7 / 2, `e09` 6 / 5, `e12` 4 / 2 (unresolved, to 2026-12-11)
examples: (TC-7231) `acme.roadblocks.owners` → `@maria` 2 / 1 / 13 / 7, `@jorge` 1 / 0 / 7 / 2, `no owner` 1 / 0 / 6 / 5
examples: (TC-7228) `hostil` `x02` resolved before it opened → 0 / 0

Roadblocks
req: LLR-5934.1, LLR-5935.1
in: tuple[RoadblockRow, ...] rows; tuple[OwnerRow, ...] owners; tuple[str, ...] notes
out: Roadblocks roadblocks
func: NEW (I-R2-3): the roadblock section; rows are [Data: RoadblockRow], owners [Data: OwnerRow]; notes always `()` (the entry log is on the board)
module: taskboard/postmortem.py
examples: (TC-7224) `acme.roadblocks` 4 rows, 3 owners

_entry_weeks
req: HLR-5936, LLR-5936.1, LLR-5936.2, LLR-5936.3
in: tuple[Entry, ...] entries; date today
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

_unforeseen
req: HLR-5937, LLR-5937.1, LLR-5937.2, LLR-5937.3, LLR-5937.4
in: Board board; str project_id; dict births; dict own; date? start; date today; bool read_ok
out: Unforeseen unforeseen
func: NEW: per task of the project, its added day: the latest own `project` move into it that is not an undo (`moved`), else its `created` moment within reach (`created`), else its first birth (`history`), else unknown; listed when after `start`, by added day then board order; foreseen when on or before it; with no `start` nothing listed or foreseen; notes: unreadable, `no start day — no stage of this project has started`, `1 task has no known added day` / `<n> tasks have no known added day`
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

_slips
req: HLR-5938, LLR-5938.1, LLR-5938.2, LLR-5938.3, LLR-5938.4, LLR-5938.5
in: Board board; dict own; _Workdays wd; date today; bool read_ok; dict since; date? start
out: Slips slips
func: NEW: per task, its own date changes of field `due` in order: a slip when not an undo, `from` and `to` are stored days and `between(from, to)` ≥ 1; an undo (`"undo": true`) withdraws the latest counted slip of the task whose `from`/`to` are its `to`/`from`; first due the first stored day among `from` then `to`; rows for tasks with a slip, by working days, then slips (highest first), then board order, a task not on the board last with no title and no due; totals; `since` `log`; notes from `_notes`
module: taskboard/postmortem.py
examples: (TC-7240) `acme.slips.rows` → `a03` 2 / 10, `a04` 1 / 9, `a05` 1 / 9, `a13` 1 / 5 (title `None`), `a07` 1 / 4; tasks 5, slips 6, days 37
examples: (TC-7242) `hostil` `h-t1`: `mañana` → 12-18 and 12-18 → `9999-12-31` no slip; 12-16 → 12-18 one slip of 2
examples: (TC-7258) `a07` 2026-11-20 → 2026-11-27 then its undo → withdrawn: `a07` 1 / 4, not 2 / 9 (`mutants.undo_ignored`)

Slips
req: LLR-5938.2
in: tuple[SlipRow, ...] rows; int tasks; int slips; int days; date? since; tuple[str, ...] notes
out: Slips slips
func: NEW (I-R2-3): the slip section; a row is [Data: SlipRow]
module: taskboard/postmortem.py
examples: (TC-7248) `app.slips` rows `()`, notes `("no data before 2026-09-01",)`

_phases
req: HLR-5939, LLR-5939.1, LLR-5939.2, LLR-5939.3
in: Board board; dict own; _Workdays wd; bool read_ok; dict since; date? start
out: Phases phases
func: NEW: per task, its own phase moves in order; each opens a stay in its `to` phase that the next closes, lead time `between(open day, close day)`; per board phase in board order with a stay: closed count, `plan._median`, max, open count; a stay in a phase not on the board counted in `left_out`; `since` `phase`; notes from `_notes`
module: taskboard/postmortem.py
examples: (TC-7245) `acme.phases.rows` → `Backlog` 10 / 9 / 63 / 0, `Doing` 10 / 7 / 22 / 0, `Revisión` 5 / 4 / 5 / 0, `Done` 0 / `None` / `None` / 11
examples: (TC-7246) `hostil.phases` → `left_out` 1 (`Fase borrada`)

Phases
req: LLR-5939.2
in: tuple[PhaseRow, ...] rows; int left_out; date? since; tuple[str, ...] notes
out: Phases phases
func: NEW (I-R2-3): the lead-time section; a row is [Data: PhaseRow]
module: taskboard/postmortem.py
examples: (TC-7247) `acme.phases.since` 2026-05-25

## Entities

[Data: postmortem kind table]
in: tuple
desc: NEW: `phase`, `date`, `project`, `stage_added`, `stage_changed` (R1's draft, I-R2-1), `status` (I-R2-2, proposed); `DUE` = `due`; a record with no `kind` key reads `phase`; one table, so a kind R1 renames changes one line

[Data: postmortem messages]
in: str
desc: NEW, exact, plain: `no owner`, `no data before {day}`, `no data — the history holds no {what} yet` (`stage changes`, `date changes`, `phase moves`), `no data — the history could not be read`, `no start day — no stage of this project has started`, `1 task has no known added day`, `{n} tasks have no known added day`, `not done`, `no start day`, `no closed day`, `closed before it started`, `a day at the calendar's edge`, `over 260 working days`

[Data: StageRow]
in: dataclass
desc: NEW: `stage_id`, `name`, `state`, `planned_start`, `planned_end`, `planned_days`, `planned_from` (`history`/`stored`), `start`, `closed`, `actual_days`, `delta`, `why`

[Data: RoadblockRow]
in: dataclass
desc: NEW: `entry_id`, `stage_id`, `text`, `owner`, `opened`, `resolved`, `days_open`, `days_silent`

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
desc: NEW: `task_id`, `title` (`None` for a task no longer on the board), `slips`, `days`, `first_due`, `due`

[Data: PhaseRow]
in: dataclass
desc: NEW: `phase`, `count`, `median`, `max`, `open`

## Edges

compile_postmortem ──▶ _read
compile_postmortem ──▶ _Workdays
compile_postmortem ──▶ project_stages
compile_postmortem ──▶ project_entries
compile_postmortem ──▶ _end_day
compile_postmortem ──▶ _start
compile_postmortem ──▶ _stages
compile_postmortem ──▶ _roadblocks
compile_postmortem ──▶ _entry_weeks
compile_postmortem ──▶ _unforeseen
compile_postmortem ──▶ _slips
compile_postmortem ──▶ _phases
compile_postmortem ──▶ Postmortem
_Workdays ──▶ Calendar
_read ──▶ _moment
_read ──▶ _fields_read
_read ──▶ _belongs
_read ──▶ [Data: postmortem kind table]
_read ──▶ [Data: history.jsonl]
_end_day ──▶ _day
_start ──▶ _day
_day ──▶ parse_iso
_stages ──▶ normalise_stage_id
_stages ──▶ _day
_stages ──▶ _Workdays.through
_stages ──▶ _ladder_days
_stages ──▶ _why
_stages ──▶ _notes
_stages ──▶ Stages
_stages ──▶ [Data: StageRow]
_ladder_days ──▶ finished_stages
_why ──▶ parse_iso
_roadblocks ──▶ _day
_roadblocks ──▶ _Workdays.between
_roadblocks ──▶ Roadblocks
_roadblocks ──▶ [Data: RoadblockRow]
_roadblocks ──▶ [Data: OwnerRow]
_roadblocks ──▶ [Data: postmortem messages]
_entry_weeks ──▶ _day
_entry_weeks ──▶ EntryWeeks
_entry_weeks ──▶ [Data: WeekRow]
_unforeseen ──▶ _moment
_unforeseen ──▶ Unforeseen
_unforeseen ──▶ [Data: AddedRow]
_unforeseen ──▶ [Data: postmortem messages]
_slips ──▶ _day
_slips ──▶ _Workdays.between
_slips ──▶ _notes
_slips ──▶ Slips
_slips ──▶ [Data: SlipRow]
_phases ──▶ _Workdays.between
_phases ──▶ _median
_phases ──▶ _notes
_phases ──▶ Phases
_phases ──▶ [Data: PhaseRow]
_notes ──▶ [Data: postmortem messages]
