# Code-Wire baseline — incG1 — the stages slice and the people form as the code stands

The code incG1 touches, as it stands on this snapshot before incG1: the board models'
projects and tasks, the project form and picker, the people directory and its form, and the
app's project-add callback. The reusable seats the new code builds on (`models.strip_controls`,
`models.parse_iso`, `DatePickerMixin._read_dates`) are included. No stages, stage readers or
person email exist today; every `stages`/`stage` key a hand-edited board holds lands in the
model's `extra`. TODAY is Thursday 2026-12-17 (`examples.json` `today`).

## Nodes

strip_controls
req: LLR-5702.6, LLR-5710.2
in: object value
out: object cleaned
func: the one control-byte rule: a str loses every C0 byte but tab and newline, DEL and every C1 byte; every other character (accents, emoji, NBSP) stays; any other value is returned unchanged
module: taskboard/models.py
examples: (LLR-5702.6) value `"Diseño\x07  r\x00apido\n"` → cleaned `"Diseño  rapido\n"` (controls gone, whitespace and newline kept)
examples: (LLR-5710.2) value `7` → cleaned `7` (non-string returned unchanged)

parse_iso
req: LLR-5702.7
in: str? value
out: date? day
func: lenient ISO date parse: blank or bad input returns `None`, never raises; accepts `YYYY-MM-DD`, basic `20261201`, ISO week `2026-W49-2`
module: taskboard/models.py
examples: (TC-6313) value `"20261201"` → day `2026-12-01`; value `"2026-1-5"` → day `None`
examples: (TC-6313) value `"2026-12-01"` → day `2026-12-01`

Project
req: HLR-5701, LLR-5701.1, LLR-5701.3
in: str name; str color = "violet"; str status = "on_track"; str? start_date = None; str? due_date = None; dict extra = {}; str id = ""
out: Project project
func: current dataclass: name, color, status, archived, pinned, start_date, due_date, show_in_present, present_rank, extra and id; no `stages` field yet, so a stored stages value sits in `extra["stages"]`
module: taskboard/models.py
examples: (AT-5701) `Project(name="App móvil")` → project with `name` `"App móvil"`, `color` `"violet"`, `status` `"on_track"`, no `stages` attribute
examples: (AT-5701) `Project(name="Portal", extra={"stages": [{"id": "s1"}]})` → `extra["stages"]` holds the raw list and the project has no `stages` field

Project.from_dict
req: HLR-5701, HLR-5702, LLR-5701.3, LLR-5701.5
in: dict d
out: Project project
func: the loading rule from a board file or `team.json` alike: reads name, color, status, flags, dates, show_in_present, present_rank, keeps unknown keys in `extra` verbatim; today `stages` is unknown and lands raw in `extra["stages"]`
module: taskboard/models.py
examples: (TC-6305) `{"id": "p1", "name": "Shared", "stages": [{"id": "s1", "name": "Diseño"}]}` → project name `"Shared"` and `extra["stages"]` raw, no `stages` field
examples: (TC-6303) `{"name": 7, "status": "weird", "color": "nope"}` → name `"Untitled"`, status `"on_track"`, color `"violet"`

Task
req: HLR-5701, HLR-5703, LLR-5701.2, LLR-5701.4
in: str title; str? project_id = None; str phase = "Backlog"; str? start_date = None; str? due_date = None; str notes = ""; bool blocked = False; dict extra = {}; str id = ""
out: Task task
func: current dataclass: title, project, phase, priority, dates, notes, urls, images, flags, depends_on, phase_changed, milestone, mark, show_in_present, created, extra and id; no `stage` field yet
module: taskboard/models.py
examples: (AT-5703) `Task("A", project_id="p1")` → task with `phase` `"Backlog"`, `blocked` `False`, no `stage` attribute
examples: (AT-5703) `Task("A", extra={"stage": "s1"})` → `extra["stage"]` holds `"s1"` raw and the task has no `stage` field

Task.from_dict
req: HLR-5701, HLR-5703, LLR-5701.2, LLR-5701.4, LLR-5703.1
in: dict d
out: Task task
func: total loading rule: rescues a bad entry, reads every current field, keeps unknown keys in `extra`; today a stored `stage` lands raw in `extra["stage"]`
module: taskboard/models.py
examples: (TC-6302) `{"id": "t1", "title": "A", "stage": "s3"}` → task with `extra["stage"]` `"s3"` and no `stage` field
examples: (TC-6316) `{"id": "t1", "title": "A"}` → task with no `stage` key and `extra` empty

