# Code-Wire baseline — incR2 — the history, the stages, the entry log and the Plan's ladder as the code stands

The code incR2 builds on. Drawn at E1 on `489c32c`; corrected at E3 (`e3-corrections.md`) to
`d6d9681`, the tree with R0a, R0b and R1 integrated: R1's action log (`append_records`, the
every-kind `read`) replaces the phase-only sidecar, and R0b's `silent_wd` counts the tray's
silence in working days. Also: the stage loader and the date reader in `models.py`, the working day in `dates.py`, the entry log's
reader and its «no follow-up» rule in `entries.py`, the Plan's finished stages and median in
`plan.py`, and the two readers of the history the views already hold (the FLOW view's cycle time
and the added list's birth rule). No `taskboard/postmortem.py` exists. TODAY is Friday 2026-12-18
(`examples.json` `today`); the calendar of every example is weekend {5, 6} plus Mexico's national
holidays (`calendar`).

## Nodes

append_records
req: to trace
in: object board_path; list[dict] records; bool undo = False
out: int written
func: R1's writer (R1's HLR-5918): appends all records of one board write with one open, each an ASCII-only JSON line; a phase change no undo made and a birth (no `kind`) in today's legacy shape `{"task", "from", "to", "at"}`, every other record a kind line of R1's table, `"undo": true` before `at` when `undo`; refused past 32 MiB; never raises
module: taskboard/history.py
examples: (TC-7268) the fixture's 118 R1 lines (`fixture.history_jsonl`, `fixture.written_by_r1`); `{"task": "a11", "from": null, "to": "Backlog", "at": "2026-08-28T15:00:00"}`

read
req: LLR-5931.1, LLR-5940.2
in: object board_path; bool every_kind = False
out: tuple(list[dict] records, int skipped)
func: R1's reader (R1's HLR-5920, HLR-5922), never raises; with `every_kind=True` every valid line as an every-kind record — a legacy line as `{"kind": "phase", "task", "project": null, "from", "to", "at"}`, a `phase` kind line only with `undo`, each kind's fields validated — and every damaged line skipped and counted; a missing file `([], 0)`, an unreadable one `([], 1)`
module: taskboard/history.py
examples: (TC-7268) the fixture's 135 lines → 120 records, 15 skipped (`fixture.reader`); `route.legacy_line_as_read`, `route.phase_undo_as_read`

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
examples: (LLR-5932.2) `7` → `None`; `"s3"` → `"s3"`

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
func: every roadblock with no `resolved` child; `last_note` the latest `at` of it and its follow-ups, `next` the latest follow-up's carrying one else its own; `silent_days = (today − next).days` (calendar days) when `next` is before today and `last_note` before `next`, else `None` (LLR-5712.2); the tray paints it in working days through `silent_wd`
module: taskboard/entries.py
examples: (LLR-5934.4) `Sitio Initech` today → `i01`, `next` 2026-12-14 (`tray_check.initech`)

silent_wd
req: LLR-5934.4
in: str? next_iso; date today; Calendar? cal = None
out: int n
func: R0b's (R-OWN-9-2, LLR-5960.1): a roadblock's days without follow-up in working days, strictly after `next` and not after TODAY on `cal`, by the arithmetic seat; the tray's and the stage gantt's count
module: taskboard/views.py
examples: (TC-7269) `next` 2026-12-14, TODAY, MX → `4` (`tray_check.initech`); `Portal Acme`'s open `e12` today → `[7]` (`shipped.acme_open_at_close.tray_wd_today`)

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
desc: one JSON object per line beside the board file: R1's legacy lines `{"task", "from", "to", "at"}` and its kind lines (`incR1/01-requirements.md` §1, fourteen kinds)

[Data: models.PROJECT_STATUSES]
in: tuple
desc: `on_track`, `paused`, `cancelled`, `completed`; `Project.from_dict` reads any other value as `on_track`

[Data: views.STAGE_OWNERLESS]
in: str
desc: `no owner`, the label of a roadblock with no owner on the stage strip and in the tray

## Edges

append_records ──▶ [Data: history.jsonl]
read ──▶ [Data: history.jsonl]
silent_wd ──▶ parse_iso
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
