# Code-Wire prototype — incP1 (plan.py new, models.py) — the Plan engine and `Stage.solo`

Only the differences from `graph-baseline-P1.cw.md`. The design honours `interfaces.md` §P1→P2
with the changes proposed in `e1-notes.md` (I-P1-1 `Step.task_lines`, I-P1-2
`PlanText.deadline_line`, I-P1-3 `finished_stages` over `(name, Board, Calendar)` triples, I-P1-4
`busy_solo` and the labelled busy interval, I-P1-5 `Row.behind`, I-P1-6 `plan_records(...,
phase)`). TODAY is Friday 2026-12-18 (`examples.json` `today`); the board calendar is weekend
{5, 6} plus Mexico's national holidays; every value below is a value of
`incP1/examples/examples.json`. `plan.py` is pure: it imports `models`, `dates` and `suggest`
only, and reads no file, no clock, no environment and no app (LLR-5829.1).

> Unchanged seats kept as guards: `normalise_stages`, `project_stages`, `Project.from_dict`,
> `Board._to_dict` carry `solo` through `normalise_stage_entry` with no edit of their own;
> `dates.add_workdays`, `workdays_between`, `first_workday_after`, `last_workday_on_or_before`,
> `read_date_word`, `refusal_notice` and `suggest.fold` are reused as they are.

## Nodes

Stage
req: LLR-5828.1
in: str id; str name; str? start = None; str? end = None; str state = "planned"; str? closed = None; bool solo = False
out: Stage stage
func: CHANGED: one normalised stage, frozen; `solo` appended after `closed` with default `False`, so a positional call keeps its six fields
module: taskboard/models.py
examples: (TC-6758) `Stage("s1", "A", "2026-12-01", "2026-12-02", "done", "2026-12-02")` → `solo_model.positional` (`closed` `2026-12-02`, `solo` `False`); fields `solo_model.stage_fields`

normalise_stage_entry
req: LLR-5828.2, LLR-5828.3, LLR-5828.4
in: object? entry
out: dict? record
func: CHANGED: the shipped record (`id`, `name`, `start`, `end`, `state`, `closed`), then `"solo": True` appended only when the stored `solo` is the JSON `true`; any other stored `solo` value adds no key
module: taskboard/models.py
examples: (TC-6759) `solo_model.stored_with_solo` raw → keys `stored_with_solo_keys`; the same without `solo` → `stored_without_solo_keys`
examples: (TC-6760) `solo` `"true"`, `1`, `"yes"`, `null`, `[true]` → no `solo` key (`solo_model.hostile`)
examples: (TC-6761) a board file holding it, loaded and saved → `solo_model.proposed_round_trip_stage`

apply_project_stages
req: LLR-5828.5
in: Board board; Project project; list stages
out: None
func: CHANGED: before normalising, a payload stage with no `solo` key takes the `solo` of the project's stored stage with the same id (`False` for a new id); a payload `solo` key is read by the solo rule; the orphan clearing is unchanged
module: taskboard/models.py
examples: (TC-6762) `solo_model.form_keep.stored` + `payload` → `form_keep.result` (`s1` renamed `QA final` stays solo; `a1b2c3d4` not solo)
examples: (TC-6762) payload `s1` with `"solo": false` → `form_keep.explicit_false` (not solo)

Step
req: HLR-5820, LLR-5820.2, LLR-5820.7
in: str name; int line_no; int? size; bool solo; bool alongside; tuple[str, ...] tasks; tuple[int, ...] task_lines
out: Step step
func: NEW: one read stage line; `size` the typed working days or `None`; `tasks` and `task_lines` parallel, in line order (I-P1-1)
module: taskboard/plan.py
examples: (TC-6706) `grammar.owner` line 2 → `Step("Diseño", 2, None, False, False, ("Mockups", "Revisión con Globex"), (3, 4))`

PlanText
req: HLR-5820, LLR-5820.9, LLR-5821.14
in: tuple[Step, ...] steps; date? deadline; int? deadline_line; tuple[tuple[int, str], ...] problems
out: PlanText plan
func: NEW: the read text: steps in line order, the one deadline and its line (I-P1-2), the problems in line order, at most one per line
module: taskboard/plan.py
examples: (TC-6708) `grammar.owner_by_mar26` → deadline `2027-03-26`, deadline line 10, no problem