Board._to_dict
req: LLR-5701.1, LLR-5701.2, LLR-5703.3, LLR-5706.1, LLR-5706.2
in: object item; bool with_created = False
out: dict d
func: serializes a Project/Task from `asdict`, drops default `show_in_present`, unset `mark`/`present_rank`/`created`, then merges preserved `extra` back in (known fields win); today a raw `extra["stages"]`/`extra["stage"]` is merged at top level and no stage key is dropped or normalised
module: taskboard/models.py
examples: (TC-6301) a project with `extra={"stages": []}` → serialised dict holds `"stages": []` (the raw extra survives)
examples: (TC-6302) a task with `extra={"stage": None}` → serialised dict holds `"stage": None` (the raw extra survives)

DatePickerMixin._read_dates
req: LLR-5705.1, LLR-5705.2
in: DatePickerMixin self
out: tuple(str? start, str? due) dates
func: reads `#f-start` then `#f-due` only through shipped `dates.read_date_word(value, today)`; on `DateWordError` toasts `dates.refusal_notice(name, value)` with markup off, focuses the field and returns `None`; an empty field is `None`
module: taskboard/modals.py
examples: (TC-6325) fields `fri` and empty → `("2026-12-18", None)`
examples: (TC-6326) `banana` in `#f-start` → `None`, one warning notice `Not a date: start "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, focus `#f-start`

DatePickerMixin.on_input_changed
req: HLR-5708, LLR-5708.4
in: DatePickerMixin self; Input.Changed event
out: None
func: the shipped echo handler (LLR-5541.2): an `Input.Changed` from `#f-start` or `#f-due` calls `show_echo()`, every other input returns at once; Textual's dispatcher runs it beside any `on_input_changed` a dialog class defines, so no dialog handler calls `super()` (`taskboard/modals.py:512-526`)
module: taskboard/modals.py
examples: (TC-6512) typing `fri` in the project dialog's `#f-start` → the key line shows the date echo; typing in `#f-name` → the echo is unchanged
examples: (TC-6512) probe `incG1/evidence/e3-dispatch-probe.txt` → a dialog's own `on_input_changed` and the mixin's both run, once each, per change

ProjectModal.__init__
req: HLR-5704, LLR-5704.1
in: ProjectModal self; Project? project = None; str? board_hint = None
out: None
func: stores `project` and the caller's `board_hint`; no stage draft, loading guard or id minting exists today
module: taskboard/modals.py
examples: (AT-5704) `ProjectModal()` → `project` `None`, no stage draft attribute
examples: (AT-5704) `ProjectModal(project)` → `project` is the passed project, no stage draft attribute

ProjectModal.BINDINGS
req: HLR-5704, HLR-5708, LLR-5708.1, LLR-5708.2, LLR-5708.3
in: none
out: list bindings
func: the shipped bindings: escape/cancel, ctrl+v, ctrl+c, ctrl+e, `FORM_KEYS`, `DATE_KEYS`; no `alt+n`/`alt+x` stage keys and no plain `n`/`x` stage actions
module: taskboard/modals.py
examples: (TC-6335) the list → holds escape, ctrl+v, ctrl+c, ctrl+e plus `FORM_KEYS` and `DATE_KEYS`; no `stage_add` or `stage_delete`
examples: (TC-6337) `KEYMAP` → no row names stages

ProjectModal.compose
req: HLR-5704, HLR-5708, HLR-5709, LLR-5704.1
in: ProjectModal self
out: ComposeResult result
func: yields the title, `#f-name`, the `.modal-grid` (color, status, pinned, start + calendar, due + calendar), the Team row, board hint, Linked dates row, Save/Cancel buttons and the shipped key line; no stage editor widgets exist today and `.modal-grid` geometry is untouched
module: taskboard/modals.py
examples: (TC-6319) new project form at 118×30 → `#f-name`, `.modal-grid`, `#f-team`, `#f-date-links`, Save/Cancel and the two calendar buttons; no `#f-stages` or `#f-stage-*`
examples: (TC-6336) key line → `alt+s save   alt+t start   alt+d due   esc cancel` (`project_key_line`); box width `project_box_width` is unchanged at 62

