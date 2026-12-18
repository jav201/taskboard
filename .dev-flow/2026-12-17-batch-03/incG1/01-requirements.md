# Requirements — taskboard — incG1, stages in the model (batch 2026-12-17-batch-03)

Commission: `.dev-flow/2026-12-17-batch-03/COMMISSION.md` (incG1, US-5701); pinned interfaces:
`.dev-flow/2026-12-17-batch-03/interfaces.md` (I-G1-1); owner brief:
`prototypes/stages/BRIEF.md`; prototype round: `prototypes/stages/round.html`,
`prototypes/stages/common.py`, `prototypes/stages/v_a_log.py`; base `b4c8f4b` (the increment
brief). The product merges batch 5 (tags, project order, lens) and batch 6 (strip, status line)
before this batch is built; this snapshot carries batch 6's tree plus `ref-batch5/` read-only.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5701, US-5702, HLR-5701..5710, LLR-5701.n..5710.n, AT-5701..5710, TC-6301..6353.
> - Base: `b4c8f4b`. Slice line numbers verified on this snapshot tree.
> - Every computed value, label, stored example, date word, refusal notice and exact notice in
>   this file is read from `incG1/examples/examples.json`, produced by
>   `examples/compute_examples.py` (run with `/home/javierg/github/taskboard/.venv/bin/python`
>   from the repository root; the script forces a throwaway HOME before importing `taskboard`,
>   mirrors the stage normalisation, the stage closed-day rule, the stage-editor rules and the
>   email cleaning below, and imports the shipped
>   `models.strip_controls`, `models.parse_iso`, `dates.read_date_word`, `dates.refusal_notice`,
>   `keymap.key_line`, `modals.MODAL_KEYS_W` and `taskboard.tcss`'s `.modal` width; it reads no
>   clipboard and writes nothing outside its `examples.json`). None of those values is typed by
>   hand here: each threshold names its `examples.json` key.
> - TODAY for every threshold is the Thursday named by `examples.json` `today` (`today_weekday`).

## 1. Scope

**In:**
- The stored shape (I-G1-1 + R-E1-3 + R-E3-2): a project's stages in the board file under the
  project's `stages` key and a task's stage under its `stage` key — a field on `Project` and on
  `Task`, chosen as incT1 chose a field for tags, each appended after every existing dataclass
  field (E3-G1-2), the field being the one store every writer sets (R-E3-2) — written only when
  there is something to write, so a board with no stages keeps its bytes; a stage's `closed` ISO day, set when its state becomes
  `done` and cleared when the state leaves `done`.
- The one readers: `models.project_stages(project) -> tuple[Stage, ...]` (`Stage(id, name,
  start, end, state, closed)`, state `planned` / `active` / `done`; "blocked" is never stored)
  and `models.task_stage(project, task) -> str | None`; both total on any stored value.
- Hostile stored values: a non-list, non-object entries, bad ids, duplicate ids, count, long
  names/ids, control characters, unreadable dates, an end before a start, an unknown state, a
  hostile `closed`; a task stage that is not a usable id and a task stage id that names no
  stage of its project.
- The people directory's email (R-E1-1, moved from incG2 to incG1): an optional email on each
  `people.Person`, stored in `people.json`, shown in the `@` people form (`modals.PersonForm`),
  cleaned for control characters and length, any non-address shape kept as text and shown as
  given, and never sent or written to any board file or team sync.
- The project form's simple stage editor on the shipped `ProjectModal`: list, add, rename, dates
  via the shipped date words, state `planned` / `active` / `done` (stamping or clearing its
  `closed` day), delete (its tasks lose their stage on save), keeping the 62-column box, the
  `.modal-grid` geometry and the key line.
- Saving the project form's stages on both the new-project and edit paths, including clearing
  the stage of every task of the project whose stage id names no saved stage, and the batch-6
  R-E5-1 save-failure rollback on both paths.
- Windows-first key record for the stage editor's keys (`alt+n`, `alt+x` and the plain `n`/`x`
  fallback in the list) against Textual 8.2.8's Windows driver source.

**Not in:**
- Entries, the entry line on `E`, roadblocks, owners, stakeholders (incG2); sending email
  (nothing is ever sent) and the task editor's stakeholder attachment (incG2).
- Drawing stages on the gantt/kanban or anywhere else; the LOG band, OPEN ROADBLOCKS, AHEAD,
  THREAD, the stage colour rule (incG3).
- The "no follow-up" notice at start; the presentation's show/hide entries keys and HTML export
  (incG4).
- The Plan view, the sizing ladder, typed plan lines, templates per project type (batch 8).
- A control to place an existing task in a stage (`TaskModal` is untouched; the `<`/`>` stage
  move belongs to incG3 per R-E1-2).
- Any change to `taskboard/views.py`, `taskboard/keymap.py`, `taskboard/team_sync.py`,
  `taskboard/dates.py`, `taskboard/models.py`'s existing readers, the report modules, or another
  board's file. incG1 changes only `models.py`, `modals.py`, `app.py` and `people.py`.

**Definitions.**
- *Stage id*: a string usable as a handle: control characters removed by the shipped
  `models.strip_controls`, outer whitespace trimmed, 1 to `stage_id_max` (64, `examples.json`
  `stage_id_max`) characters, with no whitespace inside. Anything else is not a usable id.
- *Stage name*: a stored name is cleaned by `models.strip_controls`, every run of whitespace
  collapsed to one space and outer whitespace trimmed, cut to `stage_name_max` (80,
  `examples.json` `stage_name_max`) characters and trimmed again; a missing, non-string, blank
  or nothing-left value reads as `Untitled`. A typed name is the same cleaning before the same
  bound, and a blank or over-bound typed name is refused rather than stored.
- *Stage date*: a string read through the shipped `models.parse_iso` after
  `models.strip_controls`; a parseable value is kept in canonical `YYYY-MM-DD` form
  (`date.isoformat()`), any other value — non-string, empty, unreadable, impossible — is `None`.
  Other forms `parse_iso` accepts (`20261201`, `2026-W49-2`) normalise to `YYYY-MM-DD`
  (`examples.json` `hostile.dates`).
- *Stage*: one normalised stage object, keys in `stored_shape.stage_record_keys` order —
  `id` (stage id), `name` (stage name), `start` (strict ISO date or `null`), `end` (strict ISO
  date or `null`), `state` (one of `stage_states`; any other stored value reads as
  `stage_state_default`, `planned`), `closed` (strict ISO date or `null`: the stored `closed`
  read by the stage-date rule while the state is `done`, otherwise `null`, R-E1-3). When both
  dates are present and the end is before the start, the end reads as `null` and the start is
  kept (`examples.json` `hostile.end_before_start`).
- *The readers' rejection set* (E3-G1-8): `None`, or a `str`, `int`, `float`, `bool`, `list`,
  `tuple` or `dict` (`examples.json` `project_stages_read.rejected`), is no project and no task.
  Any other object is read through its attribute (`stages`, `stage`), else — only when that
  attribute is absent — through a legacy `extra` value.
- *Stored stages of a project*: the tuple `models.project_stages(project)` returns — normalised
  stages in stored order, duplicate ids removed (first kept), at most `stages_max` (32,
  `examples.json` `stages_max`) stages; `()` when the project is in the rejection set or holds
  no readable value. A legacy `extra["stages"]` value is read only when the object's `stages`
  attribute is absent, never when the field is present and empty.
- *Task's stage*: the value `models.task_stage(project, task)` returns — a usable stage id
  after the stage-id cleaning, `None` when the task is in the rejection set, has no stage, the
  stored value is not a usable id, or (when `project` is supplied) the id names no stage in
  `models.project_stages(project)`. A legacy `extra["stage"]` value is read only when the task's
  `stage` attribute is absent, never when the field is present and `None`.
- *Stage fields* (E3-G1-2, R-E3-2): `Project.stages: list[dict]` (default empty) and
  `Task.stage: str | None` (default `None`) are appended after every existing dataclass field —
  after `id` (`examples.json` `fields.project_shipped_last`, `fields.task_shipped_last`) — so a
  shipped positional call such as `fields.positional_probe.call` keeps its priority. The field is
  the one store of a task's stage: every writer sets `Task.stage` (incG2's `t:` task, incG3's
  `<`/`>` move and its undo), and a raw `extra["stage"]` is never written.
- *Stage draft*: the project form's in-memory list of stages while the form is open — each item
  holds the stage id (existing id preserved, new id 8 lowercase hex characters matching
  `examples.json` `new_id.pattern` and not held by any other draft), the name text, the start
  and end raw text, the state, and its `closed` day (an existing stored `closed` preserved
  while its state stays `done`; `None` on a new draft or when the state leaves `done`; set to
  TODAY when a stage's state becomes `done`). It is discarded on cancel and written only on
  save.
- *Email*: a person's optional one-line contact text, at most `email_max` (120, `examples.json`
  `email_max`) characters after the one-line cleaning (the shipped `models.strip_controls`,
  whitespace runs collapsed to one space, outer whitespace trimmed, cut to `email_max` and
  trimmed again). Any shape is kept as cleaned text and shown as given; no address parser
  refuses or drops it, and nothing is ever sent (R-E1-1).
- *The stage editor*: the `ProjectModal` widgets with ids `f-stages-label` (`Label`, plain text
  `examples.json` `stage_label`), `f-stages` (`OptionList`), `f-stage-name` (`Input`, placeholder
  `stage name`), `f-stage-start` (`Input`, placeholder `start`), `f-stage-end` (`Input`,
  placeholder `end`) and `f-stage-state` (`Select` over `planned`, `active`, `done`,
  `allow_blank=False`), placed after the `Linked dates` row and before the `Save` / `Cancel`
  buttons, outside `.modal-grid`. No new `Button` is composed.
- *Row text*: the `f-stages` row of a draft stage is its cleaned name, or `(unnamed stage)`
  (`examples.json` `unnamed_row`) while the name is blank.
- *The date-word fields*: `f-stage-start` and `f-stage-end` are read only through
  `dates.read_date_word(word, today)`, which returns `None` for an empty or spaces-only field and
  raises `DateWordError` for anything else; the refusal text is `dates.refusal_notice` with the
  field names `stage start` and `stage end` (`examples.json` `date_refusals`).
- *Notices (exact):* `A stage needs a name.`, `A stage name takes at most 80 characters.`,
  `A stage cannot end before it starts.`, `Too many stages — a project takes at most 32.`,
  `Could not save the board: <reason>` (`examples.json` `messages`, `form.refusals`,
  `date_refusals`; the reason is the caught exception's text, e.g. `messages.save_failed` for
  `PermissionError(13, "Permission denied")`).

TODAY for every threshold is Thursday 2026-12-17 (`examples.json` `today`).

## 2. Source user story

- **US-5701.** As the owner, I give each project its stages (name, start, end, state) and place
  each task in a stage, so the plan's time ranges are visible apart from the kanban's phase
  columns.

## 3. High-level requirements

### HLR-5701 — the stored shape and the one readers
- **Traceability:** US-5701 · I-G1-1 · R-E1-3 · R-E3-2 · HLR-404 · LLR-404.1 · LLR-2102.1.
- **Statement:** The system shall store a project's stages under its `stages` key and a task's
  stage under its `stage` key, both on a field of the model and written only when there is
  something to write, and read them through `models.project_stages(project)` and
  `models.task_stage(project, task)`, both total on any stored value, with a normalised `Stage`
  carrying `closed` (the ISO day it was set done, `None` otherwise).
