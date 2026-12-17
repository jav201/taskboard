# E3 corrections — incG1 (batch 2026-12-17-batch-03)

Applied under `00-e3-rulings.md` (R-E3-1 blanket, R-E3-2 the `Task.stage` field) to
`incG1/01-requirements.md`, `graph-proto-G1.cw.md`, `graph-baseline-G1.cw.md` and `examples/`
(`compute_examples.py` edited and re-run with a throwaway HOME; `examples.json` only gained keys,
no existing value changed). Findings: 1 BLOCKER, 7 MAJOR applied; 1 MINOR applied as a text fix;
2 MINOR to E4.

- **E3-G1-1 (BLOCKER)** → R-E3-2 pinned on incG1's side. Scope bullet and new Definition *Stage fields* (the field is the one store every writer sets; a raw `extra["stage"]` is never written); HLR-5701 traceability + R-E3-2; new **LLR-5701.8** (TC-6348, the field read by `task_stage(project, task)` before and after save/reload; an extra-only writer reads none and writes no key); AT-5701; slice rows 1, 4, 6; new section *Cross-increment seams (E3 rulings)*. Graph: `task_stage`, `Task`, `Task.from_dict` (its ambiguous legacy example replaced), `Board._to_dict`, `[Data: Task.stage]`. Examples: `task_stage.field_writer`, `task_stage.extra_writer`. The writers' side is in the siblings' passes: incG2's `t:` builds `Task(..., stage=<id>)` (E3-G2-1); incG3's `<`/`>` and undo assign/restore `task.stage` (incG3 LLR-5729.5).
- **E3-G1-2 (MAJOR)** → `Project.stages` and `Task.stage` appended after `id` (the last field). Scope bullet + Definition *Stage fields*; new **LLR-5701.9** (TC-6349); slice rows 2, 4; canon LLR-2102.1 row. Graph: `Project` and `Task` `in:` reordered (stage/stages last), func text. Examples: `fields.*` (computed from the shipped dataclasses; the probe uses priority `high`, not the default, so the NC can fail).
- **E3-G1-3 (MAJOR)** → the form result always carries `"stages"` (`[]` when empty); only `Board._to_dict` omits an empty list. LLR-5706.1 statement + NC; new **LLR-5706.6** (TC-6351, clearing every stage on an edit); AT-5706; slice rows 6, 7, 12, 13 (`pop("stages", [])` + `apply_project_stages`, never a raw `setattr`), 14. Graph: `ProjectModal._save`, `ProjectPicker._on_edited`, `TaskboardApp._on_project_added`, `apply_project_stages`, `Board._to_dict`. Examples: `form.clear_all`.
- **E3-G1-4 (MAJOR, applied with a deviation — see Q-E3-1)** → new **LLR-5708.4** (TC-6352): the stage handler updates the draft for the three stage inputs only, and the shipped `#f-start`/`#f-due` echo keeps updating once per change. The review's "delegate to `super()`" is NOT applied. A Textual 8.2.8 probe (`incG1/evidence/e3-dispatch-probe.txt`; `textual/message_pump.py:743-800`) shows the dispatcher already runs both the dialog's and the mixin's handler. Delegating would therefore run the echo twice, against the shipped rule at `taskboard/modals.py:512-526`. LLR-5708.4 forbids the `super()` call and keeps the review's test. Also: AT-5708; slice row 11; `LLR-5541.2` added to the canon "checked" list; *Questions* Q-E3-1. Graph: `ProjectModal.on_input_changed`, new `DatePickerMixin.on_input_changed` (an UNCHANGED guard in proto; the shipped node in the baseline).
- **E3-G1-5 (MAJOR)** → `people.json` writes `email` only when non-empty. LLR-5710.1 wording; new **LLR-5710.7** (TC-6353: a legacy record keeps its keys and bytes; NC `asdict`); AT-5710; slice row 15 (+ `Directory._commit` `216-237`); canon HLR-2501 row. Graph: new `Directory._commit` (CHANGED in proto; shipped `asdict` node in baseline) with edges `Directory.add/edit ──▶ Directory._commit ──▶ [Data: Person.email]` (baseline: `──▶ [Data: people.json]`); `[Data: Person.email]`. Examples: `email.record`.
- **E3-G1-6 (MAJOR)** → `interfaces.md` I-G1-1's stale `task_stage(task)` bullet now reads `task_stage(project, task)` from the `Task.stage` field. It was changed identically in the G1 and G2 snapshots. incG1's own text already used two arguments, so no LLR changed. Also: *Cross-increment seams*; graph *Proposed interface changes* item 3. incG2's one-argument calls are fixed in incG2's pass (E3-G2-3).
- **E3-G1-7 (MAJOR)** → new **LLR-5704.7** (TC-6350): `#f-stages` rows and the `Stages` label are `Text` pieces (`Option(Text(row))`), and hostile names render literally with no span or click. Also: AT-5704; slice rows 10, 11. Graph: `ProjectModal.compose`, `ProjectModal._reload_stages`. Examples: `form.hostile_rows`.
- **E3-G1-8 (MAJOR)** → explicit rejection set. New Definition *The readers' rejection set*: `None`, `str`, `int`, `float`, `bool`, `list`, `tuple` and `dict` are rejected; any other object reads its attribute, or legacy `extra` only when the attribute is absent. Rewrote the Definitions *Stored stages of a project* and *Task's stage*. LLR-5701.3: statement, threshold now on `project_stages_read.*`, NC. LLR-5701.4: statement and NC. LLR-5703.1 wording; slice row 1. Graph: `project_stages`, `task_stage`. Examples: `project_stages_read` (a new mirror, `project_stages_of`, which `task_stage_of` now uses for membership; no existing value changed).
- **E3-G1-9 (MINOR)** → E4 addendum (a design change, not a text fix).
- **E3-G1-10 (MINOR, text fix applied)** → LLR-5710.3 threshold reads `email.long.clean` (120 `a`).
- **E3-G1-11 (MINOR, impl)** → E4 addendum.