ProjectModal.action_cancel
req: LLR-5706.3
in: ProjectModal self
out: None
func: dismisses the modal with `None`, changing no board field
module: taskboard/modals.py
examples: (TC-6331) edit form then `escape` → dismissed `None`, board bytes unchanged

ProjectModal._save
req: HLR-5705, HLR-5706, LLR-5705.1, LLR-5705.2, LLR-5706.1
in: ProjectModal self
out: None
func: reads `#f-start`/`#f-due` through `_read_dates` (stays open on refusal), builds `data` with name, color, status, pinned, start_date, due_date, date_links and country, then dismisses it; no stage validation, `closed` day or `stages` payload exists today
module: taskboard/modals.py
examples: (AT-5704) `#f-name` `App móvil` and valid dates → dismisses dict with `name` `"App móvil"`, `start_date`, `due_date`, `date_links`, `country`; no `stages` key
examples: (TC-6326) `banana` in `#f-start` → stays open, no dismiss, one refusal notice

ProjectPicker._on_edited
req: HLR-5706, HLR-5707, LLR-5706.2, LLR-5707.2
in: ProjectPicker self; Project proj; dict? data
out: None
func: on data loops the keys: `date_links` and `country` go to `proj.extra`, every other key is `setattr` on the project; then `board.save()`, `refresh_view()` and `_reload(keep=proj.id)`; no snapshot, rollback or stages handling today
module: taskboard/modals.py
examples: (TC-6330) edit payload name `Client A2` and date_links `linked` → project updated, `board.save()` called, picker reloads keeping the project
examples: (TC-6334) `board.save` raises `PermissionError(13, "Permission denied")` → today the exception escapes and the applied fields stay in memory

TaskboardApp._on_project_added
req: HLR-5706, HLR-5707, LLR-5706.1, LLR-5707.1
in: TaskboardApp self; dict? data
out: None
func: returns on cancel; pops `date_links` and `country`; constructs `Project(**data)`, puts the two extras back when set, calls `board.add_project(proj)` and `refresh_view()`; no `stages` pop, no try/except rollback today
module: taskboard/app.py
examples: (TC-6329) data with name `App móvil` and no stages → project appended and view refreshed
examples: (TC-6333) `board.add_project` raises `PermissionError(13, "Permission denied")` → today the exception escapes and the project stays appended

Person
req: HLR-5710, LLR-5710.1
in: str id; str name; str role = ""; str note = ""
out: Person person
func: current dataclass: handle `id`, `name`, `role` and `note`; no `email` field today
module: taskboard/people.py
examples: (TC-6502) `Person("ana.ruiz", "Ana Ruiz", "PM", "")` → fields id `ana.ruiz`, name `Ana Ruiz`, role `PM`, note `""`; no `email` attribute
examples: (TC-6502) a legacy people.json entry `{"id": "ana.ruiz", "name": "Ana Ruiz"}` → Person without `email`

Directory._read
req: HLR-5710, LLR-5710.1
in: Path path
out: list[Person]? people
func: reads and `clean_strings` the JSON; requires an object holding a `people` list; skips non-objects, a bad or repeated handle and a nameless entry; builds `Person(pid, name, _clean(role, 60), _clean(note, 200))`; no email is read today
module: taskboard/people.py
examples: (TC-6502) entry `{"id": "ana.ruiz", "name": "Ana Ruiz", "role": "PM", "note": "hi"}` → Person with note `hi`, no `email`
examples: (TC-6502) entry with `"email": "Ana.Ruiz@example.com"` → today the email is dropped from the Person

Directory.add
req: HLR-5710, LLR-5710.1
in: Directory self; str name; str role = ""; str note = ""
out: Person person
func: cleans name/role/note with `_clean` (caps 60/60/200), refuses an empty name with `ValueError`, derives the handle and writes the Person under the lock as a read-modify-write; no email parameter today
module: taskboard/people.py
examples: (TC-6502) `add("Ana Ruiz", "PM")` → Person id `ana.ruiz`, name `Ana Ruiz`, role `PM`, note `""`; two arguments stay valid
examples: (TC-6502) adding with a third note argument writes only `id`, `name`, `role`, `note`

