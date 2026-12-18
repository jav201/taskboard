# E4 implementer hand-back — incG1 (stages in the model, the project form's stage editor, the people email)

Batch 2026-12-17-batch-03 · worktree `taskboard-wt/g1-impl` · implementer: Claude (Opus 5.5) · no git state changed.

## Verdict

All four source files changed, nothing else in `taskboard/`. Every example I could run held:
**layer 0 140/140 + 3/3, pilot 111/111 + 15/15 + 2/2**. One example tension (F-1) and the graph deviations are listed below.
Law guards: **73 passed**. Named regressions (`test_date_echo`, the three people tests, plus the modal laws
`test_modal_keys`, `test_details_grid`): **166 passed**. No tests written (role card).

## Files changed (`git diff --stat`)

```
 taskboard/app.py    |  16 +++-
 taskboard/modals.py | 262 +++++++++++++++++++++++++++++++++++++++++++++++++---
 taskboard/models.py | 195 +++++++++++++++++++++++++++++++++++++-
 taskboard/people.py |  41 +++++---
 4 files changed, 488 insertions(+), 26 deletions(-)
```

- `taskboard/models.py`: `STAGES_MAX`, `STAGE_NAME_MAX`, `STAGE_ID_MAX`, `STAGE_STATES`, `DEFAULT_STAGE_STATE`,
  frozen `Stage(id, name, start, end, state, closed)`, `normalise_stage_id`, `clean_stage_name` (new, see D-1),
  `normalise_stage_name`, `normalise_stage_date`, `normalise_stage_entry`, `normalise_stages`, `project_stages`,
  `task_stage(project, task)`, `apply_project_stages`; `Project.stages` / `Task.stage` appended after `id`;
  `"stages"`/`"stage"` in `_PROJECT_KEYS`/`_TASK_KEYS`; `Project.from_dict`/`Task.from_dict` read them;
  `Board._to_dict` writes them only when set and drops raw `extra["stages"]`/`extra["stage"]`.
- `taskboard/modals.py`: `ProjectModal` stage editor (label, `#f-stages`, `#f-stage-name`, `#f-stage-start`,
  `#f-stage-end`, `#f-stage-state`; bindings `alt+n`/`alt+x` priority + guarded plain `n`/`x`; draft, add, delete,
  validation, `closed` stamping, `"stages"` always in the result); `ProjectPicker._on_edited` applies stages through
  `apply_project_stages` and rolls back on `OSError`; `PersonForm` gains `#f-email`, returns a 4-tuple, typed
  `ModalScreen[tuple[str, str, str, str] | None]` (E3-G1-11).
- `taskboard/app.py`: `_on_project_added` pops `stages`, builds the project with them, rolls back on `OSError`
  (notice `Could not save the board: <reason>`, title `Project`, markup off).
- `taskboard/people.py`: `EMAIL_MAX = 120`, `Person.email`, read/written cleaned; `_record(p)` replaces `asdict(p)`
  (email key only when non-empty, E3-G1-5); `add`/`edit` take `email=""` after `note`.

## Examples run

Probe scripts are saved beside this file (`e4-probe-*.py`); each forces a throwaway HOME before importing
`taskboard`, touches no clipboard and writes only under `mktemp` folders. Clock frozen to `examples.json today`
(2026-12-17) by replacing `date` in `taskboard.app/models/views/modals` (pilot probes).

### 1. Layer 0 — readers, hostile values, stored shape, team.json, apply, email (all `examples.json` keys)

