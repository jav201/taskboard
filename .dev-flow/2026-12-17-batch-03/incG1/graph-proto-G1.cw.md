# Code-Wire prototype — incG1 (models.py, modals.py, app.py, people.py) — stages and the people email

Only the differences from `graph-baseline-G1.cw.md`. The design honours I-G1-1 as amended by
R-E1-3 (`Stage(id, name, start, end, state, closed)`, `task_stage(project, task)`) and R-E1-1
(people email moved to incG1). TODAY is Thursday 2026-12-17 (`examples.json` `today`); every
computed value below is a value of `incG1/examples/examples.json`. The rulings applied are
R-E1-1 (people.py + the `@` people form's email, stored/shown/never sent), R-E1-3 (`Stage.closed`
and `task_stage(project, task)`) and R-E1-4 (Q1, Q3, Q5, Q6, Q7, Q8 accepted as proposed).
E3 corrections (`00-e3-rulings.md` R-E3-1, R-E3-2; `incG1/e3-corrections.md`): `Task.stage` is the
one store every writer sets, both new fields are appended after `id`, the readers' rejection set
is explicit, the form always sends `"stages"`, stage rows are `Text` pieces, the shipped date
echo keeps running beside the stage handler, and `people.json` writes `email` only when set.

> Unchanged seats kept as guards: `ProjectModal.action_cancel` discards the in-memory draft on
> escape/Cancel (LLR-5706.3); `PeopleDirectory._saved` already passes the form tuple through
> `*fields`, so the four-field `PersonForm` result reaches `Directory.add`/`edit` without
> changing `app.py`; `render_kanban` (and every other view) reads neither `Project.stages` nor
> `Task.stage`, so the frames stay identical (LLR-5709.1).

## Nodes

Stage
req: HLR-5701, HLR-5702, LLR-5701.3, LLR-5701.7
in: str id; str name; str? start = None; str? end = None; str state = "planned"; str? closed = None
out: Stage stage
func: NEW (I-G1-1 + R-E1-3): one normalised stage record in the order `id`, `name`, `start`, `end`, `state`, `closed`; `closed` is the ISO day the stage was set done, `None` otherwise
module: taskboard/models.py
examples: (TC-6303) `stored_shape.with_stages.stages[0]` → Stage id `s1`, name `Descubrimiento`, start `2026-11-16`, end `2026-11-27`, state `done`, closed `2026-11-27`
examples: (TC-6340) `stage_closed.read_not_done` (state `active`, stored closed `2026-12-01`) → Stage state `active`, closed `None`

normalise_stage_id
req: HLR-5702, HLR-5703, LLR-5702.3, LLR-5703.2
in: object? value
out: str? sid
func: NEW: usable stage id — only a `str`, `models.strip_controls` applied, outer whitespace trimmed, 1 to 64 characters with no whitespace inside; anything else `None`
module: taskboard/models.py
examples: (TC-6309) `hostile.bad_ids` `" s\x0701 "` → `s01`; 65 `a` → `None`; `"a"`×64 → 64 `a` (`stage_id_max`)
examples: (TC-6317) `task_stage.hostile` `" s\x07u n "` → `None`; `"s01"` → `s01`

normalise_stage_name
req: HLR-5702, LLR-5702.6
in: object? value
out: str name
func: NEW: stored name — only a `str`, strip_controls, whitespace runs collapsed to one space, outer trimmed, cut to 80 characters then trimmed; missing, non-string, blank or nothing-left reads `Untitled`
module: taskboard/models.py
examples: (TC-6312) raw `"  Diseño\n  rápido  "` → `Diseño rápido` (`hostile.names[4]`); raw `"   "` → `Untitled`; 100,000 `a` → 80 `a`
examples: (TC-6312) `hostile.controls.raw.name` → `Diseño rapido`

normalise_stage_date
req: HLR-5701, HLR-5702, LLR-5702.7, LLR-5701.7
in: object? value
out: str? iso
func: NEW: only a `str`; strip_controls then the shipped `models.parse_iso`; a parseable date becomes canonical `YYYY-MM-DD`, any other value `None`
module: taskboard/models.py
examples: (TC-6313) `hostile.dates` `"20261201"` → `2026-12-01`; `"2026-W49-2"` → `2026-12-01`; `"2026-1-5"` → `None`; `"2026-12-01\x07"` → `2026-12-01`
examples: (TC-6340) `stage_closed.read_bad` raw `"2026-1-5"` → `None`

normalise_stage_entry
req: HLR-5701, HLR-5702, LLR-5701.3, LLR-5701.7, LLR-5702.2, LLR-5702.3, LLR-5702.6, LLR-5702.7, LLR-5702.8, LLR-5702.9
in: object? entry
out: dict? stage
func: NEW: non-dict → `None`; normalises id, name, start, end, state, closed; end before start reads end `None`; unknown state reads `planned`; closed kept only while state is `done`, else `None`; keys in `stored_shape.stage_record_keys` order
module: taskboard/models.py
examples: (TC-6314) `hostile.end_before_start.before` → start `2026-12-11`, end `None`; `same_day` keeps both; `end_only` keeps end
examples: (TC-6315) `hostile.states` `" done "` → state `planned`; `"active"` → state `active`
examples: (TC-6312) `hostile.controls.raw` → name `Diseño rapido`, start `2026-12-01`, end `2026-12-11`
examples: (TC-6340) `stage_closed.read_done` → closed `2026-12-01`; `stage_closed.read_not_done` → closed `None`

normalise_stages
req: HLR-5701, HLR-5702, LLR-5701.1, LLR-5701.3, LLR-5702.1, LLR-5702.2, LLR-5702.4, LLR-5702.5
in: object? value
out: tuple[dict, ...] stages
func: NEW: non-list → `()`; ignores non-object and bad-id entries; duplicate ids keep the first; keeps at most `STAGES_MAX` (32) valid stages in stored order; never raises
module: taskboard/models.py
examples: (TC-6307) `hostile.not_list` values `"s1"`, `{"id": "s1", "name": "A"}`, `7`, `true`, `null` → each `()`
examples: (TC-6310) `hostile.duplicates.raw` → `s1` `First`, `s2` `Third`
examples: (TC-6311) `hostile.count` 5,000 entries → 32 entries `s0` … `s31`; `hostile.thirty_three.last_id` → `s31`
examples: (TC-6308) `hostile.non_objects.raw` → stages `s1` `A`, `s2` `B`

