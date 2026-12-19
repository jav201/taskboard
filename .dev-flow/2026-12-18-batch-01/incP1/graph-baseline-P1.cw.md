# Code-Wire baseline — incP1 — the stage model, the working day and the word fold as the code stands

The code incP1 builds on or touches, as it stands on `c9fe665` (branch `feat/ux-a-batch8-plan`,
`taskboard/` identical to `5b329ce`): the stage record and its loader in `models.py`, the working
day and the date words in `dates.py`, and the shipped word fold of `suggest.py`. No
`taskboard/plan.py` exists, no stage carries `solo`, and the shipped stage loader drops a stored
`solo` key. TODAY is Friday 2026-12-18 (`examples.json` `today`); the board calendar of every
example is weekend {5, 6} plus Mexico's national holidays (`examples.json` `calendar`).

## Nodes

strip_controls
req: LLR-5821.13
in: object value
out: object cleaned
func: the one control-byte rule: a str loses every C0 byte but tab and newline, DEL and every C1 byte; every other character (accents, NBSP, emoji) stays; any other value is returned unchanged
module: taskboard/models.py
examples: (LLR-5821.13) value `"Dise\x07ño\x00 3"` → cleaned `"Diseño 3"` (`hostile.bell_nul`)

parse_iso
req: LLR-5822.1, LLR-5825.5
in: str? value
out: date? day
func: lenient ISO date parse: blank or bad input returns `None`, never raises
module: taskboard/models.py
examples: (LLR-5822.3) value `"2026-1-5"` → day `None` (`finished.edge_input` `w9`)
examples: (LLR-5822.1) value `"2026-11-30"` → day `2026-11-30`

Stage
req: LLR-5828.1
in: str id; str name; str? start = None; str? end = None; str state = "planned"; str? closed = None
out: Stage stage
func: one normalised stage, frozen, fields `id`, `name`, `start`, `end`, `state`, `closed` in that order; no `solo` field
module: taskboard/models.py
examples: (LLR-5828.1) `Stage("s1", "A", "2026-12-01", "2026-12-02", "done", "2026-12-02")` → fields `solo_model.stage_fields_shipped` (six, no `solo`)

normalise_stage_entry
req: LLR-5828.2, LLR-5828.3, LLR-5828.4
in: object? entry
out: dict? record
func: one stored stage to its record with keys `id`, `name`, `start`, `end`, `state`, `closed` in that order, or `None` for a non-object or an unusable id; any other stored key, `solo` included, is dropped
module: taskboard/models.py
examples: (LLR-5828.4) stored stage with `"solo": true` → record keys `solo_model.shipped_drops_solo_keys` (no `solo`)

normalise_stages
req: LLR-5828.4
in: object? value
out: tuple[dict, ...] records
func: total read of a stored stages value: a non-list is `()`, bad entries ignored, first of a repeated id kept, at most 32, in stored order
module: taskboard/models.py
examples: (LLR-5828.4) the board round trip of a solo stage → `solo_model.shipped_round_trip_stage` (the `solo` key lost)

project_stages
req: LLR-5822.5, LLR-5825.5
in: object? project
out: tuple[Stage, ...] stages
func: the one reader: a project's normalised stages in stored order, `()` for a value in the rejection set or one holding no readable value; total
module: taskboard/models.py
examples: (LLR-5822.5) a project whose `stages` is `"no es una lista"` → `()` (`finished.edge`: project `Hostil` yields no stage)

apply_project_stages
req: LLR-5828.5
in: Board board; Project project; list stages
out: None
func: the project form's save: the payload stages normalised onto `project.stages` and the stage of every task of the project whose id names no saved stage cleared; the stored stages' other keys are not consulted
module: taskboard/models.py
examples: (LLR-5828.5) stored `s1` solo, payload `s1` renamed with no `solo` key → `s1` not solo (the mark lost; `solo_model.form_keep`)

Project.from_dict
req: LLR-5828.4
in: dict d
out: Project project
func: the loading rule from a board file or a teammate's `team.json`: reads `stages` through `normalise_stages`
module: taskboard/models.py
examples: (LLR-5828.4) `{"id": "p1", "name": "App", "stages": [<a solo stage>]}` → `project.stages[0]` without `solo`

Board._to_dict
req: LLR-5828.2
in: object item; bool with_created = False
out: dict d
func: serialises a project with its stages normalised again by `normalise_stages`, written only when non-empty
module: taskboard/models.py
examples: (LLR-5828.2) a project with one stage not solo → stored stage keys `solo_model.no_solo_saved_stage_keys`; a second load and save keeps the bytes (`solo_model.no_solo_bytes_kept_shipped` true)