read_plan
req: HLR-5820, HLR-5821, LLR-5820.1, LLR-5820.2, LLR-5820.3, LLR-5820.4, LLR-5820.5, LLR-5820.6, LLR-5820.7, LLR-5820.8, LLR-5820.9, LLR-5820.10, LLR-5820.11, LLR-5821.1, LLR-5821.2, LLR-5821.3, LLR-5821.4, LLR-5821.5, LLR-5821.6, LLR-5821.7, LLR-5821.8, LLR-5821.9, LLR-5821.10, LLR-5821.11, LLR-5821.12, LLR-5821.13, LLR-5821.14, LLR-5821.15
in: str text; date today
out: PlanText plan
func: NEW: lines from `text.splitlines()` numbered from 1; each cleaned by `models.strip_controls` and trimmed; empty lines skipped; `-` lines are tasks of the nearest stage line above; a first word `by` (casefold) is the deadline read by `dates.read_date_word(rest, today)`; any other line is a stage line: leading `!`/`|` marks, a last size word `N`/`Nd`/`Nw` (1–4 ASCII digits, w = 5 days), the rest the name; refusals as exact problems, one per line, the line read as nothing; at most 32 steps and 200 tasks; never raises
module: taskboard/plan.py
examples: (TC-6700) `grammar.owner.text` → `grammar.owner.plan` (7 steps, tasks on lines 3 and 4, no problem)
examples: (TC-6702) `QA 2w` → size 10; `Fase 2` → name `Fase`, size 2; `QA 52w` → 260 (`grammar.sizes`)
examples: (TC-6713) `QA -3` → no step, problem `messages.not_size`; (TC-6714) `QA 261` → `messages.size_range`
examples: (TC-6716) `problems.stages_33` → 32 steps, problem `messages.stages_many` at line 65
examples: (TC-6721) `QA\nby feb 30` → problem `Not a date: deadline "feb 30" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` at line 2
examples: (TC-6722) `problems.deadline_twice` → deadline `2026-12-25`, problem `The deadline is already set on line 1.` at line 3
examples: (TC-6723) `hostile.escape_bang` `"\x1b! QA"` → one solo step `QA`
examples: (TC-6725) `hostile.big_100k_lines` (100,000 lines) → 32 steps, 200 tasks, within 1 s

words
req: LLR-5823.3
in: str name
out: frozenset[str] words
func: NEW: `suggest.fold(name)`, runs of `[a-z0-9]`, kept when 2 or more characters, not all digits and not in `STOP_WORDS` (`suggest.STOP` plus `al`, `con`, `lo`, `sin`, `unas`, `unos`)
module: taskboard/plan.py
examples: (TC-6733) `Diseño de la API` → `{api, diseno}`; `QA 2` → `{qa}`; `Pruebas con usuarios` → `{pruebas, usuarios}`; `Сборка модуля` → `{}` (`words`)

Finished
req: HLR-5822
in: str project; str stage; str board; int days
out: Finished finished
func: NEW: one finished stage with its real working days, start through closed day
module: taskboard/plan.py
examples: (TC-6726) `Finished("Portal Acme", "Diseño", "Desarrollo", 11)` (`finished.round`)

finished_stages
req: HLR-5822, LLR-5822.1, LLR-5822.2, LLR-5822.3, LLR-5822.4, LLR-5822.5, LLR-5829.3
in: Iterable[tuple[str, Board, Calendar]] boards
out: list[Finished] finished
func: NEW: for each `(board name, board, calendar)` in order, each project (archived included) and each stage of `models.project_stages(project)`: a `done` stage with a readable start and a closed day not before it, counted in working days start through closed on that calendar (0 counts 1; the count stops past 260 and such a stage is left out); the caller passes readable boards only (I-P1-3)
module: taskboard/plan.py
examples: (TC-6726) the round's three boards, MX calendar → `finished.round` (12 records)
examples: (TC-6726) the same stage on `Solo MX` and `MX y US` → 10 and 9 (`finished.calendar_per_board`)
examples: (TC-6728) `finished.edge_input` → `finished.edge` (`Fin de semana` 1, `Un año` 260, `Archivada` 5; closed-before, no start, no closed, active, bad date, 261 and over left out)