project_stages
req: HLR-5701, HLR-5702, HLR-5703, LLR-5701.3, LLR-5701.7, LLR-5702.1, LLR-5702.2, LLR-5702.3, LLR-5702.4, LLR-5702.5, LLR-5702.6, LLR-5702.7, LLR-5702.8, LLR-5702.9
in: Project? project
out: tuple[Stage, ...] stages
func: NEW (I-G1-1): the one reader, total — `()` when project is in the readers' rejection set (`None`, `str`, `int`, `float`, `bool`, `list`, `tuple`, `dict`) or holds no readable value; any other object reads its `stages` attribute, else legacy `extra["stages"]` only when the attribute is absent; returns normalised `Stage` tuples with closed per R-E1-3
module: taskboard/models.py
examples: (TC-6303) `stored_shape.with_stages` project → three stages `Descubrimiento`, `Diseño`, `Integración` with closed `2026-11-27`, `None`, `None`
examples: (TC-6303) `project_stages(None)` → `()`; a project with `stages` empty and legacy `extra["stages"]` non-empty → `()`
examples: (TC-6303) `project_stages_read`: `dict` `{}` and `int` `7` → `()`; `legacy_no_attribute` (an object with no `stages` attribute and `extra["stages"]` holding three stages) → the three
examples: (TC-6315) `hostile.states` project → unknown states read `planned`

task_stage
req: HLR-5701, HLR-5703, LLR-5701.4, LLR-5701.8, LLR-5703.1, LLR-5703.2, LLR-5703.3
in: Project? project; object? task
out: str? sid
func: NEW (I-G1-1 + R-E1-3): takes `project` first; `None` for a task in the readers' rejection set, no stage or unusable id; any other object reads its `stage` attribute (the one store, R-E3-2), else legacy `extra["stage"]` only when the attribute is absent; when `project` is not `None` the id must name a stage of `project_stages(project)`
module: taskboard/models.py
examples: (TC-6304) `task_stage.valid` → `s1`; `task_stage.cleaned` → `s1`; `task_stage.no_stage` → `None`; `task_stage.non_task` → four `None`
examples: (TC-6304) `task_stage.unknown.with_project` → `None`; `task_stage.unknown.without_project` with `project` `None` → `ghost`
examples: (TC-6316) `task_stage.legacy_extra.no_attribute` → `s1`; `task_stage.legacy_extra.none_attribute` → `None`
examples: (TC-6317) `task_stage.hostile` `" s\x07u n "` → `None`; `"s01"` → `s01`
examples: (TC-6348) `task_stage.field_writer`: a task built with `stage` `s3` → `before` `s3`, `after_reload` `s3`; `task_stage.extra_writer` (field `None`, `extra["stage"]` `s3`) → `before` `None`, `after_reload` `None`

apply_project_stages
req: HLR-5706, HLR-5707, LLR-5706.2, LLR-5706.5, LLR-5706.6, LLR-5707.2
in: Board board; Project project; list stages
out: None
func: NEW: normalises the stages list onto the project (closed kept only while `done`) and clears `stage` of every task of that project whose id names no saved stage; leaves project fields and other tasks' stages untouched
module: taskboard/models.py
examples: (TC-6330) `form.orphan` saved ids `s1`, `s3` → task stages t1 `None`, t2 `s3`, t3 `None`, t4 `None`
examples: (TC-6341) saved done stage with closed `2026-11-27` and active stage with closed `None` → stored records keep those closed values
examples: (TC-6351) `form.clear_all.payload` `{"stages": []}` → project stages `()`, task stages `form.clear_all.after` (all `None`), stored project `form.clear_all.stored_project` (no `"stages"` key)

Project
req: HLR-5701, LLR-5701.1, LLR-5701.3, LLR-5701.5, LLR-5701.6, LLR-5701.9
in: str name; str color = "violet"; str status = "on_track"; str? start_date = None; str? due_date = None; dict extra = {}; str id = ""; list[dict] stages = []
out: Project project
func: CHANGED (I-G1-1): gains `stages: list[dict]` (default empty), appended after `id` as the last field so shipped positional calls keep their meaning (E3-G1-2), and `"stages"` in `_PROJECT_KEYS`, so a loaded or built project carries normalised stage dicts; written only when non-empty
module: taskboard/models.py
examples: (AT-5701) `Project(name="Portal", stages=stored_shape.with_stages.stages)` → project.stages holds the three stages closed `2026-11-27`, `None`, `None`
examples: (AT-5701) `Project(name="App móvil")` → project.stages is `[]`; a `team.json` entry for an existing project does not overwrite its stages (LLR-5701.6)
examples: (TC-6349) `fields.project_proposed_last` `stages` after `fields.project_shipped_last` `id`; positional `Project("Portal", "violet")` → stages `fields.project_positional_stages` `[]`

Project.from_dict
req: HLR-5701, HLR-5702, LLR-5701.3, LLR-5701.5, LLR-5701.7, LLR-5702.1, LLR-5702.2, LLR-5702.3, LLR-5702.4, LLR-5702.5, LLR-5702.6, LLR-5702.7, LLR-5702.8, LLR-5702.9
in: dict d
out: Project project
func: CHANGED: reads `d.get("stages")` through `normalise_stages` into `project.stages` (list of normalised stage dicts with `closed`; total; applies to board files and team.json); existing fields unchanged
module: taskboard/models.py
examples: (TC-6305) team.json project `{"id": "p1", "name": "Shared", "stages": [{"id": "s1", "name": "Diseño", "start": "dec 1"}, {"id": "s1", "name": "Dup"}, 7]}` → stages `s1` `Diseño` start `None`, closed `None`, no duplicate; hostile `"stages": 7` → `[]`
examples: (TC-6303) stored `stored_shape.with_stages` → three normalised stages; legacy `extra["stages"]` is read by the reader only when the attribute is absent

