# Code-Wire prototype — incP1 (plan.py new, models.py) — the Plan engine and `Stage.solo`

Only the differences from `graph-baseline-P1.cw.md`. The design honours `interfaces.md` §P1→P2
with the changes proposed in `e1-notes.md` (I-P1-1 `Step.task_lines`, I-P1-2
`PlanText.deadline_line`, I-P1-3 `finished_stages` over `(key, name, Board, Calendar)` tuples (amended at E3), I-P1-4
`busy_solo` and the labelled busy interval, I-P1-5 `Row.behind`, I-P1-6 `plan_records(...,
phase)`), and the E3 corrections (`e3-corrections.md`): R-OWN-8-1's trailing `~`, I-P1-6's
stored stage dicts, I-P1-7's line helpers `with_size`/`with_solo` over one stage-line anatomy,
I-P1-8's `Finished` keyed by board and carrying its words, R-E3-B8-6's bisection over a window of
at most 520 working days, and R-E3-B8-7's hostile stored dates. TODAY is Friday 2026-12-18
(`examples.json` `today`); the board calendar is weekend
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
req: HLR-5820, HLR-5821, LLR-5820.1, LLR-5820.2, LLR-5820.3, LLR-5820.4, LLR-5820.5, LLR-5820.6, LLR-5820.7, LLR-5820.8, LLR-5820.9, LLR-5820.10, LLR-5820.11, LLR-5820.12, LLR-5821.1, LLR-5821.2, LLR-5821.3, LLR-5821.4, LLR-5821.5, LLR-5821.6, LLR-5821.7, LLR-5821.8, LLR-5821.9, LLR-5821.10, LLR-5821.11, LLR-5821.12, LLR-5821.13, LLR-5821.14, LLR-5821.15
in: str text; date today
out: PlanText plan
func: NEW: lines from `text.splitlines()` numbered from 1; each cleaned by `models.strip_controls` and trimmed; empty lines skipped; `-` lines are tasks of the nearest stage line above; a first word `by` (casefold) is the deadline read by `dates.read_date_word(rest, today)`; any other line is a stage line read through `_stage_parts`: leading `!`/`|` marks, the size slot (a last size word `N`/`Nd`/`Nw`, 1–4 ASCII digits, w = 5 days; or the estimate mark `~`, size `None`, R-OWN-8-1), the rest the name, the word before a `~` kept in it whatever it is; with no slot, a last word that starts with a digit or with `+`/`-`/`~` and a digit is a size attempt, refused; refusals as exact problems, one per line, the line read as nothing; at most 32 steps and 200 tasks; never raises
module: taskboard/plan.py
examples: (TC-6700) `grammar.owner.text` → `grammar.owner.plan` (7 steps, tasks on lines 3 and 4, no problem)
examples: (TC-6702) `QA 2w` → size 10; `Fase 2` → name `Fase`, size 2; `QA 52w` → 260 (`grammar.sizes`); `Fase 2 5d` → `Fase 2`, 5 (`grammar.estimate`)
examples: (TC-6766) `Fase 2 ~` → name `Fase 2`, size `None`; `Lanzamiento 2027 ~` → `Lanzamiento 2027`; `~`, `! ~` → `messages.no_name`; `QA ~5`, `Fase 2~` → `messages.not_size` (`grammar.estimate`)
examples: (TC-6713) `QA -3` → no step, problem `messages.not_size`; (TC-6714) `QA 261` → `messages.size_range`
examples: (TC-6716) `problems.stages_33` → 32 steps, problem `messages.stages_many` at line 65
examples: (TC-6721) `QA\nby feb 30` → problem `Not a date: deadline "feb 30" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` at line 2
examples: (TC-6722) `problems.deadline_twice` → deadline `2026-12-25`, problem `The deadline is already set on line 1.` at line 3
examples: (TC-6723) `hostile.escape_bang` `"\x1b! QA"` → one solo step `QA`
examples: (TC-6725) `hostile.big_100k_lines` (100,000 lines) → 32 steps, 200 tasks, within 1 s

_stage_parts
req: LLR-5820.12, LLR-5820.13, LLR-5820.14
in: str line
out: StageParts parts
func: NEW: the one anatomy of a cleaned stage line, shared by `read_plan`, `with_size` and `with_solo` (engineering rule 7): `indent` (the leading whitespace), `marks_end` (the end of the leading run of `!`, `|` and whitespace), `solo` (a `!` in the marks), `alongside` (a `|` in the marks), `tokens` (the words after the marks), `slot` (the last token when it is a size word or exactly `~`, else `None`) and `words` (the tokens less the slot)
module: taskboard/plan.py
examples: (TC-6766) `"! Fase 2 ~"` → solo, slot `~`, words `[Fase, 2]`; `"Fase 2 5d"` → slot `5d`, words `[Fase, 2]`; `"QA ~5"` → slot `None`, words `[QA, ~5]`