- **Validation:** `test` — `Board.load`/`Board.save`, `models.project_stages`,
  `models.task_stage` and a teammate's `team.json` at layer 0; the project form through the
  pilot.
- **Numeric pass threshold:** all LLR-5701.n thresholds.
- **Acceptance test(s):** AT-5701.
- **Negative control:** always write `"stages": []` on a stage-less project: the no-stage
  project gains the key and its round-trip bytes change → TC-6301 RED.

### HLR-5702 — hostile stored stages read totally
- **Traceability:** US-5701 · I-G1-1 · HLR-402 · commission "Hostile input".
- **Statement:** The system shall read every stored `stages` value totally — a non-list, a
  non-object entry, a bad or duplicate id, a long list, a long name, control characters, an
  unreadable date, a hostile `closed`, an end before a start and an unknown state never raise —
  and apply the same loading rule to a teammate's `team.json` project.
- **Validation:** `test` — raw board files and `Project.from_dict` at layer 0; a hostile board
  opened in the project form through the pilot.
- **Numeric pass threshold:** all LLR-5702.n thresholds.
- **Acceptance test(s):** AT-5702.
- **Negative control:** iterate a non-list as a list of entries or raise on a bad entry; the
  hostile board does not open or its project is rescued → TC-6307 RED (a non-list iterated) /
  TC-6308, TC-6305, AT-5702 RED (a raise on a bad entry; E4 ruling: TC-6307 cannot see it).

### HLR-5703 — a task's stage and unknown stage ids
- **Traceability:** US-5701 · I-G1-1 · R-E1-3 · HLR-402.
- **Statement:** The system shall read a task's stage as a usable cleaned id or `None`, total
  over any stored value, and read a stage id that names no stage of the task's project as no
  stage while leaving the untouched board file's bytes unchanged.
- **Validation:** `test` — `models.task_stage(project, task)` on stored shapes at layer 0; a
  hostile board and the project form through the pilot.
- **Numeric pass threshold:** all LLR-5703.n thresholds.
- **Acceptance test(s):** AT-5703.
- **Negative control:** return a non-string stored stage as text or treat an unknown id as a
  stage: the reader returns `"7"`/`"ghost"` instead of `None` → TC-6317 RED (`"7"`) /
  TC-6318 RED (`"ghost"`) (E4 ruling: TC-6316 holds neither).

### HLR-5704 — the stage editor in the project form
- **Traceability:** US-5701 · commission incG1 · prototype `common.py`'s stages.
- **Statement:** The system shall show the stage editor in the project form (new and edit) as a
  list of the project's stages and four fields for the highlighted one, let the operator add,
  rename, change dates and state, delete a stage with `alt+n` / `alt+x` (and the plain `n` / `x`
  fallback list keys) without adding a button, and keep the shipped 62-column box.
- **Validation:** `test` — the project form through the pilot, its widget tree, focus, stage
  list, notifications and the board file.
- **Numeric pass threshold:** all LLR-5704.n thresholds.
- **Acceptance test(s):** AT-5704.
- **Negative control:** open the form with no stage widgets, or add a fifth button: the stage
  widget ids or the button inventory fails → TC-6319 RED.

### HLR-5705 — dates, state and names in the stage editor
- **Traceability:** US-5701 · commission incG1 · `dates.read_date_word`, `dates.refusal_notice`,
  HLR-5546.
- **Statement:** The system shall read stage dates only through the shipped date words, accept
  the three states, clean typed names, and refuse an unreadable date, an end before a start, a
  blank name or an over-long name in place with the exact notice, saving nothing.
- **Validation:** `test` — the date-word and notice rules at layer 0; `alt+s` on the project form
  through the pilot.
- **Numeric pass threshold:** all LLR-5705.n thresholds.
- **Acceptance test(s):** AT-5705.
- **Negative control:** silently drop a refused stage date or name and save the rest; the form
  dismisses and the board changes → TC-6326 RED (a refused date) / TC-6328, AT-5705 RED (a
  refused name; E4 ruling: TC-6326 cannot see it).

### HLR-5706 — saving the form writes the stages and clears orphans
- **Traceability:** US-5701 · commission incG1 · I-G1-1 · R-E1-3.
- **Statement:** The system shall write a new project's or an existing project's stages from
  the form on `alt+s`, preserve existing ids across a rename and mint unique ids for new
  stages, stamp a stage's `closed` day when its state becomes `done` and clear it when the
  state leaves `done`, clear the stage of every task of the project whose stage id names no
  saved stage, discard all stage edits on cancel, and push no undo entry.
- **Validation:** `test` — the board file, tasks' stages and the undo stack through the pilot.
- **Numeric pass threshold:** all LLR-5706.n thresholds.
- **Acceptance test(s):** AT-5706.
- **Negative control:** leave the deleted stage's id on its tasks, or mint a new id on rename;
  a task keeps a dropped stage or loses a kept one → TC-6330 RED.

### HLR-5707 — a failed project save rolls back (R-E5-1 pattern)
- **Traceability:** US-5701 · commission "Rules every increment carries" · R-E5-1 · LLR-5655.6.
- **Statement:** The system shall catch an `OSError` (`PermissionError` included) on the new
  project and on the project edit save, restore the board in memory and the undo stack as they
  were before the save, show the warning notice `Could not save the board: <reason>` with markup
  off, and never raise out of the handler.
- **Validation:** `test` — `Board.save`/`Board.add_project` monkeypatched to raise
  `PermissionError`; the board file, memory, undo stack and notices through the pilot.
- **Numeric pass threshold:** all LLR-5707.n thresholds.
- **Acceptance test(s):** AT-5707.
- **Negative control:** drop the rollback on the edit path: the new stages, project fields and
  cleared task stages stay in memory after the failed write → TC-6334 RED.

### HLR-5708 — keys, Windows-first delivery and the unchanged modal laws
- **Traceability:** US-5701 · commission "Windows first" · HLR-2407 · LLR-2407.1 · LLR-001.4.
- **Statement:** The system shall deliver the stage editor's `alt+n` / `alt+x` on Windows
  Terminal and the plain `n` / `x` fallback in the stage list, keep a plain letter typed in a
  field as text, take no typed text into a stage field while no stage exists (LLR-5708.5), keep the shipped keys, key line, button inventory and tab order unchanged, and
  bind no main-screen key for stages.
- **Validation:** `test` — the pilot with the terminal key names, the key seat and the modal
  inventory laws; Textual 8.2.8 source evidence recorded in §7.
- **Numeric pass threshold:** all LLR-5708.n thresholds.
- **Acceptance test(s):** AT-5708.
- **Negative control:** put the stage keys in `KEYMAP` or change the project key line: the key
  seat or `examples.json` `project_key_line` differs → TC-6336 / TC-6337 RED.

### HLR-5709 — no other surface changed and no other board written
- **Traceability:** US-5701 · commission incG1 · LLR-001.4 · LLR-403.1.
- **Statement:** The system shall draw stages on no view but the gantt (every other view
  renders identically with and without stages; the gantt draws incG3's stage gantt for a
  staged project and the shipped gantt byte for byte for a board with no stages), keep the
  project form's 62-column box and `.modal-grid` geometry unchanged, and write only the open
  board's file when opening or saving the form. *(Amended by R-E5-1, E5-G1-1: incG3 owns the
  gantt's stage drawing, LLR-5721.4.)*
- **Validation:** `test` — rendered frames with and without stages; the modal geometry; the
  bytes and folders of every other board through the pilot.
- **Numeric pass threshold:** all LLR-5709.n thresholds.
- **Acceptance test(s):** AT-5709.
- **Negative control:** mount the stage widgets inside `.modal-grid`, paint a stage name on the
  kanban, or draw the bare board's gantt by anything but the shipped `render_gantt`: the grid
  heights or the frame bytes change → TC-6338 / TC-6339 RED.

### HLR-5710 — the people directory's email (R-E1-1)
- **Traceability:** US-5702 · R-E1-1 · HLR-2501 · LLR-2501.1 · HLR-2504 · LLR-2504.3.
- **Statement:** The system shall store an optional email on each person of the people
  directory, show it as given in the `@` people form, and never send it or write it to a board
  file or team sync.
- **Validation:** `test` — `people.Directory` load/add/edit at layer 0 and `PersonForm` plus the
  people directory through the pilot; `team_sync` and board-file bytes inspected.
- **Numeric pass threshold:** all LLR-5710.n thresholds.
- **Acceptance test(s):** AT-5710.
- **Negative control:** write the email into `team.json` or a board file, or refuse/drop a
  non-address value: a board/team file holds the email or the person's email is lost instead
  of kept → TC-6507 / TC-6505 RED.

## 4. Low-level requirements

### 4.1 The stored shape and the readers (HLR-5701)

- **LLR-5701.1 — Event.** When a project with stages is saved, the system shall write its
  `"stages"` list of normalised stage objects (keys `id`, `name`, `start`, `end`, `state`,
  `closed`, in that order) under the project's `stages` key only when non-empty, writing no
  `"stages"` key for a project with no stages.
  - Threshold: the three-stage project writes `stored_shape.with_stages`; a project with no
    stages writes `stored_shape.without_stages` (no `"stages"` key); a board file with no stages
    loads and saves byte-identical; 3/3 (`examples.json` `stored_shape`).
  - *NC:* always write `"stages": []` → the no-stage project gains the key: RED. (TC-6301)
- **LLR-5701.2 — Event.** When a task with a stage is saved, the system shall write its stage
  id as a string under the task's `stage` key only when it has one, writing no `"stage"` key for
  a task with no stage.
  - Threshold: a task with stage `s3` writes `stored_shape.task_with_stage`; a task with no
    stage writes `stored_shape.task_without_stage`; a board with no stage keys loads and saves
    byte-identical; 3/3.
  - *NC:* always write `"stage": null` → the stage-less task gains the key: RED. (TC-6302)
- **LLR-5701.3 — Ubiquitous.** The system shall read a project's stages through
  `models.project_stages(project)` as a tuple of normalised `Stage` values (each carrying its
  `closed` day) in stored order with duplicate ids removed (first kept), returning `()` when
  the project is in the readers' rejection set (`None`, `str`, `int`, `float`, `bool`, `list`,
  `tuple`, `dict`) or holds no readable value, and reading any other object's `stages`
  attribute, else a legacy `extra["stages"]` value only when the attribute is absent, never
  when the field is present and empty.
  - Threshold: `examples.json` `project_stages_read`: `with_stages` → the three named stages
    (`stored_shape.with_stages`); `none` (`project_stages(None)`), `dict` (`{}`) and `int` (`7`)
    → `()`; `legacy_no_attribute` (an object outside the rejection set with no `stages`
    attribute and `extra["stages"]` holding the three stages) → the three;
    `field_empty_legacy_present` (`stages` empty, legacy `extra["stages"]` non-empty) → `()`;
    6/6.
  - *NC:* return the stored dicts as-is (unnormalised), resurrect `extra["stages"]` when the
    field is present and empty, or reject every object that is not a `Project` → the result
    differs from `stored_shape.with_stages`, yields stages from the legacy seat, or
    `legacy_no_attribute` reads `()`: RED. (TC-6303)