Task
req: HLR-5701, HLR-5703, LLR-5701.2, LLR-5701.4, LLR-5701.8, LLR-5701.9, LLR-5703.1
in: str title; str? project_id = None; str phase = "Backlog"; str priority = "normal"; dict extra = {}; str id = ""; str? stage = None
out: Task task
func: CHANGED (I-G1-1 + R-E3-2): gains `stage: str | None = None`, appended after `id` as the last field so the shipped positional calls keep `priority` 4th (E3-G1-2), and `"stage"` in `_TASK_KEYS`; the field is the one store every writer sets (incG2's `t:`, incG3's `<`/`>` and undo); the stage id is written only when set
module: taskboard/models.py
examples: (AT-5703) `Task("A", stage="s3")` → task.stage `s3`; `Task("B")` → task.stage `None`
examples: (AT-5703) a task with `project_id` `p1` and stage `s1` → task.stage `s1`
examples: (TC-6349) `fields.positional_probe` `Task("multi", None, "Backlog", "high")` → priority `high`, stage `None`; `fields.task_proposed_last` `stage` after `fields.task_shipped_last` `id`

Task.from_dict
req: HLR-5701, HLR-5703, LLR-5701.2, LLR-5701.4, LLR-5701.8, LLR-5703.1, LLR-5703.2, LLR-5703.3
in: dict d
out: Task task
func: CHANGED: reads `d.get("stage")` through `normalise_stage_id` into `Task.stage` (total; absent or unusable → `None`); existing fields and rescue rule unchanged
module: taskboard/models.py
examples: (TC-6302) task `{"stage": "s3"}` → task.stage `s3`; a task with no stage key → task.stage `None`
examples: (TC-6317) task `{"stage": " s1\x07 "}` → `s1`; task `{"stage": "s 1"}` → `None`
examples: (TC-6318) a task built from `{"id": "t1", "title": "A", "stage": "ghost"}` → task.stage `ghost` (the field, never `extra`); `task_stage(project, task)` reads `None` against a project without `ghost`
examples: (TC-6348) `task_stage.field_writer.stored` reloaded → task.stage `s3`, read `after_reload` `s3`

Board._to_dict
req: HLR-5701, HLR-5703, LLR-5701.1, LLR-5701.2, LLR-5701.8, LLR-5703.3, LLR-5706.1, LLR-5706.2, LLR-5706.6
in: object item; bool with_created = False
out: dict d
func: CHANGED: drops `"stages"` when empty and `"stage"` when `None`; writes normalised stages/task stage; drops raw `extra["stages"]`/`extra["stage"]` from the serialised copy so a legacy raw value cannot resurrect; existing fields unchanged
module: taskboard/models.py
examples: (TC-6301) `stored_shape.with_stages` project → writes `"stages"` list of `stored_shape.stage_record_keys`; a stage-less project writes no `"stages"` key (`stored_shape.without_stages`)
examples: (TC-6302) task with stage `s3` → `{"stage": "s3"}` (`stored_shape.task_with_stage`); stage-less task → no `"stage"` key (`stored_shape.task_without_stage`)
examples: (TC-6318) a board holding `"stage": "ghost"` loads, reads `None` through `task_stage(project, task)` and saves byte-identical
examples: (TC-6348) `task_stage.field_writer` → record `task_stage.field_writer.stored` (`"stage"` beside `people`); `task_stage.extra_writer` → record `task_stage.extra_writer.stored` with no `"stage"` key

ProjectModal.__init__
req: HLR-5704, HLR-5705, HLR-5706, LLR-5704.1, LLR-5704.2, LLR-5704.3, LLR-5704.4, LLR-5704.5, LLR-5704.6, LLR-5705.1, LLR-5705.2, LLR-5705.3, LLR-5705.4, LLR-5706.3, LLR-5706.4, LLR-5706.5
in: ProjectModal self; Project? project = None; str? board_hint = None
out: None
func: CHANGED: also builds the stage draft list from `project_stages(project)` (existing ids, raw start/end text, state, stored closed), keeps a loading guard and mints fresh 8-hex ids not held by any draft; everything else as shipped
module: taskboard/modals.py
examples: (TC-6320) three-stage project → draft rows `form.prefill.rows` and highlight `0` with fields `Descubrimiento`, `2026-11-16`, `2026-11-27`, `done`
examples: (TC-6320) new project → empty draft with fields `""`, `""`, `""`, state `planned` (`form.prefill.empty_project`)
examples: (TC-6322) `alt+n` on the three-stage draft → new id matches `new_id.pattern` (`^[0-9a-f]{8}$`), length `8`, different from `s1`, `s2`, `s3`

ProjectModal.BINDINGS
req: HLR-5704, HLR-5708, LLR-5704.4, LLR-5704.6, LLR-5708.1, LLR-5708.2, LLR-5708.3
in: none
out: list bindings
func: CHANGED: adds priority `alt+n` → `stage_add` and `alt+x` → `stage_delete`; plain `n`/`x` act only while `#f-stages` has focus (a plain letter in an input stays text); shipped keys, key-line words and button inventory unchanged
module: taskboard/modals.py
examples: (TC-6337) `ProjectModal.BINDINGS` → `alt+n` maps to `stage_add` and `alt+x` to `stage_delete` with priority; `KEYMAP` has no stage row; `stage_label` contains `alt+n add` and `alt+x delete`
examples: (TC-6335) `alt+n` delivered as ESC-prefixed `n` adds a draft; `n` and `x` in `#f-stage-name`, `#f-stage-start`, `#f-stage-end` and `#f-name` insert text and change no stage

ProjectModal.compose
req: HLR-5704, HLR-5708, HLR-5709, LLR-5704.1, LLR-5704.2, LLR-5704.7, LLR-5708.2, LLR-5709.2
in: ProjectModal self
out: ComposeResult result
func: CHANGED: yields the `Stages` label `#f-stages-label` (`stage_label`, a `Text` piece, no markup parser), `OptionList(id="f-stages")`, `Input` `#f-stage-name` (placeholder `stage name`), `#f-stage-start` (`start`), `#f-stage-end` (`end`), `Select` `#f-stage-state` (`planned`/`active`/`done`) after the Linked dates row and before Save/Cancel, outside `.modal-grid`; box, grid, buttons, shipped ids and key line unchanged
module: taskboard/modals.py
examples: (TC-6319) `p` and `P`→`e` at 118×30 → label text `stage_label` with width `stage_label_width` `54` inside `modal_content_width` `56`; five stage widget ids with placeholders `stage name`, `start`, `end` and three state options; none inside `.modal-grid`; buttons Save, Cancel, two calendar buttons
examples: (TC-6338) box outer width `project_box_width` `62`; `.modal-grid` children heights `grid_heights` `[2,3,2,3,2,3,2,3,2,3]`
examples: (TC-6336) key line equals `project_key_line` `alt+s save   alt+t start   alt+d due   esc cancel` at 118×30 and 80×24