Calendar
req: LLR-5822.1, LLR-5824.2
in: frozenset[int] weekend = {5, 6}; frozenset[date] holidays = frozenset()
out: Calendar cal
func: which days count as working days: `is_workday(d)` is true off the weekend and off the holidays
module: taskboard/dates.py
examples: (LLR-5824.2) MX calendar, `is_workday(2026-12-25)` → `False` (`calendar.holidays_2026_08_to_2027_04`)

add_workdays
req: LLR-5824.2, LLR-5826.2
in: date d; int n; Calendar cal
out: date day
func: `d` moved by `n` working days, one day at a time, counting only working days; `n == 0` returns `d`
module: taskboard/dates.py
examples: (LLR-5824.2) `add_workdays(2026-12-23, 2, MX)` → `2026-12-28` (the 25th skipped; `schedule.span_holiday`)

workdays_between
req: LLR-5822.1, LLR-5825.2, LLR-5826.4
in: date a; date b; Calendar cal
out: int n
func: the working days strictly after `a` and not after `b`, negated when `b < a`
module: taskboard/dates.py
examples: (LLR-5826.4) `workdays_between(2027-02-26, 2027-03-09, MX)` → `7` (`deadline.owner_feb26.short`)

last_workday_on_or_before
req: LLR-5826.1
in: date d; Calendar cal
out: date day
func: `d` when it is a working day, else the latest working day before it
module: taskboard/dates.py
examples: (LLR-5826.1) `2027-01-01` (a holiday) → `2026-12-31` (`deadline.holiday.limit`)

first_workday_after
req: LLR-5824.1, LLR-5824.3
in: date d; Calendar cal
out: date day
func: the earliest working day strictly later than `d`
module: taskboard/dates.py
examples: (LLR-5824.1) `first_workday_after(2026-12-18, MX)` → `2026-12-21`

read_date_word
req: LLR-5820.9, LLR-5821.11
in: str text; date today
out: date? day
func: the shipped date words (`today`, `tomorrow`, `eom`, `+Nd`/`+Nw`, ISO, a weekday, a month and day); `None` for an empty field; `DateWordError` for anything else, a non-ASCII character or a day more than 20 years from today
module: taskboard/dates.py
examples: (LLR-5820.9) `"mar 26"`, today 2026-12-18 → `2027-03-26`; `"fri"` → `2026-12-25`
examples: (LLR-5821.11) `"mañana"` → `DateWordError`; `""` → `None`

refusal_notice
req: LLR-5821.11
in: str field; str text
out: str notice
func: the exact refusal notice: the text in quotes when it is at most 32 characters and holds no control character, else the short form without it
module: taskboard/dates.py
examples: (LLR-5821.11) `("deadline", "feb 30")` → `Not a date: deadline "feb 30" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`

fold
req: LLR-5823.3
in: str s
out: str folded
func: NFKD, combining marks dropped, lower case; never raises
module: taskboard/suggest.py
examples: (LLR-5823.3) `"Integración con SAP"` → `"integracion con sap"`

## Entities

[Data: board file stages]
in: list
desc: a project's `stages` list in the board file, each stage `{id, name, start, end, state, closed}`; a stored `solo` key is dropped on load today

[Data: suggest.STOP]
in: set
desc: the suggester's stop words (LLR-4403.1), data never painted; holds `de`, `la`, `el`, `en`, `para`, `por`, `y`, `by` and English function words; not `con`, `sin`, `al`, `lo`

[Data: the project form's stage notices]
in: str
desc: `modals.STAGE_NO_NAME`, `modals.STAGE_NAME_TOO_LONG`, `modals.STAGES_TOO_MANY`: the exact notices the stage editor shows (LLR-5704.5, LLR-5705.4)

## Edges

Project.from_dict ──▶ normalise_stages
normalise_stages ──▶ normalise_stage_entry
normalise_stage_entry ──▶ parse_iso
normalise_stage_entry ──▶ strip_controls
project_stages ──▶ normalise_stages
apply_project_stages ──▶ normalise_stages
Board._to_dict ──▶ normalise_stages
Project.from_dict ──▶ [Data: board file stages]
Board._to_dict ──▶ [Data: board file stages]
add_workdays ──▶ Calendar
workdays_between ──▶ Calendar
last_workday_on_or_before ──▶ Calendar
first_workday_after ──▶ add_workdays