with_size
req: HLR-5820, LLR-5820.13
in: str line; int? days
out: str line
func: NEW (I-P1-7, R-E3-B8-5): a line that is not a stage line (blank, `-`, `by`) comes back unchanged; else the line, controls removed and trailing whitespace dropped, with its size slot replaced by ` <days>` (appended when it has none) or, for `None`, removed, then ` ~` written when the line would otherwise end in a size word, a size attempt or `~`; indentation, marks and the name's text as typed; `days` 1 to 260
module: taskboard/plan.py
examples: (TC-6767) `Fase 2 5d` + `None` → `Fase 2 ~`; `Fase 2` + `None` → `Fase`; `Desarrollo 3w` + 3 → `Desarrollo 3`; `Fase 2b` + `None` → `Fase 2b ~`; `  | QA  ` + 4 → `  | QA 4` (`line_helpers.with_size`)
examples: (TC-6767) `  - Mockups` + 5, `by mar 26` + 5, `""` + 5 → unchanged; over the 32 stage lines of the grammar examples, `None` and 5 keep the name and marks (`line_helpers.round_trip`)

with_solo
req: HLR-5820, LLR-5820.14
in: str line; bool on
out: str line
func: NEW (I-P1-7, R-E3-B8-5): unchanged when the line is not a stage line or its solo mark already equals `on`; else its indentation, then `| ` when its marks hold `|`, then `! ` when `on`, then the line after its marks (controls removed); unchanged too when the rewrite would read as another kind (a solo stage named `by …` or `- …`, E5-B8-3)
module: taskboard/plan.py
examples: (TC-6768) `| Integración con SAP` + on → `| ! Integración con SAP`; `!! QA` + off → `QA`; `!| QA` + off → `| QA`; `  Diseño 3` + on → `  ! Diseño 3`; `! QA` + on → unchanged (`line_helpers.with_solo`)

words
req: LLR-5823.3
in: str name
out: frozenset[str] words
func: NEW: `suggest.fold(name)`, runs of `[a-z0-9]`, kept when 2 or more characters, not all digits and not in `STOP_WORDS` (`suggest.STOP` plus `al`, `con`, `lo`, `sin`, `unas`, `unos`)
module: taskboard/plan.py
examples: (TC-6733) `Diseño de la API` → `{api, diseno}`; `QA 2` → `{qa}`; `Pruebas con usuarios` → `{pruebas, usuarios}`; `Сборка модуля` → `{}` (`words`)

Finished
req: HLR-5822, LLR-5822.5
in: str project; str stage; str board; int days; str board_key; frozenset[str] words
out: Finished finished
func: NEW: one finished stage with its real working days, start through closed day; `board` the board's name (painted), `board_key` its key (matched, E3-P1-6), `words` its stage name's words computed once (I-P1-8, R-E3-B8-6)
module: taskboard/plan.py
examples: (TC-6726) `Finished("Portal Acme", "Diseño", "Desarrollo", 11, "desarrollo", {diseno})` (`finished.round`, `finished.round_words`)

finished_stages
req: HLR-5822, LLR-5822.1, LLR-5822.2, LLR-5822.3, LLR-5822.4, LLR-5822.5, LLR-5822.6, LLR-5829.3
in: Iterable[tuple[str, str, Board, Calendar]] boards
out: list[Finished] finished
func: NEW: for each `(board key, board name, board, calendar)` in order, each project (archived included) and each stage of `models.project_stages(project)`: a `done` stage with a readable start and a closed day not before it, none of its start, end or closed an edge day (`0001-01-01`, `9999-12-31`; R-E3-B8-7), counted in working days start through closed on that calendar (0 counts 1; the count stops past 260 and such a stage is left out), its words computed once; never raises; the caller passes readable boards only (I-P1-3 as amended)
module: taskboard/plan.py
examples: (TC-6726) the round's three boards, MX calendar → `finished.round` (12 records)
examples: (TC-6726) the same stage on `Solo MX` and `MX y US` → 10 and 9 (`finished.calendar_per_board`)
examples: (TC-6728) `finished.edge_input` → `finished.edge` (`Fin de semana` 1, `Un año` 260, `Archivada` 5; closed-before, no start, no closed, active, bad date, 261 and over left out)
examples: (TC-6769) `finished.edge_dates_input` → `w10` (start `0001-01-01`), `w11` (closed `9999-12-31`), `w12` (end `9999-12-31`) left out; `Casi borde inicio` and `Casi borde fin` 4 each; no exception