Header Ids line and §8 Counts updated (TC-6301..6353).

## Addenda for E4

- **E3-G1-9 (MINOR):** the plain `n`/`x` keys need a guarded path. Use either two actions — `stage_add`/`stage_delete` for the priority `alt` keys, and `stage_add_in_list`/`stage_delete_in_list` acting only when `self.focused` is `#f-stages` — or an `on_key` gate. Name it in `ProjectModal.BINDINGS` and the graph. Add a TC that presses `n`/`x` with focus on `#f-color` and on `#save` and proves no stage change.
- **E3-G1-11 (MINOR, impl):** retype `PersonForm` as `ModalScreen[tuple[str, str, str, str] | None]` and update its docstring to the four-field tuple `(name, role, note, email)`; no behaviour change.
- **E3-G1-4 implementation note:** `ProjectModal.on_input_changed` must not call `super()`. TC-6352 asserts the echo handler runs once per change. Rerun `tests/test_date_echo.py` (TC-5861, TC-5877) at E4/E5.
- **E3-G1-5 implementation note:** replace `asdict(p)` in `Directory._commit` with the record builder. Rerun `tests/test_people_directory.py`, `tests/test_people_view.py` and `tests/test_people_picker.py`; their exact four-key records must stay green.
- **Cross-increment (E3-G1-1):** incG3's `action_stage_move` and its undo must assign and restore `task.stage`, the field. That is LLR-5729.5 in incG3's pass, and it goes with E3-G3-3.
- **Pre-existing coverage drift in `graph-proto-G1.cw.md`, left as found (predates E3):** every id is still covered, but five lines do not match the nodes' `req:` lines:
  - HLR-5702 omits `normalise_stage_date`;
  - HLR-5706 lists `Project`, whose `req:` has no HLR-5706;
  - LLR-5704.4 omits `_reload_stages`;
  - LLR-5704.5 omits `ProjectModal.__init__`;
  - LLR-5710.6 lists `PersonForm._save`, whose `req:` has no LLR-5710.6.

- **TC id overlap (batch level, for the conductor):** each increment was given a block of 40
  TC ids: incG1 6301–6340, incG2 6341–6380, incG3 6381–6420, incG4 6421–6460.
  - incG1 had already run past its block at E1 (TC-6340..6347), and its E3 TCs continue that
    sequence (TC-6348..6353).
  - So incG1's TC-6341..6353 overlap incG2's TC-6341..6353.
  - No free id range could be assigned safely here: incG3's E3 pass already reaches TC-6491 and
    incG4's TC-6465.
  - A batch-end renumbering of incG1's 13 overflow TCs is needed.
- **`interfaces.md`:** the G1 snapshot's copy now matches the G2 snapshot's. It holds the
  I-G1-1 `task_stage(project, task)` line (E3-G1-6) and incG2's I-G2-1 change: Roadblock
  `opened`/`last_note`/`next` become ISO strings (E3-G2-7), with its Amendments line.

## Final lint and counts

```
not read=0 nodes=24 entities=3 edges=17   (graph-baseline-G1.cw.md)
not read=0 nodes=39 entities=6 edges=53   (graph-proto-G1.cw.md)
```

Requirements: 10 HLR, 53 LLR (was 47; new LLR-5701.8, LLR-5701.9, LLR-5704.7, LLR-5706.6,
LLR-5708.4, LLR-5710.7), 10 AT, 53 TC (TC-6301..TC-6353). Coverage list: 63 ids, all present.
