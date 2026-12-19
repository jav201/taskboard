# Code-Wire baseline — incR2 — the history, the stages, the entry log and the Plan's ladder as the code stands

The code incR2 builds on, as it stands on `489c32c` (branch `feat/ux-a-batch9-postmortem`,
`taskboard/` identical to `main` 6c7221d): the history sidecar that records phase moves only, the
stage loader and the date reader in `models.py`, the working day in `dates.py`, the entry log's
reader and its «no follow-up» rule in `entries.py`, the Plan's finished stages and median in
`plan.py`, and the two readers of the history the views already hold (the FLOW view's cycle time
and the added list's birth rule). No `taskboard/postmortem.py` exists. TODAY is Friday 2026-12-18
(`examples.json` `today`); the calendar of every example is weekend {5, 6} plus Mexico's national
holidays (`calendar`).

## Nodes

append
req: to trace
in: object board_path; dict record; datetime? at = None
out: dict? line_record
func: appends one record to `history.jsonl` beside the board file with `at` (ISO, second precision, local, naive) added; on `OSError` sets `HISTORY_ERROR` and returns `None`; today's only records are phase moves `{"task", "from", "to", "at"}`, `from` null at a task's birth
module: taskboard/history.py
examples: (LLR-5931.2) `{"task": "a11", "from": null, "to": "Backlog"}` → line `{"task": "a11", "from": null, "to": "Backlog", "at": "2026-08-28T15:00:00"}` (`fixture.history_jsonl`)

read
req: to trace
in: object board_path
out: tuple(list[dict] records, int skipped)
func: reads every line of `history.jsonl`; a missing file is `([], 0)`; a line is skipped and counted when it is blank-free and not JSON, not an object, or its `task` or `to` is not text, its `from` not null or text, its `at` not text; it opens the file, so an unreadable file raises `OSError`
module: taskboard/history.py
examples: (LLR-5931.7) a stage change `{"kind": "stage", "project": "p-acme", "stage": "s1", ...}` → skipped today (no `task`): R1 must keep it (seam)

set_task_phase
req: to trace
in: Board self; Task task; str phase; date? today = None
out: bool moved
func: moves a task to the board's spelling of `phase`, stamps `phase_changed` and appends the phase move `{"task", "from", "to"}` (no `kind`, no `project`)
module: taskboard/models.py
examples: (LLR-5931.2) `a01` `Backlog` → `Doing` on 2026-09-08 → a record of today's shape

project_stages
req: LLR-5932.1
in: object? project
out: tuple[Stage, ...] stages
func: the one reader of a project's stages: normalised `Stage(id, name, start, end, state, closed, solo)` in stored order, `()` for a value in the rejection set; total
module: taskboard/models.py
examples: (LLR-5932.1) `Portal Acme` → 5 stages `s1`…`s5` (`fixture.stages.p-acme`)

parse_iso
req: LLR-5941.2
in: str? value
out: date? day
func: lenient ISO date parse after a strip; blank or bad input returns `None`, never raises; reads no datetime text
module: taskboard/models.py
examples: (LLR-5938.3) `"mañana"` → `None`; `"2026-11-27"` → `2026-11-27`; `"9999-12-31"` → `9999-12-31` (no bound of its own)

normalise_stage_id
req: LLR-5932.2
in: object value
out: str? sid
func: a usable stage id: text, controls removed, trimmed, 1 to 64 characters with no whitespace; else `None`
module: taskboard/models.py
examples: (LLR-5931.5) `7` → `None`; `"s3"` → `"s3"`

Calendar
req: LLR-5942.3
in: frozenset[int] weekend = {5, 6}; frozenset[date] holidays = frozenset()
out: Calendar cal
func: which days count as working days: `is_workday(d)` is true off the weekend and off the holidays
module: taskboard/dates.py
examples: (LLR-5932.4) MX calendar, `is_workday(2026-09-16)` → `False` (`calendar.holidays_2025_to_2027_01`)

workdays_between
req: LLR-5942.3
in: date a; date b; Calendar cal
out: int n
func: the working days strictly after `a` and not after `b`, negated when `b < a`; one day at a time
module: taskboard/dates.py
examples: (LLR-5934.2) `workdays_between(2026-10-13, 2026-10-26, MX)` → `9` (`workdays_check.examples`)

project_entries
req: LLR-5934.1, LLR-5936.1
in: object? project
out: tuple[Entry, ...] entries
func: the one reader of a project's entry log: `Entry(id, stage, kind, at, text, owner, next, stakeholders, parent, task_id)` in stored order, `at` and `next` canonical ISO days (any readable day, no bound), text fields cleaned of controls and cut to 200; a list over 1,000 reads as none; total
module: taskboard/entries.py
examples: (LLR-5934.1) `Portal Acme` → 15 entries, roadblocks `e03`, `e07`, `e09`, `e12` (`fixture.entries.p-acme`)
examples: (LLR-5934.6) `Hostil` → `x01` at `0001-01-01` and `x05` at `9999-12-31` kept as read

open_roadblocks
req: LLR-5934.4
in: object project; date today
out: tuple[Roadblock, ...] open
func: every roadblock with no `resolved` child; `last_note` the latest `at` of it and its follow-ups, `next` the latest follow-up's carrying one else its own; `silent_days = (today − next).days` (calendar days) when `next` is before today and `last_note` before `next`, else `None` (LLR-5712.2)
module: taskboard/entries.py
examples: (LLR-5934.4) `Sitio Initech` today → `silent_days` 4 (`shipped.initech_open_roadblock.silent_days_calendar`); `Portal Acme` today → `[9]` (`shipped.acme_open_at_close.tray_silent_today`)

finished_stages
req: LLR-5933.1, LLR-5933.2, LLR-5933.3
in: Iterable[tuple[str, str, Board, Calendar]] boards
out: list[Finished] finished
func: every `done` stage of every project (archived included) with a readable start and a closed day not before it, no edge day (`0001-01-01`, `9999-12-31`), its real working days start through closed on the board's calendar (0 counts 1; over 260 left out); the index the Plan's ladder sizes from
module: taskboard/plan.py
examples: (LLR-5933.1) the fixture board «Desarrollo», MX → 11 records, `Portal Acme` `Descubrimiento` 11 … `Hostil` `[bold]Diseño[/bold]` 4 (`agreement.rows`)

_real_days
req: LLR-5933.1
in: date start; date closed; Calendar cal
out: int n
func: working days start through closed, both counted, one day at a time; 0 counts 1; stops past 260
module: taskboard/plan.py
examples: (LLR-5933.1) `2026-09-07`, `2026-09-22`, MX → `11`

_median
req: LLR-5939.2
in: Sequence[int] days
out: int median
func: the middle value; for an even count the mean of the two middle values rounded half up (LLR-5823.6)
module: taskboard/plan.py
examples: (LLR-5939.2) `Portal Acme`'s 10 `Doing` stays → `7` (`acme.phases.rows`)

_flow_cycle_times
req: LLR-5939.2
in: dict intervals; list[str] phases
out: dict[str, tuple] cycle
func: the FLOW view's cycle time: per phase the median of closed intervals in calendar days (`.5` kept) and the open count; an interval opens on a record's `to` and closes at the task's next record
module: taskboard/views.py
examples: (LLR-5939.2) `Portal Acme`'s `Doing` in calendar days → a float median (`mutants.float_median` shows 6.5 on working days)

added_rows
req: LLR-5937.1
in: list lanes
out: list[AddedRow] rows
func: the added list's moment per task: its valid naive `created`, else the `at` of its first birth record (`from` null) in file order, else unknown (LLR-4304.2)
module: taskboard/views.py
examples: (LLR-5937.1) `a11` «Bitácora heredada» (no `created`) → its birth of 2026-08-28 (`fixture.history_jsonl`)

## Entities

[Data: history.jsonl]
in: list
desc: one JSON object per line beside the board file; today only phase moves `{"task", "from", "to", "at"}`; R1 adds kinds with `kind`, `project`, `from`, `to` (interfaces §R1→R2)

[Data: models.PROJECT_STATUSES]
in: tuple
desc: `on_track`, `paused`, `cancelled`, `completed`; `Project.from_dict` reads any other value as `on_track`

[Data: views.STAGE_OWNERLESS]
in: str
desc: `no owner`, the label of a roadblock with no owner on the stage strip and in the tray

## Edges

set_task_phase ──▶ append
append ──▶ [Data: history.jsonl]
read ──▶ [Data: history.jsonl]
project_stages ──▶ normalise_stage_id
project_stages ──▶ parse_iso
open_roadblocks ──▶ project_entries
open_roadblocks ──▶ parse_iso
finished_stages ──▶ project_stages
finished_stages ──▶ parse_iso
finished_stages ──▶ _real_days
_real_days ──▶ Calendar
workdays_between ──▶ Calendar
added_rows ──▶ read