- **LLR-5701.4 — Ubiquitous.** The system shall read a task's stage through
  `models.task_stage(project, task)` as a usable stage id or `None` — `None` when the task is
  in the readers' rejection set (`None`, `str`, `int`, `float`, `bool`, `list`, `tuple`,
  `dict`), has no stage, its stored value is not a usable id, or (when `project` is not `None`)
  the id names no stage of that project; any other object's `stage` attribute is read, else a
  legacy `extra["stage"]` value only when the attribute is absent, never when the field is
  present and `None`.
  - Threshold: `task_stage` `valid` (`s1`), `cleaned` (`s1`), `no_stage` (`null`), `non_task`
    (`null` four times), `unknown.with_project` (`null`) and `unknown.without_project` (`ghost`
    with `project` `None`), `legacy_extra.no_attribute` (`s1`) and
    `legacy_extra.none_attribute` (`null`); 8/8 (`examples.json` `task_stage`).
  - *NC:* ignore project membership → `unknown.with_project` returns `ghost`; resurrect the
    legacy extra when the field is present and `None` → returns `s1`; or reject every object
    that is not a `Task` → `legacy_extra.no_attribute` returns `null`: RED. (TC-6304)
- **LLR-5701.5 — If a new project entry comes from a teammate's `team.json`, then the system
  shall read its stages through the same loading rule (`Project.from_dict`), giving the synced
  project its normalised stages.**
  - Threshold: a `team.json` project `{"id": "p1", "name": "Shared", "stages": [{"id": "s1",
    "name": "Diseño", "start": "dec 1"}, {"id": "s1", "name": "Dup"}, 7]}` new to the board →
    stages `s1` `Diseño` with `start` `null` (the unreadable date), `closed` `null`, and no
    duplicate; a synced entry with hostile `"stages": 7` → `()`; 2/2.
  - *NC:* copy the synced stages raw → `Diseño` or the duplicate `Dup` survives: RED. (TC-6305)
- **LLR-5701.6 — State.** While an existing project on the board has stages, the system shall
  keep those stages unchanged when a teammate's `team.json` entry for the same project is
  applied.
  - Threshold: an existing project holding the three stages against a `team.json` entry holding
    one different stage keeps the three; 1/1.
  - *NC:* overwrite the existing project's stages with the synced stages → the count becomes 1:
    RED. (TC-6306)
- **LLR-5701.7 — If a stored stage's `closed` is read, then the system shall keep a string
  that reads as an ISO date in canonical `YYYY-MM-DD` form only when the stage's state is
  `done`, and read any other value or a state other than `done` as `null` (R-E1-3).**
  - Threshold: `examples.json` `stage_closed`: `read_done` (`2026-12-01`); `read_bad`
    (`"2026-1-5"` → `null`); `read_not_done` (state `active` holding `2026-12-01` → `null`);
    3/3.
  - *NC:* keep `closed` for a non-`done` stage or accept an unparseable date as text →
    `read_not_done` or `read_bad` is not `null`: RED. (TC-6340)
- **LLR-5701.8 — Event.** When a task whose `Task.stage` field holds a stage id of its project
  is saved and the board is loaded again, the system shall read that id through
  `models.task_stage(project, task)` both before and after the save, the field being the one
  store (R-E3-2) and a raw `extra["stage"]` never being written.
  - Threshold: `examples.json` `task_stage.field_writer`: a task built with the field (`stage`
    `s3`, `extra` holding only `people`) reads `before` `s3`, writes `stored` (the `"stage"` key
    beside `people`) and reads `after_reload` `s3`; `task_stage.extra_writer`: a task whose field
    is `None` and whose `extra["stage"]` is `s3` reads `before` `null`, writes `stored` with no
    `"stage"` key and reads `after_reload` `null`; 6/6.
  - *NC:* serialise the raw `extra["stage"]` or read it while the field is present → the
    `extra_writer` record holds `"stage"` or reads `s3`: RED. (TC-6508)
- **LLR-5701.9 — Ubiquitous.** The system shall append `Project.stages` and `Task.stage` after
  every existing dataclass field (after `id`), so a shipped positional `Project` or `Task` call
  keeps binding its arguments to the same fields and reads no stage.
  - Threshold: `examples.json` `fields`: the last `Task` field is `task_proposed_last` (`stage`,
    after `task_shipped_last` `id`); the last `Project` field is `project_proposed_last`
    (`stages`, after `project_shipped_last` `id`); `positional_probe` (`Task("multi", None,
    "Backlog", "high")`) reads priority `high` and stage `null`; a positional `Project("Portal",
    "violet")` reads stages `project_positional_stages` (`[]`); 4/4.
  - *NC:* place `stage` right after `phase` → the fourth positional field becomes
    `fields.nc_after_phase_fourth` (`stage`), the probe reads stage `high` and priority
    `normal`: RED. (TC-6509)

### 4.2 Hostile stored stages (HLR-5702)

- **LLR-5702.1 — If a project's stored `stages` value is not a list, then the system shall read
  the project as holding no stages, never raising.**
  - Threshold: `"s1"`, `{"id": "s1", "name": "A"}`, `7`, `true` and `null` each read `()`
    (`examples.json` `hostile.not_list`); 5/5.
  - *NC:* iterate the value as a list → `"s1"` yields characters or raises: RED. (TC-6307)
- **LLR-5702.2 — If a stored stages list holds a non-object entry, then the system shall ignore
  that entry and keep the object entries.**
  - Threshold: `hostile.non_objects.raw` (`"s1"`, `7`, `null`, `["s1"]` among two stage objects)
    → `hostile.non_objects.stages` (`s1` `A`, `s2` `B`); 1/1.
  - *NC:* flatten a nested list or read a scalar as a stage → more than 2 stages or a raise:
    RED. (TC-6308)
- **LLR-5702.3 — If a stored stage's `id` is not a usable stage id, then the system shall ignore
  that stage.**
  - Threshold: `examples.json` `hostile.bad_ids`: `7`, `""`, `"   "`, `"s 1"` and `"a"`×65
    each read `null` (ignored), `"a"`×64 reads that id (`stage_id_max`), `" s\x0701 "` reads
    `s01` (controls removed, trimmed) and `"s2"` reads `s2`; 8/8.
  - *NC:* accept a 65-character id or an id with an inner space → a stage is returned: RED.
    (TC-6309)
- **LLR-5702.4 — If two stored stages share an id, then the system shall keep the first and
  drop the later.**
  - Threshold: `hostile.duplicates.raw` → `hostile.duplicates.stages` (`s1` `First`, `s2`
    `Third`); 1/1.
  - *NC:* keep the last occurrence → `s1` reads `Second` and the order changes: RED. (TC-6310)
- **LLR-5702.5 — If a stored stages list holds more than 32 valid stages (or thousands of
  entries), then the system shall read it totally, keeping the first 32 valid stages in stored
  order and never raising.**
  - Threshold: 5,000 entries `s0 … s4999` → `hostile.count.stages` (32 entries, `s0 … s31`,
    `hostile.count.len`); 33 entries → `hostile.thirty_three.len` = 32 with last id `s31`; 2/2
    (`examples.json` `stages_max`).
  - *NC:* keep every valid entry → 33 or 5,000 stages returned: RED. (TC-6311)
- **LLR-5702.6 — If a stored stage's `name` holds control characters or is very long, or is
  missing, not a string or blank, then the system shall clean it — control characters removed,
  whitespace runs collapsed, outer whitespace trimmed, cut to 80 characters, blank reading as
  `Untitled`.**
  - Threshold: `examples.json` `hostile.names`: 100,000 `a` → 80 `a`; `"   "`, `null` and `7` →
    `Untitled`; `"  Diseño\n  rápido  "` → `Diseño rápido`; `"word "×30` → the 80-character
    trimmed result in `hostile.names[5]`; `hostile.controls.stage.name` → `Diseño rapido`; 7/7.
  - *NC:* keep the control bytes or truncate to 81/100,000 characters → the name differs from
    `hostile.names`: RED. (TC-6312)
- **LLR-5702.7 — If a stored stage's `start` or `end` is read, then the system shall keep a
  string that reads as an ISO date in canonical `YYYY-MM-DD` form and read any other value as
  `null`.**
  - Threshold: `examples.json` `hostile.dates`: `"2026-12-01"` and `"2026-12-01\x07"` →
    `2026-12-01`; `"20261201"` and `"2026-W49-2"` → `2026-12-01`; `"2026-1-5"`,
    `"2026-02-30"`, `7`, `null` and `""` → `null`; 9/9.
  - *NC:* keep the stored spelling or accept an unparseable date as text → `"20261201"` or
    `"2026-1-5"` survives: RED. (TC-6313)
- **LLR-5702.8 — If a stored stage's start and end both read as dates and the end is before the
  start, then the system shall read the end as `null` and keep the start.**
  - Threshold: `hostile.end_before_start`: the reversed pair reads `start` `2026-12-11`, `end`
    `null`; the same day keeps both dates; an end without a start keeps the end; 3/3.
  - *NC:* keep the reversed end or drop the stage → the stage differs from `end_before_start`:
    RED. (TC-6314)
- **LLR-5702.9 — If a stored stage's `state` is anything other than exactly `planned`, `active`
  or `done`, then the system shall read its state as `planned`.**
  - Threshold: `examples.json` `hostile.states`: the three names keep themselves; `PLANNED`,
    `blocked`, `""`, `7`, `null` and `" done "` all read `planned`; 9/9.
  - *NC:* keep an unknown state or fold case/space → `" done "` or `PLANNED` reads `done`: RED.
    (TC-6315)

### 4.3 A task's stage (HLR-5703)

- **LLR-5703.1 — Ubiquitous.** The system shall read a task's stage totally: `None` for no
  task, a value in the readers' rejection set or a task with no stage; `None` for a stored value that is not a
  usable id; a valid id is returned; a legacy `extra["stage"]` is read only when the task's
  `stage` attribute is absent.
  - Threshold: `task_stage.no_stage` (`null`), `task_stage.non_task` (four `null`),
    `task_stage.valid` (`s1`), `task_stage.legacy_extra.no_attribute` (`s1`) and
    `legacy_extra.none_attribute` (`null`); 5/5 (`examples.json` `task_stage`).
  - *NC:* read the legacy extra when the field is present and `None` → returns `s1`: RED.
    (TC-6316)
- **LLR-5703.2 — If a task's stored stage value is read, then the system shall clean it as a
  stage id — control characters removed and outer whitespace trimmed — returning `None` when
  it is not a string, blank, holds whitespace inside or is longer than 64 characters.**
  - Threshold: `examples.json` `task_stage.cleaned` (`" s1\x07 "` → `s1`); `task_stage.hostile`:
    `7`, `null`, `""`, `"   "`, `"a"`×65, `"s 1"` and `" s\x07u n "` each read `null`, `"s01"`
    reads `s01` and `"a"`×64 reads that id; 10/10 (`stage_id_max`).
  - *NC:* keep the control byte or accept an inner space/65 characters → the id differs from
    `task_stage.hostile`: RED. (TC-6317)