```
cd /tmp/g1probe && HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -I \
  /home/javierg/github/taskboard-wt/g1-impl/.dev-flow/2026-12-17-batch-03/incG1/evidence/e4-probe-l0.py /home/javierg/github/taskboard-wt/g1-impl
```
```
HELD stages_max
HELD stage_name_max
HELD stage_id_max
HELD stage_states
HELD email_max
HELD psr.with_stages
HELD psr.none
HELD psr.dict
HELD psr.int
HELD psr.legacy_no_attribute
HELD psr.field_empty_legacy_present
HELD psr.rejected str
HELD psr.rejected int
HELD psr.rejected float
HELD psr.rejected bool
HELD psr.rejected list
HELD psr.rejected tuple
HELD psr.rejected dict
HELD stage_record_keys
HELD ts.valid
HELD ts.cleaned
HELD ts.no_stage
HELD ts.non_task
HELD ts.hostile 7
HELD ts.hostile via task 7
HELD ts.hostile None
HELD ts.hostile via task None
HELD ts.hostile ''
HELD ts.hostile via task ''
HELD ts.hostile '   '
HELD ts.hostile via task '   '
HELD ts.hostile 'aaaaaaaaaaaaaaaaaaa
HELD ts.hostile via task 'aaaaaaaaaaaaaaaaaaa
HELD ts.hostile 'aaaaaaaaaaaaaaaaaaa
HELD ts.hostile via task 'aaaaaaaaaaaaaaaaaaa
HELD ts.hostile 's 1'
HELD ts.hostile via task 's 1'
HELD ts.hostile ' s\x07u n '
HELD ts.hostile via task ' s\x07u n '
HELD ts.hostile 's01'
HELD ts.hostile via task 's01'
HELD ts.unknown.with_project
HELD ts.unknown.without_project
HELD ts.legacy.no_attribute
HELD ts.legacy.none_attribute
HELD hostile.not_list 's1'
HELD hostile.not_list {'id': 's1', 'name': 'A'}
HELD hostile.not_list 7
HELD hostile.not_list True
HELD hostile.not_list None
HELD hostile.non_objects
HELD hostile.bad_ids 7
HELD hostile.bad_ids ''
HELD hostile.bad_ids '   '
HELD hostile.bad_ids 's 1'
HELD hostile.bad_ids 'aaaaaaaaaaa
HELD hostile.bad_ids 'aaaaaaaaaaa
HELD hostile.bad_ids ' s\x0701 '
HELD hostile.bad_ids 's2'
HELD hostile.duplicates
HELD hostile.controls
HELD hostile.names 'aaaaaaaaaaaa'
HELD hostile.names '   '
HELD hostile.names 'None'
HELD hostile.names '7'
HELD hostile.names '  Diseño\n  r'
HELD hostile.names 'word word wo'
HELD hostile.dates '2026-12-01'
HELD hostile.dates '20261201'
HELD hostile.dates '2026-W49-2'
HELD hostile.dates '2026-1-5'
HELD hostile.dates '2026-02-30'
HELD hostile.dates 7
HELD hostile.dates None
HELD hostile.dates ''
HELD hostile.dates '2026-12-01\x07'
HELD hostile.end_before_start
HELD hostile.same_day
HELD hostile.end_only
HELD hostile.states 'planned'
HELD hostile.states 'active'
HELD hostile.states 'done'
HELD hostile.states 'PLANNED'
HELD hostile.states 'blocked'
HELD hostile.states ''
HELD hostile.states 7
HELD hostile.states None
HELD hostile.states ' done '
HELD hostile.count
HELD hostile.count.len
HELD hostile.thirty_three
HELD closed.read_done
HELD closed.read_bad
HELD closed.read_not_done
HELD fields.task_last
HELD fields.task_before_last
HELD fields.project_last
HELD fields.project_before_last
HELD fields.positional_probe
HELD fields.task_fourth
HELD fields.project_positional_stages
HELD stored.with_stages
HELD stored.without_stages
HELD stored.task_with_stage
HELD stored.task_without_stage
HELD stored.roundtrip byte-identical (with stages)
HELD stored.roundtrip byte-identical (no stages)
HELD stored.no stage keys
HELD ghost reads None
HELD ghost bytes unchanged
HELD field_writer.before
HELD extra_writer.before
HELD field_writer.stored keys
HELD extra_writer.stored has no stage
HELD field_writer.after_reload
HELD extra_writer.after_reload
HELD team.new project stages
HELD team.hostile stages
HELD team.existing keeps its three
HELD form.orphan.after
HELD form.orphan other project untouched
HELD form.clear_all.stages
HELD form.clear_all.after
HELD form.clear_all.stored_project
HELD email.valid stored
HELD email.control stored
HELD email.control reloaded
HELD email.long stored
HELD email.long reloaded
HELD email.shape stored
HELD email.shape reloaded
HELD email.spaces stored
HELD email.spaces reloaded
HELD email.empty stored
HELD email.empty reloaded
HELD email.legacy_missing
HELD email.record.legacy_keys
HELD email.record.legacy_text
HELD email.record.with_email
HELD email.two-arg add kept

140/140 held
exit 0
```
**Held 140/140** — covers LLR-5701.1–.9 (incl. `task_stage.field_writer`/`extra_writer`, `fields.*`, byte-identical
round-trips, `team.json` new/hostile/existing), LLR-5702.1–.9, LLR-5703.1–.3, `form.orphan`, `form.clear_all`,
LLR-5710.1–.4, .7 (`email.record.*`).