Size
req: HLR-5823
in: int days; bool estimated; str rung; tuple[Finished, ...] basis
out: Size size
func: NEW: a step's size; `rung` one of `typed`, `similar`, `board`, `default`; `estimated` false only for `typed`
module: taskboard/plan.py
examples: (TC-6732) `ladder.owner` `Diseño` → `Size(11, True, "similar", (Portal Acme 11, App móvil 10, Sitio Initech 13))`

size_of
req: HLR-5823, LLR-5823.1, LLR-5823.2, LLR-5823.4, LLR-5823.5
in: Step step; Sequence[Finished] finished; str board_name
out: Size size
func: NEW: the typed size; else the median of the finished stages on any board sharing a word with the step's name; else the median of `board_name`'s finished stages; else 3
module: taskboard/plan.py
examples: (TC-6731) `Desarrollo 3w` → `Size(15, False, "typed", ())`
examples: (TC-6734) `Capacitación` on `Desarrollo` → 10 `board` (9 stages); (TC-6735) `Cotizar mudanza` on `Operación` → 3 `default`
examples: (TC-6732) `Estrategia digital` on `Operación` → 10 `similar` from `Comercial` (`ladder.other_board_similar`)

_median
req: LLR-5823.6
in: Sequence[int] days
out: int median
func: NEW: the middle value of the sorted days; for an even count the mean of the two middle values rounded half up
module: taskboard/plan.py
examples: (TC-6736) `[10, 11]` → 11; `[2, 3]` → 3; `[3, 2, 10, 1]` → 3; `[10, 11, 13]` → 11 (`median`)

busy_solo
req: LLR-5825.5
in: Board board; str project_id; date today
out: tuple[tuple[date, date, str], ...] busy
func: NEW (I-P1-4): every stage marked solo of the board's projects other than `project_id`, not archived, state not `done`, readable start and end, end on or after `today`, as `(start, end, "<project name> · <stage name>")` in board order
module: taskboard/plan.py
examples: (TC-6747) the round's `Desarrollo` board, `p-globex`, TODAY → `busy_solo.round` (`2027-02-08`, `2027-02-12`, `App móvil · QA`)
examples: (TC-6747) `busy_solo.edge` → `Abierto · Solo vigente`, `Abierto · Solo hoy` only

Row
req: HLR-5824, LLR-5825.2
in: Step step; Size size; date start; date end; int wait; str behind
out: Row row
func: NEW: one step dated; `wait` the working days a solo step waited from its group's start, `behind` the label it starts right after (I-P1-5), `0` and `""` when it did not move
module: taskboard/plan.py
examples: (TC-6744) `schedule.owner` `QA` → start `2027-02-15`, end `2027-02-19`, wait 3, behind `App móvil · QA`

Schedule
req: HLR-5824, HLR-5826
in: tuple[Row, ...] rows; bool? fits; date? latest_start; int short
out: Schedule schedule
func: NEW: the dated plan; `fits` `None` with no deadline or no step; `latest_start` the laid-back start, or the day it should have started; `short` the working days missing, 0 when it fits
module: taskboard/plan.py
examples: (TC-6751) `deadline.owner_feb26` → `fits` False, `short` 7, `latest_start` `2026-12-09`

schedule
req: HLR-5824, HLR-5825, HLR-5826, LLR-5824.1, LLR-5824.5, LLR-5824.6, LLR-5826.1, LLR-5826.2, LLR-5826.3, LLR-5826.4, LLR-5826.5, LLR-5826.6, LLR-5829.2
in: Sequence[Step] steps; Sequence[Size] sizes; Sequence[tuple[date, date, str]] busy_solo; Calendar cal; date today; date? deadline
out: Schedule schedule
func: NEW: the first day (today when working, else the next working day); the forward layout from it; with a deadline, the limit (the deadline or the working day before it): fits when the forward layout ends on or before the limit, then laid from the latest working day (searched down from the latest start that ignores the slots) that still ends by it; else the forward layout kept, `short` = working days after the limit through its end, `latest_start` searched back at most 520 working days before the first day, `None` when none clears the slots
module: taskboard/plan.py
examples: (TC-6741) the owner's steps, `ladder.owner` sizes, `busy_solo.round`, MX, TODAY, no deadline → `schedule.owner` (2026-12-18 to 2027-03-09)
examples: (TC-6749) the same with `by mar 26` → `deadline.owner_mar26` (fits, latest start `2027-01-12`, ends `2027-03-26`)
examples: (TC-6752) `deadline.no_clear` → fits False, short 248, latest start `None`
examples: (TC-6748) `QA 1` by Sat 2026-12-19 → fits, `2026-12-18` to `2026-12-18` (`deadline.non_working_one`)