- **LLR-5703.3 — If a task's stage id names no stage of its project, then the system shall read
  it as no stage and leave the board file's bytes unchanged on load and save.**
  - Threshold: `task_stage.unknown`: stored id `ghost` against the project's stages → `null`
    with `project` supplied, `ghost` with `project` `None`; a board holding `"stage": "ghost"`
    loads, reads `None` and saves byte-identical (until the project's stages are saved,
    LLR-5706.2); 2/2.
  - *NC:* return the stored id regardless of the project's stages → `ghost` is read: RED.
    (TC-6318)

### 4.4 The stage editor in the project form (HLR-5704)

- **LLR-5704.1 — Event.** When the project form opens — for a new project with `p` or for an
  existing one with `P` → `e` — the system shall show the stage editor after the `Linked dates`
  row and before the `Save` / `Cancel` buttons, outside `.modal-grid`: the `Stages` label with
  the exact text `examples.json` `stage_label` (width `stage_label_width`, inside the modal's
  content width `modal_content_width`), the `f-stages` list, and the `f-stage-name`,
  `f-stage-start`, `f-stage-end`, `f-stage-state` fields with the placeholders and options in
  `form.prefill.placeholders` and `form.prefill.state_options` (while the list is empty the
  name field shows the hint of LLR-5708.5 instead, R-E5-2), composing no new button.
  - Threshold: at 118×30, `p` and `P` → `e` both show the label with plain text `stage_label`,
    the five widgets with those ids/placeholders and the three state options, none inside
    `.modal-grid`; the button ids are exactly the shipped Save, Cancel and two calendar
    buttons; 2/2.
  - *NC:* mount a stage widget inside `.modal-grid` or omit a widget → the tree/ids differ:
    RED. (TC-6319)
- **LLR-5704.2 — State.** While the project form is open, the system shall list the project's
  stages in their stored order as rows whose text is the stage name or `(unnamed stage)`, with
  the first row highlighted and the four fields showing that stage's name, start, end (each
  stored `YYYY-MM-DD` text or empty) and state; with no stages the list is empty, no row is
  highlighted and the fields are empty with state `planned` (and disabled, LLR-5708.5); a new
  draft stage shows `(unnamed stage)`.
  - Threshold: `examples.json` `form.prefill`: the three-stage project shows rows
    `Descubrimiento`, `Diseño`, `Integración`, highlight `0`, fields `Descubrimiento`,
    `2026-11-16`, `2026-11-27`, `done`; a new project shows `empty_project`; `row_unnamed`,
    `row_named` and `add_draft.row` match `form.row_unnamed`/`row_named`/`add_draft.row`; 5/5.
  - *NC:* show the stages in reverse order or leave the fields blank when a stage is highlighted
    → the prefill differs from `form.prefill`: RED. (TC-6320)
- **LLR-5704.3 — Event.** When the highlighted row changes, the system shall show the new
  stage's draft values in the four fields, and when a field changes update the highlighted
  stage's draft (its row text following its name) without writing the board until save.
  - Threshold: the three-stage project highlighted row 0, `tab` to the list, move to row 1 →
    fields `Diseño`, `2026-11-30`, `2026-12-11`, `active`; type in `f-stage-name` `Diseño 2` →
    row 1 text `Diseño 2` and the board file's bytes unchanged; return to row 0 and back → the
    typed name and dates are still in the draft; 3/3.
  - *NC:* reload the fields from the board on every change or never update the draft → the
    typed name is lost or the row text stays old: RED. (TC-6321)
- **LLR-5704.4 — Event.** When `alt+n` is pressed anywhere in the project form or `n` is pressed
  while `#f-stages` has focus, the system shall append a new draft stage with a fresh id (8
  lowercase hex characters matching `examples.json` `new_id.pattern`, `new_id.length`, not held
  by another draft), blank name and dates and state `planned`, highlight it, show it in the
  fields and focus `#f-stage-name`; a plain `n` typed in an input stays text.
  - Threshold: on the three-stage project, `alt+n` → list has 4 rows, highlight 3, row
    `add_draft.row`, fields `""`, `""`, `""`, `planned`, focus `#f-stage-name`, the new id
    matches `new_id.pattern`/`length` and differs from `s1`, `s2`, `s3`; `n` with the list
    focused adds a second draft; typing `n` in `#f-stage-name` inserts `n` and adds no row; 4/4.
  - *NC:* leave `alt+n` unbound, or let plain `n` in an input add a stage → no stage is added or
    the typed text is stolen: RED. (TC-6322)
- **LLR-5704.5 — If `alt+n` (or `n` in the list) is pressed while the draft already holds 32
  stages, then the system shall add nothing, keep the 32 stages, and show the warning notice
  `Too many stages — a project takes at most 32.` with markup off.**
  - Threshold: a draft of `examples.json` `form.too_many.draft_count` (32) stages, `alt+n` →
    count stays `after_add_count` (32), highlight and fields unchanged, one warning notice
    `form.too_many.notice`; a 31-stage draft adds the 32nd; 2/2 (`stages_max`).
  - *NC:* allow the 33rd stage or drop the notice → 33 stages or no notice: RED. (TC-6323)
- **LLR-5704.6 — Event.** When `alt+x` is pressed anywhere in the project form or `x` is pressed
  while `#f-stages` has focus, the system shall remove the highlighted draft stage from the
  draft, highlight the next row (else the previous, else none), reload the fields from it and
  do nothing when no row is highlighted, leaving the board file unchanged until save and a
  plain `x` typed in an input stays text.
  - Threshold: the three-stage project, highlight row 1, `alt+x` → rows `Descubrimiento`,
    `Integración`, highlight row 1 (`Integración`) and fields `Integración`, `2026-12-07`,
    `2026-12-23`, `planned`; deleting the last remaining draft leaves the list empty, no
    highlight, empty fields, state `planned`; `alt+x` with an empty list changes nothing; `x`
    with the list focused deletes, `x` typed in `#f-stage-name` inserts `x`; board bytes
    unchanged throughout; 5/5.
  - *NC:* let `x` in an input delete a stage or delete the wrong row → the wrong draft is gone
    or typed text is lost: RED. (TC-6324)
- **LLR-5704.7 — Ubiquitous.** The system shall build every `#f-stages` row and the `Stages`
  label as a `rich.text.Text` assembled from plain pieces (`Option(Text(row))`, no markup
  parser), so a stage name holding markup is shown literally and carries no style, link or click
  action.
  - Threshold: `examples.json` `form.hostile_rows`: stage names `[b]x[/b]`,
    `[@click=app.quit]x[/]` and `[link=https://example.com]x[/link]` each show a row whose plain
    text is `row_plain` (the name exactly) with `row_spans` (0) spans, and a click on the row runs
    no action; the `Stages` label's plain text is `stage_label`; 4/4.
  - *NC:* hand the row text to `Option(str)` or the markup parser → the row reads
    `markup_plain` (`x`) with `markup_spans` (1) span: RED. (TC-6510)
