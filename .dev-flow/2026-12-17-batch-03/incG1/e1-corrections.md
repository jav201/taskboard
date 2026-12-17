# E1 corrections — incG1 — rulings applied (batch 2026-12-17-batch-03)

Source: `.dev-flow/2026-12-17-batch-03/00-e1-rulings.md`. Every edit is in
`incG1/01-requirements.md` and its `incG1/examples/`; `examples/compute_examples.py` was updated
and re-run with a throwaway `HOME` to regenerate `examples/examples.json`. Counts changed from
9 HLR / 39 LLR / 9 AT / 39 TC / 3 files / 14 slice units to 10 HLR / 47 LLR / 10 AT / 47 TC /
4 files / 16 slice units.

## R-E1-1 — the people directory's email moved to incG1 (files 4: models.py, modals.py, app.py, people.py)

- `examples/compute_examples.py`: added `EMAIL_MAX = 120`, the email cleaning rule
  (`strip_controls`, whitespace collapse/trim, cut to 120 then trim) and the `email` examples
  (`max`, `valid`, `control`, `long`, `shape`, `spaces`, `empty`, `legacy_missing`); re-ran the
  script with a temp HOME.
- Requirements: scope In gains the people directory's email (stored in `people.json`, shown in
  the `@` people form, cleaned, non-address shape kept as shown, never sent or written to a
  board/team file); scope Not in drops "people e-mail (incG2)", keeps sending out and adds the
  task-editor stakeholder attachment as incG2; files list becomes `models.py`, `modals.py`,
  `app.py`, `people.py`; Definitions gain *Email*; new **HLR-5710** and **LLR-5710.1**–**.6**
  (store/load/legacy missing, control/whitespace cleaning, length cut, non-address shape kept,
  `PersonForm` `#f-email` shown/saved, local-only never sent) with **TC-6342**–**TC-6347**;
  new **AT-5710**; slice rows 15 (people.py `EMAIL_MAX`, `Person`, `Directory._read`/`add`/`edit`)
  and 16 (`PersonForm.compose`/`_save`, labelled `Email` `#f-email`, four-field tuple);
  canon amendments added for `HLR-2501`/`LLR-2501.1` and `HLR-2504`/`LLR-2504.3`.
- LLR ids: LLR-5710.1, LLR-5710.2, LLR-5710.3, LLR-5710.4, LLR-5710.5, LLR-5710.6.

## R-E1-3 — interface amendments: `Stage.closed` and `task_stage(project, task)`

- `examples/compute_examples.py`: `normalise_stage_entry` adds `closed` (normalised by the
  stage-date rule only while `state == "done"`, else `None`); `stored_shape.stage_record_keys`
  becomes `id, name, start, end, state, closed`; `PORTAL_STAGES`, `form.saved_stage` and
  `form.saved_payload` carry `closed` (`2026-11-27` for the done stage, `None` otherwise);
  `stage_closed` adds `read_done`, `read_bad`, `read_not_done` and the editor transitions
  `becomes_done`, `leaves_done`, `stays_done`, `new_done`, `new_planned`. `task_stage_of`
  signature becomes `(project, task)` and all `task_stage` / `legacy_extra` / `unknown` calls
  pass `project` first; examples re-run with a temp HOME.
- Requirements: Definitions *Stage* adds `closed` in the record key order (strict ISO date while
  `done`, else `null`), *Stage draft* carries `closed`, *Task's stage* and *Task* signature is
  `models.task_stage(project, task)`. HLR-5701 statement and validation updated; HLR-5702 adds
  hostile `closed`; HLR-5703 validation updated; HLR-5706 statement adds stamping/clearing
  `closed`. **LLR-5701.1** keys add `closed`; **LLR-5701.3** `Stage` carries `closed`;
  **LLR-5701.4** signature `task_stage(project, task)` with `project` first / `project=None`
  membership skip; **LLR-5701.5** adds `closed` `null`; **LLR-5703.3** threshold wording uses
  `project` supplied vs `project=None`; **LLR-5706.1**/.2 mention `closed`; **LLR-5706.5** (new)
  writes/keeps/clears `closed` on state transitions; new **LLR-5701.7** reading `closed`
  (strict ISO only while `done`). New TCs: **TC-6340** (LLR-5701.7) and **TC-6341**
  (LLR-5706.5); AT-5701 covers LLR-5701.7, AT-5706 covers LLR-5706.5. Slice rows 1, 3, 7, 8, 12
  reference `closed` / the new signature.
- LLR ids: LLR-5701.1, LLR-5701.3, LLR-5701.4, LLR-5701.5, LLR-5701.7, LLR-5703.3, LLR-5706.1,
  LLR-5706.2, LLR-5706.5.

## R-E1-4 — accepted answers (G1 Q1, Q3, Q5, Q6, Q7, Q8) and the remaining questions

- Q1 (stored fields `Project.stages` / `Task.stage`), Q3 (stage editor design), Q5 (bounds and
  repair rules), Q6 (keys on the `Stages` label), Q7 (save-failure title `Project`) and Q8
  (`team.json` / existing projects) were accepted as proposed; the requirements already carried
  those rules (LLR-5701.1–.6, LLR-5702.3/.5/.6/.8/.9, LLR-5704.1/.4/.6, LLR-5706.1, LLR-5707.1/.2)
  and the `Changes` above cite the accepted answers for Q2 (now R-E1-3's `task_stage(project,
  task)`) and Q4 (moved to incG3 by R-E1-2).
- All eight answered items were deleted from `## Questions for the conductor`; the section now
  says none — every E1 question was answered in `00-e1-rulings.md` (no new questions). The
  scope Not-in line records that the existing-task stage move belongs to incG3 (R-E1-2).
- LLR ids touched only through the cited rulings: LLR-5701.1–.6, LLR-5702.3/.5/.6/.8/.9,
  LLR-5704.1/.4/.6, LLR-5706.1, LLR-5707.1/.2.

## Counts correction

- `## 8. Counts`: "10 HLR (5701..5710), 47 LLR (5701.1..5710.6), 10 AT (AT-5701..5710), 47 TC
  (TC-6301..TC-6347); 4 source files, 16 slice units. Every LLR has one exact negative control."