ProjectModal._reload_stages
req: HLR-5704, LLR-5704.2, LLR-5704.4, LLR-5704.5, LLR-5704.6, LLR-5704.7
in: ProjectModal self; int? highlight = None
out: None
func: NEW: rebuilds `#f-stages` rows from the draft as `Option(Text(row))` pieces, never a markup string (cleaned name or `unnamed_row` `(unnamed stage)`), restores the highlight (default first), then shows the highlighted draft's fields or clears them with state `planned`
module: taskboard/modals.py
examples: (TC-6320) three-stage draft → rows `Descubrimiento`, `Diseño`, `Integración`, highlight `0`, fields `Descubrimiento`, `2026-11-16`, `2026-11-27`, `done` (`form.prefill`)
examples: (TC-6320) empty draft → no rows, no highlight, fields `""`, `""`, `""`, state `planned` (`form.prefill.empty_project`)
examples: (TC-6324) after deleting row 1 → rows `Descubrimiento`, `Integración`, highlight 1 (`Integración`)
examples: (TC-6350) `form.hostile_rows` names `[b]x[/b]`, `[@click=app.quit]x[/]`, `[link=https://example.com]x[/link]` → each row plain text `row_plain` (the name) with `row_spans` 0; no click action

ProjectModal._show_stage
req: HLR-5704, LLR-5704.2, LLR-5704.3, LLR-5704.6
in: ProjectModal self; int? index = None
out: None
func: NEW: with the loading guard set, writes the highlighted draft's name, start, end and state into the four stage fields; never writes the board
module: taskboard/modals.py
examples: (TC-6320) highlight row 1 → fields `Diseño`, `2026-11-30`, `2026-12-11`, `active`
examples: (TC-6324) after deleting row 1 on the three-stage project → fields `Integración`, `2026-12-07`, `2026-12-23`, `planned`

ProjectModal.on_option_list_option_highlighted
req: HLR-5704, LLR-5704.3
in: ProjectModal self; object event
out: None
func: NEW: when `#f-stages` highlight changes, updates the draft highlight and calls `_show_stage` to repaint the four fields (no board write)
module: taskboard/modals.py
examples: (TC-6321) highlight moves from row 0 to row 1 → fields `Diseño`, `2026-11-30`, `2026-12-11`, `active`; board bytes unchanged

ProjectModal.on_input_changed
req: HLR-5704, HLR-5708, LLR-5704.3, LLR-5708.4
in: ProjectModal self; object event
out: None
func: NEW: for `#f-stage-name`, `#f-stage-start` or `#f-stage-end`, updates the highlighted draft's corresponding raw text (row text follows the name) under the loading guard; other inputs and the board are untouched; never calls `super()` — Textual's dispatcher also runs `DatePickerMixin.on_input_changed`, so the `#f-start`/`#f-due` echo keeps updating once per change (E3-G1-4, `incG1/evidence/e3-dispatch-probe.txt`)
module: taskboard/modals.py
examples: (TC-6321) typing `Diseño 2` in `#f-stage-name` → row 1 text `Diseño 2`, board bytes unchanged; returning to row 0 and back keeps the typed text
examples: (TC-6321) typing in `#f-name` → no stage draft changes
examples: (TC-6352) typing `fri` in `#f-start` → the shipped key-line echo, run once, and no stage draft change; typing `Diseño 2` in `#f-stage-name` → row text changes, echo state unchanged