### 2. Layer 0 — LLR-5710.6, the team push and the board file hold no email

```
cd /tmp/g1probe && HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -I \
  /home/javierg/github/taskboard-wt/g1-impl/.dev-flow/2026-12-17-batch-03/incG1/evidence/e4-probe-l0b.py /home/javierg/github/taskboard-wt/g1-impl
```
```
push ok: True | files: ['board.me.json']
HELD LLR-5710.6 team push holds no email
HELD LLR-5710.6 board file holds no email
HELD LLR-5710.6 people.json holds it
exit 0
```
**Held 3/3.**

### 3. Pilot — the stage editor through `TaskboardApp.run_test` (118×30 and 80×24)

```
cd /tmp/g1probe && HOME=$(mktemp -d) timeout 900 /home/javierg/github/taskboard/.venv/bin/python -I \
  /home/javierg/github/taskboard-wt/g1-impl/.dev-flow/2026-12-17-batch-03/incG1/evidence/e4-probe-l1.py /home/javierg/github/taskboard-wt/g1-impl
```
```
HELD prefill.rows @118x30
HELD prefill.highlight @118x30
HELD prefill.fields @118x30
HELD label text @118x30
HELD placeholders @118x30
HELD state options @118x30
HELD none inside .modal-grid @118x30
HELD buttons @118x30
HELD box width @118x30
HELD grid heights @118x30
HELD key line @118x30
HELD label width fits @118x30
HELD tab f-date-links -> f-stages @118x30
HELD tab order after f-stages @118x30
HELD prefill.rows @80x24
HELD prefill.highlight @80x24
HELD prefill.fields @80x24
HELD label text @80x24
HELD placeholders @80x24
HELD state options @80x24
HELD none inside .modal-grid @80x24
HELD buttons @80x24
HELD box width @80x24
HELD grid heights @80x24
HELD key line @80x24
HELD label width fits @80x24
HELD tab f-date-links -> f-stages @80x24
HELD tab order after f-stages @80x24
HELD LLR-5704.3 row1 fields
HELD LLR-5704.3 row text follows
HELD LLR-5704.3 board bytes unchanged
HELD back to row 0 fields
HELD row 1 keeps typed name
HELD alt+n rows
HELD alt+n highlight
HELD alt+n row text
HELD alt+n fields
HELD alt+n focus
HELD alt+n new id pattern
HELD n/x typed in #f-stage-name stay text
HELD row text follows typed name
HELD n/x typed in #f-stage-start stay text
HELD n/x typed in #f-stage-end stay text
HELD n/x typed in #f-name stay text
HELD n in list adds
HELD x in list deletes
HELD n/x with focus on #f-color no stage change
HELD n/x with focus on #save no stage change
HELD board bytes unchanged through edits
HELD alt+x rows
HELD alt+x highlight
HELD alt+x fields
HELD delete last -> empty
HELD alt+x on empty changes nothing
HELD bytes unchanged
HELD too_many count
HELD too_many highlight/fields unchanged
HELD too_many notice
HELD 31-stage draft adds the 32nd
HELD hostile row [b]x[/b]
HELD hostile row [@click=app.quit]x[/]
HELD hostile row [link=https://example.com]x[/link]
HELD click on a hostile row runs nothing
HELD date word 'fri'
HELD date word '+3d'
HELD date word 'dec 11'
HELD date word 'eom'
HELD date word 'jan 11'
HELD date word 'today'
HELD date word '2026-12-01'
HELD refusal start_banana
HELD refusal end_banana
HELD refusal start_ime
HELD refusal start_control
HELD refusal start_long
HELD refusal end_before_start
HELD refusal no_name
HELD refusal name_too_long
HELD accepted same_day
HELD accepted end_only
HELD accepted name 80
HELD accepted controls name
HELD new project prefill
HELD new.saved ids pattern
HELD new.saved payload (ids minted; new done stamped today)
HELD new.undo unchanged
HELD new.empty payload writes no stages key
HELD orphan.after
HELD orphan saved ids
HELD orphan s1 keeps closed
HELD edit undo unchanged
HELD rename keeps id and tasks
HELD clear_all.payload
HELD clear_all.stored_project
HELD clear_all.after
HELD clear_all in memory
HELD cancel (escape) leaves everything
HELD cancel (cancel) leaves everything
HELD cancelled new project adds none
HELD closed editor
HELD rollback new
HELD rollback edit
HELD rollback picker lists the project unchanged
HELD echo once per change
HELD echo text
HELD echo changed no stage draft
HELD typing in stage name leaves the echo
HELD PersonForm #f-email prefill
HELD PersonForm dismisses 4-tuple
HELD PersonForm reopen shows stored
HELD email not in board file

111/111 held
exit 0
```
**Held 111/111** — LLR-5704.1–.7 (incl. `form.hostile_rows`, a click runs nothing), LLR-5705.1–.4 (`date_words`,
every `date_refusals` key, `form.refusals.*`, same day, end only, 80-char name, control name), LLR-5706.1–.6,
`stage_closed.editor`, LLR-5707.1–.2 (rollback on both paths), LLR-5708.1–.4 (alt keys posted as the terminal
delivers them `Key("alt+n","n")`; plain `n`/`x` in `#f-stage-name`, `#f-stage-start`, `#f-stage-end`, `#f-name`
stay text; **E3-G1-9: `n`/`x` with focus on `#f-color` and on `#save` change no stage**; key line, tab order,
echo runs once per change), LLR-5709.2 geometry (box 62, grid heights), LLR-5710.5 (`#f-email`).