_layout
req: LLR-5824.2, LLR-5824.3, LLR-5824.4, LLR-5825.1, LLR-5825.2, LLR-5825.3, LLR-5825.4
in: Sequence[Step] steps; Sequence[Size] sizes; Sequence[tuple[date, date, str]] busy; Calendar cal; date first
out: tuple[Row, ...] rows
func: NEW: groups in line order, each starting the working day after the group above ends; each step spans its size in working days from its group's start; a solo step moves past the busy interval or earlier solo step in its way that ends last until its whole span is clear, intervals compared on working days, an interval holding no working day or ending before it starts ignored
module: taskboard/plan.py
examples: (TC-6739) `A 5` `| B 2` `| C 7` `D 1` from 2026-12-18 → `schedule.alongside` (`D` on 2026-12-30)
examples: (TC-6743) `! A 3` `| ! B 2` `! C 1` `D 1` → `schedule.solo_plan` (`B` 2026-12-23 wait 3 behind `A`)
examples: (TC-6746) `! QA 2` against a weekend-only interval → 2026-12-18 to 2026-12-21, wait 0 (`schedule.busy_weekend`)

plan_records
req: HLR-5827, LLR-5827.1, LLR-5827.2, LLR-5827.3, LLR-5827.4
in: Schedule schedule; str project_id; str phase
out: tuple[list[Stage], list[Task]] records
func: NEW (I-P1-6): one `Stage` per row in order (name, start and end as ISO days, `planned`, `closed` None, the step's `solo`, a fresh 8-hex id unique in the plan); one `Task` per task title in line order (project id, phase, its stage's start and end, its stage's id, `created` None)
module: taskboard/plan.py
examples: (TC-6754) `deadline.owner_mar26` schedule, `p-globex`, `Backlog` → `records.stages` (7, `QA` solo) and `records.tasks` (2, stage index 1)
examples: (TC-6755) ids match `^[0-9a-f]{8}$`, unique over 1,000 runs (`records.ids_unique_1000_runs`)
examples: (TC-6757) a schedule with no row → `([], [])`

## Entities

[Data: board file stages]
in: list
desc: CHANGED: a project's `stages` list in the board file; each stage `{id, name, start, end, state, closed}` plus `"solo": true` only for a solo stage, so a board with no solo stage keeps its bytes

[Data: plan problem messages]
in: str
desc: NEW: the exact problems of `read_plan` (`messages`): three equal to the project form's notices, six new, and the shipped deadline refusal; plain text, never markup

[Data: plan.STOP_WORDS]
in: frozenset
desc: NEW: `suggest.STOP` plus `al`, `con`, `lo`, `sin`, `unas`, `unos`; data never painted (the English law guard's exemption list gains it)

## Edges

read_plan ──▶ strip_controls
read_plan ──▶ read_date_word
read_plan ──▶ refusal_notice
read_plan ──▶ PlanText
read_plan ──▶ Step
read_plan ──▶ [Data: plan problem messages]
words ──▶ fold
words ──▶ [Data: plan.STOP_WORDS]
finished_stages ──▶ project_stages
finished_stages ──▶ parse_iso
finished_stages ──▶ Calendar
finished_stages ──▶ Finished
size_of ──▶ words
size_of ──▶ _median
size_of ──▶ Size
busy_solo ──▶ project_stages
busy_solo ──▶ parse_iso
schedule ──▶ _layout
schedule ──▶ first_workday_after
schedule ──▶ last_workday_on_or_before
schedule ──▶ add_workdays
schedule ──▶ workdays_between
schedule ──▶ Schedule
_layout ──▶ add_workdays
_layout ──▶ first_workday_after
_layout ──▶ workdays_between
_layout ──▶ Row
plan_records ──▶ Stage
normalise_stage_entry ──▶ [Data: board file stages]
apply_project_stages ──▶ project_stages