DatePickerMixin.on_input_changed
req: HLR-5708, LLR-5708.4
in: DatePickerMixin self; object event
out: None
func: UNCHANGED guard: the shipped echo handler still runs for `ProjectModal` beside its stage handler (Textual's dispatcher walks every class of the MRO) and rewrites the `#f-start`/`#f-due` echo once per change (LLR-5541.2)
module: taskboard/modals.py
examples: (TC-6352) typing `fri` in `#f-start` on the project dialog with the stage editor → the same key-line echo as the shipped dialog, the handler run once per change

ProjectModal.on_select_changed
req: HLR-5704, LLR-5704.3
in: ProjectModal self; object event
out: None
func: NEW: when `#f-stage-state` changes, updates the highlighted draft's state under the loading guard without writing the board
module: taskboard/modals.py
examples: (TC-6321) changing `#f-stage-state` to `done` → highlighted draft state `done`; board bytes unchanged until save

ProjectModal.action_stage_add
req: HLR-5704, HLR-5708, LLR-5704.4, LLR-5704.5, LLR-5708.1, LLR-5708.3
in: ProjectModal self
out: None
func: NEW: appends a new draft with a fresh 8 lowercase hex id not held by any draft, blank name and dates, state `planned`, closed `None`; when the draft already holds 32 stages adds nothing and shows warning `Too many stages — a project takes at most 32.` with markup off; else highlights the new row, shows fields and focuses `#f-stage-name`
module: taskboard/modals.py
examples: (TC-6322) three-stage draft + `alt+n` → 4 rows, highlight 3, row `(unnamed stage)` (`form.add_draft.row`), fields `""`, `""`, `""`, state `planned`, focus `#f-stage-name`, id matches `new_id.pattern`/`8` not `s1`,`s2`,`s3`
examples: (TC-6323) 32-stage draft + `alt+n` → count stays 32 (`form.too_many.after_add_count`), highlight and fields unchanged, one warning notice `form.too_many.notice` (`messages.too_many`)
examples: (TC-6322) `n` with `#f-stages` focused adds a second draft; typing `n` in `#f-stage-name` inserts `n` and adds no row

ProjectModal.action_stage_delete
req: HLR-5704, HLR-5708, LLR-5704.6, LLR-5708.1, LLR-5708.3
in: ProjectModal self
out: None
func: NEW: removes the highlighted draft (no row highlighted → does nothing), highlights next else previous else none, reloads the fields; `alt+x` anywhere and `x` in `#f-stages` only; board unchanged until save
module: taskboard/modals.py
examples: (TC-6324) three-stage draft highlight row 1 + `alt+x` → rows `Descubrimiento`, `Integración`, highlight 1, fields `Integración`, `2026-12-07`, `2026-12-23`, `planned`
examples: (TC-6324) delete last remaining draft → list empty, no highlight, empty fields, state `planned`; `alt+x` on empty list changes nothing; record bytes unchanged
examples: (TC-6324) `x` with `#f-stages` focused deletes; `x` typed in `#f-stage-name` inserts `x`

ProjectModal._focus_stage_field
req: HLR-5704, LLR-5704.4, LLR-5705.2, LLR-5705.3, LLR-5705.4
in: ProjectModal self; str field_id
out: None
func: NEW: focuses the named stage widget (`#f-stage-name`, `#f-stage-start`, `#f-stage-end`) after add or a save refusal
module: taskboard/modals.py
examples: (TC-6322) after `alt+n` → focus `#f-stage-name`
examples: (TC-6326) `banana` in `#f-stage-start` → focus `#f-stage-start`

ProjectModal.action_cancel
req: HLR-5706, LLR-5706.3
in: ProjectModal self
out: None
func: UNCHANGED guard: dismisses the modal with `None`, so the in-memory stage draft is discarded and no project, task stage, board byte or undo entry changes
module: taskboard/modals.py
examples: (TC-6331) edit the three-stage project, add, rename and delete a stage, press `escape` → board bytes, stages, tasks' stages and undo unchanged; Cancel behaves the same; a new project with a stage cancelled adds none

ProjectModal._save
req: HLR-5705, HLR-5706, HLR-5708, LLR-5705.1, LLR-5705.2, LLR-5705.3, LLR-5705.4, LLR-5706.1, LLR-5706.2, LLR-5706.3, LLR-5706.4, LLR-5706.5, LLR-5706.6, LLR-5708.2
in: ProjectModal self
out: None
func: CHANGED: after `_read_dates` validates each draft in order — typed name cleaned with strip_controls/whitespace collapse/trim and refused if blank (`A stage needs a name.`) or over 80 (`A stage name takes at most 80 characters.`), start/end only through `dates.read_date_word(today)` with `dates.refusal_notice("stage start"|"stage end", text)`, end before start refused with `A stage cannot end before it starts.` (markup off); keeps the form open, highlights the stage and focuses the offending field; on success stamps closed to TODAY when state becomes `done`, keeps stored closed while done, clears it otherwise, always adds the `"stages"` payload (`[]` when the draft is empty; only `Board._to_dict` omits an empty list) and dismisses
module: taskboard/modals.py
examples: (TC-6325) `date_words` `fri` → `2026-12-18`, `+3d` → `2026-12-20`, `dec 11` → `2027-12-11`, `eom` → `2026-12-31`, `jan 11` → `2027-01-11`, `today` → `2026-12-17`, `2026-12-01` → `2026-12-01`; a blank field saves `None`; saved stage `form.saved_stage` (closed `None` for active)
examples: (TC-6326) `banana` in `#f-stage-start` → `date_refusals.start_banana`, form stays open, stage highlighted, `#f-stage-start` focused, board bytes unchanged; `banana` in end → `date_refusals.end_banana`; `mañana` → `start_ime`; `fri\x07` → `start_control`; 100,000 `a` → `start_long`
examples: (TC-6327) start `2026-12-11`, end `2026-12-01` → `form.refusals.end_before_start`, focus `#f-stage-end`, board unchanged; same day keeps both; end alone keeps start `None`
examples: (TC-6328) blank name → `form.refusals.no_name`; 81 `a` → `form.refusals.name_too_long`; 80 `a` accepted; typed controls name saves `Diseño rapido` (`hostile.controls.stage.name`)
examples: (TC-6329) saved payload → `form.saved_payload` (closed `2026-11-27` done, `None` active); a new project with no stages → `form.empty_payload` and no `"stages"` key (`stored_shape.without_stages`)
examples: (TC-6341) `stage_closed.editor` `becomes_done` `2026-12-17`, `leaves_done` `None`, `stays_done` `2026-11-27`, `new_done` `2026-12-17`, `new_planned` `None`
examples: (TC-6351) every draft deleted on an existing project → form result `form.clear_all.payload` `{"stages": []}`

ProjectPicker._on_edited
req: HLR-5706, HLR-5707, HLR-5709, LLR-5706.2, LLR-5706.6, LLR-5707.2, LLR-5709.2
in: ProjectPicker self; Project proj; dict? data
out: None
func: CHANGED: snapshots the project's fields, `extra` (`date_links`, `country`), stages and every task's stage; always pops `stages` (default `[]`) and applies it through `apply_project_stages`, never a raw `setattr`; wraps `board.save()` in `try/except (OSError, PermissionError)` restoring the snapshot and task stages on failure, showing warning `Could not save the board: <reason>` (title `Project`, markup off), keeping the picker open; success refreshes and reloads; pushes no undo entry
module: taskboard/modals.py
examples: (TC-6334) `PermissionError(13, "Permission denied")` on `board.save` → project name, stages and tasks' stages restored (t1 keeps `s2`), picker open unchanged, one warning `messages.save_failed` `Could not save the board: [Errno 13] Permission denied`, board bytes and undo unchanged
examples: (TC-6330) saving an edited three-stage project → `form.orphan.after` t1 `None`, t2 `s3`, t3 `None`, t4 `None`; the renamed stage keeps id `s2` and closed `2026-11-27`; other project fields, board bytes and undo unchanged
examples: (TC-6339) three-board registry, opening and saving the form → only the open board's bytes change; other boards' bytes, mtimes and folder entries unchanged; opening the form alone writes nothing
examples: (TC-6351) payload `form.clear_all.payload` → stages `()`, tasks `form.clear_all.after` (all `None`), board file project `form.clear_all.stored_project`, undo unchanged

TaskboardApp._on_project_added
req: HLR-5706, HLR-5707, LLR-5706.1, LLR-5707.1
in: TaskboardApp self; dict? data
out: None
func: CHANGED: pops `stages` (default `[]`), `date_links` and `country`; builds `Project(**data)` with `stages`; wraps `board.add_project(proj)`/save in `try/except (OSError, PermissionError)`, removing the project from `board.projects` on failure, showing warning `Could not save the board: <reason>` (title `Project`, markup off) and refreshing; pushes no undo entry
module: taskboard/app.py
examples: (TC-6329) new project with two stages saved → board file holds `form.saved_payload`; no stages → no `"stages"` key (`stored_shape.without_stages`), undo unchanged
examples: (TC-6333) new project `App móvil` with one stage, save raises `PermissionError(13, "Permission denied")` → project not in `board.projects`, board bytes and undo unchanged, one warning `messages.save_failed`, no traceback

render_kanban
req: HLR-5709, LLR-5709.1
in: Board board; bool show_archived; str? selected_id
out: object frame
func: UNCHANGED guard: draws no project stage and no task stage; every view (kanban, gantt, lanes, agenda, presentation, report) renders identically with and without stages
module: taskboard/views.py
examples: (TC-6338) rendered kanban, gantt, agenda and presentation frames of a three-stage board with task stages equal the frames of the same board with every `stages` and `stage` value removed; 4/4

Person
req: HLR-5710, LLR-5710.1
in: str id; str name; str role = ""; str note = ""; str email = ""
out: Person person
func: CHANGED (R-E1-1): gains `email: str = ""`, the optional contact text stored only in people.json; never sent
module: taskboard/people.py
examples: (TC-6342) `Person("ana.ruiz", "Ana Ruiz", "PM", "", "Ana.Ruiz@example.com")` → email `Ana.Ruiz@example.com` (`email.valid.clean`); legacy `Person("ana.ruiz", "Ana Ruiz")` → email `""` (`email.legacy_missing`)

Directory._read
req: HLR-5710, LLR-5710.1, LLR-5710.2, LLR-5710.3, LLR-5710.4
in: Path path
out: list[Person]? people
func: CHANGED: also reads `item.get("email")` cleaned with strip_controls, whitespace runs collapsed, outer trimmed, cut to `EMAIL_MAX` 120 and trimmed again (absent or non-string → `""`); any shape kept as text; existing handle/name rules unchanged
module: taskboard/people.py
examples: (TC-6342) entry without `email` → email `""` (`email.legacy_missing`)
examples: (TC-6343) entry email `" ana\x07@example.com\n "` (`email.control.raw`) → `ana@example.com` (`email.control.clean`); `"   "` → `""`; `null` → `""`
examples: (TC-6344) entry email `"a"`×130 (`email.long.raw`) → 120 `a` (`email.long.clean`)
examples: (TC-6345) entry email `"ana at example"` (`email.shape.raw`) → `ana at example` (`email.shape.clean`)

Directory.add
req: HLR-5710, LLR-5710.1, LLR-5710.2, LLR-5710.3, LLR-5710.4, LLR-5710.6
in: Directory self; str name; str role = ""; str note = ""; str email = ""
out: Person person
func: CHANGED: accepts optional `email=""` after `note` (existing 1–3-argument callers unchanged), stores the cleaned email under `"email"` in `people.json`; writes no board or team file and sends nothing
module: taskboard/people.py
examples: (TC-6342) `add("Ana Ruiz", "PM", "", "Ana.Ruiz@example.com")` → stored people.json record email `email.valid.clean`
examples: (TC-6343) `add(..., email=" ana\x07@example.com\n ")` → stored `email.control.clean`; `email.long.raw` → `email.long.clean`; `email.shape.raw` → `email.shape.clean`
examples: (TC-6347) adding a person with email → every board file's bytes and the team sync push output hold no email

Directory.edit
req: HLR-5710, LLR-5710.1, LLR-5710.2, LLR-5710.3, LLR-5710.4, LLR-5710.5, LLR-5710.6
in: Directory self; str handle; str name; str role; str note; str email = ""
out: Person person
func: CHANGED: accepts optional `email=""` after `note` and writes the cleaned email for the handle (handle never changes); existing validation and OSError behaviour unchanged
module: taskboard/people.py
examples: (TC-6346) `edit("ana.ruiz", "Ana Ruiz", "PM", "", "ana at example")` → stored and reopened email `email.shape.clean`
examples: (TC-6347) editing with an email → `people.json` holds it; no board or team file holds it

Directory._commit
req: HLR-5710, LLR-5710.1, LLR-5710.7
in: Directory self; callable change
out: object result
func: CHANGED (E3-G1-5): writes each record through a record builder — `id`, `name`, `role`, `note`, plus `email` only when non-empty — instead of `asdict(p)`; lock, re-read, set-aside and `write_atomic` unchanged
module: taskboard/people.py
examples: (TC-6353) a legacy record rewritten by an unrelated add → keys `email.record.legacy_keys` (= `shipped_keys`) and text `email.record.legacy_text`; a person with an email → `email.record.with_email`
examples: (TC-6353) NC `asdict(p)` → keys `email.record.nc_asdict_keys` (`"email": ""` on every record)

PersonForm.compose
req: HLR-5710, LLR-5710.4, LLR-5710.5
in: PersonForm self
out: ComposeResult result
func: CHANGED: adds the labelled `Email` input `#f-email` after the Note field (value `p.email` as given, placeholder `email (optional)`), keeping Name/Role/Note relative order, Save/Cancel buttons and key line unchanged
module: taskboard/modals.py
examples: (TC-6346) editing `Ana Ruiz` with email `email.valid.clean` → `#f-email` value `Ana.Ruiz@example.com` under label `Email`
examples: (TC-6346) editing email `email.shape.clean` → `#f-email` shows `ana at example` as given

PersonForm._save
req: HLR-5710, LLR-5710.4, LLR-5710.5
in: PersonForm self
out: None
func: CHANGED: reads `#f-email` beside name/role/note and dismisses the four-field tuple `(name, role, note, email)`; an empty name still notifies `A person needs a name.` and focuses `#f-name`; a non-address email is accepted as given
module: taskboard/modals.py
examples: (TC-6345) name `Ana Ruiz`, email `email.shape.raw` → dismisses `("Ana Ruiz", "", "", "ana at example")` (email kept as given)
examples: (TC-6346) name `Ana Ruiz`, email `email.valid.clean` → fourth field `Ana.Ruiz@example.com`; blank name → notice `A person needs a name.`, form open

TaskboardApp.PeopleDirectory._saved
req: HLR-5710, LLR-5710.5, LLR-5710.6
in: TaskboardApp.PeopleDirectory self; str? handle
out: callable done
func: UNCHANGED guard: passes the form's four-field tuple through `*fields` to `Directory.add`/`edit`, catches `(OSError, ValueError)` with `The directory was not saved: <reason>`, re-orders and repaints; no board write or send
module: taskboard/app.py
examples: (TC-6346) form result `("Ana Ruiz", "PM", "", "ana@example.com")` → reaches `Directory.add`/`edit` and `people.json` holds email `Ana.Ruiz@example.com` / `ana@example.com`; reopen shows it in `#f-email`
examples: (TC-6347) saving the form changes only `people.json`, no board file or team sync output

## Edges

normalise_stages ──▶ normalise_stage_entry
normalise_stage_entry ──▶ normalise_stage_id
normalise_stage_entry ──▶ normalise_stage_name
normalise_stage_entry ──▶ normalise_stage_date
project_stages ──▶ normalise_stages
task_stage ──▶ normalise_stage_id
task_stage ──▶ project_stages
Project.from_dict ──▶ normalise_stages
Task.from_dict ──▶ normalise_stage_id
Board._to_dict ──▶ normalise_stages
Board._to_dict ──▶ normalise_stage_id
apply_project_stages ──▶ normalise_stages
[Data: Project.stages] ──▶ project_stages
[Data: Project.stages] ──▶ apply_project_stages
[Data: Project.stages] ──▶ Board._to_dict
[Data: Task.stage] ──▶ task_stage
[Data: Task.stage] ──▶ Board._to_dict
ProjectModal.__init__ ──▶ project_stages
ProjectModal.__init__ ──▶ [Data: ProjectModal.stage_draft]
ProjectModal._reload_stages ──▶ [Data: ProjectModal.stage_draft]
ProjectModal._reload_stages ──▶ ProjectModal._show_stage
ProjectModal.on_option_list_option_highlighted ──▶ ProjectModal._show_stage
ProjectModal.on_input_changed ──▶ [Data: ProjectModal.stage_draft]
ProjectModal.on_select_changed ──▶ [Data: ProjectModal.stage_draft]
[Data: ProjectModal.stage_draft] ──▶ ProjectModal._show_stage
[Data: ProjectModal.stage_draft] ──▶ ProjectModal.action_stage_add
[Data: ProjectModal.stage_draft] ──▶ ProjectModal.action_stage_delete
[Data: ProjectModal.stage_draft] ──▶ ProjectModal._save
ProjectModal.action_stage_add ──▶ ProjectModal._reload_stages
ProjectModal.action_stage_add ──▶ ProjectModal._focus_stage_field
ProjectModal.action_stage_delete ──▶ ProjectModal._reload_stages
ProjectModal._save ──▶ ProjectModal._focus_stage_field
ProjectModal._save ──▶ [Data: Project.stages]
ProjectModal.compose ──▶ [Data: ProjectModal.stage_draft]
ProjectPicker._on_edited ──▶ apply_project_stages
ProjectPicker._on_edited ──▶ [Data: Project.stages]
ProjectPicker._on_edited ──▶ [Data: Task.stage]
TaskboardApp._on_project_added ──▶ Project
TaskboardApp._on_project_added ──▶ [Data: Project.stages]
Person ──▶ [Data: Person.email]
Directory._read ──▶ [Data: Person.email]
Directory.add ──▶ [Data: Person.email]
Directory.add ──▶ Person
Directory.edit ──▶ [Data: Person.email]
Directory.edit ──▶ Person
Directory.add ──▶ Directory._commit
Directory.edit ──▶ Directory._commit
Directory._commit ──▶ [Data: Person.email]
PersonForm.compose ──▶ [Data: Person.email]
PersonForm._save ──▶ [Data: Person.email]
TaskboardApp.PeopleDirectory._saved ──▶ Directory.add
TaskboardApp.PeopleDirectory._saved ──▶ Directory.edit
PersonForm._save ──▶ TaskboardApp.PeopleDirectory._saved
when: the @ people form is dismissed through the directory's save callback

## Entities

[Data: Project.stages]
in: list[dict]
desc: the project's normalised stage dicts in stored order (`id`, `name`, `start`, `end`, `state`, `closed`), kept on `Project.stages`, written only when non-empty and cleared from a legacy `extra` copy on save

[Data: Task.stage]
in: str?
desc: the task's stage id (a usable stage id or None), kept on `Task.stage` — the one store every writer sets (R-E3-2) — written only when set; membership in the project's stages is resolved by `task_stage(project, task)`

[Data: ProjectModal.stage_draft]
in: list[dict]
desc: the in-memory draft while the project form is open — each item holds id, name text, raw start/end text, state and closed day; updated by the stage fields, discarded on cancel, written only on save

[Data: Person.email]
in: str
desc: the optional one-line email on a person, stored only in people.json (the key written only when non-empty) after cleaning and cut to `EMAIL_MAX` 120, shown in `#f-email` as given and never sent or written to a board or team file

[Interface: project form stage keys]
desc: the stage editor's keys on ProjectModal
offers: (TC-6322) "alt+n add" → ProjectModal.action_stage_add
offers: (TC-6324) "alt+x delete" → ProjectModal.action_stage_delete

[Interface: PersonForm email field]
desc: the labelled Email input on the @ people form
offers: (TC-6346) "Email #f-email" → PersonForm._save

### Proposed interface changes
1. `people.Person` gains `email: str = ""`; `Directory.add(name, role="", note="", email="")` and `Directory.edit(handle, name, role, note, email="")` take the optional email after `note`; `modals.PersonForm` returns `(name, role, note, email)` instead of the three-field tuple. This extends canon HLR-2501/LLR-2501.1 and HLR-2504/LLR-2504.3 for R-E1-1 without changing I-G1-1 (its amendments in `interfaces.md` already carry `Stage(... closed)` and `task_stage(project, task)`).
2. No change to I-G1-1, I-G2-1, I-G3-1 or the stage widgets' ids: the design uses the amended `Stage(id, name, start, end, state, closed)` and `task_stage(project, task)` exactly as pinned.
3. E3: `interfaces.md` I-G1-1's stale one-argument `task_stage(task)` line now reads `task_stage(project, task)` from the `Task.stage` field (E3-G1-6, R-E3-2); `Task.stage` and `Project.stages` are appended after `id` (E3-G1-2), so siblings construct them by keyword (`Task(..., stage=<id>)`).

### Requirement coverage
HLR-5701 → Stage, normalise_stage_date, normalise_stage_entry, normalise_stages, project_stages, task_stage, Project, Project.from_dict, Task, Task.from_dict, Board._to_dict
HLR-5702 → Stage, normalise_stage_id, normalise_stage_name, normalise_stage_entry, normalise_stages, project_stages, Project.from_dict
HLR-5703 → normalise_stage_id, project_stages, task_stage, Task, Task.from_dict, Board._to_dict
HLR-5704 → ProjectModal.__init__, ProjectModal.BINDINGS, ProjectModal.compose, ProjectModal._reload_stages, ProjectModal._show_stage, ProjectModal.on_option_list_option_highlighted, ProjectModal.on_input_changed, ProjectModal.on_select_changed, ProjectModal.action_stage_add, ProjectModal.action_stage_delete, ProjectModal._focus_stage_field
HLR-5705 → ProjectModal.__init__, ProjectModal._save
HLR-5706 → apply_project_stages, Project, ProjectModal.__init__, ProjectModal.action_cancel, ProjectModal._save, ProjectPicker._on_edited, TaskboardApp._on_project_added
HLR-5707 → apply_project_stages, ProjectPicker._on_edited, TaskboardApp._on_project_added
HLR-5708 → ProjectModal.BINDINGS, ProjectModal.compose, ProjectModal.on_input_changed, DatePickerMixin.on_input_changed, ProjectModal.action_stage_add, ProjectModal.action_stage_delete, ProjectModal._save
HLR-5709 → ProjectModal.compose, ProjectPicker._on_edited, render_kanban
HLR-5710 → Person, Directory._read, Directory.add, Directory.edit, Directory._commit, PersonForm.compose, PersonForm._save, TaskboardApp.PeopleDirectory._saved
LLR-5701.1 → normalise_stages, Project, Board._to_dict
LLR-5701.2 → Task, Task.from_dict, Board._to_dict
LLR-5701.3 → Stage, normalise_stage_entry, normalise_stages, project_stages, Project, Project.from_dict
LLR-5701.4 → Task, Task.from_dict, task_stage
LLR-5701.5 → Project, Project.from_dict
LLR-5701.6 → Project
LLR-5701.7 → Stage, normalise_stage_date, normalise_stage_entry, project_stages, Project.from_dict
LLR-5701.8 → task_stage, Task, Task.from_dict, Board._to_dict
LLR-5701.9 → Project, Task
LLR-5702.1 → normalise_stages, project_stages, Project.from_dict
LLR-5702.2 → normalise_stage_entry, normalise_stages, project_stages, Project.from_dict
LLR-5702.3 → normalise_stage_id, normalise_stage_entry, project_stages, Project.from_dict
LLR-5702.4 → normalise_stages, project_stages, Project.from_dict
LLR-5702.5 → normalise_stages, project_stages, Project.from_dict
LLR-5702.6 → normalise_stage_name, normalise_stage_entry, project_stages, Project.from_dict
LLR-5702.7 → normalise_stage_date, normalise_stage_entry, project_stages, Project.from_dict
LLR-5702.8 → normalise_stage_entry, project_stages, Project.from_dict
LLR-5702.9 → normalise_stage_entry, project_stages, Project.from_dict
LLR-5703.1 → task_stage, Task, Task.from_dict
LLR-5703.2 → normalise_stage_id, task_stage, Task.from_dict
LLR-5703.3 → task_stage, Task.from_dict, Board._to_dict
LLR-5704.1 → ProjectModal.__init__, ProjectModal.compose
LLR-5704.2 → ProjectModal.__init__, ProjectModal.compose, ProjectModal._reload_stages, ProjectModal._show_stage
LLR-5704.3 → ProjectModal.__init__, ProjectModal._show_stage, ProjectModal.on_option_list_option_highlighted, ProjectModal.on_input_changed, ProjectModal.on_select_changed
LLR-5704.4 → ProjectModal.__init__, ProjectModal.BINDINGS, ProjectModal.action_stage_add, ProjectModal._focus_stage_field
LLR-5704.5 → ProjectModal.action_stage_add, ProjectModal._reload_stages
LLR-5704.6 → ProjectModal.__init__, ProjectModal.BINDINGS, ProjectModal.action_stage_delete, ProjectModal._reload_stages, ProjectModal._show_stage
LLR-5704.7 → ProjectModal.compose, ProjectModal._reload_stages
LLR-5705.1 → ProjectModal.__init__, ProjectModal._save
LLR-5705.2 → ProjectModal.__init__, ProjectModal._save, ProjectModal._focus_stage_field
LLR-5705.3 → ProjectModal.__init__, ProjectModal._save, ProjectModal._focus_stage_field
LLR-5705.4 → ProjectModal.__init__, ProjectModal._save, ProjectModal._focus_stage_field
LLR-5706.1 → ProjectModal._save, TaskboardApp._on_project_added, Board._to_dict
LLR-5706.2 → apply_project_stages, ProjectModal._save, ProjectPicker._on_edited, Board._to_dict
LLR-5706.3 → ProjectModal.__init__, ProjectModal.action_cancel, ProjectModal._save
LLR-5706.4 → ProjectModal.__init__, ProjectModal._save
LLR-5706.5 → apply_project_stages, ProjectModal.__init__, ProjectModal._save
LLR-5706.6 → apply_project_stages, Board._to_dict, ProjectModal._save, ProjectPicker._on_edited
LLR-5707.1 → TaskboardApp._on_project_added
LLR-5707.2 → apply_project_stages, ProjectPicker._on_edited
LLR-5708.1 → ProjectModal.BINDINGS, ProjectModal.action_stage_add, ProjectModal.action_stage_delete
LLR-5708.2 → ProjectModal.BINDINGS, ProjectModal.compose, ProjectModal._save
LLR-5708.3 → ProjectModal.BINDINGS, ProjectModal.action_stage_add, ProjectModal.action_stage_delete
LLR-5708.4 → ProjectModal.on_input_changed, DatePickerMixin.on_input_changed
LLR-5709.1 → render_kanban
LLR-5709.2 → ProjectModal.compose, ProjectPicker._on_edited
LLR-5710.1 → Person, Directory._read, Directory.add, Directory.edit, Directory._commit
LLR-5710.2 → Directory._read, Directory.add, Directory.edit
LLR-5710.3 → Directory._read, Directory.add, Directory.edit
LLR-5710.4 → Directory._read, Directory.add, Directory.edit, PersonForm.compose, PersonForm._save
LLR-5710.5 → Directory.edit, PersonForm.compose, PersonForm._save, TaskboardApp.PeopleDirectory._saved
LLR-5710.6 → Directory.add, Directory.edit, PersonForm._save, TaskboardApp.PeopleDirectory._saved
LLR-5710.7 → Directory._commit