Two probe expectations of mine were wrong on the first run and were corrected in the probe, not the product:
(a) Textual 8.2.8's `Input` selects its text on focus, so typing after `focus()` replaces it — the probe now
types the whole `Diseño 2` (the LLR-5704.3 threshold's own text); (b) `pilot.click` on `#f-stages` was outside
the visible region at 118×30 — the probe scrolls the list into view first.

### 4. Pilot — AT-5702 hostile board, LLR-5709.2 three-board registry, LLR-5709.1 frames

```
cd /tmp/g1probe && HOME=$(mktemp -d) timeout 600 /home/javierg/github/taskboard/.venv/bin/python -I \
  /home/javierg/github/taskboard-wt/g1-impl/.dev-flow/2026-12-17-batch-03/incG1/evidence/e4-probe-l1b.py /home/javierg/github/taskboard-wt/g1-impl
cd /tmp/g1probe && HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -I \
  /home/javierg/github/taskboard-wt/g1-impl/.dev-flow/2026-12-17-batch-03/incG1/evidence/e4-probe-l1c.py /home/javierg/github/taskboard-wt/g1-impl
```
```
HELD AT-5702 project NotList rows
HELD AT-5702 project NonObj rows
HELD AT-5702 project Dups rows
HELD AT-5702 project Long rows
HELD AT-5702 saving the long project writes 32 normalised stages
HELD AT-5702 project Ctrl rows
HELD AT-5702 end-before-start shows start, no end
HELD LLR-5709.2 opening the form writes nothing
HELD LLR-5709.2 saving changes the open board
HELD LLR-5709.2 other boards' bytes, mtimes and folders unchanged
HELD LLR-5709.2 open board folder has no sidecar
HELD LLR-5709.1 kanban frame identical with/without stages
HELD LLR-5709.1 gantt frame identical with/without stages
HELD LLR-5709.1 agenda frame identical with/without stages
HELD LLR-5709.1 swimlanes frame identical with/without stages

15/15 held
exit 0
HELD LLR-5709.1 presentation (gantt) frame identical with/without stages
HELD LLR-5709.1 presentation (split) frame identical with/without stages
```
**Held 15/15 + 2/2.** Note for the test author: the first run of "opening the form writes nothing" failed because
I snapshotted the open board right after `run_test` started — the app's own start-up save (shipped, not the
form) rewrites it. Snapshotted after the start-up settles, it held. LLR-5709.1's "lanes" frame was checked as
`swimlanes`; the presentation as `render_present` (`gantt` and `split`).

### 5. Shipped suites (the owner's test scope)