Size
req: HLR-5823
in: int days; bool estimated; str rung; tuple[Finished, ...] basis
out: Size size
func: NEW: a step's size; `rung` one of `typed`, `similar`, `board`, `default`; `estimated` false only for `typed`
module: taskboard/plan.py
examples: (TC-6732) `ladder.owner` `Diseño` → `Size(11, True, "similar", (Portal Acme 11, App móvil 10, Sitio Initech 13))`

size_of
req: HLR-5823, LLR-5823.1, LLR-5823.2, LLR-5823.4, LLR-5823.5, LLR-5829.2
in: Step step; Sequence[Finished] finished; str board_key
out: Size size
func: NEW: the typed size; else the median of the finished stages on any board whose `words` share a word with the step's name (no history name folded per call); else the median of the finished stages whose `board_key` is `board_key`; else 3
module: taskboard/plan.py
examples: (TC-6731) `Desarrollo 3w` → `Size(15, False, "typed", ())`
examples: (TC-6734) `Capacitación` on `Desarrollo` → 10 `board` (9 stages); (TC-6735) `Cotizar mudanza` on `Operación` → 3 `default`
examples: (TC-6732) `Estrategia digital` on `Operación` → 10 `similar` from `Comercial` (`ladder.other_board_similar`)
examples: (TC-6734) `Pruebas con usuarios` on `desarrollo-2`, both boards named `Desarrollo` → 5 `board` from 2 stages, not `by_name_median` 9 (`ladder.same_name_boards`)

_median
req: LLR-5823.6
in: Sequence[int] days
out: int median
func: NEW: the middle value of the sorted days; for an even count the mean of the two middle values rounded half up
module: taskboard/plan.py
examples: (TC-6736) `[10, 11]` → 11; `[2, 3]` → 3; `[3, 2, 10, 1]` → 3; `[10, 11, 13]` → 11 (`median`)

busy_solo
req: LLR-5825.5, LLR-5825.6
in: Board board; str project_id; date today
out: tuple[tuple[date, date, str], ...] busy
func: NEW (I-P1-4): every stage marked solo of the board's projects other than `project_id`, not archived, state not `done`, readable start and end both within `dates.LIMIT_DAYS` of `today` (R-E3-B8-7: an edge day is out of reach), as `(start, end, "<project name> · <stage name>")` when its end is on or after `today`, and as `(start, today, …)` when it is `active` and its end is before `today` (E3-P1-11), in board order; never raises
module: taskboard/plan.py
examples: (TC-6747) the round's `Desarrollo` board, `p-globex`, TODAY → `busy_solo.round` (`2027-02-08`, `2027-02-12`, `App móvil · QA`)
examples: (TC-6747) `busy_solo.edge` → `Abierto · Solo vigente`, `Abierto · Solo vencido` (to 2026-12-18), `Abierto · Solo hoy`, `Abierto · Solo al límite` only; `busy_solo.overdue_active` → `! QA 2` waits 1 behind `Abierto · Solo vencido`
examples: (TC-6770) `Solo lejano`, `Solo borde fin` (`9999-12-31`), `Solo borde inicio` (`0001-01-01`) → no interval; `busy_solo.edge_only` → no interval, `! QA 2` from 2026-12-18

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
in: Sequence[Step] steps; Sequence[Size] sizes; Sequence[tuple[date, date, str]] busy; Calendar cal; date today; date? deadline
out: Schedule schedule
func: NEW: the first day (today when working, else the next working day); the forward layout from it; with a deadline, the limit (the deadline or the working day before it): fits when the forward layout ends on or before the limit, then laid from the latest start in the search window (at most 520 working days from the latest start that ignores the slots down to the first day) that still ends by it, found by bisection (the top day first, then the bottom, then halving), or from the first day when no day of the window does; else the forward layout kept, `short` = working days after the limit through its end, `latest_start` by the same bisection over the 520 working days down from the earlier of the latest start that ignores the slots and the working day before the first day, `None` when no day of the window clears the slots (R-E3-B8-6); the parameter is `busy`, so the module's `busy_solo` is not shadowed (E3-P1-13)
module: taskboard/plan.py
examples: (TC-6741) the owner's steps, `ladder.owner` sizes, `busy_solo.round`, MX, TODAY, no deadline → `schedule.owner` (2026-12-18 to 2027-03-09)
examples: (TC-6749) the same with `by mar 26` → `deadline.owner_mar26` (fits, latest start `2027-01-12`, ends `2027-03-26`)
examples: (TC-6752) `deadline.no_clear` → fits False, short 248, latest start `None`
examples: (TC-6748) `QA 1` by Sat 2026-12-19 → fits, `2026-12-18` to `2026-12-18` (`deadline.non_working_one`)
examples: (TC-6764) `performance.schedule_fit` → fits, no day of the window 2029-11-02..2031-11-21 fits, latest start the first day 2026-12-18; `performance.schedule_late` → late, latest start `None`; each within 0.2 s; the bisection equals a scan of the whole window on 402 cases (`schedule.bisection_check`)