Directory.edit
req: HLR-5710, LLR-5710.1
in: Directory self; str handle; str name; str role; str note
out: Person person
func: cleans name/role/note, refuses an empty name or bad handle with `ValueError`, writes the Person for the handle under the lock (the handle never changes); no email parameter today
module: taskboard/people.py
examples: (TC-6506) `edit("ana.ruiz", "Ana Ruiz", "PM", "hi")` → stored Person with those four fields, no email
examples: (TC-6507) editing a person writes only `people.json`, never a board file

Directory._commit
req: HLR-5710, LLR-5710.7
in: Directory self; callable change
out: object result
func: under the file lock re-reads `people.json`, applies `change`, writes `{"version": 1, "people": [asdict(p) ...]}` with `write_atomic`, then holds the result; every record carries exactly the `Person` fields
module: taskboard/people.py
examples: (TC-6513) a legacy record rewritten by an unrelated add → keys `email.record.shipped_keys` (`id`, `name`, `role`, `note`) and text `email.record.legacy_text`
examples: (TC-6513) the same `asdict` once `Person` gains `email` → keys `email.record.nc_asdict_keys` (an `"email": ""` added to every record)

PersonForm.compose
req: HLR-5710, LLR-5710.5
in: PersonForm self
out: ComposeResult result
func: yields the title, `#f-name`, `#f-role`, `#f-note` under the labels Name, Role, Note, Save/Cancel buttons and the key line `↵ / alt+s save   ⇥ next field   esc cancel`; no email field today
module: taskboard/modals.py
examples: (TC-6506) new person form → `#f-name`, `#f-role`, `#f-note`; no `#f-email`
examples: (TC-6506) edit form for Ana → inputs prefilled with name, role, note; no email value shown

PersonForm._save
req: HLR-5710, LLR-5710.5
in: PersonForm self
out: None
func: reads and strips `#f-name`, `#f-role`, `#f-note`; an empty name notifies `A person needs a name.` (warning) and focuses `#f-name`; else dismisses the three-field tuple `(name, role, note)`
module: taskboard/modals.py
examples: (TC-6506) name `Ana Ruiz`, role `PM`, note `hi` → dismisses `("Ana Ruiz", "PM", "hi")` (three fields)
examples: (TC-6506) blank name → stays open, notice `A person needs a name.`, focus `#f-name`

TaskboardApp.PeopleDirectory._saved
req: HLR-5710, LLR-5710.5
in: TaskboardApp.PeopleDirectory self; str? handle
out: callable done
func: returns the callback that calls `people.add(*fields)` for a new person or `people.edit(handle, *fields)` for an edit, notifies `The directory was not saved: <reason>` on OSError/ValueError, re-orders and repaints
module: taskboard/app.py
examples: (TC-6506) form result `("Ana Ruiz", "PM", "", "ana@example.com")` → with the current three-parameter `add`, today the fourth element raises `TypeError`; with `email=""` added it reaches `Directory.add`
examples: (TC-6507) saving a person changes no board file

## Entities

[Data: Project.extra]
in: dict
desc: preserved unknown project keys; today `stages` sits here raw when a hand-edited board or team.json carries it

[Data: Task.extra]
in: dict
desc: preserved unknown task keys; today `stage` sits here raw

[Data: people.json]
in: dict
desc: the people directory file beside the boards registry, holding `version` and the `people` records with handle, name, role and note today (no email)

## Edges

Project.from_dict ──▶ [Data: Project.extra]
Task.from_dict ──▶ [Data: Task.extra]
Board._to_dict ──▶ [Data: Project.extra]
Board._to_dict ──▶ [Data: Task.extra]
Directory._read ──▶ [Data: people.json]
Directory.add ──▶ [Data: people.json]
Directory.edit ──▶ [Data: people.json]
Directory.add ──▶ Directory._commit
Directory.edit ──▶ Directory._commit
Directory._commit ──▶ [Data: people.json]
ProjectModal._save ──▶ DatePickerMixin._read_dates
ProjectPicker._on_edited ──▶ ProjectModal.compose
TaskboardApp._on_project_added ──▶ Project
TaskboardApp._on_project_added ──▶ ProjectModal.compose
TaskboardApp.PeopleDirectory._saved ──▶ Directory.add
TaskboardApp.PeopleDirectory._saved ──▶ Directory.edit
PersonForm._save ──▶ Person