- **LLR-5704.8 — State.** While the project form is open — new (`p`) or edit (`P` → `e`), at
  any terminal size — the system shall keep every row of the form at its readable height:
  each `Horizontal` row of `#modal-box` (Team, Linked dates, the stage fields, the buttons) at
  least as tall as its tallest child (that child's outer height plus its vertical margin) and
  each `.modal-grid` cell at `grid_heights`, the form scrolling as a whole (`#modal-box`, its
  key line docked) so the stage editor never squashes a shipped row. *(Added at the batch end
  by R-BE-1, F-CAP-1: the stage editor made the form taller than the screen, and the Team and
  Linked dates rows, at Textual's default `height: 1fr`, shrank to 1 cell at 196×62.)*
  - Threshold: at 196×62, 194×29 and 118×30, on `p` and on `P` → `e` of a project holding
    `stages_max` stages (`#f-stages` at its bounded height): no `Horizontal` row of
    `#modal-box` is shorter than its tallest child; the `.modal-grid` children's heights equal
    `grid_heights`; `#f-team` and `#f-date-links`, each scrolled into view, paint the label of
    their chosen value (`Board` and the default rule on `p`, the project's country and
    `together` on the edit); 3 sizes × 2 forms = 6/6.
  - *NC:* leave the Team or the Linked dates row at the default `height: 1fr` → with the stage
    editor the row is 1 cell high and its select paints only its top border: RED. (TC-6515)

### 4.5 Dates, state and names (HLR-5705)

- **LLR-5705.1 — Event.** When the project form reads a stage's start or end, the system shall
  read its text only through `dates.read_date_word(word, today)`, store the resolved date as
  `YYYY-MM-DD` and an empty or spaces-only field as `null`, with no second date parser.
  - Threshold: `examples.json` `date_words`: `fri` → `2026-12-18`, `+3d` → `2026-12-20`,
    `dec 11` → `2027-12-11`, `eom` → `2026-12-31`, `jan 11` → `2027-01-11`, `today` →
    `2026-12-17`, `2026-12-01` → `2026-12-01`; a stage saved with `start` `2026-12-01` and
    `end` `2026-12-11` holds `form.saved_stage`; a blank field saves `null`; 9/9.
  - *NC:* accept a word outside `read_date_word` or parse only ISO strings → `fri` is refused
    or not resolved: RED. (TC-6325)
- **LLR-5705.2 — If `dates.read_date_word` raises `DateWordError` for a stage's start or end
  text, then the system shall keep the project form open, save nothing, highlight that stage,
  focus the offending field, and show the exact notice
  `dates.refusal_notice("stage start" | "stage end", text)` with markup off.**
  - Threshold: `examples.json` `date_refusals`: `start_banana` (`banana` in `f-stage-start`),
    `end_banana` (`banana` in `f-stage-end`), `start_ime` (`mañana`), `start_control` (`fri\x07`)
    and `start_long` (100,000 `a`); in each the form stays open, the offending stage is
    highlighted and its field focused, the board file's bytes are unchanged, and one warning
    notice has the exact text; 5/5.
  - *NC:* save the stage with the bad date dropped, or show a hand-written notice → the form
    dismisses or the text differs from `date_refusals`: RED. (TC-6326)
- **LLR-5705.3 — If a stage's end resolves before its start (both present), then the system
  shall keep the project form open, save nothing, highlight that stage, focus `#f-stage-end`,
  and show the warning notice `A stage cannot end before it starts.` with markup off, while
  accepting the same day and either date alone.**
  - Threshold: `examples.json` `form.refusals.end_before_start` (`A stage cannot end before it
    starts.`); start `2026-12-11` end `2026-12-01` → form stays open, notice, `#f-stage-end`
    focused, board unchanged; `hostile.end_before_start.same_day` (`2026-12-11` to
    `2026-12-11`) saves both; `end_only` saves the end with `start` `null`; 3/3.
  - *NC:* accept the reversed pair or refuse the same-day stage → the form saves or refuses:
    RED. (TC-6327)
- **LLR-5705.4 — If a stage draft's name is blank after cleaning or longer than 80 characters,
  then the system shall keep the project form open, save nothing, highlight that stage, focus
  `#f-stage-name`, and show the exact notice `A stage needs a name.` or `A stage name takes at
  most 80 characters.` with markup off, cleaning a typed name by removing control characters
  with `models.strip_controls`, collapsing whitespace runs to one space and trimming outer
  whitespace before checking.**
  - Threshold: `examples.json` `form.refusals.no_name` for `"   "`; `name_too_long` for
    `"a"`×`stage_name_max+1` (81); a name of exactly `stage_name_max` (80) is accepted; a typed
    `Dise\xf1o\x07  r\x00apido\n` saves `Diseño rapido` (`hostile.controls.stage.name`); in each
    refusal the form stays open, the stage is highlighted, `#f-stage-name` focused, the board
    file unchanged; 4/4.
  - *NC:* save a blank or 81-character name, or count the raw text before collapsing whitespace
    → the form dismisses or the wrong text is refused: RED. (TC-6328)

### 4.6 Saving the form (HLR-5706)

- **LLR-5706.1 — Event.** When `alt+s` saves a new project with a valid stage editor, the
  system shall create the project with the draft's stages as its `stages` payload in list order
  (normalised names, resolved ISO dates or `null`, states, `closed` set to TODAY when the
  state is `done` else `null`, minted new ids) — the form result always carrying the
  `"stages"` list (`[]` when the draft is empty) and the board file writing the `"stages"` key
  only when the list is non-empty — close the form, save the board and push no undo entry.
  - Threshold: `p` with two stages added (`Diseño`, `2026-12-01`, `2026-12-11`, `active`; and a
    second) saved → the board file's project holds `form.saved_payload` (including its `closed`
    values and ids matching `examples.json` `new_id.pattern`); a new project saved with no
    stages holds no `"stages"` key (`stored_shape.without_stages`, `form.empty_payload`); the
    undo stack is unchanged; 3/3.
  - *NC:* drop `stages` from the form result or write `"stages": []` in the board file → the
    file lacks the stages or gains an empty key: RED. (TC-6329)
- **LLR-5706.2 — Event.** When `alt+s` saves an existing project, the system shall replace the
  project's stages with the draft's stages (existing ids preserved on rename, order as listed,
  each stage's `closed` stamped or cleared per LLR-5706.5), keep every other project field
  unchanged, and clear the stage of every task of that project whose stage id names no stage
  in the saved list while keeping the stage of tasks whose id is still present and of
  stage-less tasks `None`, saving the board and pushing no undo entry.
  - Threshold: a project with the three stages edited to remove `s2` and add none → `examples.json`
    `form.orphan`: task `t1` (`s2`) loses its stage, `t2` (`s3`) keeps it, `t3` (`s9`, already
    unknown) loses it and `t4` (`None`) stays `None`; the renamed stage keeps its id and its
    `closed` (`saved_payload`); the project's name, color, status, pinned, dates, `date_links`
    and `country` are unchanged; the undo stack is unchanged; 3/3.
  - *NC:* leave the removed stage's id on its tasks or mint a new id on rename → `t1` keeps
    `s2` or `t2` loses `s3`: RED. (TC-6330)
- **LLR-5706.3 — Event.** When the project form is cancelled (`escape` or Cancel), the system
  shall dismiss it without changing the project's fields or stages, any task's stage, the board
  file's bytes or the undo stack.
  - Threshold: edit a three-stage project, add a stage, rename one, delete one, press `escape`
    → board file bytes unchanged, stages unchanged, tasks' stages unchanged, undo stack
    unchanged; the same with Cancel; a new project typed with a stage then cancelled adds no
    project; 3/3.
  - *NC:* apply the stage draft on cancel → the file or the project's stages change: RED.
    (TC-6331)
- **LLR-5706.4 — Event.** When a stage is saved, the system shall keep the stored id of every
  draft that already existed (so a rename keeps its tasks) and give each new draft a fresh id of
  8 lowercase hex characters matching `examples.json` `new_id.pattern` not held by any other
  stage of the project.
  - Threshold: renaming `s2` `Diseño` → `Diseño 2` leaves `s2` on the saved stage and its tasks
    keep `s2`; a new stage gets an id of `new_id.length` matching `new_id.pattern` different
    from `s1`, `s2`, `s3`; adding two stages gives two different ids; a project whose stored
    stages already hold a 64-character id keeps it (`stage_id_max`); 4/4.
  - *NC:* mint a new id on every save of an existing stage or reuse an existing id for a new
    stage → a task loses its stage or two stages share an id: RED. (TC-6332)
- **LLR-5706.5 — Event.** When the project form saves a stage, the system shall set its
  `closed` day to TODAY's ISO date when its state becomes `done` from another state, keep its
  stored `closed` day while its state stays `done`, and clear `closed` to `null` when its state
  is not `done` (R-E1-3).
  - Threshold: `examples.json` `stage_closed.editor`: `becomes_done` (`2026-12-17`),
    `leaves_done` (`null`), `stays_done` (`2026-11-27`), `new_done` (`2026-12-17`) and
    `new_planned` (`null`); the saved stage records hold those values; 5/5.
  - *NC:* keep `closed` after the state leaves `done` or stamp a new date on a stage already
    `done` → `leaves_done` or `stays_done` differs: RED. (TC-6501)
- **LLR-5706.6 — Event.** When `alt+s` saves an existing project whose stage draft is empty,
  the system shall send `"stages": []` in the form result and apply it through
  `models.apply_project_stages`, removing every stage of the project and clearing the stage of
  every task of the project, the board file then holding no `"stages"` key for it.
  - Threshold: `examples.json` `form.clear_all`: the three-stage project with tasks staged
    `s2`/`s3`/`s9`/none, every draft deleted, `alt+s` → the form result carries `payload`
    (`{"stages": []}`), `models.project_stages(project)` is `()`, the board file's project
    record matches `stored_project` (no `"stages"` key), the tasks read `after` (all `null`), and
    the undo stack is unchanged; 4/4.
  - *NC:* omit the `"stages"` key when the draft is empty and apply stages only when the key is
    present → the three stages and `t2`'s `s3` stay in memory and on disk: RED. (TC-6511)

### 4.7 Save failure (HLR-5707)

- **LLR-5707.1 — If the board save fails (`OSError`, `PermissionError` included) when a new
  project's form result is applied, then the system shall remove that project from the board in
  memory, leave the tasks, the board file's bytes and the undo stack as they were, show the
  warning notice `Could not save the board: <reason>` with markup off (title `Project`), and
  never raise.**
  - Threshold: `p`, name `App móvil`, one stage, `alt+s` with `Board.save`/`Board.add_project`
    raising `PermissionError(13, "Permission denied")` → `App móvil` is not in `board.projects`,
    board file bytes and undo stack unchanged, one warning notice
    `examples.json` `messages.save_failed`, no traceback; 1/1.
  - *NC:* leave the project appended when `add_project` raises → the project stays in memory:
    RED. (TC-6333)
- **LLR-5707.2 — If the board save fails on a project edit (`OSError`, `PermissionError`
  included), then the system shall restore the project's fields, its `date_links` and `country`
  extras, its stages and every task's stage to their values before the save, keep the project
  picker open with the project unchanged, leave the board file's bytes and the undo stack as
  they were, show the warning notice `Could not save the board: <reason>` with markup off
  (title `Project`), and never raise.**
  - Threshold: `P` → `e`, rename the project and `s2`, delete `s2` (so `t1` would lose its
    stage), `alt+s` with `Board.save` raising `PermissionError(13, "Permission denied")` → the
    project's name, stages and its tasks' stages read as before (including `t1`'s `s2`), picker
    stays open listing the project unchanged, board file bytes and undo stack unchanged, one
    warning notice `messages.save_failed`, no traceback; 1/1.
  - *NC:* apply the stages and clear tasks before saving without rollback → the renamed project,
    new stages or `t1`'s cleared stage stay in memory: RED. (TC-6334)

### 4.8 Keys, Windows-first delivery and modal laws (HLR-5708)

- **LLR-5708.1 — Event.** When `alt+n` or `alt+x` is delivered to the project form (including
  the ESC-prefixed `n`/`x` a terminal sends for `alt+<letter>`) or when plain `n` or `x` is
  pressed while `#f-stages` has focus, the system shall run the add / delete stage actions of
  LLR-5704.4 and LLR-5704.6 and keep a plain `n` or `x` typed in any input as text.
  - Threshold: in the project form, `alt+n` (posted as the terminal delivers it) adds a draft
    and `alt+x` removes it; `n` and `x` with `#f-stages` focused do the same; `n` and `x` in
    `#f-stage-name`, `#f-stage-start`, `#f-stage-end` and `#f-name` insert their characters and
    change no stage; 4/4.
  - *NC:* omit the `alt+n` binding or let a plain `n` binding fire while an input has focus →
    no stage is added or the typed text is stolen: RED. (TC-6335)
- **LLR-5708.2 — State.** While the project form is open, the system shall keep the shipped
  keys and key line (`p` opens the new form, `P` → `e` opens the edit form, `alt+s` saves,
  `escape` cancels, `alt+t`/`alt+d` keep opening the start/due calendars), its shipped widget
  ids and their relative order, the stage editor tab order after the `Linked dates` row and
  before the `Save` / `Cancel` buttons, and the key line equal to `examples.json`
  `project_key_line`.
  - Threshold: at 118×30 and 80×24 the project dialog's key line equals `project_key_line`;
    the shipped widget ids (`f-name`, `f-color`, `f-status`, `f-pinned`, `f-start`, `f-due`,
    `f-team`, `f-date-links`, Save, Cancel, two calendar buttons) are present in their shipped
    relative order; `tab` from `#f-date-links` reaches `#f-stages` before Save; `p`, `P` → `e`,
    `alt+s`, `escape`, `alt+t`, `alt+d` still act; 4/4.
  - *NC:* change a word in the key line or move the stage widgets before `#f-name` → the key
    line differs from `project_key_line` or the tab order changes: RED. (TC-6336)
- **LLR-5708.3 — Ubiquitous.** The system shall bind the stage keys only on the project form
  (`alt+n` and `alt+x` priority; plain `n`/`x` acting only while `#f-stages` has focus), show
  their keys on the `Stages` label (`examples.json` `stage_label`), add no main-screen key or
  `KEYMAP` row, and add no button or key-line word.
  - Threshold: `ProjectModal.BINDINGS` holds `alt+n` → `stage_add` and `alt+x` → `stage_delete`
    with priority; `KEYMAP` has no row whose action names stages; the `Stages` label text
    contains `alt+n add` and `alt+x delete`; the button set equals the shipped one; 4/4.
  - *NC:* add a stage row to `KEYMAP` or a stage button → the key seat or the modal inventory
    changes: RED. (TC-6337)
- **LLR-5708.4 — Event.** When an input of the project form changes, the system shall update
  the highlighted stage's draft only for `#f-stage-name`, `#f-stage-start` and `#f-stage-end`
  while the shipped `DatePickerMixin.on_input_changed` keeps rewriting the `#f-start`/`#f-due`
  key-line echo exactly once per change (LLR-5541.2), `ProjectModal.on_input_changed` handling
  the stage inputs alone and never calling `super()`: Textual 8.2.8 runs the handler of each
  class in the MRO (`textual/message_pump.py:743-800`, `incG1/evidence/e3-dispatch-probe.txt`),
  so a delegation would run the echo twice (the shipped rule at `taskboard/modals.py:512-526`).
  - Threshold: typing `fri` in `#f-start` shows the same key-line echo as the shipped project
    dialog, runs the echo handler once and changes no stage draft; typing `Diseño 2` in
    `#f-stage-name` changes the highlighted row's text and leaves the key line's echo state
    unchanged; the shipped project-dialog echo cases TC-5861 and TC-5877 of
    `tests/test_date_echo.py` stay green; 3/3.
  - *NC:* define `ProjectModal.on_input_changed` so the mixin's handler no longer runs, or also
    call `super().on_input_changed(event)` → the `#f-start` echo stays stale or runs twice per
    change: RED. (TC-6512)

- **LLR-5708.5 — State.** While the stage list is empty, the system shall keep
  `#f-stage-name`, `#f-stage-start`, `#f-stage-end` and `#f-stage-state` disabled, with
  `#f-stage-name` showing the exact placeholder hint `alt+n adds a stage` (R-E5-2), move the
  focus to `#f-stages` when the last stage is deleted from inside one of them, and enable the
  four with the shipped placeholders (`form.prefill.placeholders`) once a stage is added, so
  no typed text is ever taken by a stage field with no stage to hold it. *(Added by R-E5-2,
  E5-G1-2.)*
  - Threshold: at 118×30, on a new project (`p`) the four fields are disabled and the name
    placeholder is the hint; a focus call on `#f-stage-name` leaves the focus off the four;
    `tab` from `#f-date-links` reaches `#f-stages` and then `save`; `Obra` typed in `#f-name`
    lands there; `alt+n` (as the terminal sends it) enables the four, restores `stage name`,
    focuses `#f-stage-name`, and `Diseño` typed then is saved as the project's one stage; on
    the three-stage project, `alt+x` ×3 from inside `#f-stage-name` leaves the four disabled,
    the hint shown and the focus on `#f-stages`, where `abc` adds no row, fills no field and
    leaves `#f-name` unchanged; `alt+n` then enables the four with `stage name`; 6/6.
  - *NC:* leave the fields enabled with no stage → a name typed there is accepted and dropped
    on save with no stage and no notice: RED. (TC-6514)

### 4.9 Scope guards (HLR-5709)

- **LLR-5709.1 — State.** While a board holds stages and task stage ids, the system shall draw
  them on no view but the gantt: the kanban, lanes, agenda, presentation and report render
  identically to the same board with every `stages` and `stage` value removed, the gantt draws
  incG3's stage gantt for the staged project (HLR-5721), and the same board with no stages
  draws the shipped gantt byte for byte (LLR-5721.4). *(Amended by R-E5-1, E5-G1-1.)*
  - Threshold: at 118×30 and at 100×30, the rendered kanban, agenda and presentation frames of
    a three-stage board with task stages equal (plain and spans) the frames of the same board
    with those values removed; the staged board's gantt frame equals `views.stage_gantt` on
    `views._stage_scope` and begins `◆ GANTT · STAGES`; the bare board's gantt frame equals
    the shipped `views.render_gantt` (plain and spans) and holds no `◆ GANTT · STAGES`; 4/4.
  - *NC:* paint a stage name on the kanban, agenda or presentation, or draw the bare board's
    gantt by anything but the shipped `render_gantt` → that frame differs: RED. (TC-6338)
- **LLR-5709.2 — Ubiquitous.** The system shall keep the project form's box at 62 columns
  (`examples.json` `project_box_width`), `.modal-grid` children heights equal to
  `grid_heights`, the stage widgets outside `.modal-grid`, and write only the open board's file
  when opening or saving the form, creating no sidecar, backup, quarantine or temp file in any
  board's folder.
  - Threshold: the project form's box outer width is `project_box_width`; `.modal-grid`
    children heights equal `grid_heights`; none of the stage widgets is a child of `.modal-grid`;
    with a three-board registry, opening the form and saving a project with stages changes only
    the open board's bytes while the other boards' bytes, mtimes and folder entries stay
    unchanged, and opening the form alone writes nothing; 4/4.
  - *NC:* place a stage widget inside `.modal-grid` or read/write/quarantine another board →
    the grid heights differ or another board's bytes/folder change: RED. (TC-6339)

### 4.10 The people directory's email (HLR-5710)

- **LLR-5710.1 — Event.** When a person is added or edited, the system shall store their email
  under the `email` key of their `people.json` record (`people.Person` gaining
  `email: str = ""`; the key written only when the email is non-empty, LLR-5710.7) and read it
  on load; a record without an `email` key reads `""`.
  - Threshold: adding `Ana Ruiz` with email `Ana.Ruiz@example.com` writes `email.valid.clean`
    in `people.json`; a `people.json` entry without `email` loads `email.legacy_missing` (`""`);
    2/2 (`examples.json` `email`).
  - *NC:* drop the email on write or refuse a legacy record without it → the stored email is
    empty or the person is skipped: RED. (TC-6502)
- **LLR-5710.2 — If a stored or typed email holds control characters or extra whitespace, then
  the system shall clean it — the shipped `models.strip_controls` applied, every whitespace run
  collapsed to one space and outer whitespace trimmed — and store that text.**
  - Threshold: `email.control.raw` → `email.control.clean` (`ana@example.com`);
    `email.spaces.raw` (`"   "`) → `""`; `email.empty.raw` (`null`) → `""`; 3/3.
  - *NC:* keep the control byte or the line break → the stored email differs from
    `email.control.clean`: RED. (TC-6503)
- **LLR-5710.3 — If an email is longer than `email_max` (120, `examples.json` `email_max`)
  characters, then the system shall cut it to `email_max` characters and trim it again.**
  - Threshold: `email.long.raw` (130 `a`) → `email.long.clean` (120 `a`); 1/1.
  - *NC:* keep the full 130 characters → the stored email is longer than `email_max`: RED.
    (TC-6504)
- **LLR-5710.4 — If an email's shape is not an address, then the system shall keep it as cleaned
  text and show it as given, never refusing or dropping it.**
  - Threshold: `email.shape.raw` (`ana at example`) → stored and shown
    `email.shape.clean` (`ana at example`); 1/1.
  - *NC:* refuse the form or drop the value → the person's email is lost or the form stays
    open: RED. (TC-6505)
- **LLR-5710.5 — State.** While the `@` people form (`modals.PersonForm`) is open, the system
  shall show the person's stored email as given in the labelled `#f-email` field and save the
  typed value with the other fields on `alt+s` / `enter` / Save; editing an existing person
  prefills it with the stored value and reopening shows the saved cleaned value.
  - Threshold: editing `Ana Ruiz` whose email is `email.valid.clean` shows `#f-email` equal to
    it; saving `email.shape.raw` stores `email.shape.clean` and reopening shows that text; 2/2.
  - *NC:* omit `#f-email` or show it empty when a stored email exists → the field's value
    differs from the stored email: RED. (TC-6506)
- **LLR-5710.6 — State.** While the people directory is used, the system shall keep every
  email only in `people.json`: no board file, `team.json` or team sync record holds it and
  nothing is sent anywhere.
  - Threshold: after adding/editing a person with an email, `people.json` holds it while every
    board file's bytes and `team.json` (team sync push output) hold none of its text, and no
    network or clipboard call is made; 2/2.
  - *NC:* carry the email into a board file or the team sync push → `team.json` or a board file
    contains the address: RED. (TC-6507)
- **LLR-5710.7 — Event.** When `people.json` is rewritten by any add or edit, the system shall
  build each person's record with the keys `id`, `name`, `role` and `note` and add the `email`
  key only when that person's email is non-empty, so a legacy record keeps its keys and bytes.
  - Threshold: `examples.json` `email.record`: a legacy person rewritten by an unrelated
    person's add keeps `legacy_keys` (equal to the shipped `shipped_keys`) and its text
    `legacy_text` (equal to the shipped `asdict` text); a person with an email writes
    `with_email`; the shipped exact-record tests (`tests/test_people_directory.py`,
    `tests/test_people_view.py`, `tests/test_people_picker.py`) keep passing; 3/3.
  - *NC:* serialise with `asdict(p)` → the legacy record gains `"email": ""`
    (`email.record.nc_asdict_keys`): RED. (TC-6513)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path`, pressing
real keys (`p`, `P`, `e`, `tab`, `alt+s`, `alt+n`, `alt+x`, `escape`, typed characters); the
suite's `tests/conftest.py` already points `Path.home()` at a temporary folder. The clock is
frozen to `examples.json today` (`2026-12-17`) by replacing `date` in `taskboard.modals` (and
`taskboard.models`/`taskboard.dates` when read) the way the working-day suite freezes `date`.
`alt+n`/`alt+x` are posted as a terminal delivers them (the pilot's `press` with the escaped
key form, as `tests/test_capture_wait_app.py` posts `alt+w`). Stage fields are located by id.

- **AT-5701** — stored shape, round-trip and readers. On a board with no stages, open the app
  and create a project `App móvil` with two stages through `p` → the board file holds
  `form.saved_payload`-shaped stages under `"stages"` (ids matching `new_id.pattern`); a second
  project saved with no stages holds no `"stages"` key; a board file with no stages or task
  stages loaded and saved is byte-identical; a task with stage `s3` writes
  `stored_shape.task_with_stage` and a stage-less task writes `stored_shape.task_without_stage`;
  at layer 0 `models.project_stages` and `models.task_stage` return the `examples.json`
  `stored_shape`/`task_stage` values; a home whose board settings point to a temporary shared
  folder holding `team.json` with a new project carrying stages gives that project the
  normalised stages, while an existing project keeps its own (LLR-5701.5/.6); a task built with
  `Task(..., stage="s3")` reads `s3` through `models.task_stage(project, task)` before and after
  a save and reload, while a task holding only `extra["stage"]` reads none and writes no
  `"stage"` key (`task_stage.field_writer`/`extra_writer`); the last `Task` and `Project`
  fields are `stage` and `stages` and a positional `Task("multi", None, "Backlog", "high")`
  keeps priority `high` (`fields`).
  - Covers HLR-5701, LLR-5701.1, LLR-5701.2, LLR-5701.3, LLR-5701.4, LLR-5701.5, LLR-5701.6,
    LLR-5701.7, LLR-5701.8, LLR-5701.9, LLR-5706.1.
- **AT-5702** — a hostile board file opens and shows safe stages. Write a raw board whose
  projects hold a non-list `stages`, non-object entries, bad/duplicate ids, 5,000 entries, long
  and blank names, control characters, unreadable dates, an end before a start and unknown
  states (`examples.json` `hostile`): open the app, press `P` → `e` on each project — the form
  opens with no traceback and lists the values in `examples.json` `hostile` (e.g. the 5,000
  project lists 32 rows `Stage 0 … Stage 31`, the control project shows `Diseño rapido`); saving
  the long project writes only the normalised stages.
  - Covers HLR-5702, LLR-5702.1, LLR-5702.2, LLR-5702.3, LLR-5702.4, LLR-5702.5, LLR-5702.6,
    LLR-5702.7, LLR-5702.8, LLR-5702.9.
- **AT-5703** — a task's stage. A raw board with tasks holding a valid stage, a control-holding
  stage, a blank/over-long stage, a non-string stage and a `ghost` id: `models.task_stage`
  returns the `examples.json` `task_stage` values; opening and saving the board leaves the
  `ghost` file bytes unchanged; saving the project's stages clears the orphaned task stages per
  `form.orphan`.
  - Covers HLR-5703, LLR-5703.1, LLR-5703.2, LLR-5703.3, LLR-5706.2.
- **AT-5704** — the stage editor. Open `P` → `e` on the three-stage project: the `Stages` label
  reads `examples.json` `stage_label`, rows are `form.prefill.rows`, row 0 is highlighted and
  the fields show `form.prefill.fields`; move the highlight to row 1 and edit its name → the row
  text follows; `alt+n` adds a row `unnamed_row` and focuses `#f-stage-name`, a fresh id matches
  `new_id.pattern`; type a name, press `tab` through start/end/state; `alt+x` removes the
  highlighted row; calling `alt+n` on a 32-stage draft shows `form.too_many.notice`; `n`/`x` in
  the list act, `n`/`x` typed in an input stay text; a project whose stages are named
  `form.hostile_rows` shows each row literally with no span and a click runs nothing.
  - Covers HLR-5704, HLR-5708, LLR-5704.1, LLR-5704.2, LLR-5704.3, LLR-5704.4, LLR-5704.5,
    LLR-5704.6, LLR-5704.7, LLR-5708.1.
- **AT-5705** — date words, state and refusals in place. Open the edit form on a stage and type
  date words in `#f-stage-start`/`#f-stage-end` (`fri`, `+3d`, `dec 11`, `eom`, `jan 11`,
  `today`, `2026-12-01`) and save → the file holds the `examples.json` `date_words` ISO values;
  a blank date saves `null`; type `banana` in start → `date_refusals.start_banana`, form open,
  board unchanged; `banana` in end → `date_refusals.end_banana`; `mañana`, `fri\x07` and a
  100,000-character text → the `date_refusals` texts; start `2026-12-11` end `2026-12-01` →
  `form.refusals.end_before_start`; same-day saves; a blank name → `form.refusals.no_name`; an
  81-character name → `form.refusals.name_too_long`; controls in a name save cleaned; the state
  Select offers `planned`, `active`, `done` and saves the chosen one.
  - Covers HLR-5705, LLR-5705.1, LLR-5705.2, LLR-5705.3, LLR-5705.4.
- **AT-5706** — saving new and edit, orphans, cancel. Create a new project with stages →
  `form.saved_payload` shape; edit a project with tasks staged `s2`/`s3`/`s9`/none: rename `s2`,
  delete it, save → the renamed stage keeps its id, the orphaned tasks read
  `form.orphan.after`; clear all stages and save → the form result carries `form.clear_all.payload`,
  the `"stages"` key is gone and every task of the project has no stage (`form.clear_all.after`);
  open again, add/rename/delete, press `escape` → board file bytes, stages and tasks' stages
  unchanged; the undo stack is unchanged after every save.
  - Covers HLR-5706, LLR-5706.1, LLR-5706.2, LLR-5706.3, LLR-5706.4, LLR-5706.5, LLR-5706.6.
- **AT-5707** — a failed save rolls back. With `Board.save`/`Board.add_project` raising
  `PermissionError(13, "Permission denied")`: `p`, name, one stage, `alt+s` → no project added,
  file bytes and undo stack unchanged, one warning notice `examples.json`
  `messages.save_failed`; `P` → `e`, rename the project, rename and delete stages, `alt+s` →
  project name/stages and tasks' stages restored, picker open unchanged, file bytes and undo
  stack unchanged, same notice, no traceback.
  - Covers HLR-5707, LLR-5707.1, LLR-5707.2.
- **AT-5708** — keys, Windows-first and modal geometry. At 118×30 and 80×24: `p` and `P` → `e`
  open the form; tab order keeps the shipped fields and reaches the stage widgets after Linked
  dates before Save; `alt+s`, `escape`, `alt+t`, `alt+d` act; the key line equals `examples.json`
  `project_key_line`; the box width is `project_box_width`; `.modal-grid` children heights are
  `grid_heights`; the button set is the shipped one; no `KEYMAP` row names stages; the `Stages`
  label shows `alt+n`/`alt+x`; typing `fri` in `#f-start` shows the shipped echo once and typing
  in `#f-stage-name` leaves it untouched.
  - Covers HLR-5708, HLR-5709, LLR-5708.2, LLR-5708.3, LLR-5708.4, LLR-5709.2.
- **AT-5709** — no other surface changed. Rendered kanban, agenda and presentation frames
  of a three-stage board with task stages equal the frames of the same board with those values
  removed; the staged board's gantt is incG3's stage gantt and the bare board's gantt is the
  shipped one byte for byte (amended by R-E5-1); with a three-board registry, opening and saving the project form writes only the
  open board's file; the other boards' bytes, mtimes and folder entries are unchanged and
  opening the form alone writes nothing.
  - Covers HLR-5709, LLR-5709.1, LLR-5709.2.
- **AT-5710** — the people directory's email. Open the `@` people directory, edit a person with
  stored email `email.valid.clean` → `#f-email` shows it; save `email.control.raw` →
  `people.json` holds `email.control.clean`; save `email.long.raw` → `email.long.clean`;
  save `email.shape.raw` → stored and reopened as `email.shape.clean`; a `people.json` entry
  without `email` loads `email.legacy_missing`; board files and `team_sync` output hold no
  email; adding another person leaves a legacy record at `email.record.legacy_keys` and
  `legacy_text`.
  - Covers HLR-5710, LLR-5710.1, LLR-5710.2, LLR-5710.3, LLR-5710.4, LLR-5710.5, LLR-5710.6,
    LLR-5710.7.

## 6. Slice of functions to change (verified at file:line on `b4c8f4b` snapshot)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | models.py | new constants `STAGES_MAX = 32`, `STAGE_NAME_MAX = 80`, `STAGE_ID_MAX = 64`, `STAGE_STATES`, `DEFAULT_STAGE_STATE`, `Stage` dataclass (`id, name, start, end, state, closed`) and the normalisation helpers (`normalise_stage_id`, `normalise_stage_name`, `normalise_stage_date`, `normalise_stage_entry`, `normalise_stages`, `project_stages`, `task_stage`) beside `Project` (`models.py:963`), reusing `strip_controls` (`530`) and `parse_iso` (`782`) | new: the one readers and the rules of I-G1-1 + R-E1-3 (total over any stored value with the readers' rejection set of E3-G1-8, legacy `extra` seats only when the attribute is absent, `task_stage(project, task)` with `project` first, ISO dates, end-before-start, state default, `closed` kept only while `done`) | LLR-5701.3, LLR-5701.4, LLR-5701.7, LLR-5701.8, LLR-5702.1–.9, LLR-5703.1–.3 |
| 2 | models.py | `Project` dataclass (`964-978`) and `_PROJECT_KEYS` (`838-839`) | add `stages: list[dict]` field (default empty), appended after `id` as the last field (E3-G1-2), and `"stages"` to `_PROJECT_KEYS` | LLR-5701.1, LLR-5701.3, LLR-5701.5, LLR-5701.9, LLR-5706.1 |
| 3 | models.py | `Project.from_dict` (`981-1000`) | read `d.get("stages")` through `normalise_stages` into the field (list of stage dicts with `closed`; total; applies to board files and `team.json`) | LLR-5701.3, LLR-5701.5, LLR-5701.7, LLR-5702.1–.9 |
| 4 | models.py | `Task` dataclass (`1004-1041`) and `_TASK_KEYS` (`840-844`) | add `stage: str | None = None` field, appended after `id` as the last field (E3-G1-2) and the one store every writer sets (R-E3-2), and `"stage"` to `_TASK_KEYS` | LLR-5701.2, LLR-5701.4, LLR-5701.8, LLR-5701.9, LLR-5703.1–.3 |
| 5 | models.py | `Task.from_dict` (`1044-1100`) | read `d.get("stage")` through `normalise_stage_id` (total) | LLR-5701.4, LLR-5703.2 |
| 6 | models.py | `Board._to_dict` (`1207-1228`) | drop `"stages"` when empty and `"stage"` when `None`; write normalised stages/task stage; drop raw `extra["stages"]`/`extra["stage"]` from the serialised copy so a legacy raw value cannot resurrect | LLR-5701.1, LLR-5701.2, LLR-5701.8, LLR-5703.3, LLR-5706.1, LLR-5706.2, LLR-5706.6 |
| 7 | models.py | new `apply_project_stages(board, project, stages)` (beside `normalise_stages`) | new: normalise and assign the stages list (keeping `closed` normalisation) and clear the `stage` of every task of the project whose id names no saved stage, an empty list clearing them all (used by both form apply paths) | LLR-5706.1, LLR-5706.2, LLR-5706.5, LLR-5706.6, LLR-5707.2 |
| 8 | modals.py | `ProjectModal.__init__` (`1619-1624`) | keep the stage draft list (existing ids, `closed` and raw date text from `project_stages(project)`), the loading guard and the fresh-id minting | LLR-5704.1–.6, LLR-5705.1–.4, LLR-5706.3, LLR-5706.4 |
| 9 | modals.py | `ProjectModal.BINDINGS` (`1613-1617`) | add priority `alt+n` → `stage_add` and `alt+x` → `stage_delete`; add plain `n`/`x` actions guarded to act only while `#f-stages` has focus (a plain letter typed in an input stays text) | LLR-5704.4, LLR-5704.6, LLR-5708.1, LLR-5708.3 |
| 10 | modals.py | `ProjectModal.compose` (`1626-1682`) and `ProjectModal.DEFAULT_CSS` | yield the `Stages` label `#f-stages-label` (a `Text` piece, no markup parser), `OptionList(id="f-stages")`, `Input` `#f-stage-name`, `#f-stage-start`, `#f-stage-end`, `Select` `#f-stage-state` after the Linked dates row and before the buttons, outside `.modal-grid`; CSS rules only for the new widgets; grid, box, buttons and key line unchanged | LLR-5704.1, LLR-5704.2, LLR-5704.7, LLR-5708.2, LLR-5709.2 |
| 11 | modals.py | new handlers in `ProjectModal` (`_reload_stages`, `_show_stage`, `on_option_list_option_highlighted`, stage field `on_input_changed`/`on_select_changed`, `action_stage_add`, `action_stage_delete`, `_focus_stage_field`) | new: list rows/prefill as `Option(Text(row))` pieces (no markup parser), highlight→fields, fields→draft live (`on_input_changed` handles the stage inputs only and never calls `super()`; Textual's dispatcher still runs `DatePickerMixin.on_input_changed`), add/delete with cap notice `Too many stages — a project takes at most 32.` and fresh 8-hex ids, focus movement | LLR-5704.2–.7, LLR-5708.1, LLR-5708.3, LLR-5708.4 |
| 12 | modals.py | `ProjectModal._save` (`1708-1723`) | after `_read_dates` validate each draft in order (name cleaning/bounds, `dates.read_date_word` on start/end, end-before-start), refuse in place with the exact notices and highlight/focus the offending stage/field, stamp or clear each stage's `closed` day per LLR-5706.5 (R-E1-3), or add `"stages": [...]` to the payload (always, `[]` when the draft is empty) and dismiss | LLR-5705.1–.4, LLR-5706.1–.6 |
| 13 | modals.py | `ProjectPicker._on_edited` (`1815-1831`) | snapshot the project's fields/`extra`/stages and its tasks' stages; always `pop("stages", [])` and apply it through `apply_project_stages` (never a raw `setattr`); wrap `board.save()` in `try/except (OSError, PermissionError)` restoring the snapshot and each task's stage, showing the warning `Could not save the board: <reason>` (title `Project`, markup off), keeping the picker open; success reloads as shipped; no undo entry | LLR-5706.2, LLR-5706.6, LLR-5707.2 |
| 14 | app.py | `TaskboardApp._on_project_added` (`5974-5986`) | pop `"stages"` (default `[]`) and build the project with them; wrap `board.add_project(proj)`/save in `try/except (OSError, PermissionError)` removing the project from `board.projects`, showing the same warning and refreshing; no undo entry | LLR-5706.1, LLR-5707.1 |
| 15 | people.py | `EMAIL_MAX = 120`; `Person` dataclass (`47-51`) gains `email: str = ""`; `Directory._read` (`171-193`), `Directory._commit` (`216-237`), `Directory.add` (`253-266`) and `Directory.edit` (`268-282`) | add the optional `email` field: read it cleaned (absent/non-string reads `""`), store it cleaned under `"email"` in `people.json` through a record builder that writes the key only when non-empty (replacing `asdict(p)` in `_commit`, E3-G1-5); `add`/`edit` take optional `email=""` after `note`, keeping two/three-argument callers; nothing sent or written to a board or team file (R-E1-1) | LLR-5710.1–.7 |
| 16 | modals.py | `PersonForm.compose` (`2790-2810`) and `PersonForm._save` (`2817-2824`) | add the labelled `Email` input `#f-email` after the Note field, prefilled with the person's stored email as given; `_save` reads it and dismisses with the four-field tuple `(name, role, note, email)`, keeping the existing refusal and key line | LLR-5710.4, LLR-5710.5 |

**Count:** 16 slice units in 4 source files (`models.py`, `modals.py`, `app.py`, `people.py`),
inside the increment's cap of 4 and the commission's named files.

No change is needed to `TaskModal` (untouched: its layout, ids and key line are pinned; the
`<`/`>` stage move belongs to incG3 per R-E1-2), `ProjectPicker._project_line`/`_reload` (the
picker's list is unchanged), `ProjectPicker.action_edit` (the modal reads the project's stages
from the passed `project`), `Board.load`/`Board._serialized` (the fields ride
`Project.from_dict`/`Board._to_dict`), `models.Project.from_dict`'s existing fields or
`Task.from_dict`'s existing fields, `keymap.KEYMAP`, `taskboard/views.py`,
`taskboard/team_sync.py`, `taskboard/dates.py`, the report modules, or any test file.
`ProjectModal`'s shipped key line (`modals.py:1680-1682`), `MODAL_KEYS_W`, `FORM_KEYS`,
`DATE_KEYS`, `.modal`/`.modal-grid` CSS and its existing widget ids stay as they are; the new
CSS rules live in `ProjectModal.DEFAULT_CSS` (`modals.py`), not in `taskboard.tcss`.
`PeopleDirectory._saved` (app.py) already passes the form's tuple through `*fields`, so the
four-field `PersonForm` result reaches `Directory.add`/`edit` without changing app.py.

## 7. Windows-first key record

Textual 8.2.8 source inspected in the venv at
`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual`. On Windows the
`WindowsDriver` starts `win32.EventMonitor` (`textual/drivers/windows_driver.py:103`), which reads
`ReadConsoleInputW` `KEY_EVENT` records and feeds each key-down's `uChar.UnicodeChar` to
`XTermParser` (`textual/drivers/win32.py:265-292`); ordinary characters and letters arrive as
their Unicode character, and `_character_to_key` maps single alphanumeric characters to
themselves (`textual/keys.py:341-355`). `alt+<key>` comes from the parser's ESC-prefix path
(`textual/_xterm_parser.py:462-466`), pinned for `ESC s` → `alt+s` by the existing batch canon
LLR-4203.16 / `tests/test_colour_pens.py:209`.

| key used in incG1 | reaches the app on Windows Terminal? | evidence | fallback |
|---|---|---|---|
| `alt+n` (add stage) | yes: ESC-prefixed `n` → `alt+n`; a priority binding on `ProjectModal` acts from any field | `textual/_xterm_parser.py:462-466`; `textual/drivers/win32.py:265-292`; `modals.py` `ProjectModal.BINDINGS` | plain `n` while `#f-stages` has focus |
| `alt+x` (delete stage) | yes: ESC-prefixed `x` → `alt+x`; priority binding on `ProjectModal` | same parser path; `ProjectModal.BINDINGS` | plain `x` while `#f-stages` has focus |
| `n` / `x` in `#f-stages` | yes: plain letters reach the focused `OptionList`, which binds only arrows/enter/home/end/pageup/pagedown, so the dialog binding fires | `textual/widgets/_option_list.py:112-120`; `textual/drivers/win32.py:265-292` | `alt+n` / `alt+x` (same actions from any field) |
| letters/digits/`ñ`/`,`/space/`-`/`_`/`#` typed in `#f-stage-name`, `#f-stage-start`, `#f-stage-end` | yes: Unicode `uChar` reaches the focused `Input` as text; no binding lookup; a plain `n`/`x` typed in an input stays text (`Input.check_consume_key`/`_on_key` stop printable keys) | `textual/widgets/_input.py:498-510,743-754`; `textual/drivers/win32.py:265-292` | `ctrl+v` paste into the field (existing `ProjectModal` binding) |
| `tab` (focus next field/button) | yes: Textual parser's `tab` key (`\t`) reaches focus traversal | `textual/_xterm_parser.py:57`; `textual/drivers/win32.py:265-292` | `shift+tab` backwards; clicking a field focuses it |
| `p` / `P` / `e` / `alt+s` / `escape` / `alt+t` / `alt+d` (shipped keys) | unchanged: same paths as incT1's record | `textual/drivers/win32.py:265-292`; `taskboard/modals.py`; LLR-2407.1 / incT1 §7 | unchanged shipped fallbacks (Save button via `tab`+`enter`; Cancel button) |

No new main-screen key is introduced by incG1; `KEYMAP` is unchanged.

## 8. Counts

10 HLR (5701..5710), 54 LLR (5701.1..5710.7), 10 AT (AT-5701..5710), 54 TC (TC-6301..TC-6514);
4 source files, 16 slice units. Every LLR has one exact negative control. E3 added LLR-5701.8
(TC-6508), LLR-5701.9 (TC-6509), LLR-5704.7 (TC-6510), LLR-5706.6 (TC-6511), LLR-5708.4
(TC-6512) and LLR-5710.7 (TC-6513). E5 added LLR-5708.5 (TC-6514, R-E5-2) and amended
LLR-5709.1, HLR-5709 and AT-5709 (R-E5-1). The batch end added LLR-5704.8 (TC-6515, R-BE-1,
F-CAP-1).

## Amended or superseded canon requirements

| canon id | status | reason / change |
|---|---|---|
| HLR-404 | amended (extended) | a synced `team.json` project entry's `stages` is read through the same loading rule (`Project.from_dict`, LLR-5701.5); an existing board project keeps its own stages because `team_sync.apply_config_to_board`'s shipped field list is unchanged (`team_sync.py` is outside this increment's slice; LLR-5701.6). |
| LLR-404.1 | amended (extended) | `Project.from_dict` shall also read `stages` through the stages loading rule (hostile list/type/id/dup/count/name/date/end-before-start/state rules, HLR-5702); its existing fields' rules stand unchanged. |
| LLR-2102.1 | amended (extended) | `_PROJECT_KEYS` now also includes `stages` (and `_TASK_KEYS` includes `stage`), both fields appended after `id` (LLR-5701.9); `Board._to_dict` drops `stages` when empty and `stage` when `None` in the shipped write-only-when-set pattern (LLR-5701.1/.2). `show_in_present`/`present_rank` behaviour is unchanged. |
| HLR-5546 / LLR-5546.2, LLR-5546.3 | amended (extended) | the project dialog's stage date fields are read through the same shipped date words on save and refuse an unreadable date with the shipped notice, storing the resolved dates (LLR-5705.1/.2); the shipped `#f-start`/`#f-due` behaviour is unchanged. |
| LLR-5545.3 | amended (extended) | the project dialog's new stage date fields carry the placeholders `start` and `end` and never the examples (LLR-5704.1); the shipped `#f-start`/`#f-due` placeholders stay `start`/`due`. |
| HLR-2501 / LLR-2501.1 | amended (extended) | `people.Person` gains `email: str = ""`, read from and written to `people.json` with the one-line cleaning and `email_max` (120), the key written only when non-empty and a record without `email` reading `""` (R-E1-1, LLR-5710.1–.4, LLR-5710.7); the other fields' rules stand unchanged. |
| HLR-2504 / LLR-2504.3 | amended (extended) | `modals.PersonForm` gains the labelled `Email` input `#f-email`, prefilled as given and returned as the fourth field; fields Name, Role, Note keep their relative order and the key line/buttons stay unchanged (R-E1-1, LLR-5710.5–.6). |

Checked and left unchanged (active, pinned by the slice and existing tests): `HLR-402` /
`LLR-402.1` (control-byte rule reused), `LLR-001.4` (ProjectModal keeps its 62-column box),
`LLR-403.1` (grid rules untouched), `LLR-5541.2` (the project dialog's `#f-start`/`#f-due` echo, kept by
LLR-5708.4), `HLR-2407` / `LLR-2407.1` (`alt+s`/`alt+t`/`alt+d`/`esc`,
key line, button inventory and "a plain letter typed in a field stays text" — no new button),
`LLR-604.5` (Linked dates select), `HLR-5424` / `LLR-5424.1`–`.5` (Team select and country
storage), `HLR-2507`/`LLR-2507.1` (team sync carries mentions only, never directory fields —
kept for email in LLR-5710.6), and `LLR-2602.1` (write-only-when-set pattern). No canon
requirement is superseded.

## Cross-increment seams (E3 rulings)

- **R-E3-2 / E3-G1-1:** `Task.stage` is the one store of a task's stage (LLR-5701.8). incG2's
  `t:` task is built with `Task(..., stage=<id>)` (incG2's pass, E3-G2-1); incG3's `<`/`>`
  move and its undo assign and restore `task.stage` (incG3's LLR-5729.5, incG3's pass).
- **E3-G1-6:** every caller reads `models.task_stage(project, task)`; `interfaces.md` I-G1-1's
  one-argument line is corrected; incG2's calls are fixed in incG2's pass (E3-G2-3).
- **E3-G2-8:** deleting a stage in incG1's editor stays allowed (incG1 does not read entries);
  incG2 owns entries and roadblocks whose stage id names no stage of the project.

## Questions for the conductor

Every E1 question was answered in `00-e1-rulings.md` (R-E1-1: people email moved to incG1;
R-E1-2: existing-task stage move moved to incG3; R-E1-3: interfaces amended, `Stage.closed` and
`task_stage(project, task)`; R-E1-4: Q1, Q3, Q5, Q6, Q7 and Q8 accepted as proposed). E3 adds
one question:

- **Q-E3-1 (E3-G1-4, a deviation to confirm):** the review's fix delegates from
  `ProjectModal.on_input_changed` to `DatePickerMixin.on_input_changed`. A Textual 8.2.8 probe
  (`incG1/evidence/e3-dispatch-probe.txt`) shows the dispatcher already runs both classes'
  handlers, so delegating would run the date echo twice, against the shipped rule at
  `taskboard/modals.py:512-526`. LLR-5708.4 keeps the review's goal and its test (the echo still
  updates, once) and forbids the `super()` call. Proposed answer: accept LLR-5708.4 as written.