```
HOME=$(mktemp -d) .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_markup_census.py \
  tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
73 passed in 115.00s (0:01:55)
HOME=$(mktemp -d) .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_date_echo.py \
  tests/test_people_directory.py tests/test_people_view.py tests/test_people_picker.py tests/test_modal_keys.py tests/test_details_grid.py
166 passed in 144.08s (0:02:24)
```
`test_modal_keys.py` and `test_details_grid.py` are not in the named list; I ran them because HLR-5708/5709 cite
the modal inventory and grid laws they hold. Not run: `test_project_tags_app.py`, `test_edit_window.py` and the
rest of the suite (scope rule).

## Finding (example vs example)

- **F-1 — `form.saved_payload` vs `stage_closed.editor.new_done` on the NEW path (LLR-5706.1).** The LLR-5706.1
  threshold says a project created with `p` holds `form.saved_payload`, whose first stage is `done` with
  `closed` `2026-11-27`. A stage created in the new-project form has no stored `closed`, and R-E1-3 /
  LLR-5706.5 (`stage_closed.editor.new_done` = `2026-12-17`) stamp TODAY when it is set done. I followed
  LLR-5706.5 and its example: the probe compares the new-path save with `saved_payload` except ids (minted) and
  `closed` of the done stage (TODAY). `saved_payload` as written holds on the edit path (s1 stays done). The
  tester should build TC-6329 from `saved_payload`'s shape with `new_done` for a new done stage.

## Deviations from `graph-proto-G1.cw.md`

- **D-1** `models.clean_stage_name` (new helper): the one-line cleaning shared by `normalise_stage_name` (stored
  names, then the 80-cut and `Untitled`) and `ProjectModal` (typed names, refused when blank or over 80).
- **D-2** `ProjectModal._show_stage()` takes no index; it shows `self._stage_index`, the draft the fields write.
  Extra private helpers: `on_mount`, `_row_text`, `_highlight`, `_stage_refused`, `_read_stages`,
  `_stage_list_focused`.
- **D-3** The "loading guard" is Textual's `self.prevent(Input.Changed, Select.Changed)` (and
  `prevent(OptionList.OptionHighlighted)` when the form moves the highlight itself), not a boolean flag: a flag
  cannot catch the `Changed` messages Textual queues on a programmatic `value` set, which would arrive after the
  flag was reset and write one stage's text into another.
- **D-4** E3-G1-9: the guarded path is two actions, `stage_add_in_list` / `stage_delete_in_list`, bound to plain
  `n` / `x` (non-priority) in `ProjectModal.BINDINGS`; each raises `SkipAction` unless `#f-stages` has focus, so the
  key goes on as usual (an `Input` already consumes printable keys before the binding is looked up). The graph
  still names only "plain `n`/`x` act only while `#f-stages` has focus": **the conductor should add the two
  actions to the graph** (not my file). The TC with focus on `#f-color` and `#save` is left to the tester; the
  probe held it.
- **D-5** `people._record(p)` is the graph's unnamed "record builder".
- **D-6** Layout: `#f-stage-start`, `#f-stage-end`, `#f-stage-state` sit in one `Horizontal#f-stage-row` (an id the
  requirements do not name); every required id, placeholder, option and the order list → name → start → end →
  state → Save hold. New CSS lives only in `ProjectModal.DEFAULT_CSS` (`#f-stages:focus` uses the accent, a focus
  role, as `#proj-list:focus` does).
- **D-7** `_save` order: dates → tags (batch 5's field, absent from the `b4c8f4b` snapshot) → stages.
- **D-8** `ProjectPicker._on_edited` failure path restores memory and calls `_reload(keep)` but not
  `refresh_view` (memory is as before, so the view is too). `_on_project_added` removes the project by identity
  in place (`projects[:] = …`) and refreshes.
- **D-9** `PersonForm.compose` prefills with `getattr(p, "email", "")`.

## Risks / notes for E5

- Typing in the stage fields while no stage exists (new project before `alt+n`) is ignored: nothing in the
  requirements says otherwise. The owner may want `alt+n` to be obvious (it is on the `Stages` label).
- A stored task `stage` that is not a usable id (e.g. `7`) reads None and is not kept in `extra`, so the next
  save drops it (the graph's `Task.from_dict` rule). LLR-5703.3's byte-identical `ghost` round-trip holds for a
  file in the app's key order (`"stage"` last, after `id`).
- The batch-level TC id overlap (incG1 TC-6501..6513 vs incG2) is still open (e3-corrections).
- Cross-increment: incG3's `<`/`>` and undo must set `task.stage` (the field); incG2's `t:` must build
  `Task(..., stage=<id>)`.