_layout
req: LLR-5824.2, LLR-5824.3, LLR-5824.4, LLR-5825.1, LLR-5825.2, LLR-5825.3, LLR-5825.4
in: Sequence[Step] steps; Sequence[Size] sizes; Sequence[tuple[date, date, str]] blocks; Calendar cal; date first
out: tuple[Row, ...] rows
func: NEW: groups in line order, each starting the working day after the group above ends; each step spans its size in working days from its group's start; a solo step moves past the busy interval or earlier solo step in its way that ends last until its whole span is clear, intervals compared on working days, an interval holding no working day or ending before it starts ignored
module: taskboard/plan.py
examples: (TC-6739) `A 5` `| B 2` `| C 7` `D 1` from 2026-12-18 → `schedule.alongside` (`D` on 2026-12-30)
examples: (TC-6743) `! A 3` `| ! B 2` `! C 1` `D 1` → `schedule.solo_plan` (`B` 2026-12-23 wait 3 behind `A`)
examples: (TC-6746) `! QA 2` against a weekend-only interval → 2026-12-18 to 2026-12-21, wait 0 (`schedule.busy_weekend`)

plan_records
req: HLR-5827, LLR-5827.1, LLR-5827.2, LLR-5827.3, LLR-5827.4
in: Schedule schedule; str project_id; str phase
out: tuple[list[dict], list[Task]] records
func: NEW (I-P1-6, E3-P1-2): one stored stage dict per row in order, built through `normalise_stage_entry` (keys `id`, `name`, `start`, `end`, `state`, `closed`, then `"solo": true` only for a solo step; name, start and end as ISO days, `planned`, `closed` None, a fresh 8-hex id from `models._new_id` unique in the plan), so `normalise_stage_entry(rec) == rec`; one `Task` per task title in line order (project id, phase, its stage's start and end, its stage's id, `created` None)
module: taskboard/plan.py
examples: (TC-6754) `deadline.owner_mar26` schedule, `p-globex`, `Backlog` → `records.stages` (7 dicts, `QA` the one with `solo`; keys `records.stage_keys`) and `records.tasks` (2, stage index 1)
examples: (TC-6755) ids match `^[0-9a-f]{8}$`, unique over 1,000 runs (`records.ids_unique_1000_runs`)
examples: (TC-6757) a schedule with no row → `([], [])`; every record returned unchanged by the amended loader (`records.loader_unchanged`)

## Entities

[Data: board file stages]
in: list
desc: CHANGED: a project's `stages` list in the board file; each stage `{id, name, start, end, state, closed}` plus `"solo": true` only for a solo stage, so a board with no solo stage keeps its bytes

[Data: plan problem messages]
in: str
desc: NEW: the exact problems of `read_plan` (`messages`): three equal to the project form's notices, six new (`not_size` and `size_range` naming the `~` way out, R-OWN-8-1), and the shipped deadline refusal; plain text, never markup

[Data: plan.STOP_WORDS]
in: frozenset
desc: NEW: `suggest.STOP` plus `al`, `con`, `lo`, `sin`, `unas`, `unos`; data never painted (the English law guard's exemption list gains it)

## Edges

read_plan ──▶ strip_controls
read_plan ──▶ _stage_parts
read_plan ──▶ read_date_word
read_plan ──▶ refusal_notice
read_plan ──▶ PlanText
read_plan ──▶ Step
read_plan ──▶ [Data: plan problem messages]
with_size ──▶ strip_controls
with_size ──▶ _stage_parts
with_solo ──▶ strip_controls
with_solo ──▶ _stage_parts
words ──▶ fold
words ──▶ [Data: plan.STOP_WORDS]
finished_stages ──▶ project_stages
finished_stages ──▶ parse_iso
finished_stages ──▶ Calendar
finished_stages ──▶ Finished
finished_stages ──▶ words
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
plan_records ──▶ normalise_stage_entry
plan_records ──▶ _new_id
plan_records ──▶ Task
normalise_stage_entry ──▶ [Data: board file stages]
apply_project_stages ──▶ project_stages
